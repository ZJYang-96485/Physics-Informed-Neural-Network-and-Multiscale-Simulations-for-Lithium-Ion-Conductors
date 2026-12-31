"""Exploratory two-factor deletion diagnostic after all primary results were seen."""
from pathlib import Path
import sys
SELF=Path(__file__).resolve()
sys.path.insert(0,str(SELF.parent.parent))
from common import *
from models import calibrate,bases,predict
from metrics import enhanced
from statistics import mean

# R=1 omits reference curves C1 and C4. D=1 omits step 32 in C2 and C3.
# No change to model code, bounds, historical 24P variants or evaluation membership.
LOSS=('Q_abs_mAh','taper_MAE_A')
PHASES=((0,0),(1,0),(0,1),(1,1))

def run():
    dev=inputs(DATA/'development.csv.gz')
    prefix=inputs(DATA/'prefix.csv.gz')
    raw_ref=np.loadtxt(DATA/'reference.csv.gz',delimiter=',',skiprows=1)
    settings=bases()
    trajectories,coefs={},{}
    table_summary=[]
    for r,d in PHASES:
        blocks={(c,s):dev[c,s] for c in TRAIN for s in REGIMES['lower']['train']
            if not(d and c in (2,3) and s==32)}
        u=np.median(raw_ref[:,[2,3] if r else list(TRAIN)],axis=1)
        cal=calibrate(blocks,u,'lower',settings,'quadratic',bool(d))
        info=cal[1]
        name=f'R{r}D{d}'
        coefs[name]=dict(drop_reference=int(r),drop_dynamic=int(d),reference_cells=[2,3] if r else list(TRAIN),
            dynamic_blocks=len(blocks),thermal=info['thermal'],fits=info['fits'])
        for model in MODELS:
            for c in HELD:
                trajectories[r,d,model,c]=predict(prefix[c,36],36,model,1.,cal)
        table_summary.append(dict(drop_reference=r,drop_dynamic=d,reference_n=2 if r else 4,blocks=len(blocks),
             voltage_rows=info['rows'],thermal_rows=info['thermal_rows'],U_2000mAh_mV=1e3*cal[0][2000],
             be37_gain_mohm=1e3*info['fits']['be37']['beta'][-1],be37_train_rmse_mV=info['fits']['be37']['train_rmse_mV']))
    # End of forecasting. Compare only against the two frozen corners.
    verify_folder(DATA)
    verify_folder(HERE/'frozen')
    verify_folder(HERE/'scores')
    suffix=inputs(DATA/'suffix.csv.gz')
    ctrl={r['id']:r for r in rows(HERE/'frozen/controllers.csv.gz')}
    old={r['id']:r for name in ('primary','sensitivity') for r in rows(HERE/'scores'/(name+'.csv.gz'))}
    values={}
    corners,identical,max_shift=0,0,0.
    for (r,d,model,c),(a,meta) in trajectories.items():
        y=np.vstack([prefix[c,36],suffix[c,36]])
        measured=enhanced(y,a,10.5,None)
        rec=dict(drop_reference=r,drop_dynamic=d,model=model,cell=c,prediction_sha256=payload(a),
                 offset_mV=meta['offset_mV'],**{k:measured[k] for k in
                (*LOSS,'Q_error_mAh','I900_error_A','timing_s','observed_proxy_s','predicted_proxy_s','suffix_V_MAE_mV')})
        if r==d:
            key=f"lower_quadratic_c{c}s36_{model}_"+('trim' if d else 'main')
            corners+=1
            identical+=int(ctrl[key]['prediction_sha256']==payload(a))
            max_shift=max(max_shift,*[abs(rec[k]-float(old[key][k])) for k in
                (*LOSS,'Q_error_mAh','predicted_proxy_s','suffix_V_MAE_mV')])
        values[r,d,model,c]=rec
    require(corners==48 and max_shift<1e-4,'Corner score discrepancy')
    result=[]
    for m in MODELS:
        for col in LOSS:
            def contrast(r,d,c):
                ref=values[r,d,m,c][col]
                return ref-values[r,d,'be37',c][col] if m!='be37' else ref
            for c in (*HELD,'mean'):
                def select(r,d):
                    if c=='mean':
                        return mean(contrast(r,d,j) for j in HELD)
                    return contrast(r,d,c)
                a,b,f,g=[select(*p) for p in PHASES]
                result.append(dict(model=m,cell=c,metric=col,quantity='loss' if m=='be37' else 'gain_vs_control',
                    R0D0=a,R1D0=b,R0D1=f,R1D1=g,R_alone=b-a,D_alone=f-a,interaction=g-b-f+a,
                    R_given_D=g-f,D_given_R=g-b,total=g-a))
    print('Frozen corners',identical,'/',corners,'exact. Maximum stored score shift',max_shift)
    for x in result:
        if x['cell']=='mean':
            print(x['model'],x['metric'],*[round(x[k],7) for k in ('R0D0','R1D0','R0D1','R1D1','interaction')])
    return result,values,coefs,table_summary,dict(status='post hoc diagnostic only',script=sha(SELF),
        sealed_scores=sha(HERE/'scores/manifest.json'),sealed_corners=corners,exact_corners=identical,
        max_corner_score_difference=max_shift)

if __name__=='__main__':
    results,values,coefs,summ,receipt=run()
    if len(sys.argv)==1:
        folder=SELF.parent/'tables'
        verify_folder(folder)
        require(receipt['script']==read(folder/'receipt.json')['script'],'Changed diagnostic code')
        for current,saved in zip(results,rows(folder/'contrasts.csv.gz'),strict=True):
            require(all(abs(v-float(saved[k]))<1e-4 for k,v in current.items() if isinstance(v,float)),'Changed contrast')
        print('Exploratory contrasts verified.')
    else:
        require(len(sys.argv)==2 and receipt['exact_corners']==48,'Exact replay required to seal')
        commit(Path(sys.argv[1]),{'fits.json.gz':gzip.compress(encoded(coefs),mtime=0),
            'cases.csv.gz':table(list(values.values())),'contrasts.csv.gz':table(results),
            'design.csv.gz':table(summ),'receipt.json':encoded(receipt)})
