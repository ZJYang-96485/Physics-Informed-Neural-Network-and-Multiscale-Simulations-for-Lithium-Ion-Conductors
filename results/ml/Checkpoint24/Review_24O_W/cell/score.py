"""Independent event, error and transfer scorer. No calibration code is loaded."""
from pathlib import Path
import argparse, sys
import numpy as np
from records import (HERE, PIN, PLAN, REGIMES, HELD, STEPS, AMP, T0, T1, check, rows, save, require,
                     read_json, write_json, digest, payload, read_book, freeze)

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

def audit(c,s,y,arms,info):
    t,i,v,q,temp,e=y.T
    q=q-q[0]
    obs=first(v>=4.1995)
    key=dict(cell=c,step=s,rate_C=AMP[s]/3.5)
    native=dict(**key,native_s=obs,drop_s=first((t>5)&(i<AMP[s]*.99)),initial_A=i[0],
         max_A=max(i),I900_A=i[-1],V900_V=v[-1],T900_C=temp[-1],Tmax_C=temp.max(),Q900_Ah=q[-1],
         E900_Wh=e[-1]-e[0],added_mAh=1000*(q[-1]-q[T0]),counter_residual_mAh=q[-1]*1000-np.trapezoid(i)/3.6,
         work_residual_Wh=e[-1]-e[0]-np.trapezoid(i*v)/3600,table_sha256=payload(y))
    physical=[]
    vol=2*.615*.058*71.e-6*(1-.171)
    for arm,p in arms.items():
        sv=(p['A_ext_m2']+p['A_slot_wet_m2'])/p['V_m3']
        Imax=p['j_range_A_m2'][1]*sv*vol
        Qmax=96485.33212*vol*(50165.26498633016-p['cbar_range_mol_m3'][0])/3600
        physical.append(dict(**key,arm=arm,upper_volume_m3=vol,Imax_A=Imax,Qmax_Ah=Qmax,
            I_start_margin_A=Imax-i[0],I_event_margin_A=None if obs is None else Imax-i[obs],
            I_worst_margin_A=Imax-i.max(),I_first_s=first(i>Imax),Q_first_s=first(q>Qmax),
            Q_margin_240_Ah=Qmax-q[T0],Q_margin_900_Ah=Qmax-q[-1],T_proxy_departure_s=first(abs(temp-25)>1e-8),
            assignment='excluded',depth_inventory_reference='unknown'))
    supports=[]
    for regime,rule in REGIMES.items():
        if s not in rule['test']:
            continue
        for name,x in [('I_A',i),('q_Ah',q),('T_C',temp)]:
            lo,hi=info[regime][name]
            mask=(x<lo)|(x>hi)
            supports.append(dict(**key,regime=regime,variable=name,dev_min=lo,dev_max=hi,observed_min=x.min(),
                            observed_max=x.max(),first_outside_s=first(mask),out_of_range=int(mask.sum()),
                            prefix_out_of_range=int(mask[:T0+1].sum()),suffix_out_of_range=int(mask[T0+1:].sum())))
    return native,physical,supports

def plot_rows(c,regime,model,x,origin):
    onset=first(x[:,1]>=4.1995,origin)
    indexes=set(range(origin,T1+1,5))
    if onset is not None:
        indexes.update(range(max(origin,onset-2),min(T1,onset+2)+1))
    ans=[]
    for t in sorted(indexes):
        i,v,q,temp=x[t-origin,:4]
        ans.append(dict(cell=c,regime=regime,model=model,t_s=t,I_A=round(i,8),V_V=round(v,9),
                        dQ_mAh=round(1000*q,6),T_C=round(temp,6),onset_s=onset))
    return ans

def statistics(results):
    bykey={(r['regime'],r['step'],r['model'],r['variant'],r['cell']):r for r in results}
    require(len(bykey)==len(results)==204,'Missing predictions')
    boot=PLAN['score']['bootstrap']
    draws=np.random.default_rng(boot['seed']).integers(0,4,size=(boot['n'],4))
    summaries,gains,scatter,sens,screen=[],[],[],[],[]
    for regime,rule in REGIMES.items():
        for s in rule['test']:
            keys=dict(regime=regime,step=s,rate_C=AMP[s]/3.5)
            def get(m,variant='main'):
                if m=='rate':
                    variant='main'
                return [bykey[regime,s,m,variant,c] for c in HELD]
            contenders=CONTROLS+(('rate',) if regime=='all' else ())
            for m in contenders+NEW:
                group=get(m)
                summary=dict(**keys,model=m,cells=len(group))
                for metric in ['observed_censored','predicted_censored','missed','false_switch','early','late']:
                    summary[metric]=sum(r[metric] for r in group)
                for metric in (*METRICS,'Q_error_mAh','taper_bias_A','timing_s','suffix_I_bias_A','suffix_V_bias_mV',
                        'suffix_T_bias_K','I900_error_A','V900_error_mV','V900_abs_mV','T900_error_K','T900_abs_K',
                        'signed_before_mAh','signed_timing_mAh','signed_decay_mAh','residual_mAh','energy_error_Wh',
                        'aligned_taper_MAE_A','aligned_decay_mAh','aligned_timing_mAh','both_taper_MAE_A',
                        'drop_timing_s','drop_taper_MAE_A'):
                    vals=[r[metric] for r in group if r[metric] is not None]
                    summary[metric]=np.mean(vals) if vals else None
                    if metric in METRICS:
                        summary[metric+'_n']=len(vals)
                        summary[metric+'_median']=np.median(vals) if vals else None
                        summary[metric+'_worst']=max(vals) if vals else None
                summaries.append(summary)
                if m!='rate':
                    for a,b in zip(group,get(m,'half')):
                        sens.append(dict(**keys,cell=a['cell'],model=m,**{k+'_half_minus_main':finite_diff(b[k],a[k])
                                     for k in (*METRICS,'Q_error_mAh','predicted_proxy_s','I900_error_A')}))
            passed=[]
            for ref in contenders:
                ctrl=get(ref)
                cand=get('be37')
                ch=get(ref,'half')
                ph=get('be37','half')
                for metric in METRICS:
                    diff=[]
                    perturb=[]
                    for a,b,ah,bh in zip(ctrl,cand,ch,ph):
                        d=finite_diff(a[metric],b[metric])
                        dh=finite_diff(ah[metric],bh[metric])
                        scatter.append(dict(**keys,reference=ref,cell=a['cell'],metric=metric,
                                           gain=d,gain_half=dh,shift=finite_diff(dh,d)))
                        if d is not None:
                            diff.append(d)
                            if dh is not None:
                                perturb.append(abs(dh-d))
                    lo=hi=None
                    if len(diff)==4:
                        lo,hi=np.quantile(np.array(diff)[draws].mean(axis=1),[.025,.975])
                    allowance=max(perturb) if len(perturb)==4 else None
                    win=int(lo is not None and allowance is not None and lo>allowance)
                    if metric in PRIMARY:
                        passed.append(win)
                    gains.append(dict(**keys,reference=ref,candidate='be37',metric=metric,n=len(diff),
                        mean_gain=np.mean(diff) if diff else None,median_gain=np.median(diff) if diff else None,
                        worst_gain=min(diff) if diff else None,lo=lo,hi=hi,half_step_allowance=allowance,
                        above_allowance=win,seed=boot['seed'],draws=boot['n'] if len(diff)==4 else 0))
            screen.append(dict(**keys,controls=len(contenders),required=len(passed),passed=sum(passed),promote=int(all(passed))))
    return summaries,gains,scatter,sens,screen

def run(books,kit,legacy,forecast,out,guard=False):
    require(not out.exists(),'Choose a fresh scores directory')
    check(forecast)
    ledger=read_json(forecast/'inputs.json')
    require(ledger['source_pins']==PIN and all(digest(HERE/f)==h for f,h in ledger['script_and_plan'].items()),'Changed lock')
    ctrl=rows(forecast/'controller.csv')
    info=read_json(forecast/'fits.json')
    pred={}
    with np.load(forecast/'predictions.npz',allow_pickle=False) as z:
        for r in ctrl:
            x=z[r['sha256']]
            require(x.shape==(661,5) and np.isfinite(x).all() and payload(x)==r['sha256']==r['trash_suffix_sha256'],
                    'Prediction digest mismatch')
            pred[r['id']]=x
    require(len(pred)==204,'Incomplete predictions')
    anchors=read_json(kit/'reference/events.json',PIN['kit_events_with_workbook_hashes'])
    arms=read_json(legacy/'solver/parameters.json',PIN['parameters'])['arms']
    old=legacy/'cell/scores/per_case.csv'
    require(digest(old)==PIN['legacy_scores'],'Wrong 24N baseline')
    old_rows={(int(r['cell']),int(r['step']),r['model'],r['variant']):r for r in rows(old)}
    print('Verified forecast and source identities before opening evaluation outcomes.',flush=True)
    prefix={(int(r['cell']),int(r['step'])):r['array_sha256'] for r in rows(forecast/'inputs.csv')}
    labels,raw,support,physical,coordinates={},{},[],[],[]
    for c in HELD:
        logs,_=read_book(books,anchors['native_sha256'],c,{s:T1 for s in STEPS})
        for (cell,s),y in logs.items():
            require(payload(y[:T0+1])==prefix[c,s],'Prefix changed')
            native,ph,sup=audit(c,s,y,arms,info)
            labels[c,s]=y
            raw[c,s]=native
            support.extend(sup)
            physical.extend(ph)
            if s==36:
                z=y[:,1:].copy()
                z[:,2]-=z[T0,2]
                coordinates.extend(plot_rows(c,'observed','measured',z,0))
    # Replicate all 108 existing predictions on the new reader before evaluating additions.
    results,replicate=[],[]
    for r in sorted(ctrl,key=lambda rec:rec['model'] in NEW or rec['regime']!='all'):
        c,s=int(r['cell']),int(r['step'])
        model,variant=r['model'],r['variant']
        x=pred[r['id']]
        y=labels[c,s]
        scores=compare(y,x,AMP[s])
        if r['regime']=='all' and model not in NEW:
            oldrow=old_rows[c,s,model,variant]
            errors=[]
            for k,v in scores.items():
                if k not in oldrow:
                    continue
                require((oldrow[k]=='')==(v is None),f'Censor mismatch {k}')
                if v is not None:
                    errors.append(abs(float(oldrow[k])-v))
            require(len(errors)>15 and max(errors)<PLAN['forecast']['criteria']['legacy_scores_abs'],
                    f'24N score mismatch {r["id"]} {errors}')
            replicate.append(dict(id=r['id'],values_checked=len(errors),max_absolute_difference=max(errors)))
        else:
            require(len(replicate)==108,'Legacy comparisons incomplete')
        if s==36 and variant=='main':
            coordinates.extend(plot_rows(c,r['regime'],model,x,T0))
        results.append(dict(id=r['id'],regime=r['regime'],cell=c,step=s,rate_C=AMP[s]/3.5,model=model,variant=variant,**scores))
    summary,gain,scatter,sens,screen=statistics(results)
    if guard:
        sys.path.insert(0,str(Path.cwd()))
        import manage
        with manage.mutex():
            print('Checked before write',manage.check()['status'],flush=True)
    out.mkdir(parents=True)
    for name,data in [('per_case',results),('summary',summary),('paired',gain),('scatter',scatter),
            ('sensitivity',sens),('screen',screen),('native',list(raw.values())),('support',support),
            ('domain',physical),('plot',coordinates),('replication',replicate)]:
        save(out/(name+'.csv'),data)
    write_json(out/'receipt.json',dict(locked_forecasts=digest(forecast/'manifest.json'),scorer=digest(Path(__file__)),
                  reader=digest(HERE/'records.py'),native=digest(out/'native.csv'),scores=len(results),distinct_cells=4,
                  new_cells=0,plateau='first V >= 4.1995',proxy='first I < 0.99 * command after 5 s',
                  gain='reference loss minus BE37 loss',resampling=PLAN['score']['bootstrap']))
    freeze(out)
    for z in summary:
        print(z['regime'],z['rate_C'],z['model'],*[round(z[m],7) if z[m] is not None else '-' for m in PRIMARY])
    print('Verified',len(replicate),'24N cases, score digest',digest(out/'manifest.json'))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for field in ['books','legacy','kit','forecast','out']:
        p.add_argument('--'+field,type=Path,required=True)
    p.add_argument('--guard',action='store_true')
    run(**vars(p.parse_args()))
