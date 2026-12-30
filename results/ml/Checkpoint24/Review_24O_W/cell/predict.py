"""Rebuild 24N forecasts, then freeze both 24O training regimes. No held outcomes."""
from pathlib import Path
import argparse, sys
import numpy as np
from records import (PIN, HERE, STEPS, PLAN, TRAIN, HELD, REGIMES, AMP, T0, T1, digest, payload,
                     require, read_json, write_json, save, freeze, visible)
from model import bases, calibrate, predict, prefix, LIMIT

def admit(guard):
    if guard:
        # Only used when launched explicitly from the local coordinator.
        sys.path.insert(0,str(Path.cwd()))
        import manage
        with manage.mutex():
            print('Checked before write',manage.check()['status'],flush=True)

def run(books,legacy,kit,out,guard=False):
    require(not out.exists(),'Use a new forecast destination')
    anchors=read_json(kit/'reference/events.json',PIN['kit_events_with_workbook_hashes'])
    arms=read_json(legacy/'solver/parameters.json',PIN['parameters'])['arms']
    coeff=read_json(legacy/'numerics/model.json',PIN['model'])
    old=legacy/'cell/forecast/predictions.npz'
    require(digest(old)==PIN['legacy_predictions'],'24N prediction checksum mismatch')
    basis=bases(arms,coeff,anchors)
    dev,pre,reference,ledger=visible(books,anchors['native_sha256'])
    require(len(dev)==28 and len(pre)==12 and all(len(y)==241 for y in pre.values()),'Visibility')
    try:
        prefix(pre[5,36][:-1])
    except ValueError:
        pass
    else:
        raise ValueError('Missing cutoff accepted')
    admit(guard)
    out.mkdir(parents=True)
    save(out/'inputs.csv',ledger)
    identity={p:digest(HERE/p) for p in ['plan.json','PLAN.md','records.py','model.py','predict.py']}
    write_json(out/'inputs.json',dict(script_and_plan=identity,source_pins=PIN,
               sha256_input_table=digest(out/'inputs.csv'),raw_reference_sha256=payload(reference),
               columns=['t_s','I_A','V_V','counter_Ah','T1_C','counter_Wh'],missing_240_rejected=True))
    # First compare the old controls only. Legacy labels are not opened here.
    old_modes={m:v for m,v in basis.items() if m not in ('be37','exp37')}
    historical,_=calibrate(dev,reference,'all',old_modes)
    replication=[]
    with np.load(old,allow_pickle=False) as archive:
        for (c,s),raw in pre.items():
            for name in [*old_modes,'rate']:
                for variant,h in [('main',1.),('half',.5)]:
                    if name=='rate' and h!=1:
                        continue
                    key=f'c{c}s{s}_{name}_{variant}'
                    x,info=predict(raw,s,name,h,historical)
                    err=np.max(np.abs(x-archive[key]),axis=0)
                    require(err.max()<LIMIT['legacy_max_abs_SI_or_native_units'],f'Legacy mismatch {key} {err}')
                    replication.append(dict(id=key,emax_A=err[0],emax_V=err[1],emax_Ah=err[2],
                                            emax_K=err[3],emax_Wh=err[4],identical=int(payload(x)==payload(archive[key]))))
    print('Historical trajectories passed',len(replication),flush=True)
    rng=np.random.default_rng(PLAN['forecast']['seed'])
    all_predictions,controllers,identity_rc={},[],[]
    fitinfo={}
    profiles,columns,correlations=[],[],[]
    for regime,rule in REGIMES.items():
        restricted={(c,s):dev[c,s] for c in TRAIN for s in rule['train']}
        fit,diag=calibrate(restricted,reference,regime,basis)
        fitinfo[regime]=fit[1]
        profiles.extend(diag[0])
        columns.extend(diag[1])
        correlations.extend(diag[2])
        if regime=='all':
            for m in old_modes:
                require(np.array_equal(fit[1]['fits'][m]['beta'],historical[1]['fits'][m]['beta']),'Baseline drift')
        for s in rule['test']:
            for c in HELD:
                raw=pre[c,s]
                # Inject invalid synthetic suffixes. The post-freeze check also uses the real suffix.
                trash=rng.normal(size=(T1-T0,6))
                trash[:,0]=rng.permutation(np.arange(T0+1,T1+1))
                contaminated=np.vstack([raw,trash])
                for name in [*basis]+(['rate'] if regime=='all' else []):
                    for h in ([1.] if name=='rate' else [1.,.5]):
                        variant='main' if h==1 else 'half'
                        key=f'{regime}_c{c}s{s}_{name}_{variant}'
                        x,info=predict(raw,s,name,h,fit)
                        require(x.shape==(661,5) and np.isfinite(x).all(),f'Incomplete {key}')
                        junk=predict(contaminated,s,name,h,fit)[0]
                        require(payload(junk)==payload(x),f'Suffix sensitivity {key}')
                        all_predictions.setdefault(payload(x),x)
                        controllers.append(dict(id=key,regime=regime,cell=c,step=s,rate_C=AMP[s]/3.5,
                            model=name,variant=variant,dt_s=h,sha256=payload(x),
                            trash_suffix_sha256=payload(junk),**info))
                        if name=='be37':
                            for probe in (False,True):
                                z=predict(raw,s,name,h,fit,rc=True,probe=probe)[0]
                                compare=predict(raw,s,name,h,fit,probe=True)[0] if probe else x
                                err=np.max(abs(z-compare),axis=0)
                                require(err.max()<LIMIT['rc_max_abs_SI_or_native_units'],f'RC discrepancy {key} {err}')
                                identity_rc.append(dict(id=key,gain_mohm=1 if probe else fit[1]['fits'][name]['beta'][-1]*1e3,
                                       probe=int(probe),emax_A=err[0],emax_V=err[1],emax_Ah=err[2],
                                       emax_K=err[3],emax_Wh=err[4]))
        print('Forecast complete',regime,flush=True)
    require(len(controllers)==204 and len(identity_rc)==64,'Incomplete runs')
    admit(guard)
    np.savez_compressed(out/'predictions.npz',**all_predictions)
    np.save(out/'reference.npy',fit[0])
    write_json(out/'basis.json',{k:vars(v) for k,v in basis.items()})
    write_json(out/'fits.json',fitinfo)
    for name,table in [('replication',replication),('controller',controllers),('rc_identity',identity_rc),
                       ('profile',profiles),('conditioning',columns),('correlation',correlations)]:
        save(out/(name+'.csv'),table)
    freeze(out)
    print('Frozen',len(controllers),'predictions, distinct',len(all_predictions),'manifest',digest(out/'manifest.json'))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for field in ['books','legacy','kit','out']:
        p.add_argument('--'+field,type=Path,required=True)
    p.add_argument('--guard',action='store_true')
    run(**vars(p.parse_args()))
