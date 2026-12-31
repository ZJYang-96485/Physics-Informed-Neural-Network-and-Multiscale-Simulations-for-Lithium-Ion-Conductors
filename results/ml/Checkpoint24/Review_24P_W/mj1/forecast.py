"""Calibrate and freeze predictions without loading any evaluation suffix."""
from models import bases,calibrate,predict
from common import *

VARIANTS={'main':(False,1.,0.),'half':(False,.5,0.),'sensor_lo':(False,1.,-.0001),
          'sensor_hi':(False,1.,.0001),'trim':(True,1.,0.)}

def calibrations():
    audit=read(DATA/'audit.json')
    require(audit['locked_plan']==sha(HERE/'PLAN.md') and not audit['quarantined'],'Quality or lock failure')
    checks=read(DATA/'manifest.json')
    for name in ('audit.json','development.csv.gz','reference.csv.gz','prefix.csv.gz','basis.json','base.json'):
        require(sha(DATA/name)==checks[name],name+' digest')
    reference=np.loadtxt(DATA/'reference.csv.gz',delimiter=',',skiprows=1)
    require(np.array_equal(reference[:,0],np.arange(3001)),'Reference grid')
    dev=inputs(DATA/'development.csv.gz')
    prefix=inputs(DATA/'prefix.csv.gz')
    require(len(dev)==28 and len(prefix)==12,'Unexpected case counts')
    require(all(len(y)==241 and np.max(y[:,0])==T0 for y in prefix.values()),'Exposed outcome')
    basis=bases()
    models={}
    for trim in (False,True):
        # Locked soft-flag sensitivity. C/20 references 1 and 4 and C2/C3 step 32
        # flagged on alternating midpoints. The reduction uses no evaluation outcomes.
        selected=[2,3] if trim else list(TRAIN)
        U=np.median(reference[:,selected],axis=1)
        for regime,rule in REGIMES.items():
            training={(c,s):dev[c,s] for c in TRAIN for s in rule['train'] if not (trim and c in (2,3) and s==32)}
            for form in FORMS:
                key=label(regime,form,trim)
                models[key]=calibrate(training,U,regime,basis,form,trim)
    return models,prefix

def label(regime,form,trim):
    return regime+'_'+form+('_trim' if trim else '')

def cases():
    for regime,rule in REGIMES.items():
        for form in FORMS:
            for s in rule['test']:
                for c in HELD:
                    # The trajectory control has no voltage-law parameterization.
                    models=MODELS+(('rate',) if regime=='all' and form=='linear' else ())
                    for model in models:
                        for var,(trim,h,delta) in VARIANTS.items():
                            if model=='rate' and var=='half':
                                continue
                            yield dict(id=f'{regime}_{form}_c{c}s{s}_{model}_{var}',regime=regime,form=form,
                                       cell=c,step=s,model=model,variant=var)

def forecast(row,fits,y,rc=False):
    var=row['variant']
    trim,h,dv=VARIANTS[var]
    selected=fits[label(row['regime'],row['form'],trim)]
    if dv:
        y=y.copy()
        y[:,2]+=dv
    return predict(y,int(row['step']),row['model'],h,selected,rc=rc)

def serialize(fits):
    return {key:fit[1] for key,fit in fits.items()}

def freeze_cases(legacy,destination):
    fits,prefix=calibrations()
    old={r['id']:r for r in rows(checked_legacy(legacy,'forecast/controller.csv'))}
    frozen=[]
    check=[]
    rng=np.random.default_rng(240416)
    with np.load(checked_legacy(legacy,'forecast/predictions.npz'),allow_pickle=False) as source:
        for r in cases():
            c,s,m,v=r['cell'],r['step'],r['model'],r['variant']
            visible=prefix[c,s]
            x,stats=forecast(r,fits,visible)
            require(np.isfinite(x).all() and len(x)==661,'Missing or nonfinite forecast')
            legacy_error=legacy_sha=rc_error=None
            if r['form']=='linear' and v in ('main','half'):
                oldrow=old[f"{r['regime']}_c{c}s{s}_{m}_{v}"]
                archived=source[oldrow['sha256']]
                legacy_sha=payload(archived)
                require(legacy_sha==oldrow['sha256'],'Legacy identity')
                legacy_error=float(abs(x-archived).max())
                require(legacy_error<1e-8,f"Historical replay missed {r['id']} {legacy_error}")
                check.append(r['id'])
            if m=='be37':
                rc_error=float(abs(forecast(r,fits,visible,True)[0]-x).max())
                require(rc_error<1e-8,'Lost positive RC equivalence')
            trash=rng.normal(size=(660,6))
            trash[:,0]=rng.permutation(np.arange(241,901))
            if v=='main':
                challenge,meta=forecast(r,fits,np.vstack([visible,trash]))
                require(payload(challenge)==payload(x) and meta==stats,'Suffix leak')
            frozen.append(dict(**r,prediction_sha256=payload(x),**stats,legacy_error=legacy_error,
                               legacy_sha256=legacy_sha,rc_max_difference=rc_error))
    require(len(check)==204 and len(frozen)==1008,'Controller count')
    freeze=dict(status='frozen before scoring',cases=len(frozen),historical_replays=len(check),
              max_abs_historical=max(r['legacy_error'] for r in frozen if r['legacy_error'] is not None),
              max_abs_rc=max(r['rc_max_difference'] for r in frozen if r['rc_max_difference'] is not None),
              source=sha(DATA/'manifest.json'),scripts={k:sha(HERE/k) for k in ['common.py','models.py','forecast.py','PLAN.md']},
              versions=dict(python=sys.version.split()[0],numpy=np.__version__),variants=VARIANTS,seed=240416,
              prediction_columns=['I_A','V_V','added_Ah','T1_C','added_Wh'],
              prediction_format='SHA-256 little-endian row-major float64 on seconds 240:900 inclusive')
    commit(destination,{'fit.json.gz':gzip.compress(encoded(serialize(fits)),mtime=0),
           'controllers.csv.gz':table(frozen),'freeze.json':encoded(freeze)})
    print('Reproduced 204 original trajectories. Max trajectory error',freeze['max_abs_historical'],
          'RC difference',freeze['max_abs_rc'],'for',len(frozen),'predictions.')
    for key,fit in fits.items():
        b=fit[1]['fits']['be37']
        print(key,'BE37 gain mOhm',b['beta'][-1]*1000,'training mV',b['train_rmse_mV'])

if __name__=='__main__':
    freeze_cases(*map(Path,sys.argv[1:]))
