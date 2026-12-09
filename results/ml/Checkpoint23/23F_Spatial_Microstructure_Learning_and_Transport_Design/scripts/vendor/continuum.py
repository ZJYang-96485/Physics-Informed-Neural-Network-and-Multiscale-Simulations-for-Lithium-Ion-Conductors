"""Dimension-general Q1 diffusion with jump interfaces, derived from archive 23B."""
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
import time

import numpy as np
from scipy import sparse
from scipy.sparse import csgraph
from scipy.sparse.linalg import spsolve, cg


@dataclass
class Response:
    factor: float
    residual: float
    balance: float
    bound: float
    concentration: np.ndarray
    flux: np.ndarray
    spans: bool
    seconds: float
    method: str


def tensors(axes,anisotropy):
    v=np.asarray(axes,float)
    if not np.isfinite(anisotropy) or anisotropy<1 or not np.allclose(np.linalg.norm(v,axis=1),1,atol=1e-6):
        raise ValueError("Expected finite unit axes and an anisotropy ratio >= 1")
    return np.eye(3)[None]-(1-1/anisotropy)*np.einsum("gi,gj->gij",v,v)


def plane_tensor(k,closure):
    if closure=="zero_normal_gradient":
        return k[:,:2,:2]
    if closure=="zero_normal_local_flux":
        return k[:,:2,:2]-np.einsum("gi,gj,g->gij",k[:,:2,2],k[:,2,:2],1/k[:,2,2])
    raise ValueError(closure)


@lru_cache(maxsize=32)
def quadrature(d,h):
    bits=np.array(list(product((0,1),repeat=d)))
    q=(.5-.5/np.sqrt(3),.5+.5/np.sqrt(3))
    diff=[]
    for x in product(q,repeat=d):
        v=np.where(bits,x,1-np.array(x))
        diff.append(np.stack([(2*bits[:,i]-1)*np.prod(v[:,np.arange(d)!=i],axis=1)/h[i] for i in range(d)],axis=-1))
    G=np.asarray(diff)
    proto=np.einsum("gai,gbj->abij",G,G)*np.prod(h)/len(G)
    a=np.array([[2.,1.],[1.,2.]])/6
    mass=a if d==2 else np.kron(a,a)
    return bits,proto,G.mean(axis=0),mass


class Grid:
    def __init__(self,grain,diffusion,beta=0.,extent=None,periodic=False):
        start=time.perf_counter()
        self.g=np.asarray(grain,int)
        self.shape=np.asarray(self.g.shape,int); d=self.g.ndim
        self.d=d
        self.extent=np.ones(d) if extent is None else np.asarray(extent,float)
        self.h=self.extent/self.shape
        self.v=float(np.prod(self.h)); self.volume=float(np.prod(self.extent))
        self.periodic=periodic
        if d not in (2,3) or np.any(self.shape<2) or np.prod(self.shape)>160_000 or np.any(self.extent<=0):
            raise ValueError("A bounded 2D or 3D cell grid is required")
        if not np.isfinite(beta) or beta<0 or periodic and beta>0:
            raise ValueError("Nonnegative resistance, with perfect interfaces for periodic benchmark")
        k=np.asarray(diffusion,float)
        if k.ndim!=3 or k.shape[-2:]!=(d,d) or not np.isfinite(k).all() or not np.allclose(k,k.swapaxes(1,2)):
            raise ValueError("Constituent tensors must be finite and symmetric")
        eig=np.linalg.eigvalsh(k)
        if eig.min()<=0:
            raise ValueError("Constituent tensors must be strictly positive definite")
        mask=self.g>=0
        if not mask.any() or self.g[mask].max()>=len(k):
            raise ValueError("No valid material cells")
        bits,proto,self.grad,face=quadrature(d,tuple(self.h))
        self.cell=np.argwhere(mask)
        self.k=k[self.g[mask]]
        self.x=(self.cell[:,None,:]+bits[None,:,:])*self.h
        idx=np.full(tuple(self.shape),-1)
        idx[mask]=np.arange(len(self.cell))
        p=2**d
        node=np.arange(len(self.cell)*p).reshape(-1,p)
        cuts=[]; li=[];ri=[]
        for ax in range(d):
            a=np.flatnonzero((self.cell[:,ax]<self.shape[ax]-1)|periodic)
            x=self.cell[a].copy();x[:,ax]=(x[:,ax]+1)%self.shape[ax]
            b=idx[tuple(x.T)]
            a,b=a[b>=0],b[b>=0]
            seam=(self.g[tuple(self.cell[a].T)]!=self.g[tuple(self.cell[b].T)])&(beta>0)
            l=np.flatnonzero(bits[:,ax]==1)
            r=np.flatnonzero(bits[:,ax]==0)
            li.append(node[a[~seam]][:,l].ravel())
            ri.append(node[b[~seam]][:,r].ravel())
            if seam.any():
                cuts.append((np.column_stack([node[a[seam]][:,l],node[b[seam]][:,r]]),
                             np.block([[face,-face],[-face,face]])*(self.v/self.h[ax])/beta))
        i=np.concatenate(li);j=np.concatenate(ri)
        self.ndof,mapping=csgraph.connected_components(sparse.coo_matrix((np.ones(len(i),np.int8),(i,j)),
                           shape=(node.size,node.size)),directed=False)
        self.loc=mapping[node]
        self.ke=np.einsum("cij,abij->cab",self.k,proto,optimize=True)
        rows=[];cols=[];values=[]
        def assemble(dof,k):
            s=(len(dof),dof.shape[-1],dof.shape[-1])
            rows.append(np.broadcast_to(dof[:,:,None],s).ravel())
            cols.append(np.broadcast_to(dof[:,None,:],s).ravel())
            values.append(np.broadcast_to(k,s).ravel())
        assemble(self.loc,self.ke)
        for nodes,jump in cuts:
            assemble(mapping[nodes],jump)
        self.A=sparse.coo_matrix((np.concatenate(values),(np.concatenate(rows),np.concatenate(cols))),
                    shape=(self.ndof,self.ndof)).tocsr()
        self.A.eliminate_zeros()
        self.nseams=int(sum(len(n) for n,v in cuts))
        self.csr=int(self.A.data.nbytes+self.A.indices.nbytes+self.A.indptr.nbytes)
        _,self.components=csgraph.connected_components(self.A,directed=False)
        self.assembly_s=time.perf_counter()-start

    def field(self,u):
        grad=np.einsum("ca,ai->ci",u,self.grad)
        flux=-np.einsum("cij,cj->ci",self.k,grad)
        a=np.full(self.g.shape,np.nan);b=np.full((*self.g.shape,self.d),np.nan)
        a[tuple(self.cell.T)]=u.mean(axis=1)
        b[tuple(self.cell.T)]=flux
        return a,b

    def solve(self,axis,condition="mixed",strategy="auto"):
        if self.periodic or not 0<=axis<self.d or condition not in ("mixed","affine"):
            raise ValueError("Finite boundary condition and valid axis required")
        start=time.perf_counter()
        length=self.extent[axis]
        first=np.isclose(self.x[:,:,axis],0,atol=1e-12)
        last=np.isclose(self.x[:,:,axis],length,rtol=0,atol=1e-12)
        lo=np.unique(self.loc[first]);hi=np.unique(self.loc[last])
        span=np.intersect1d(self.components[lo],self.components[hi])
        c=np.zeros(self.ndof)
        if condition=="mixed":
            c[lo]=1.
            c[np.isin(self.components,np.setdiff1d(self.components[lo],span))]=1.
            c[hi]=0.
            free=np.isin(self.components,span)
            force_fixed=np.r_[lo,hi]
        else:
            boundary=np.any(np.isclose(self.x,0,atol=1e-12)|np.isclose(self.x,self.extent,rtol=0,atol=1e-12),axis=-1)
            force_fixed=self.loc[boundary]
            c[force_fixed]=1-self.x[:,:,axis][boundary]/length
            free=np.isin(self.components,np.unique(self.components[force_fixed]))
        free[force_fixed]=False
        if free.any():
            A=self.A[free][:,free]
            rhs=-(self.A@c)[free]
            strategy=("CG" if self.ndof>=24000 and self.d==3 else "direct") if strategy=="auto" else strategy
            if strategy=="CG":
                diag=A.diagonal()
                if (diag<=0).any():
                    raise ArithmeticError("Positive diagonal required for Jacobi CG")
                c[free],info=cg(A,rhs,M=sparse.diags(1/diag),rtol=3e-12,atol=1e-14,maxiter=3500)
                if info!=0:
                    raise ArithmeticError(f"CG convergence code {info}")
            elif strategy=="direct":
                c[free]=spsolve(A,rhs)
            else:
                raise ValueError("Unknown linear solver")
        else:
            strategy="empty-free-system"
        r=self.A@c
        e=float(c@r)
        span_reacts=list(map(float,(r[lo].sum(),-r[hi].sum())))
        den=max(abs(e),*map(abs,span_reacts),1.)
        a,b=self.field(c[self.loc])
        free=np.ones(self.ndof,bool);free[force_fixed]=False
        residual=float(np.max(abs(r[free]),initial=0)/den)
        if condition=="mixed":
            bal=abs(span_reacts[0]-span_reacts[1])/den
            F=(sum(span_reacts)/2)*length**2/self.volume if len(span) else 0.
        else:
            flux=float(np.nansum(b[...,axis])*self.v)
            F=e*length**2/self.volume
            # Affine drives external side faces. Flux/energy dual balance is appropriate.
            bal=max(abs(float(r.sum())),abs(e-flux/length))/den
        upper=float(self.k[:,axis,axis].sum()*self.v/self.volume)
        if not np.isfinite([F,bal,residual]).all():
            raise ArithmeticError("Nonfinite output")
        return Response(float(F),residual,float(bal),upper,a,b,bool(len(span)),time.perf_counter()-start,strategy)

    def homogenize(self):
        if not self.periodic:
            raise ValueError("Periodic variables were not assembled")
        axes=np.arange(self.d)
        free=np.ones(self.ndof,bool)
        free[np.unique(self.components,return_index=True)[1]]=False
        out=[];errors=[]
        for ax in axes:
            a=self.x[:,:,ax]
            force=-np.einsum("cab,cb->ca",self.ke,a)
            rhs=np.bincount(self.loc.ravel(),force.ravel(),minlength=self.ndof)
            v=np.zeros(self.ndof)
            v[free]=spsolve(self.A[free][:,free],rhs[free])
            errors.append(np.max(abs(self.A@v-rhs),initial=0))
            _,h=self.field(a+v[self.loc])
            out.append(-np.nansum(h,axis=tuple(axes))*self.v/self.volume)
        return np.array(out).T,max(errors)


def verification():
    start=time.perf_counter()
    results={}
    def close(k,a,b,tol=2e-10):
        errors=np.abs(np.asarray(a)-b)
        results[k]=float(np.max(errors))
        assert results[k]<tol,(k,results[k])
    for d in (2,3):
        e=np.diag(np.linspace(.4,1.25,d))
        for n in (8,12,18):
            q=np.zeros((n,)*d,int)
            test=Grid(q,[e])
            out=[test.solve(i) for i in range(d)]
            close(f"{d}D homogeneous n={n}",[r.factor for r in out],e.diagonal())
            close(f"{d}D conservation n={n}",[r.balance for r in out],0.)
            q[:n//2]=1
            a=Grid(q,[np.eye(d),np.eye(d)*.25],beta=.12)
            close(f"{d}D jump n={n}",a.solve(0).factor,1/(.5+.5/.25+.12))
            close(f"{d}D transverse n={n}",a.solve(1).factor,.625)
        off=e.copy()
        off[0,1]=off[1,0]=.11
        out=Grid(np.zeros((7,)*d,int),[off],periodic=True)
        k,eps=out.homogenize()
        close(f"{d}D periodic tensor",k,off)
        close(f"{d}D reciprocal tensor",k,k.T)
        close(f"{d}D periodic algebraic residual",eps,0.)
        direct=Grid(np.zeros((13,)*d,int),[off])
        close(f"{d}D affine tensor",direct.solve(0,"affine").factor,off[0,0])
        close(f"{d}D affine balance",direct.solve(0,"affine").balance,0.)
        p=np.arange(d)[::-1]
        other=Grid(np.transpose(q,p),np.asarray([e,e*2])[:,p[:,None],p],beta=.1)
        orig=Grid(q,[e,e*2],beta=.1)
        close(f"{d}D rotation covariance",other.solve(d-1).factor,orig.solve(0).factor)
        q[q.shape[0]//2]= -1
        zz=Grid(q,[e,e*2],beta=.1).solve(0)
        close(f"{d}D through-void disconnected",zz.factor,0.)
        assert not zz.spans
    return dict(verified=True,max_difference=max(results.values()),elapsed_seconds=time.perf_counter()-start,tests=results)

if __name__=="__main__":
    import json
    from pathlib import Path
    info=verification()
    out=Path(__file__).resolve().parents[1]/"stages/Verification.json"
    out.write_text(json.dumps(info,indent=2))
    print(info,flush=True)
