"""Post-freeze challenge on actual held suffixes and conditional support checks.

Do not train or revise any prediction. Test the production path from the frozen
parameters with the full, removed and field-by-field permuted suffix.
"""
from pathlib import Path
import argparse
import numpy as np
from records import (HERE, PLAN, PIN, STEPS, AMP, TRAIN, HELD, T0, T1, read_book, read_json, write_json,
                     digest, rows, save, freeze, check, require, payload)
from model import Modes, predict
from predict import admit
from score import compare

def synthetic_events():
    i=np.full(901,7.)
    q=np.arange(901)*7/3600
    y=np.column_stack([np.arange(901),i,np.full(901,4.),q,np.full(901,25.),4*q])
    x=y[T0:,1:].copy()
    x[:,[2,4]]-=x[0,[2,4]]
    cases=[]
    for measured,forecast in [(None,None),(None,600),(600,None),(600,590),(600,610),(900,900)]:
        a=y.copy()
        b=x.copy()
        if measured is not None:
            a[measured:,2]=4.2
        if forecast is not None:
            b[forecast-T0:,1]=4.2
        r=compare(a,b,7.)
        require(r['observed_proxy_s']==measured and r['predicted_proxy_s']==forecast
              and r['missed']==int(measured is not None and forecast is None)
              and r['false_switch']==int(measured is None and forecast is not None)
              and (r['taper_MAE_A'] is None)==(measured in (None,900)),'Censoring challenge')
        cases.append(dict(measured=measured,predicted=forecast,missed=r['missed'],
                          false_switch=r['false_switch'],taper_MAE_A=r['taper_MAE_A']))
    return cases

def run(books,kit,root,out,guard=False):
    folder=root/'forecast'
    check(folder)
    check(root/'scores')
    require(not out.exists(),'Fresh destination required')
    kitdata=read_json(kit/'reference/events.json',PIN['kit_events_with_workbook_hashes'])
    ctrl=rows(folder/'controller.csv')
    info=read_json(folder/'fits.json')
    modes={k:Modes(np.asarray(v['tau']),np.asarray(v['weights']).reshape(len(v['weights']),len(v['tau'])),v['be'])
                     for k,v in read_json(folder/'basis.json').items()}
    for fit in info.values():
        for b in fit['fits'].values():
            b['beta']=np.array(b['beta'])
    ref=np.load(folder/'reference.npy',allow_pickle=False)
    require(all(payload(ref)==v['reference_sha256'] for v in info.values()),'Reference integrity')
    events=synthetic_events()
    logs,stop={},[]
    for c in TRAIN+HELD:
        channels,_=read_book(books,kitdata['native_sha256'],c,{s:3600 for s in STEPS})
        logs.update(channels)
        for (c,s),z in channels.items():
            require(z[-1,0]==3600 and min(z[:,1])>.175,'Unexpected observed termination')
            stop.append(dict(cell=c,step=s,duration_s=z[-1,0],min_A=min(z[:,1]),last_A=z[-1,1],stop='time limit'))
    templates={}
    for s in STEPS:
        a=np.array([logs[c,s][T0:T1+1,1:] for c in TRAIN])
        for j in (2,4):
            a[:,:,j]-=a[:,0:1,j]
        templates[s]=a.mean(axis=0)
    rng=np.random.default_rng(PLAN['forecast']['seed'])
    tests,departures=[],[]
    for r in ctrl:
        y=logs[int(r['cell']),int(r['step'])]
        regime=r['regime']
        fit=info[regime]
        calibration=(ref,fit,modes,templates if regime=='all' else {})
        def call(x):
            return predict(x,int(r['step']),r['model'],float(r['dt_s']),calibration)
        shuffled=y.copy()
        for j in range(y.shape[1]):
            shuffled[T0+1:,j]=rng.permutation(shuffled[T0+1:,j])
        full,track=call(y)
        deleted,truncated=call(y[:T0+1])
        scrambled,bad=call(shuffled)
        require(track==truncated==bad and payload(full)==r['sha256']==payload(deleted)==payload(scrambled),
                f'Actual suffix affected {r["id"]}')
        tests.append(dict(id=r['id'],full=payload(full),removed=payload(deleted),scrambled=payload(scrambled)))
        if r['variant']=='main':
            for name,x in [('I_A',full[:,0]),('q_Ah',full[:,2]+track['q_start_Ah']),('T_C',full[:,3])]:
                lo,hi=fit[name]
                outside=np.flatnonzero((x<lo)|(x>hi))
                departures.append(dict(id=r['id'],regime=regime,cell=r['cell'],step=r['step'],model=r['model'],
                         variable=name,dev_min=lo,dev_max=hi,predicted_min=x.min(),predicted_max=x.max(),
                         first_outside_s=None if not len(outside) else int(T0+outside[0]),n_outside=len(outside)))
    require(len(tests)==204 and len(stop)==24,'Incomplete suffix tests')
    admit(guard)
    out.mkdir(parents=True)
    for name,table in [('leakage',tests),('termination',stop),('predicted_support',departures),('event_tests',events)]:
        save(out/(name+'.csv'),table)
    write_json(out/'receipt.json',dict(script=digest(Path(__file__)),score_manifest=digest(root/'scores/manifest.json'),
          forecast_manifest=digest(folder/'manifest.json'),cases=len(tests),seed=PLAN['forecast']['seed'],
          from_s=241,to_s=3600,fields=['t_s','I_A','V_V','Q_Ah','T1_C','E_Wh'],equality='float64 payload and controller diagnostics'))
    freeze(out)
    print('Passed',len(tests),'actual held suffix deletion/permutation checks,',len(stop),'time limits,',len(events),'event controls')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for field in ['books','kit','out']:
        p.add_argument('--'+field,type=Path,required=True)
    p.add_argument('--root',type=Path,default=HERE)
    p.add_argument('--guard',action='store_true')
    run(**vars(p.parse_args()))
