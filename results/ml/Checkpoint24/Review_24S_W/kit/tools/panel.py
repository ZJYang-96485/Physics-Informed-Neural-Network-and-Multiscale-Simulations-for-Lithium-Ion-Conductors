"""Read-only matched history A minus B jobs and frozen grouped evaluation.
One JSON to stdout. The coordinator persists a complete result only after the resource check.
"""
import argparse,hashlib,json,time,sys
from pathlib import Path
from types import SimpleNamespace
import pulse24s as solver
import paired_ml as ml
from verify import check
from fields import compare,restrict
import numpy as np

# Parent = site realization, all histories and meshes travel together.
GROUPS={'train':list(range(24530000,24530024)), 'blind':list(range(24530100,24530108)),
        'shift':list(range(24530200,24530208))}
DEV=240700
METRICS={'lag_mol_m3':('lag_mol_m3',1.),'potential_uV':('mV_rise',1000.),
         'hot5_A_m2':('top5_A_m2',1.),'Jz_rms_umol_m2_s':('xyz_rms',1.)}

def cohort(seed):
    if seed==DEV:return 'development'
    for group,ids in GROUPS.items():
        if seed in ids:return group
    raise ValueError('Seed outside plan')

def endpoint(row,key):
    source,factor=METRICS[key]
    v=row['events']['240'][source]
    return (v[2] if source=='xyz_rms' else v)*factor

def worker(q,seed,stage):
    tic=time.perf_counter()
    group=cohort(seed);kind='uniform' if group=='shift' else 'power'
    a=SimpleNamespace(q=q,kind=kind,seed=seed,port='right',window='original',phase=-.25,
                      d0=4e-15,ratio=8.,mode='full',contact_nm=48.,dt=.5,level=1,refine=False)
    ebsd=solver.pin_solver(q)
    sys.path.insert(0,str(ebsd))
    import pulse
    p=solver.specimen(a,ebsd)
    digest=hashlib.sha256(p['ids'].astype('<i4').tobytes()+p['axes'].astype('<f8').tobytes()).hexdigest()
    result=dict(parent=str(seed),cohort=group,kind=kind,stage=stage,grid_sha=digest)
    if stage=='coarse':
        # Geometry-only descriptors, extracted before any fine run.
        sec=solver.mo.sec
        v=sec.seeds(800,seed)
        w=solver.mo.weights(800,seed)
        if kind=='uniform':w*=0.
        g=solver.mo.labels(v,w,a.phase)
        check(np.all(g[34:46,34:46,50:52]==p['labels'][p['ids']]),'inconsistent patch labels')
        qq=sec.quant(np.concatenate([sec.counts(g,j) for j in range(3)]))[1]
        result['features']=dict(d50_um=float(qq[2]),d90_um=float(qq[4]),c2=float((p['axes'][p['ids'],0]**2).mean()))
    states={}
    for history in 'AB':
        a.history=history
        base,bc=solver.simulate(p,pulse,a,1,.5)
        states[history]=dict(coarse=base)
        if stage=='fine':
            finer,fc=solver.simulate(p,pulse,a,2,.5)
            half,_=solver.simulate(p,pulse,a,1,.25)
            diffs={}
            for ev in ('240','zero','242','360'):
                x=bc[ev][...,1:];y=fc[ev][...,1:];vol=np.ones(x.shape[:3])
                diffs[ev]=compare(x,restrict(y,np.ones(y.shape[:3])/8,vol),vol)
            states[history].update(fine=finer,half=half,field_errors=diffs)
    result['arms']=states
    result['seconds']=time.perf_counter()-tic
    return result

def rows(directory,scored=False):
    def record(parent,stage):
        from run_panel import read
        x=read(directory,f'{parent}_{stage}.rcpt')
        check((x['parent'],x['cohort'],x['stage'])==(str(parent),cohort(parent),stage),'receipt identity')
        check(x['kind']==('uniform' if cohort(parent)=='shift' else 'power'),'family mismatch')
        return x
    for group,seeds in GROUPS.items():
        for parent in seeds:
            a=record(parent,'coarse')
            b=record(parent,'fine') if scored or group=='train' else None
            if b:check(a['grid_sha']==b['grid_sha'],'geometry mismatch')
            for key in METRICS:
                coarse=[endpoint(a['arms'][h]['coarse'],key) for h in 'AB']
                fine=allowance=''
                if b:
                    repeat=[endpoint(b['arms'][h]['coarse'],key) for h in 'AB']
                    np.testing.assert_allclose(coarse,repeat,rtol=1.e-8,atol=1.e-9)
                    f=[endpoint(b['arms'][h]['fine'],key) for h in 'AB']
                    half=[endpoint(b['arms'][h]['half'],key) for h in 'AB']
                    fine=str(f[0]-f[1])
                    # Sensitivity screen only, not a bound on continuum error.
                    allowance=str(sum(abs(u-v)+abs(v-w) for u,v,w in zip(f,coarse,half)))
                z=[str(parent),'train' if group=='train' else 'blind',a['kind']+'_AminusB',key,
                   str(coarse[0]-coarse[1]),fine,allowance]+[str(a['features'][k]) for k in ('d50_um','d90_um','c2')]
                yield dict(zip(ml.HEADER.split(','),z,strict=True))

def score(directory,lock):
    rr=list(rows(directory,bool(lock)))
    out=ml.forward(rr,lock)
    if lock:
        out['by_cohort']={}
        for c in ['power_AminusB','uniform_AminusB']:
            sub=[r for r in rr if r['split']=='train' or r['context']==c]
            out['by_cohort'][c]=ml.forward(sub)['scores']
    return out

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--q',type=Path)
    g=ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--plan',action='store_true')
    g.add_argument('--seed',type=int)
    g.add_argument('--receipts',type=Path)
    ap.add_argument('--stage',choices=['coarse','fine'])
    ap.add_argument('--expect',help='32-byte prediction digest in hex, after blind reference release')
    a=ap.parse_args()
    if a.plan:out=GROUPS
    elif a.receipts:out=score(a.receipts,a.expect)
    else:
        if not (a.stage and a.q):ap.error('seed needs --stage and --q')
        if cohort(a.seed) in ['blind','shift'] and a.stage=='fine':
            if not a.expect or len(a.expect)!=64:ap.error('freeze blind predictions first')
        out=worker(a.q.resolve(),a.seed,a.stage)
    print(json.dumps(out,sort_keys=True,allow_nan=False,default=lambda x:x.item()))
