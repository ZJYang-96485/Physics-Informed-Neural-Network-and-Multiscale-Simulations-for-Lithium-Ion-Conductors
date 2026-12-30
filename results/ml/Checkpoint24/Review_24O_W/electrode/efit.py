"""Training-only readers and model selection for the 2327 experiment."""
import itertools
import numpy as np
from scipy.optimize import nnls
from e24 import TAUS, REST, M, X0, cols, open_source, VOLT, TIME, require, hash_payload
from eforecast import TWO, FAMILIES, raw_arrays, average_features

N=18
BLOCKS=((6,10),(10,14),(14,18))
POLES=tuple(itertools.chain.from_iterable(itertools.combinations(range(6),k) for k in [1,2]))

def targets(parquet,records):
    f,_=open_source(parquet)
    require([x['pulse'] for x in records]==list(range(1,N+1)),'training rows only')
    out=[]
    for x in records:
        g=2+2*x['pulse']
        load=cols(f,g,[VOLT])[0]*1000.
        t,v=cols(f,g+1,[TIME,VOLT])
        require(t[0]==x['zero'] and t[-1]-t[0]>=120,'training clock coverage')
        u=np.interp(x['r'],t-t[0],v*1000.)
        require(np.isfinite(load).all() and np.isfinite(u).all(),'training outcomes')
        out.append(np.r_[x['anchor'],load,u])
    return out

def trapezoid(x):
    d=np.diff(x)
    require((d>0).all(),'nonpositive quadrature')
    return .5*(np.r_[d,0.]+np.r_[0.,d])/d.sum()

def historical(records,states,y):
    # Same rest only NNLS as 24N, with the corrected first-zero clock.
    tau=TAUS
    times=REST[TWO::2]
    zero=np.array([s[1+len(x['t'])] for s,x in zip(states,records,strict=True)])
    design=zero[:,None,:]*(np.exp(-2./tau)-np.exp(-times[:,None]/tau))
    curves=np.array([u[-len(REST)+TWO::2] for u in y])
    sqrtw=np.sqrt(trapezoid(times))
    target=(curves[:,0,None]-curves)*sqrtw
    models={};sweep=[]
    for poles in POLES:
        mat=design[:,:,poles]*sqrtw[None,:,None]
        coef,r=nnls(mat.reshape(-1,len(poles)),target.ravel())
        item=dict(poles=poles,tau_s=tau[list(poles)],coef=coef,train_rms_mV=r/np.sqrt(N))
        sweep.append(item)
        key=f'RC{len(poles)}_24N'
        if key not in models or item['train_rms_mV']<models[key]['train_rms_mV']:
            models[key]=item
    return models,sweep

def anchor_slope(records,k,variable):
    q=np.array([x['pre']/M for x in records[:k]])
    v=np.array([x['anchor'] for x in records[:k]])
    H=np.column_stack([q-q*q/(2*X0),q*q/(2*X0)]) if variable else q[:,None]
    # Free intercept disappears upon centering, leaving nonnegative endpoint slopes.
    b,r=nnls(H-H.mean(axis=0),v-v.mean())
    intercept=float(v.mean()-H.mean(axis=0)@b)
    if not variable:b=np.repeat(b,2)
    return b,dict(n=k,variable=variable,slopes_mV_per_fraction=b,intercept_mV=intercept,rms_mV=r/np.sqrt(k))

def design(records,states,y,features):
    """Stack all predictors and labels after identical window transforms."""
    blocks=[];starts=[0]
    available=[k for k in FAMILIES if k in features and all(v is not None for v in features[k][:N])]
    names=['ocp_zero','ocp_full','series',*[str(t) for t in TAUS],*available,'prior','observed']
    for j,(x,s,u) in enumerate(zip(records,states,y,strict=True)):
        n=1+len(x['t'])
        L=raw_arrays(x,s)
        phys=average_features(x,{k:features[k][j] for k in available})
        q=L[:,0]
        q2=q*q/(2*X0)
        P=np.column_stack([q-q2,q2,L[:,1:],*[phys[k]['excess'] for k in available],u])
        # First sampled reversal at row 1 contributes to the state but not to E_Q.
        target=np.vstack([P[2:n]-P[0],P[n+TWO]-P[n+TWO:]])
        w=np.sqrt(.5*np.r_[trapezoid(x['q'][1:]),trapezoid(REST[TWO:])])
        require(abs(w@w-1.)<1e-12,'pulse weight')
        tr=target*w[:,None]
        blocks.append(np.column_stack([tr[:,:-1],np.full(len(w),q[0]/X0),tr[:,-1]]))
        starts.append(starts[-1]+len(w))
    A=np.vstack(blocks)
    return {k:A[:,j] for j,k in enumerate(names)},starts,available

def fit_design(X,y,extra,k,unit=False):
    """No penalty. Normalize columns solely to diagnose rank and improve conditioning."""
    p=X.shape[1]
    keep=list(range(p))
    removed=[]
    while True:
        norm=np.linalg.norm(X[:,keep],axis=0)
        mat=X[:,keep]/np.where(norm>0.,norm,1.)
        sv=np.linalg.svd(mat,compute_uv=False)
        if sv[-1]>1e-10*sv[0]:break
        require(len(keep)>1,'series term undefined')
        if extra>0 and not removed:
            removed=keep[-extra:]
            keep=keep[:-extra]
        else:
            removed.append(keep.pop())
    coef=np.zeros(p)
    if unit and p-1 in keep:
        require(extra==1,'unit extra')
        coef[-1]=1.
        coef[keep[:-1]]=nnls(mat[:,:-1],y-X[:,-1])[0]/norm[:-1]
    else:
        coef[keep]=nnls(mat,y)[0]/norm
    r=y-X@coef
    return coef,dict(rank=len(keep),singular_ratio=sv[-1]/sv[0],removed=removed,coef=coef,
                    bound_hits=(coef==0.),train_mse_mV2=r@r/k)

def profile(X,y,coef):
    """Weighted full-pulse projection and fixed-gain refits."""
    base=X[:,:-1];a=X[:,-1]
    b=np.linalg.lstsq(base,a,rcond=1e-10)[0]
    resid=a-base@b
    denom=float(a@a)
    sign=np.linalg.lstsq(X,y,rcond=1e-10)[0][-1]
    prof=[]
    for tag,gain in zip(('zero','half','optimum','double','unit'),(0.,.5*coef[-1],coef[-1],2*coef[-1],1.),strict=True):
        c,r=fit_design(base,y-a*gain,0,N)
        prof.append(dict(profile=tag,gain=gain,base_coef=c,rms_mV=np.sqrt(r['train_mse_mV2'])))
    return dict(base_projection=b,total_norm=np.sqrt(denom),remaining_norm=np.linalg.norm(resid),
                explained_fraction=None if denom==0 else 1.-float(resid@resid)/denom,
                free_sign_gain=sign,profile=prof)

def select(options):
    require(options,'empty selection')
    low=min(d['cv_mse_mV2'] for d in options)
    return next(d for d in options if d['cv_mse_mV2']<=low+1e-10)

def train(records,states,truth,features):
    require(len(records)==len(states)==len(truth)==N,'development gate')
    hist,hist_sweep=historical(records,states,truth)
    A,offset,available=design(records,states,truth,features)
    slopes={};history=[]
    for k in (6,10,14,18):
        for law in ('constant','affine'):
            slopes[k,law],item=anchor_slope(records,k,law=='affine')
            history.append(item)

    def matrix(poles,name=None,extra=None,state=False):
        X=[A['series'],*[A[str(TAUS[j])] for j in poles]]
        if name:
            f=A[str(TAUS[extra])] if name=='RC' else A[name]
            X+=([f*(1.-A['prior']),f*A['prior']] if state else [f])
        return np.column_stack(X)
    def target(k,law):
        l,h=slopes[k,law]
        return A['observed']-l*A['ocp_zero']-h*A['ocp_full']

    def validate(poles,name=None,extra=None):
        X=matrix(poles,name,extra)
        rows=[]
        for k,v in BLOCKS:
            y=target(k,'constant')
            coef,info=fit_design(X[:offset[k]],y[:offset[k]],int(bool(name)),k)
            a=X[offset[k]:offset[v]]
            err=y[offset[k]:offset[v]]-a@coef
            rows.append(dict(fit_end=k,validation_end=v,mse_mV2=err@err/(v-k),
                             free_last=np.linalg.lstsq(X[:offset[k]],y[:offset[k]],rcond=1e-10)[0][-1],**info))
        return dict(poles=poles,taus_s=TAUS[list(poles)],feature=name,extra=extra,folds=rows,
                    cv_mse_mV2=np.mean([a['mse_mV2'] for a in rows]))
    sweep=[validate(poles) for poles in POLES]
    poles=select(sweep)['poles']
    extra_sweep=[validate(poles,'RC',j) for j in range(6) if j not in poles]
    extra=select(extra_sweep)['extra']
    physical_cv=[validate(poles,name) for name in available]
    sphere=[row for row in physical_cv if row['feature'] in ('sphereA','sphereV')]
    selected=select(sphere)['feature'] if sphere else None
    matched={};diagnostics={}
    def estimate(key,name,law='constant',state=False,unit=False):
        ids=() if name=='current' else poles
        feature=None if name in ('current','B') else name
        X=matrix(ids,feature,extra,state)
        y=target(N,law)
        coef,info=fit_design(X,y,(1+int(state))*int(bool(feature)),N,unit)
        if feature and not state and not unit:info.update(profile(X,y,coef))
        if state:
            info['free_gain_endpoints']=np.linalg.lstsq(X,y,rcond=1e-10)[0][-2:]
        matched[key]=dict(poles=ids,feature=name,coef=coef,law=law,state=state)
        diagnostics[key]=info
    estimate('current','current')
    for name in ['B','RC',*available]:
        estimate(name,name)
        estimate(name+'_slope',name,law='affine')
        if name!='B':
            estimate(name+'_state',name,law='affine',state=True)
            estimate(name+'_unit',name,unit=True)

    origin={a:float((features[a][0][0]-features[a][0][1]).mean(axis=0)[0]) for a in available}
    model=dict(matched=matched,slopes={k:slopes[N,k] for k in ['constant','affine']},
               extra=extra,poles=poles,taus_s=TAUS[list(poles)],extra_tau_s=TAUS[extra],sphere=selected,
               historical=hist,origin_mV=records[0]['anchor'],origin_excess=origin)
    details=dict(n=N,rows=offset[-1],labels_sha256=hash_payload(truth),matrix_sha256=hash_payload(A),
                 anchor_slope=history,historical_sweep=hist_sweep,electrical_cv=sweep,
                 additions_cv=extra_sweep+physical_cv,fit=diagnostics,physical_training=available)
    return model,details
