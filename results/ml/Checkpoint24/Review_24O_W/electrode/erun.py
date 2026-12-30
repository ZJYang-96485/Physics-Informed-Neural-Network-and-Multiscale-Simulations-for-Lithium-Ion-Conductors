"""Training, perturbation and forecast lock, separate from scoring.
Usage: erun.py train|verify|replay PARQUET DEST [--scope reduced|full].
"""
from pathlib import Path
import argparse, json, io
import numpy as np
from e24 import HERE, LOCK, require, sha, packed, save, replay
from epredict import read, get_basis, features, build, nominal, support, spread, FAMILIES

def guard():
    # When run in the live local tree recheck the coordinator before bounded writes.
    root=HERE.parents[1]
    if (root/'manage.py').is_file() and (root/'start.json').is_file():
        import sys
        sys.path.insert(0,str(root))
        import manage
        with manage.mutex():manage.check()

def run(parquet,out,scope,verify=False):
    from efit import targets,train
    from eleak import verify as test
    data,states,ids=read(parquet)
    proof=json.loads((HERE/'chronology.json').read_bytes())
    require(ids['native_forcing']==proof['inputs'] and ids['electric']==proof['rc_sha256'],'prior forcing audit')
    names=FAMILIES[:3] if scope=='reduced' else FAMILIES
    requests={k:list(names) for k in features.SCENARIOS}
    if verify:requests=json.loads((out/'receipt.json').read_bytes())['requests']
    raw=get_basis(data,'base',requests['base'])
    expected=tuple(n for n in FAMILIES[:3] if n not in raw)
    require(not expected,'missing primary reduction or sphere')
    print('Input and electrical clock verified',sorted(raw),flush=True)
    truth=targets(parquet,data[:18])
    fit,details=train(data[:18],states[:18],truth,{k:v[:18] for k,v in raw.items()})
    fit=json.loads(packed(fit))
    print('CV poles, extra, sphere',fit['taus_s'],fit['extra_tau_s'],fit['sphere'],flush=True)
    print('24N rest replay',fit['historical'],flush=True)
    print('Nominal coefficients',{k:v['coef'] for k,v in fit['matched'].items() if k==v['feature']},flush=True)
    print('Slope fits',fit['slopes'],flush=True)
    tests=test(parquet,data,states,raw,fit)
    print('All 36 suffix deletion, current mutation and duration tests exact',flush=True)
    meta,hashes=build(data,states,fit,raw,requests)
    requests=meta['physical_coverage']
    items={'model.json':fit,'development.json':details,'tests.json':tests,'metadata.json':meta,
           'predictions.json':hashes,'support.json':support(data),'spread.json':spread(data,raw)}
    if verify:
        for k,v in items.items():require(json.loads(packed(v))==json.loads((out/k).read_bytes()),k)
        replay(out,parquet)
        print('Fit, coverage, perturbations, predictions replayed',len(meta['models']))
        return
    stream=io.BytesIO()
    np.savez_compressed(stream,**nominal(data))
    require(stream.tell()<4*1024**2,'nominal budget')
    require(sum(len(packed(v)) for v in items.values())<1024**2,'report budget')
    guard()
    out.mkdir(parents=True,exist_ok=True)
    for k,v in items.items():save(out/k,v)
    with (out/'nominal.npz').open('xb') as dest:dest.write(stream.getvalue())
    files={k:sha(out/k) for k in [*items,'nominal.npz']}
    seal=dict(files=files,predictor_input=ids,requests=requests,scope=scope,
              code={k:sha(HERE/k) for k in ['efit.py','eleak.py','erun.py','eaudit.py','chronology.json',*LOCK]},
              provider_sha256=sha(features.__file__),
              predict_code={k:sha(HERE/k) for k in ['e24.py','eforecast.py','epredict.py']})
    save(out/'receipt.json',seal)
    print('Forecast models',len(meta['models']),'signed receipt',sha(out/'receipt.json'))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=('train','verify','replay'))
    p.add_argument('parquet',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--scope',choices=('reduced','full'),default='full')
    args=p.parse_args()
    if args.mode=='replay':
        records=replay(args.out,args.parquet)
        print('Locked outputs replayed',len(records),'pulses')
    else:run(args.parquet,args.out,args.scope,args.mode=='verify')
