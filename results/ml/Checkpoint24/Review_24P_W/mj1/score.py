"""Score only after replaying each immutable trajectory and verifying its forecast hash."""
from common import *
from forecast import calibrations,forecast,VARIANTS,label,cases
from metrics import enhanced,collect,state_account

def regenerate():
    verify_folder(HERE/'frozen')
    receipt=read(HERE/'frozen/freeze.json')
    require(receipt['source']==sha(DATA/'manifest.json') and all(sha(HERE/k)==v for k,v in receipt['scripts'].items()),'Changed input')
    fits,prefix=calibrations()
    ctrl=rows(HERE/'frozen/controllers.csv.gz')
    predicted={}
    for r,meta in zip(cases(),ctrl,strict=True):
        require(r['id']==meta['id'],'Case order')
        x,stats=forecast(r,fits,prefix[r['cell'],r['step']])
        require(payload(x)==meta['prediction_sha256'],r['id']+' unreadable lock')
        predicted[r['id']]=(x,stats)
    print('Rebuilt',len(ctrl),'verified cases before opening measured suffix.',flush=True)
    return fits,prefix,predicted

def load_labels(prefix):
    verify_folder(DATA)
    labels=inputs(DATA/'suffix.csv.gz')
    y={k:np.vstack([v,labels[k]]) for k,v in prefix.items()}
    events={(int(r['cell']),int(r['step'])):r for r in rows(DATA/'events.csv.gz')}
    require(all(np.array_equal(v[:,0],np.arange(901)) for v in y.values()),'Incomplete evaluation')
    return y,events

def sampled(x):
    return {k:(float(format(v,'.12g')) if isinstance(v,(float,np.floating)) else v) for k,v in x.items()}

def coords(c,regime,form,model,x,t0):
    ans=[]
    onset=np.flatnonzero(x[:,1]>=4.1995)
    ticks=set(range(t0,901,10))
    if len(onset):
        ticks.update(range(t0+onset[0]-2,t0+onset[0]+3))
    for t in sorted(ticks):
        if t<t0 or t>900:
            continue
        i,v,q,temp,_=x[t-t0]
        ans.append(dict(cell=c,regime=regime,form=form,model=model,
                     t_s=t,I_A=round(i,8),V_V=round(v,9),added_mAh=round(q*1000,6),T1_C=round(temp,6)))
    return ans

def score(legacy,out):
    fits,pre,frozen=regenerate()
    y,events=load_labels(pre)
    old={r['id']:r for r in rows(checked_legacy(legacy,'scores/per_case.csv'))}
    details,info,leaks,errors,plot=[],[],[],[],[]
    rng=np.random.default_rng(240416)
    for c in HELD:
        observed=y[c,36][:,1:].copy()
        observed[:,2]-=observed[T0,2]
        plot.extend(coords(c,'observed','native','measured',observed,0))
    for r in cases():
        c,s,m,form,reg,v=(r[k] for k in ['cell','step','model','form','regime','variant'])
        x,stats=frozen[r['id']]
        raw=y[c,s]
        trim,h,delta=VARIANTS[v]
        measured=raw.copy()
        measured[:,2]+=delta
        evt=events[c,s]['log_s']
        scores=enhanced(measured,x,AMP[s],int(evt) if evt else None)
        details.append(dict(**r,**scores))
        if form=='linear' and v in ('main','half'):
            row=old[f'{reg}_c{c}s{s}_{m}_{v}']
            for k,val in scores.items():
                if k in row:
                    require((val is None)==(row[k]==''),'Changed censoring')
                    if val is not None:
                        errors.append(abs(val-float(row[k])))
        if v=='main':
            # Delete the suffix (already done in regenerate), supply it, and permute all six fields independently.
            altered=raw.copy()
            for j in range(6):
                altered[T0+1:,j]=rng.permutation(altered[T0+1:,j])
            a,st=forecast(r,fits,raw)
            b,st2=forecast(r,fits,altered)
            require(payload(x)==payload(a)==payload(b) and stats==st==st2,'Label leakage')
            leaks.append(dict(id=r['id'],deleted=payload(x),full=payload(a),shuffled=payload(b)))
            if s==36 and m in ('area','be37','rate','electrical'):
                plot.extend(coords(c,reg,form,m,x,T0))
            if m!='rate':
                fit=fits[label(reg,form,trim)]
                acc=state_account(raw,x,fit,m,stats['offset_mV']*.001)
                moments=[300,580,900]
                if scores['observed_proxy_s'] is not None:
                    moments.append(scores['observed_proxy_s'])
                for time in sorted(set(moments)):
                    j=time-T0
                    info.append(dict(id=r['id'],cell=c,step=s,regime=reg,form=form,model=m,t_s=time,
                         I_A=raw[time,1],V_V=raw[time,2],Q_Ah=raw[time,3],T1_C=raw[time,4],
                         I_hat_A=x[j,0],V_hat_V=x[j,1],added_hat_Ah=x[j,2],T1_hat_C=x[j,3],
                         **{k:z[time] for k,z in acc.items()}))
    require(max(errors)<1e-7 and len(leaks)==204,'Historical score or leakage discrepancy')
    summary,leave,paired,decisions=collect(details)
    primary=[r for r in details if r['variant']=='main']
    alternative=[{k:r[k] for k in ('id','cell','step','regime','form','model','variant','Q_abs_mAh','Q_error_mAh',
                         'taper_MAE_A','observed_proxy_s','predicted_proxy_s','missed','false_switch','suffix_V_MAE_mV')}
                 for r in details if r['variant']!='main']
    tables={'primary':primary,'sensitivity':alternative,'state':info,'leakage':leaks,'plot':plot,'summary':summary,
             'leave_one_out':leave,'pairs':paired,'screen':decisions}
    files={name+'.csv.gz':table([sampled(r) for r in group]) for name,group in tables.items()}
    files['receipt.json']=encoded(dict(score_scripts={n:sha(HERE/n) for n in ('metrics.py','score.py')},
                  freeze=sha(HERE/'frozen/manifest.json'),cases=len(details),leak_tests=len(leaks),
                  historical_cases=204,historical_metrics=len(errors),max_abs_error=max(errors),
                  independent_cells=4,unseen_cells=0,bootstrap_seed=240301,draws=10000,leak_seed=240416))
    print('Report bytes',{k:len(v) for k,v in files.items()})
    commit(out,files)
    for r in summary:
        if r['step']==36:
            print(r['regime'],r['form'],r['model'],r['Q_abs_mAh'],r['taper_MAE_A'])
    print('Historical accuracy',max(errors))

if __name__=='__main__':
    score(*map(Path,sys.argv[1:]))
