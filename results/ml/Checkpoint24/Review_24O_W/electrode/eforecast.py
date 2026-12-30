"""Frozen transformations. No outcome reader or fitter imports."""
import numpy as np
from e24 import M, X0, TAUS, REST, rc_all, require, hash_payload

TWO=int(np.flatnonzero(REST==2.)[0])
FAMILIES=('sphereA','sphereV','m37','robin','coupled')
CANDIDATES=FAMILIES[2:]

def raw_arrays(x,z):
    n=len(x['t'])
    q=np.r_[x['pre'],x['q'],np.full(len(REST),x['qzero'])]/M
    i=np.r_[0.,1000.*x['i'],np.zeros(len(REST))]
    require(len(z)==len(q) and 0<=q[0]<=X0,'inventory or state shape')
    return np.column_stack((q,i,z))

def average_features(x,raw):
    out={}
    for key,pair in raw.items():
        require(key in FAMILIES,'unknown physical family '+key)
        if pair is None:continue
        pred,uniform=map(np.asarray,pair)
        shape=(4,1+len(x['t'])+len(x['r']))
        require(pred.shape==uniform.shape==shape,key+' physical array shape')
        require(np.isfinite(pred).all() and np.isfinite(uniform).all(),key+' physical array invalid')
        out[key]=dict(absolute=pred.mean(axis=0),uniform=uniform.mean(axis=0),
                      excess=(pred-uniform).mean(axis=0))
    return out

def equilibrium(q,slopes):
    # Slopes at 0 and complete extraction, mV / fraction.
    a,b=slopes
    return a*q+((b-a)/(2*X0))*q*q

def extra_feature(name,L,phys,extra):
    if name=='RC':
        return L[:,extra+2]
    if name in phys:return phys[name]['excess']
    return None

def wave(L,feature,beta,poles,state=False):
    # Use explicit additions to keep prefixes bit-identical under suffix deletion.
    y=beta[0]*L[:,1]
    for k,index in enumerate(poles):y+=beta[k+1]*L[:,index+2]
    if feature is not None:
        value=beta[-1]
        if state:
            x=L[0,0]/X0
            value=beta[-2]*(1.-x)+beta[-1]*x
        y+=feature*value
    return y

def forecasts(x,z,phys,fit,scenario=False):
    """Predict each pulse without looking up later events or evaluating labels."""
    n=len(x['t'])
    L=raw_arrays(x,z)
    anchor=x['anchor']
    result={}
    def pair(v):
        require(len(v)==len(L) and np.isfinite(v).all(),'forecast shape or finiteness')
        return v[1:n+1],v[n+1:]
    for name,f in phys.items():
        result[name+'_abs']=pair(f['absolute'])
        result[name+'_prefix']=pair(anchor+(f['absolute']-f['absolute'][0]))
        if not scenario:
            result[name+'_uniform']=pair(f['uniform'])
            result[name+'_uniform_prefix']=pair(anchor+(f['uniform']-f['uniform'][0]))
    for key,m in fit['matched'].items():
        name=m['feature']
        if scenario and (key!=name or name not in phys):continue
        feature=extra_feature(name,L,phys,fit['extra'])
        if name not in ('B','current') and feature is None:continue
        y=equilibrium(L[:,0],fit['slopes'][m['law']])
        y+=wave(L,feature,m['coef'],m['poles'],m['state'])
        result[key]=pair(anchor+(y-y[0]))
        if not scenario and key==name and key!='current':
            # No later voltage enters the continuously propagated alternative.
            origin=fit['origin_mV']
            if name in phys:origin-=fit['origin_excess'][name]*m['coef'][-1]
            result[name+'_cont']=pair(origin+y)
    if not scenario:
        d=result['B'][1][TWO]-result['B'][1][-1]
        for key in ('RC',*FAMILIES):
            if key not in result:continue
            load,rest=result[key]
            drop=rest[TWO]-rest[-1]
            if drop<=1e-10:continue
            y=rest.copy()
            y[TWO:]=rest[TWO]+d/drop*(rest[TWO:]-rest[TWO])
            result[key+'_shape']=(load,y)
        for model,m in fit['historical'].items():
            # Reconstruct 24N's piecewise linear 2 s grid after +2.
            y=z[n+1:,m['poles']]@m['coef']
            y-=float(y[TWO])
            y[TWO:]=np.interp(REST[TWO:],REST[TWO::2],y[TWO::2])
            result[model]=(None,y)
    return result

def add_predictions(records,states,features,fit,tag=None):
    require(all(len(v)==len(records) for v in features.values()),'physical coverage metadata')
    outputs=[]
    for j,(x,z) in enumerate(zip(records,states,strict=True)):
        a=average_features(x,{k:v[j] for k,v in features.items()})
        y=forecasts(x,z,a,fit,tag is not None)
        if tag is None:
            x.update(predictions=y,scenarios={},excess={k:(v['excess'][1:1+len(x['t'])],v['excess'][1+len(x['t']):])
                                                           for k,v in a.items()})
        else:
            for key,pred in y.items():
                if key in x['predictions']:
                    x['scenarios'].setdefault(key,{})[tag]=pred
        outputs.append(y)
    return hash_payload(outputs)

def scope(records,fit,scenarios):
    models={}
    for x in records:
        for name in x['predictions']:
            kind=('historical' if name.endswith('_24N') else
                  'prescribed' if name.endswith(('_abs','_prefix','_uniform')) else
                  'shape' if name.endswith('_shape') else
                  'matched' if name in ('B','RC',*FAMILIES) else 'sensitivity')
            anchor=not name.endswith(('_cont','_abs','_uniform','_24N'))
            m=models.setdefault(name,dict(kind=kind,anchored=anchor,coverage=[],scenario_coverage={}))
            m['coverage'].append(x['pulse'])
            for tag in x['scenarios'].get(name,{}):
                m['scenario_coverage'].setdefault(tag,[]).append(x['pulse'])
    return dict(models=models,candidates=[s for s in CANDIDATES if s in models],scenarios=scenarios,
                controls={'baseline':'B','electrical':'RC','sphere':fit['sphere']})

