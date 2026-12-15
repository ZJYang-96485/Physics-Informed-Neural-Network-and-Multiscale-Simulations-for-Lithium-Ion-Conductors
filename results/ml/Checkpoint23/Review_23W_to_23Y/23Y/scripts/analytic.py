"""Oblique anisotropic half-space truncated by its exact Dirichlet data.
The correction uses the same graph diffusion as the bath with fixed traces eliminated."""
from solver import *
from scipy.special import erfc
import pandas as pd
from scipy.sparse.linalg import cg
def one(n,dt,repair):
 guard();start=time.time();cpu=time.process_time()
 slow=np.array([.8,.48,.36]);H=np.eye(3)-.875*np.outer(slow,slow)
 op=rw.system(SimpleNamespace(labels=np.zeros((n,n,n),int)),H[None],0,0,rule='spectral',dt=dt,bc='manufactured')
 nc=len(op.g);prev=np.zeros(nc);F=Factor(op.A);total=0.;steps=[];maxact=0
 try:
  for k in range(1,1+round(.01/dt)):
   t=k*dt;r=2*np.sqrt(t*H[0,0]);op.bval[:]=erfc(op.fc[:,0]/r)
   op.rhs(prev);z=op.z0.copy();z[op.free]=F.solve(op.r)
   mark=np.zeros(nc,bool);store=None;modified=None
   for j in range(16):
    f=op.recover(z);u=walls(op,f);a=f['c']
    bad=defect_mask(a)|defect_mask(u).any(1)|defect_mask(z)[op.F].any(1)
    if not repair or not bad.any() or j==15:break
    if store is not None:op.W[ix],op.w[ix],op.den[ix],op.M,op.A=store
    if j>0:
     for _ in range(min(5,1+(j-1)//3)):bad=expand(op,bad)
    mark|=bad
    if j==14:mark[:]=True
    ix=np.flatnonzero(mark);P,store=stabilize(op,ix);modified=(ix,P)
    op.A=op.M[op.free][:,op.free].tocsr();op.rhs(prev);z=op.solve(guess=z)
   diag=fluxmetrics(op,f,u,modified)
   if store is not None:op.W[ix],op.w[ix],op.den[ix],op.M,op.A=store
   maxact=max(maxact,mark.mean())
   # exact cell averages of erfc(x/r) and -D[:,0] dc/dx
   x=op.x[:,0];l=x-.5/n;b=x+.5/n
   prim=lambda u:u*erfc(u/r)-r/np.sqrt(np.pi)*np.exp(-(u/r)**2)
   true=n*(prim(b)-prim(l));exact=prim(1.)-prim(0.)
   J=(n*(erfc(l/r)-erfc(b/r)))[:,None]*H[:,0]
   flow=-f['outward'].sum();total+=flow*dt
   err=lambda q,v:np.linalg.norm(q-v)/np.linalg.norm(v)
   steps.append(dict(n=n,dt=dt,repair=repair,t=t,exact=exact,c_L2=err(a,true),J_L2=err(f['J'],J),integral=total,int_rel=abs(total/exact-1),lo=min(a.min(),u.min(),z.min()),hi=max(a.max(),u.max(),z.max()),inventory=abs(total-a.mean()),applied=mark.mean(),**diag))
   prev=a
 finally:F.close()
 save(L/f'analytical_{n}_{round(dt*1e8)}_{repair}.json',dict(utc=stamp(),cpu=time.process_time()-cpu,wall=time.time()-start,peak_MB=psutil.Process().memory_info().peak_wset/1e6,source=sha(S/'analytic.py')))
 return steps
if __name__=='__main__':
 out=[]
 for n in [8,16,32]:
  for dt in [.00125,.000625,.0003125]:
   for repair in [False,True]:out+=one(n,dt,repair)
  pd.DataFrame(out).to_csv(D/'oblique_control.csv',index=False)
  print(n,len(out),flush=True)
