"""Independent measurement scoring from 24O definitions and new sensitivity tables."""
from common import *
CLOCK=np.arange(T0,T1+1)
PRIMARY=('Q_abs_mAh','taper_MAE_A')
METRICS=PRIMARY+('timing_abs_s','suffix_I_MAE_A','I900_abs_A','suffix_V_MAE_mV','suffix_T_MAE_K')
CONTROLS=('area','sphere','electrical','kernel')
NEW=('be37','exp37')

def first(mask,offset=0):
    idx=np.flatnonzero(mask)
    return int(idx[0]+offset) if len(idx) else None

def integral(z,a=T0,b=T1):
    return float(np.trapezoid(z[a-T0:b-T0+1]))

def mean(z,start=T0):
    return integral(z,start)/(T1-start) if start is not None and start<T1 else None

def finite_diff(a,b):
    return a-b if a is not None and b is not None else None

def compare(y,x,command):
    i,v,q,temp,e=y[T0:,1:].T
    ip,vp,qp,tp,ep=x.T
    require(np.array_equal(x[0],[i[0],v[0],0.,temp[0],0.]),'Prefix mismatch')
    obs,pred=first(v>=4.1995,T0),first(vp>=4.1995,T0)
    drop=first((y[:,0]>5)&(y[:,1]<.99*command))
    drop_p=first(ip<.99*command,T0)
    require(drop is None or drop>=T0,'Drop precedes forecast')
    lag=finite_diff(pred,obs)
    err=ip-i
    a,b=sorted([obs or T1,pred or T1])
    pre,unequal,shared=[integral(err,u,w)/3.6 for u,w in [(T0,a),(a,b),(b,T1)]]
    charge=1000*(qp[-1]-(q[-1]-q[0]))
    qp_res=qp[-1]*1000-integral(ip)/3.6
    q_res=(q[-1]-q[0])*1000-integral(i)/3.6
    residual=qp_res-q_res
    require(abs(charge-pre-unequal-shared-residual)<1e-8,'Signed phase accounting failed')
    aligned=decay=timing=span=None
    if lag is not None and b<T1:
        span=T1-b
        mismatch=ip[pred-T0:pred-T0+span+1]-i[obs-T0:obs-T0+span+1]
        aligned=float(np.trapezoid(abs(mismatch))/span)
        decay=float(np.trapezoid(mismatch)/3.6)
        timing=(integral(ip,a,pred)-integral(i,a,obs)+
                integral(ip,pred+span,T1)-integral(i,obs+span,T1))/3.6
        require(abs(charge-pre-timing-decay-residual)<1e-8,'Aligned phase accounting failed')
    return dict(observed_proxy_s=obs,predicted_proxy_s=pred,timing_s=lag,timing_abs_s=None if lag is None else abs(lag),
                observed_censored=int(obs is None),predicted_censored=int(pred is None),
                missed=int(obs is not None and pred is None),false_switch=int(obs is None and pred is not None),
                early=int(lag is not None and lag<0),late=int(lag is not None and lag>0),
                observed_drop_s=drop,predicted_drop_s=drop_p,drop_timing_s=finite_diff(drop_p,drop),
                drop_taper_MAE_A=mean(abs(err),drop),measured_delta_Ah=q[-1]-q[0],predicted_delta_Ah=qp[-1],
                Q_error_mAh=charge,Q_abs_mAh=abs(charge),taper_MAE_A=mean(abs(err),obs),taper_bias_A=mean(err,obs),
                suffix_I_MAE_A=mean(abs(err)),suffix_I_bias_A=mean(err),
                suffix_V_MAE_mV=mean(abs(vp-v))*1000,suffix_V_bias_mV=mean(vp-v)*1000,
                suffix_T_MAE_K=mean(abs(tp-temp)),suffix_T_bias_K=mean(tp-temp),
                I900_A=ip[-1],I900_error_A=err[-1],I900_abs_A=abs(err[-1]),
                V900_V=vp[-1],V900_error_mV=1000*(vp[-1]-v[-1]),V900_abs_mV=1000*abs(vp[-1]-v[-1]),
                T900_C=tp[-1],T900_error_K=tp[-1]-temp[-1],T900_abs_K=abs(tp[-1]-temp[-1]),
                signed_before_mAh=pre,signed_timing_mAh=unequal,signed_decay_mAh=shared,residual_mAh=residual,
                quadrature_pred_mAh=qp_res,quadrature_observed_mAh=q_res,both_taper_MAE_A=mean(abs(err),b),
                aligned_support_s=span,aligned_taper_MAE_A=aligned,aligned_decay_mAh=decay,aligned_timing_mAh=timing,
                energy_error_Wh=ep[-1]-(e[-1]-e[0]),pred_E_residual_Wh=ep[-1]-integral(ip*vp)/3600,
                measured_E_residual_Wh=e[-1]-e[0]-integral(i*v)/3600)


def enhanced(y,x,amp,cv):
    r=compare(y,x,amp)
    i,v,q,temp,_=y[T0:,1:].T
    ie,ve=x[:,0]-i,x[:,1]-v
    obs=r['observed_proxy_s']
    early_end=obs if obs else T1
    sample=np.flatnonzero(v[::2]>=4.1995)
    onset=int(T0+sample[0]*2) if len(sample) else None
    r.update(log_s=cv if cv is not None and cv<=T1 else None,
        log_taper_A=mean(abs(ie),cv) if cv is not None and cv<T1 else None,
        grid2_s=onset,grid2_A=None if onset is None or onset>=T1 else np.trapezoid(abs(ie[onset-T0::2]),dx=2)/(T1-onset),
        Q_integral_abs_mAh=abs(x[-1,2]*1000-np.trapezoid(i)/3.6),
        voltage_CC_mV=1000*integral(ve,T0,early_end)/(early_end-T0),
        voltage_CV_mV=1000*mean(ve,obs) if obs is not None and obs<T1 else None,
        charge_support_s=T1-T0)
    if cv is not None and cv<T1:
        r['I_at_log_A']=i[cv-T0]
    else:
        r['I_at_log_A']=None
    return r

def state_account(y,x,fit,model,bias):
    """Retrospective substitution after forecast and primary score. Each array starts at t=0."""
    U,info,modes,_=fit
    coeff=info['fits'][model]['beta']
    b0,bq,rl,rh,ba,bt=coeff[:6]
    second=info['form']=='quadratic'
    mg=coeff[7 if second else 6:]
    i,v,q,temp,_=y[:,1:].T
    q=q-q[0]
    ip=np.r_[i[:T0],x[:,0]]
    vp=np.r_[v[:T0],x[:,1]]
    qp=np.r_[q[:T0],x[:,2]+q[T0]]
    tp=np.r_[temp[:T0],x[:,3]]
    u=np.interp(q*1000,np.arange(3001),U)
    up=np.interp(qp*1000,np.arange(3001),U)
    def resistance(z):
        return rl*(1-z)**2+2*coeff[6]*z*(1-z)+rh*z*z if second else rl+(rh-rl)*z
    def terms(a):
        z=y.copy()
        z[:,1]=a
        return modes[model].terms(z)@mg
    r=resistance(q/3.)
    memory=terms(i)
    on_observed=u+b0+bq*q/3+i*r+ba*np.arcsinh(i/3.5)+bt*(temp-25)+bias+memory
    current=(ip-i)*r+ba*(np.arcsinh(ip/3.5)-np.arcsinh(i/3.5))
    state=(up-u)+bq*(qp-q)/3+ip*(resistance(qp/3)-r)
    thermal=bt*(tp-temp)
    lag=terms(ip)-memory
    closure=vp-(on_observed+current+state+thermal+lag)
    require(np.max(abs(closure[T0+1:]))<1e-8,'Substitution accounting')
    return dict(free_bias_mV=1000*(vp-v),current_error_A=ip-i,charge_error_mAh=1000*(qp-q),T_error_K=tp-temp,
            observed_state_bias_mV=1000*(on_observed-v),current_term_mV=1000*current,charge_term_mV=1000*state,
            predicted_T_term_mV=1000*thermal,predicted_memory_term_mV=1000*lag,
            ref_minus_V_mV=1000*(u-v),intercept_offset_mV=1000*(b0+bias+np.zeros_like(i)),
            charge_slope_mV=1000*bq*q/3,resistance_mV=1000*i*r,kinetic_mV=1000*ba*np.arcsinh(i/3.5),
            measured_T_term_mV=1000*bt*(temp-25),measured_memory_term_mV=1000*memory,
            closure_uV=1e6*closure)

def avg(values):
    valid=[v for v in values if v is not None]
    return np.mean(valid) if valid else None

def collect(details):
    """Index primary and scenario comparisons using one common whole-cell draw matrix."""
    index={(r['regime'],r['step'],r['form'],r['model'],r['variant'],r['cell']):r for r in details}
    summary,leave,contrasts,decisions=[],[],[],[]
    rng=np.random.default_rng(240301)
    draws=rng.integers(0,4,(10000,4))
    def compare_pair(ref,target,what):
        results=[]
        for metric in PRIMARY:
            def difference(var='main',col=metric):
                vals=[finite_diff(x[col],z[col]) for x,z in zip(group(*ref,var),group(*target,var))]
                return np.array(vals) if None not in vals else None
            diff=difference()
            support_keys=['half','sensor_lo','sensor_hi','trim','integral','grid2','drop','log']
            context=dict(**keys,kind=what,reference='_'.join(ref),candidate='_'.join(target),metric=metric)
            if diff is None:
                contrasts.append(dict(**context,n=0,mean=None,lo=None,hi=None,loo_min=None,loo_max=None,
                    **{k+'_gain':None for k in support_keys},half_allowance=None,max_shift=None,
                    bootstrap_pass=0,robust=0))
                results.append((False,False))
                continue
            lo,hi=np.quantile(diff[draws].mean(axis=1),[.025,.975])
            checks={k:difference(k) for k in support_keys[:4]}
            checks.update(integral=difference(col='Q_integral_abs_mAh') if metric==PRIMARY[0] else diff,
                          grid2=difference(col='grid2_A') if metric==PRIMARY[1] else diff,
                          drop=difference(col='drop_taper_MAE_A') if metric==PRIMARY[1] else diff,
                          log=difference(col='log_taper_A') if metric==PRIMARY[1] else diff)
            guard=float(max(abs(diff-checks['half'])))
            worst=max(max(abs(diff-v)) for v in checks.values() if v is not None)
            means={k+'_gain':v.mean() if v is not None else None for k,v in checks.items()}
            loo=(diff.sum()-diff)/3
            ok=bool(lo>guard)
            robust=ok and min(loo)>0 and all(v is not None and v.mean()>0 for v in checks.values())
            contrasts.append(dict(**context,n=len(diff),mean=diff.mean(),lo=lo,hi=hi,loo_min=min(loo),loo_max=max(loo),
                         **means,half_allowance=guard,max_shift=worst,bootstrap_pass=int(ok),robust=int(robust)))
            results.append((ok,robust))
        return all(a for a,b in results),all(b for a,b in results)
    for regime,rule in REGIMES.items():
        for step in rule['test']:
            keys=dict(regime=regime,step=step,rate_C=AMP[step]/3.5)
            def group(form,model,var='main'):
                if model=='rate':
                    form='linear'
                    if var=='half':
                        var='main'
                return [index[regime,step,form,model,var,c] for c in HELD]
            for form in FORMS:
                for model in MODELS+(('rate',) if form=='linear' and regime=='all' else ()):
                    main=group(form,model)
                    row=dict(**keys,form=form,model=model,cells=len(main))
                    for k in ('observed_censored','predicted_censored','missed','false_switch','early','late'):
                        row[k]=sum(x[k] for x in main)
                    for k in (*METRICS,'Q_error_mAh','taper_bias_A','timing_s','signed_before_mAh','signed_timing_mAh',
                            'signed_decay_mAh','residual_mAh','aligned_taper_MAE_A','I900_error_A','T900_error_K',
                            'voltage_CC_mV','voltage_CV_mV','Q_integral_abs_mAh','grid2_A','drop_taper_MAE_A','log_taper_A'):
                        row[k]=avg(x[k] for x in main)
                    row['taper_n']=sum(x['taper_MAE_A'] is not None for x in main)
                    for variant in ('half','sensor_lo','sensor_hi','trim'):
                        for k in PRIMARY:
                            row[variant+'_'+k]=avg(x[k] for x in group(form,model,variant))
                    summary.append(row)
                    for c in HELD:
                        retained=[x for x in main if x['cell']!=c]
                        leave.append(dict(**keys,form=form,model=model,removed_cell=c,
                            **{k:avg(x[k] for x in retained) for k in METRICS}))
                wanted=(form,'be37')
                tests=[compare_pair((form,name),wanted,'memory') for name in CONTROLS]
                if regime=='all':
                    tests.append(compare_pair(('linear','rate'),wanted,'memory'))
                decisions.append(dict(**keys,form=form,comparators=len(tests),
                      both_clear=sum(a for a,b in tests),both_robust=sum(b for a,b in tests),
                      all_clear=int(all(a for a,b in tests)),all_robust=int(all(b for a,b in tests))))
            for name in MODELS:
                compare_pair(('linear',name),('quadratic',name),'correction')
    return summary,leave,contrasts,decisions
