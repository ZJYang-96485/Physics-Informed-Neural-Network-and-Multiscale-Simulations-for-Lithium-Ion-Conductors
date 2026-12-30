"""Build signed forecast arrays and verify an existing bundle without opening score labels."""
from pathlib import Path
import sys,json,io
import numpy as np
from e24 import HERE, LOCK, M, X0, inputs, rc_all, packed, sha, check, require, hash_payload
from eforecast import FAMILIES, TWO, add_predictions, scope
sys.path.insert(0,str(HERE.parent/'physics'))
import features

def get_basis(records,tag,scope_names):
    # Remove anchors entirely at the transport interface.
    forcing=[{k:x[k] for k in ('pulse','t','q','i','prev','pre','zero','final','qzero','r','temp')} for x in records]
    arrays=features.physical(forcing,scenario=tag)
    return {k:arrays[k] for k in scope_names if k in arrays}

def source(tag):
    return {'half':'time','quarter':'time','strict':'algebraic','fine':'mesh','mesh_shift':'placement',
            'state_i0':'state_i0','state_D':'state_D'}.get(tag,tag.split('_')[0])

def read(parquet):
    d=inputs(parquet,anchors=True)
    states=rc_all(d)
    return d,states,dict(inputs=hash_payload(d),electric=hash_payload(states),
                         native_forcing=hash_payload([{k:v for k,v in x.items() if k!='anchor'} for x in d]))

def support(data):
    def values(x):
        return dict(prior_mAh=x['pre'],pre_temp_C=x['temp'],pre_mV=x['anchor'],
                    sustained_s=x['t'][-1]-x['t'][1],current_mA=1000.*np.median(x['i'][1:]),
                    prior_fraction=x['pre']/M,removed_fraction_of_initial=x['pre']/M/X0)
    a=[values(x) for x in data]
    dev={k:[min(x[k] for x in a[:18]),max(x[k] for x in a[:18])] for k in a[0]}
    rows=[dict(pulse=i+1,outside=[k for k,(l,h) in dev.items() if not l<=x[k]<=h],**x) for i,x in enumerate(a)]
    return dict(training=dev,rows=rows)

def spread(records,raw):
    out=[]
    for k,values in raw.items():
        for x,pair in zip(records,values,strict=True):
            if pair is None:continue
            n=1+len(x['t'])
            v,u=pair
            d=v[:,n+TWO]-v[:,-1]
            out.append(dict(family=k,pulse=x['pulse'],absolute_end_mV=v[:,n-1],prefix_change_mV=v[:,n-1]-v[:,0],
                            absolute_max_width_mV=np.ptp(v[:,2:n],axis=0).max(),
                            prefix_max_width_mV=np.ptp(v[:,2:n]-v[:,0,None],axis=0).max(),
                            excess_max_width_mV=np.ptp((v-u)[:,2:n],axis=0).max(),drop_mV=d,drop_width_mV=np.ptp(d)))
    return out

def build(data,states,fit,base,requests):
    digest={}
    def apply(tag,raw):
        digest[tag]=dict(physical={k:hash_payload(v) for k,v in raw.items()},
                         predictions=add_predictions(data,states,raw,fit,None if tag=='base' else tag))
    apply('base',base)
    for tag,names in requests.items():
        if tag=='base':continue
        apply(tag,get_basis(data,tag,names))
    metadata=scope(data,fit,{tag:source(tag) for tag in requests if tag!='base'})
    metadata['physical_coverage']={tag:sorted(z['physical']) for tag,z in digest.items()}
    metadata['arm_order']=list(features.arms)
    payload=[dict(pulse=x['pulse'],sha256=hash_payload([x['predictions'],x['scenarios'],x['excess']])) for x in data]
    return metadata,dict(numeric=digest,per_pulse=payload)

def nominal(data):
    # Float64 primary array layout by model, in pulse order, native load then rest.
    d={}
    for name in ('B','RC',*FAMILIES):
        rows=[np.r_[x['predictions'][name][0],x['predictions'][name][1]] for x in data if name in x['predictions']]
        if rows:
            d[name]=np.concatenate(rows)
            d[name+'_offsets']=np.cumsum([0]+list(map(len,rows)),dtype=np.int64)
    return d

def replay_locked(bundle,parquet):
    seal=json.loads((bundle/'receipt.json').read_bytes())
    check(bundle,seal['files'])
    check(HERE,LOCK)
    check(HERE,seal['predict_code'])
    data,states,anchors=read(parquet)
    require(anchors==seal['predictor_input'],'predictor digest')
    fit=json.loads((bundle/'model.json').read_bytes())
    scope_names=seal['requests']
    base=get_basis(data,'base',scope_names['base'])
    md,proof=build(data,states,fit,base,scope_names)
    require(md==json.loads((bundle/'metadata.json').read_bytes()),'forecast scope changed')
    require(proof==json.loads((bundle/'predictions.json').read_bytes()),'numeric forecast digest changed')
    with np.load(bundle/'nominal.npz',allow_pickle=False) as f:
        outputs=nominal(data)
        require(set(outputs)==set(f.files),'nominal model inventory')
        for name,v in outputs.items():
            require(np.array_equal(f[name],v),'stored forecast '+name)
    return data
