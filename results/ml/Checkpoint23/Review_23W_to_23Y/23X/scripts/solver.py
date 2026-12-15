"""23X. All currents are integrated, positive out of each solid cell. No clipping."""
from core import *
from types import SimpleNamespace
import numpy as np
from scipy import sparse,ndimage
import referencew as rw
from stencilw import B as N,scat
def make(key,n,dt=None,beta=.06,tau=.003,bi=1.,ratio=8.,axis=0):
 with np.load(D/'inputs'/(key+'.npz')) as p:a=p['labels'];r=p['R']
 assert n%len(a)==0
 for j in range(3):a=np.repeat(a,n//a.shape[j],axis=j)
 return rw.system(SimpleNamespace(labels=a,R=r),r@np.diag([1.,1.,1./ratio])@r.transpose(0,2,1),beta,tau,axis=axis,rule='spectral',dt=dt,bc='reservoir' if dt else 'drive',exchange=bi if dt else 0.)
def walls(op,f):return f['trace'][op.F]+f['q']*op.beta[op.F]/(2*op.h**2)
class Factor:
 def __init__(self,M):
  dll=Path(sys.prefix)/'Library/bin/mkl_rt.2.dll'
  self.lib=None
  if not dll.exists() or os.getenv('SCIPY_ONLY'):
   self.f=sparse.linalg.splu(M.tocsc());return
  self.lib=ctypes.CDLL(str(dll))
  self.p=self.lib.pardiso;self.p.restype=None
  self.p.argtypes=[ctypes.c_void_p]*16
  self.pt=np.zeros(64,'int64');self.par=np.zeros(64,'int32')
  self.par[[0,1,7,9,34]]=[1,2,1,13,1]
  T=sparse.triu(M,format='csr');T.sort_indices()
  self.na=T.shape[0];self.A=T.data.copy();self.ia=T.indptr.astype('int32');self.ja=T.indices.astype('int32');self.perm=np.zeros(self.na,'int32')
  self.run(12,np.zeros(self.na))
 def run(self,phase,b):
  out=np.empty_like(b);err=ctypes.c_int(0)
  p=lambda i:ctypes.byref(ctypes.c_int(i))
  assert b.dtype==np.float64 and len(b)==self.na and b.flags.c_contiguous
  self.p(self.pt.ctypes.data,p(1),p(1),p(2),p(phase),p(self.na),self.A.ctypes.data,self.ia.ctypes.data,self.ja.ctypes.data,self.perm.ctypes.data,p(1),self.par.ctypes.data,p(0),b.ctypes.data,out.ctypes.data,ctypes.byref(err))
  if err.value:raise ArithmeticError('PARDISO '+str(err.value))
  return out
 def solve(self,b):return self.run(33,b) if self.lib else self.f.solve(b)
 def close(self):
  if self.lib:self.run(-1,np.zeros(self.na));self.lib=None
def snapshot(op,f,tag):
 z=f['trace'];q=f['q'];c=f['c'];wall=walls(op,f)
 m=op.M.tocoo();pos=(m.row!=m.col)&(m.data>1e-14)
 return dict(key=tag,grid=op.n,dt=op.dt,nc=len(c),nf=len(z),positive_offdiag=pos.sum(),max_pos=m.data[pos].max(initial=0.),**{k+'_'+s:fun(a) for k,a in [('cell',c),('wall',wall),('trace',z)] for s,fun in [('min',np.min),('max',np.max)]},**rw.check(op,f))


def fluxmetrics(op,f,wall,changed=None):
 # Explicit independent sums on faces include the massless sheet.
 q=f['q'];z=f['trace'];scale=max(np.max(abs(q)),1.e-12)
 faces=scat(op.nf,op.F,q)-f['outward']
 if len(op.sheet):
  faces-=np.bincount(op.sheet[:,0],weights=f['sheet_q'],minlength=op.nf)
  faces+=np.bincount(op.sheet[:,1],weights=f['sheet_q'],minlength=op.nf)
 diff=f['c'][:,None]-wall
 law=op.h*(np.einsum('ij,ijk->ik',diff@N,op.D)@N.T+(diff@abs(N)*op.stab)@abs(N).T)
 defect=abs(law-q).max()/scale
 if changed:
  ids,P=changed;law[ids]+=np.einsum('ijk,ik->ij',P,diff[ids])
 def mx(a):return abs(a).max(initial=0)
 j=op.gb[op.F]
 # divide by integrated-current scale, independent re-check of the half jump
 jump=0
 if j.any() and op.beta.max()>0:
  r=op.beta[op.F]/(2*op.h**2);b=r>0
  jump=mx((wall-z[op.F])[b]/r[b]-q[b])/scale
 return dict(local=f['local'],balance=f['balance'],original_law=defect,law=mx(law-q)/scale,ordinary=mx(faces[~op.gb&~op.ext])/scale,sheet=mx(faces[op.gb])/scale,external=mx(faces[op.ext])/scale,jump=jump)
def defect_mask(c):return (c< -1.e-9)|(c>1.+1.e-9)
def expand(op,mark):
 y=np.zeros(op.nf,bool);y[op.F[mark]]=True
 return y[op.F].any(1)
def stabilize(op,ids):
 # H has positive row sums. PSD graph diffusion deletes its positive off-diagonals.
 H=op.h*(N@op.D[ids]@N.T+abs(N)@(op.stab[ids,:,None]*np.eye(3))@abs(N).T)
 e=np.arange(6);P=-np.maximum(H,0.);P[:,e,e]=0.;P[:,e,e]=-P.sum(2)
 Q=np.linalg.inv(H+P);F=op.F[ids];Q[:,e,e]+=op.beta[F]/(2*op.h**2)
 W=np.linalg.inv(Q);w=W.sum(2);den=w.sum(1)+op.mass
 o=op.W[ids],op.w[ids],op.den[ids],op.M,op.A
 def K(W,w,d):return W-w[:,:,None]*w[:,None,:]/d[:,None,None]
 dK=K(W,w,den)-K(*o[:3]);rr=np.broadcast_to(F[:,:,None],W.shape)
 op.W[ids]=W;op.w[ids]=w;op.den[ids]=den
 op.A=op.M=op.M+sparse.coo_matrix((dK.ravel(),(rr.ravel(),rr.transpose(0,2,1).ravel())),shape=op.M.shape).tocsr()
 return P,o
def solve_step(op,prev,factor=None,correct=True,bath=1.):
 op.rhs(prev,bath)
 z=factor.solve(op.r) if factor else op.solve()
 f=op.recover(z);wall=walls(op,f);c=f['c']
 lo=min(wall.min(),z.min(),c.min());hi=max(wall.max(),z.max(),c.max())
 diag=dict(predictor_min=lo,predictor_max=hi,corrections=0,fraction=0.,changed_cells=0)
 if not correct or (lo>=-1.e-9 and hi<=1+1.e-9):
  return f,wall,dict(**diag,**fluxmetrics(op,f,wall))
 mark=np.zeros(len(c),bool)
 for k in range(1,16):
  bad=defect_mask(c)|defect_mask(z)[op.F].any(1)|defect_mask(wall).any(1)
  region=bad
  if k>=2:
   for _ in range(min(5,1+(k-2)//3)):region=expand(op,region)
  mark|=region
  if k==15:mark[:]=True
  ids=np.flatnonzero(mark)
  P,o=stabilize(op,ids)
  try:
   op.rhs(prev,bath)
   z=op.solve(guess=z);f=op.recover(z);wall=walls(op,f);c=f['c']
   if (min(wall.min(),z.min(),c.min())>=-1.e-9 and max(wall.max(),z.max(),c.max())<=1+1.e-9) or k==15:
    diag.update(corrections=k,fraction=mark.mean(),changed_cells=len(ids))
    return f,wall,dict(**diag,**fluxmetrics(op,f,wall,(ids,P)))
  finally:op.W[ids],op.w[ids],op.den[ids],op.M,op.A=o
def extremes(f,wall):
 return {k+'_'+s:fun(a) for k,a in [('cell',f['c']),('wall',wall),('trace',f['trace'])] for s,fun in [('min',np.min),('max',np.max)]}
def checkstep(a):
 return bool(min(a[k+'_min'] for k in ['cell','wall','trace'])>=-1e-7 and max(a[k+'_max'] for k in ['cell','wall','trace'])<=1+1e-7 and max(a[k] for k in ['balance','step_error','inventory_error'])<.001 and max(a[k] for k in ['ordinary','sheet','external','local','law','jump'])<1.e-6 and np.isfinite(list(a.values())).all())
def geometry(op):
 void=op.geo.labels<0;isolated=ndimage.binary_fill_holes(~void)&void
 cc,n=ndimage.label(~void);ids=np.unique(cc[tuple(op.ix[op.adj[op.access].max(axis=1)].T)])
 closed=((cc>0)&~np.isin(cc,ids))
 return dict(closed_pores=isolated.mean(),inaccessible=closed.mean(),capacity=(~void&~closed).mean(),area=op.access.sum()*op.h**2)
def record(f,wall,t):
 return dict(c=f['c'],Jx=f['J'][:,0],Jy=f['J'][:,1],Jz=f['J'][:,2],Jmag=f['norm'],face_flow=f['q'],trace=f['trace'],wall=wall,half_jump=wall-f['trace'][record.F],sheet_current=f['sheet_q'],surface_exchange=f['outward'],time=t)
def blend(a,b,p):
 return {k:(1-p)*a[k]+p*b[k] for k in ['c','J','q','trace','sheet_q','outward']}
def bath(op,prefix,correct=True,movie=False,full=False,limit=None):
 t0=time.time();dt=op.dt;gg=geometry(op);old=np.zeros(len(op.g));intake=0;hist=[];snap={};frames=[];last=None
 record.F=op.F
 assert gg['inaccessible']==0
 a=Factor(op.M)
 try:
  for k in range(1,1+(limit or round(2.5/dt))):
   if k%12==0:guard(1.25,5)
   t=k*dt;f,wall,diag=solve_step(op,old,a,correct)
   c=f['c'];m=c.mean();sd=c.std();inflow=f['uptake']*dt;intake+=inflow
   line=dict(k=k,time=t,mean=m,sd=sd,inventory=m*gg['capacity'],net_in=f['uptake'],step_error=abs(m-old.mean()-inflow/gg['capacity']),inventory_error=abs(m-intake/gg['capacity']),**extremes(f,wall),**diag)
   line['passed']=checkstep(line);hist.append(line)
   if k==round(.1/dt):snap['time']=(f,t)
   if m>=.8 and 'fill' not in snap:
    p=(.8-old.mean())/(m-old.mean());b=blend(last,f,p);b['norm']=np.linalg.norm(b['J'],axis=1)
    snap['fill']=(b,t-dt+p*dt)
   if movie and (k==1 or k%round(.0125/dt)==0):frames.append((t,m,c,f['J']))
   if k%100==0 and prefix:save(prefix/'partial.json',dict(step=k,elapsed=time.time()-t0,mean=m,utc=stamp()))
   old=c;last=f
   if t>=.1 and m>.92:break
 finally:a.close()
 q=lambda s:np.array([r[s] for r in hist])
 passed=all(q('passed')) and len(snap)==2
 summ=dict(steps=k,**gg,passed=passed,steps_corrected=(q('corrections')>0).sum(),max_fraction=q('fraction').max(),global_steps=(q('fraction')==1).sum(),peak_sd=q('sd').max(),t_peak=q('time')[q('sd').argmax()],t80=snap['fill'][1] if 'fill' in snap else None,sd80=np.interp(.8,q('mean'),q('sd')),sd10=np.interp(.1,q('time'),q('sd')),inventory10=np.interp(.1,q('time'),q('inventory')),final_mean=m,**{s:(min if s.endswith('_min') else max)(q(s)) for s in hist[0] if s not in ['time','k','sd','mean','inventory','net_in','passed']})
 if prefix:
  import io
  t=io.StringIO();cw=csv.DictWriter(t,fieldnames=list(hist[0]),lineterminator='\n');cw.writeheader();cw.writerows(hist);write(prefix/'history.csv',t.getvalue())
  for name,(b,t) in snap.items():
   fields=record(b,walls(op,b),t) if full else dict(c=b['c'],J=b['J'],time=t)
   np.savez(prefix/(name+'.npz'),**fields)
  if full:
   np.savez_compressed(prefix/'mesh.npz',labels=op.geo.labels,R=op.geo.R,ix=op.ix,x=op.x,fc=op.fc,adj=op.adj,F=op.F,gb=op.gb,access=op.access,sheet=op.sheet,beta=op.beta,tau=op.tau,rate=op.rate)
  if movie:
   np.savez(prefix/'movie.npz',**{k:np.array(x) for k,x in zip(['t','mean','c','J'],zip(*frames))})
 return summ,hist

