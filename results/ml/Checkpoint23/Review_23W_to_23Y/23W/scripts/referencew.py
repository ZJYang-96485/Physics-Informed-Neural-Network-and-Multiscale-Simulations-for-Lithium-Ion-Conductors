"""Conforming refinement of explicitly faceted geometries and joined thin sheets."""
import numpy as np
from scipy import sparse
from itertools import combinations
from stencilw import Hybrid,qualify,B
from src.cathode_transport.fields.contract import Geometry
from src.cathode_transport.fields.storage import diagnostics,store
from src.cathode_transport.ports23r import laplacian
def refine(g,k):
    a=g.labels
    for j in range(3):a=np.repeat(a,k,axis=j)
    return Geometry(a,g.R,g.parent,g.evidence,g.source,g.L_um)
def reset(op):
    op.M.eliminate_zeros()
    op.A=op.M[op.free][:,op.free].tocsr()
    op.factor=None
    op.rhs()
def system(g,tensors,beta=.06,tau=.003,mode='joined',wet=1.,wet_region=None,**kw):
    op=Hybrid(g,tensors,beta=beta,tau=tau if mode=='planar' else 0,**kw)
    op.junction_links=0
    if tau<0 or not 0<=wet<=1:raise ValueError('invalid interface')
    if tau and mode!='planar':
        nodes={}
        for j in np.flatnonzero(op.gb):
            center=np.rint(2*op.fc[j]*op.n).astype(int)
            for a in range(3):
                if a==op.ax[j]:continue
                for sign in [-1,1]:
                    p=center.copy();p[a]+=sign
                    key=tuple(p) if mode=='joined' else (*p,*sorted(op.pair[j]))
                    nodes.setdefault(key,[]).append(j)
        edges=[];weights=[]
        for inc in nodes.values():
            for i,j in combinations(inc,2):
                edges.append((i,j));weights.append(2*tau/len(inc))
                op.junction_links+=int(len(inc)>2)
        op.sheet=np.array(edges,int).reshape(-1,2);op.tau=np.array(weights)
        if edges:op.M+=laplacian(op.nf,*op.sheet.T,op.tau)
    if wet!=1:
        internal=op.ext&~np.any((op.fc<1e-10)|(op.fc>1-1e-10),1)
        if wet_region is not None:
            missing=op.fc+np.eye(3)[op.ax]*(np.where(op.adj[:,0]<0,-.5,.5)*op.h)[:,None]
            internal&=wet_region(missing)
        delta=(wet-1)*op.rate*internal
        op.rate+=delta;op.M+=sparse.diags(delta)
    if wet!=1 or (tau and mode!='planar'):reset(op)
    return op
def check(op,f):
    wall=f['trace'][op.F]+f['q']*(op.beta[op.F]/(2*op.h**2))
    # Independent constitutive reconstruction at the two bulk-side traces.
    jump=f['c'][:,None]-wall
    q=op.h*((jump@B)[:,None,:]@op.D@B.T+(jump@abs(B)*op.stab)[:,None,:]@abs(B).T)[:,0]
    constit=np.max(abs(q-f['q']))/max(1e-12,np.max(abs(f['q'])))
    low=min(wall.min(),f['minimum'],f['trace_min'])
    high=max(wall.max(),f['maximum'],f['trace_max'])
    return dict(low=low,high=high,balance=f['balance'],local=f['local'],constitutive=constit,strict=bool(qualify(f) and low>=-1e-7 and high<=1+1e-7 and constit<1e-6))
def reduced(op,f,k=1):
    key=np.ravel_multi_index((op.ix//k).T,(op.n//k,)*3)
    u,ids,ct=np.unique(key,return_inverse=True,return_counts=True)
    assert np.all(ct==k**3)
    def avg(v):return np.bincount(ids,weights=v)/ct
    J=np.stack([avg(x) for x in f['J'].T],axis=1)
    return dict(J=J,norm=np.linalg.norm(J,axis=1),c=avg(f['c']),G=f['G'],**{k:f[k] for k in ['local','balance','minimum','maximum']},**check_omit(op,f))
def check_omit(op,f):return {k:v for k,v in check(op,f).items() if k not in ['local','balance']}
def assess(a,b):
    e=diagnostics(a,b)
    hot=b['norm']>=np.quantile(b['norm'],.9)
    region=abs(a['norm'][hot].sum()/b['norm'][hot].sum()-1)
    scalar=bool(a['strict'] and b['strict'] and e['effective_error']<.05 and b['G']>1e-10)
    field=bool(scalar and e['J_L2']<.10 and e['c_L2']<.1 and min(e['hot_Jaccard'],e['cold_Jaccard'])>=.5 and region<.1)
    return dict(**e,coarse_G=a['G'],fine_G=b['G'],regional=region,scalar=scalar,field=field,coarse_strict=a['strict'],fine_strict=b['strict'],fine_low=b['low'],fine_high=b['high'],fine_local=b['local'],fine_balance=b['balance'],constitutive=b['constitutive'])
def save(path,op,f,**kw):
    store(path,op,f,dict(parent=op.geo.parent,evidence=op.geo.evidence,n=op.n,axis=op.axis,**kw),sheet_weights=np.broadcast_to(op.tau,len(op.sheet)),exchange=op.rate)

