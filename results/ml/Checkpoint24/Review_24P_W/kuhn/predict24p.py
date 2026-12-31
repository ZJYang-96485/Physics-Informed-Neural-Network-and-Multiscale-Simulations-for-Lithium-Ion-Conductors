"""Locked 24O replay + pre-pulse-only secant. No targets are passed to predictors."""
import math
from common24p import *

def fixed(model):
    # Exactly the evaluation order in kit/tools/diagnose.py
    M=96485.33212*63104*math.pi*.009**2*74e-6*.77*.92/3.6
    return model['slopes']['constant'][0]/M

def secant(curr,prev,ref):
    if prev is None:
        require(curr['pulse']==1,'missing preceding anchor')
        return ref,0.
    require(curr['pulse']==prev['pulse']+1,'nonadjacent pulse')
    dq=curr['pre']-prev['pre']
    require(np.isfinite(dq) and dq>0.,'invalid secant denominator')
    return (curr['anchor']-prev['anchor'])/dq,dq

def offsets(x,slope_delta):
    return (slope_delta*(x['q']-x['pre']),slope_delta*(x['qzero']-x['pre']))

def shifted(v,increment):
    return v[0]+increment[0],v[1]+increment[1]

def transform(x,prev,y,ref):
    s,dq=secant(x,prev,ref)
    delta=s-ref
    inc=offsets(x,delta)
    z={m:shifted(v,inc) for m,v in y.items()
       if v[0] is not None and not m.endswith(('_abs','_prefix','_uniform'))}
    # The kit's plot axis starts at the first positive read.
    # Subtraction of this scalar from each new forecast reproduces that origin.
    return z,dict(pulse=x['pulse'],anchor_mV=x['anchor'],prior_mAh=x['pre'],span_mAh=dq,
            slope_mV_mAh=s,delta_mV_mAh=delta,first_pulse_default=int(prev is None),
            terminal_increment_mV=inc[0][-1],rest_increment_mV=inc[1],plot_origin_mV=inc[0][1])

def causal(parquet,records,model,ref):
    import e24,epredict,eforecast
    basis=epredict.get_basis(records,'base',PHYS)
    results=[]
    for j,x in enumerate(records):
        p=j+1;cut=len(x['t'])//2;g=2+2*p
        baseline=x['corrected']
        proof=dict(pulse=p,forbidden_reads=0,last_voltage_group=g-1,prefix_row=cut)
        for treatment in ('delete','duration','future_current'):
            def censor(f,idx,names):
                if e24.VOLT in names or e24.TEMP in names:
                    require(idx<g,'access to deleted field')
                v=e24.cols(f,idx,names)
                if idx==g and treatment=='future_current' and e24.CURRENT in names:
                    t,i,cmd=v
                    i=i.copy();i[cut+1:]*=1.137
                    v=t,i,cmd
                if idx==g+1 and treatment=='duration':
                    t,i,cmd=v
                    d=t-t[0]
                    v=np.where(d>120.,t[0]+120.+(d-120.)*241./(d[-1]-120.),t),i,cmd
                return v
            r=e24.inputs(parquet,True,stop=p,reader=censor)
            curr=r[-1];prev=r[-2] if p>1 else None
            z=e24.rc_all(r)[-1]
            physical=eforecast.average_features(curr,{k:raw[j] for k,raw in basis.items()})
            if treatment=='future_current':
                require(x['qzero']!=curr['qzero'],'missing current perturbation')
                # The separate direct-solver test uses its own physically altered suffix.
                # Poison all future features to catch any downstream look-ahead.
                for f in physical.values():
                    for arr in f.values():arr[cut+2:]+=12.75
            elif treatment=='duration':
                require(curr['final']<x['final'],'pause was unchanged')
            y=eforecast.forecasts(curr,z,physical,model)
            new,info=transform(curr,prev,y,ref)
            if treatment=='future_current':
                def loads(row):return {k:v[0][:cut+1] for k,v in row.items()}
                require(e24.hash_payload(loads(new))==e24.hash_payload(loads(baseline)),'future current leakage')
                require(new['B'][0][-1]!=baseline['B'][0][-1],'positive control unchanged')
                proof['current_prefix_sha256']=e24.hash_payload(loads(new))
            else:
                require(e24.hash_payload(new)==e24.hash_payload(baseline),'cutoff leakage '+treatment)
                proof[treatment+'_sha256']=e24.hash_payload(new)
        results.append(proof)
    return results

def locked(parquet,O,tests):
    import e24
    records=e24.replay(O/'electrode',parquet)
    model=read(O/'electrode/model.json')
    ref=fixed(model)
    require(abs(ref-48.02116104430518)<1e-12,'kit slope')
    preds=[];traces=[];sec=[];positions=[]
    previous=None
    for x in records:
        y=x['predictions'];p=x['pulse']
        z,info=transform(x,previous,y,ref)
        x['corrected']=z;x['secant']=info
        sec.append(info)
        inc=offsets(x,info['delta_mV_mAh'])
        x['adjusted_scenarios']={m:{tag:shifted(v,inc) for tag,v in x['scenarios'].get(m,{}).items()}
                                  for m in MATCHED}
        payload=e24.hash_payload([y,z,x['scenarios'],x['adjusted_scenarios']])
        preds.append(dict(pulse=p,sha256=payload,n_loaded=len(x['t']),n_rest=len(x['r'])))
        if p in PICKS:
            for j in range(len(x['t'])):
                positions.append(dict(pulse=p,row_in_group=j,**{m:y[m][0][j] for m in MATCHED}))
            for j,t in enumerate(x['r']):
                traces.append(dict(pulse=p,seconds=t,**{m:y[m][1][j] for m in MATCHED}))
        previous=x
    products={}
    if tests:
        checks=causal(parquet,records,model,ref)
        products={'causality.csv.gz':table(checks),'secants.csv.gz':table(sec,'.17g'),
             'parameters.json':jsonbytes(model),'fixed_loaded.csv.gz':table(positions,'.12g'),
             'fixed_rest.csv.gz':table(traces,'.12g')}
        print('Prefix invariance passed for',len(checks),'pulses and',len(z),'secant-shifted fitted curves')
    stats=dict(predictions=preds,fixed_mV_mAh=ref,source=RECEIPT,corrected=sorted(z),
             primary=MATCHED,base_count=len(y),corrected_count=len(z),prefixes=len(records))
    return records,stats,products
