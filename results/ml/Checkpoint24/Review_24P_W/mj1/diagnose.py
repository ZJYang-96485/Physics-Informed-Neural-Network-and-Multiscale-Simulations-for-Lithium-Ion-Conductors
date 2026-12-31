"""Descriptive checks after scoring. No calibration or scoring inputs changed."""
import math
from audit import *
from statistics import mean,stdev

def ranges(folder):
    pins={r['file']:r['sha256'] for r in rows(DATA/'books.csv.gz')}
    out=[]
    for c in TRAIN+HELD:
        with book(folder,c,pins) as z:
            blocks,_,info,_,_=stream(z,c)
        require(info['current_range']=='+15/-15A(0.3A/3A/6A/15A)','Unexpected range list')
        for s in STEPS:
            rr=blocks[s]
            require(all(seconds(r[2])==j for j,r in enumerate(rr)),'Unexpected high-rate clock')
            current=np.array([float(r[4]) for r in rr])
            for threshold in [6.,3.,.3]:
                desc=np.flatnonzero((current[1:]<=threshold)&(current[:-1]>threshold))+1
                rec=dict(cell=c,step=s,range_A=threshold,descending_crossings=len(desc))
                first=int(desc[0]) if len(desc) else None
                choices=[]
                if first is not None:
                    for j in range(max(1,first-2),min(first+3,len(rr))):
                        x,y=rr[j-1:j+1]
                        q=(float(y[6])-float(x[6]))*1000-(float(x[4])+float(y[4]))/7.2
                        e=(float(y[7])-float(x[7]))*1000-(float(x[4])*float(x[5])+float(y[4])*float(y[5]))/7.2
                        dt=(datetime.fromisoformat(y[8])-datetime.fromisoformat(x[8])).total_seconds()
                        choices.append(dict(max_Q_t_s=j,point=y[0],I_prev_A=x[4],I_A=y[4],
                            delta_V_mV=1e3*(float(y[5])-float(x[5])),delta_T_K=float(y[10])-float(x[10]),
                            dt_wall_s=dt,dt_total_s=seconds(y[3])-seconds(x[3]),Q_error_mAh=q,E_error_mWh=e))
                hit=max(choices,key=lambda r:abs(r['Q_error_mAh'])) if choices else {}
                out.append(dict(**rec,first_s=first,**hit))
        del blocks
    for r in out:
        for k in out[0]:
            r.setdefault(k,None)
    return out

def data_stats():
    pre=inputs(DATA/'prefix.csv.gz')
    suf=inputs(DATA/'suffix.csv.gz')
    dev=inputs(DATA/'development.csv.gz')
    y={**dev,**{k:np.vstack([v,suf[k]]) for k,v in pre.items()}}
    out=[]
    for s in STEPS:
        for group,cells in [('train',TRAIN),('evaluation',HELD)]:
            for t in [0,240,300,580,900]:
                samples=[y[c,s] for c in cells]
                z=np.array([a[t,1:] for a in samples])
                rec=dict(step=s,group=group,t_s=t)
                for k,vec in zip(COLS[1:],z.T):
                    rec[k+'_mean']=mean(vec)
                    rec[k+'_sd']=stdev(vec)
                rec['command_error_mA']=1e3*(rec['I_A_mean']-AMP[s])
                rec['min_T1_C']=min(z[:,3])
                rec['max_T1_C']=max(z[:,3])
                out.append(rec)
    return out

def score_stats():
    scores=HERE/'scores'
    states=rows(scores/'state.csv.gz')
    scores=rows(scores/'primary.csv.gz')
    diag=[]
    for reg in REGIMES:
        for law in FORMS:
            for t in [300,580,900]:
                subset=[r for r in states if r['step']=='36' and r['model']=='be37' and r['form']==law
                    and r['regime']==reg and int(r['t_s'])==t]
                require(len(subset)==4,'Missing anchor')
                after=False
                result=dict(regime=reg,form=law,t_s=t)
                for k in subset[0]:
                    after|=k=='I_A'
                    if after:
                        vec=[float(r[k]) for r in subset]
                        result[k]=mean(vec)
                        if k in ('free_bias_mV','observed_state_bias_mV','current_error_A'):
                            result[k+'_lo']=min(vec)
                            result[k+'_hi']=max(vec)
                diag.append(result)
    trims=[]
    for form in FORMS:
        for model in MODELS+(('rate',) if form=='linear' else ()):
            selected=[x for x in scores if x['model']==model and x['form']==form and x['step']=='32']
            require(len(selected)==4,'Case loss')
            for include in [HELD,(7,8)]:
                subset=[r for r in selected if int(r['cell']) in include]
                result=dict(step=32,model=model,form=form,cells='/'.join(map(str,include)))
                for k in ['Q_abs_mAh','taper_MAE_A','timing_s','suffix_I_MAE_A','suffix_V_MAE_mV','suffix_T_MAE_K']:
                    result[k]=mean(float(x[k]) for x in subset)
                trims.append(result)
    return diag,trims

def main(books,out,preview):
    from draw import render
    for name in ('data','frozen','scores'):
        verify_folder(HERE/name)
    diag,trim=score_stats()
    pdf=render(diag,preview)
    summary=data_stats()
    ranges_all=ranges(books)
    commit(out,{'anchors.csv.gz':table(diag),'omit_late_alerts.csv.gz':table(trim),
          'range.csv.gz':table(ranges_all),'dispersion.csv.gz':table(summary),'mj1.pdf':pdf,
          'receipt.json':encoded(dict(post_score=True,scores=sha(HERE/'scores/manifest.json'),
                         scripts={f:sha(HERE/f) for f in ('diagnose.py','draw.py')}))})
    for r in diag:
        print(r['regime'],r['form'],r['t_s'],*[round(r[k],5) for k in ['free_bias_mV',
              'observed_state_bias_mV','current_term_mV','charge_term_mV','predicted_T_term_mV','predicted_memory_term_mV']])
    for th in [6.,3.,.3]:
        hit=[r for r in ranges_all if r['range_A']==th and r['first_s'] is not None]
        print(th,len(hit),'first range times',min(r['first_s'] for r in hit),max(r['first_s'] for r in hit),
              'worst',sorted([abs(r['Q_error_mAh']) for r in hit],reverse=True)[:4])

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
