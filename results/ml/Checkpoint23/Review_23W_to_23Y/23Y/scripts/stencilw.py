"""Conservative cell/trace diffusion. Integrated fluxes positive out of cells."""
import numpy as np
from scipy import sparse,ndimage
from scipy.sparse.linalg import cg,spsolve
def laplacian(n,i,j,g):
    i,j,g=np.asarray(i,int),np.asarray(j,int),np.asarray(g,float)
    if len(i)!=len(j) or len(i)!=len(g) or (i<0).any() or (j<0).any() or (i>=n).any() or (j>=n).any():
        raise ValueError("Each edge needs two valid end points and a conductance.")
    if np.any(~np.isfinite(g)) or np.any(g<0):
        raise ValueError("The equilibrium conductance must be finite and nonnegative.")
    mask=(g>0)&(i!=j)
    a,b,w=i[mask],j[mask],g[mask]
    K=sparse.coo_matrix((np.r_[w,w,-w,-w],(np.r_[a,b,a,b],np.r_[a,b,b,a])),shape=(n,n)).tocsr()
    K.eliminate_zeros()
    return K

B=np.repeat(np.eye(3),2,axis=0)*np.tile([-1,1],3)[:,None]
def scat(n,link,x):return np.bincount(link.ravel(),weights=x.ravel(),minlength=n)
def topology(geo):
    lab=geo.labels;n=lab.shape[0]
    if lab.shape!=(n,n,n):raise ValueError('3D cubic grid required, pad inactive space explicitly')
    ix=np.argwhere(lab>=0); grain=lab[tuple(ix.T)]
    u=2*ix[:,None,:]+1+B.astype(int)
    key=np.ravel_multi_index(tuple(np.moveaxis(u,-1,0)),(2*n+1,)*3)
    keys,link=np.unique(key.ravel(),return_inverse=True)
    link=link.reshape(len(ix),6)
    fc=np.array(np.unravel_index(keys,(2*n+1,)*3)).T
    ax=(fc%2==0).argmax(1)
    adj=np.full((len(keys),2),-1,int)
    for k in range(6):adj[link[:,k],1-k%2]=np.arange(len(ix))
    ext=(adj<0).any(1)
    pair=np.where(adj<0,-1,grain[adj])
    gb=(pair[:,0]!=pair[:,1])&~ext
    air=ndimage.binary_fill_holes(lab>=0)
    access=ext.copy()
    missing=fc[ext]//2-np.eye(3,dtype=int)[ax[ext]]*(adj[ext,0]<0)[:,None]
    access[ext]=~np.pad(air,1)[tuple((missing+1).T)]
    return ix,grain,link,fc,ax,adj,pair,gb,ext,access
class Hybrid:
    def __init__(self,geo,tensors,axis=0,beta=0.,tau=0.,dt=None,bc='drive',boundary=None,source=0.,blocked=False,exchange=0.,sheet_ends=False,rule="legacy"):
        self.geo=geo;self.n=n=len(geo.labels);self.h=h=1/n
        ix,g,F,fc,ax,adj,pair,gb,ext,access=topology(geo)
        self.ix=ix;self.g=g;self.F=F;self.x=(ix+.5)*h;self.fc=fc*h/2
        self.gb=gb;self.pair=pair;self.ext=ext;self.access=access;self.axis=axis;self.adj=adj;self.ax=ax
        nf=self.nf=len(fc); self.dt=dt
        self.D=D=np.asarray(tensors)[g]
        if not np.allclose(D,D.transpose(0,2,1)) or np.linalg.eigvalsh(D).min()<=0:raise ValueError('SPD required')
        self.beta=np.broadcast_to(beta,(nf,))*gb
        if self.beta.min()<0 or tau<0 or exchange<0:raise ValueError('negative coefficient')
        diag=np.diagonal(D,axis1=1,axis2=2)
        if rule=='legacy':s=diag
        elif rule=='conditional':s=1/np.diagonal(np.linalg.inv(D),axis1=1,axis2=2)
        elif rule=='spectral':s=np.linalg.eigvalsh(D)[:,2,None]*np.ones_like(diag)
        else:s=diag*float(rule)
        # Correct only anisotropic cells with nonzero mixed derivatives.
        self.stab=np.where((np.abs(D-D*np.eye(3)).max(axis=(1,2))>1e-11)[:,None],s,diag)
        H=h*(B@D@B.T+abs(B)@(self.stab[:,:,None]*np.eye(3))@abs(B).T)
        r=self.beta[F]/(2*h*h)
        inv=np.linalg.inv(H)
        k=np.arange(6);inv[:,k,k]+=r
        if blocked:
            # decouple each blocked half-face from the common trace
            mask=gb[F]
            inv*=~(mask[:,:,None]|mask[:,None,:]);inv[:,k,k]+=mask
        self.W=W=np.linalg.inv(inv)
        if blocked:W[:,k,k]-=mask
        self.w=w=W.sum(2)
        self.mass=0 if dt is None else h**3/dt
        self.den=w.sum(1)+self.mass
        if np.min(self.den)<=0:raise ValueError('isolated cell under perfect blocking needs prescribed mean')
        self.source=np.broadcast_to(source,(len(g),))*h**3
        A=W-w[:,:,None]*w[:,None,:]/self.den[:,None,None]
        row=np.broadcast_to(F[:,:,None],A.shape)
        M=sparse.coo_matrix((A.ravel(),(row.ravel(),row.transpose(0,2,1).ravel())),shape=(nf,nf)).tocsr()
        self.sheet=np.empty((0,2),int); self.tau=tau
        if tau:
            # Sheet terminates at facet steps, changes of pair, and junctions.
            lk={tuple(fc[j]):j for j in np.flatnonzero(gb)}
            edges=[]
            for p,j in lk.items():
                for a in range(3):
                    if a==ax[j]:continue
                    i=lk.get(tuple(fc[j]+2*np.eye(3,dtype=int)[a]))
                    if i is not None and np.array_equal(pair[j],pair[i]):edges.append((j,i))
            self.sheet=np.asarray(edges,int).reshape(-1,2)
            M+=laplacian(nf,*self.sheet.T,np.full(len(edges),tau))
        lo=self.lo=fc[:,axis]==0;hi=self.hi=fc[:,axis]==2*n
        self.fixed=(lo|hi) if bc=='drive' else (ext.copy() if bc=='manufactured' else np.zeros(nf,bool))
        self.bval=lo.astype(float) if boundary is None else np.broadcast_to(boundary(self.fc),(nf,)).copy()
        self.rate=exchange*h*h*access.astype(float)
        self.res=np.zeros(nf)
        if sheet_ends:
            sel=gb&(ax!=axis)&np.isin(fc[:,axis],[1,2*n-1])
            self.rate[sel]=2*tau
            self.res[sel]=(fc[sel,axis]==1)
        self.M=M=(M+sparse.diags(self.rate)).tocsr()
        M.eliminate_zeros()
        self.gauge=np.zeros(nf,bool)
        if dt is None:
            _,cc=sparse.csgraph.connected_components(M,directed=False)
            _,first=np.unique(cc,return_index=True)
            j=first[~np.isin(cc[first],cc[self.fixed|(self.rate>0)])]
            self.gauge[j]=True; self.bval[j]=.5
        self.free=~(self.fixed|self.gauge)
        self.A=M[self.free][:,self.free].tocsr()
        self.factor=None;self.rhs()
    def rhs(self,old=0.,reservoir=None):
        if reservoir is not None:self.res[:]=reservoir
        self.b=self.source+self.mass*np.broadcast_to(old,(len(self.g),))
        self.y=scat(self.nf,self.F,self.w*(self.b/self.den)[:,None])+self.rate*self.res
        self.z0=self.bval*(~self.free)
        self.r=(self.y-self.M@self.z0)[self.free]
    def solve(self,mode='auto',steps=0,guess=None):
        z=self.z0.copy();A=self.A
        if mode=='direct' or (mode=='auto' and len(self.r)<2400):
            if self.factor is None:self.factor=sparse.linalg.splu(A.tocsc())
            z[self.free]=self.factor.solve(self.r)
        else:
            d=1/A.diagonal()
            z[self.free],info=cg(A,self.r,M=sparse.diags(d),atol=1e-14,rtol=2e-12,maxiter=steps or 12000,x0=None if guess is None else guess[self.free])
            if info and not steps:raise ArithmeticError(f'CG stalled {info}')
        return z
    def recover(self,z):
        c=((self.w*z[self.F]).sum(1)+self.b)/self.den
        q=np.einsum('ijk,ik->ij',self.W,c[:,None]-z[self.F])
        J=q@B/(2*self.h**2)
        sheetq=-self.tau*np.diff(z[self.sheet],axis=1).ravel()
        cell=q.sum(1)+self.mass*c-self.b
        res=self.M@z-self.y
        out=-res*self.fixed+self.rate*(z-self.res)
        influx=-out[self.lo].sum();eff=.5*(influx+out[self.hi].sum())
        scale=max(np.abs(out).sum(),np.abs(self.b-self.mass*c).sum(),1e-12)
        balance=abs(out.sum()+(self.mass*c-self.b).sum())/scale
        local=max(abs(cell).max(),abs(res[~self.fixed]).max(initial=0))/max(abs(q).max(),1e-12)
        return dict(trace=z,c=c,mu=c.copy(),q=q,J=J,norm=np.linalg.norm(J,axis=1),sheet_q=sheetq,
          cell_residual=cell,face_residual=np.where(self.fixed,0,res),outward=out,
          G=eff,balance=balance,local=local,minimum=c.min(),maximum=c.max(),
          trace_min=z.min(),trace_max=z.max(),storage=(self.mass*c-self.b).sum(),uptake=-out.sum())
    def steady(self):return self.recover(self.solve())
def qualify(a):
    return bool(np.isfinite(a['J']).all() and a['minimum']>=-1e-7 and a['maximum']<=1+1e-7 and a['balance']<.001 and a['local']<1e-6)

