from common import *
import numpy as np
import poly as t
from scipy.sparse import diags
from scipy.sparse.linalg import cg,LinearOperator
from itertools import product
def compare(x,y,wt):
 val=np.sqrt((wt[:,None]*(x-y)**2).sum(0)/wt.sum())
 ref=np.sqrt((wt[:,None]*y**2).sum(0)/wt.sum())
 rel=np.divide(val,ref,out=np.full_like(val,np.nan),where=ref>1e-6)
 vec=np.linalg.norm(val[1:])/np.linalg.norm(ref[1:])
 return dict(**dict(zip(['c','Jx','Jy','Jz'],rel)),J=vec,max_abs=val[1:].max(),resolved=int(np.isfinite(rel[1:]).sum()),accuracy=bool(max(*rel,vec)<.1 and np.isfinite(rel).all()))
def deciles(x,y):
 a,b=(np.linalg.norm(v[:,1:],axis=1) for v in (x,y))
 if min(np.ptp(a),np.ptp(b))<1e-9:return dict(hot=None,cold=None,hot_move=None)
 n=max(1,int(len(a)*.1));d={}
 for key,s in [('hot',-1),('cold',1)]:
  i,j=(np.argsort(v*s)[:n] for v in (a,b))
  d[key]=len(np.intersect1d(i,j))/len(np.union1d(i,j))
  if key=='hot':d['hot_move']=abs(a[j].mean()/b[j].mean()-1)
 return d
def solve(N=8,law='rotated',angle=0,res=.4,shift=0,sign=1,stair=False,transient=False,half=False):
 tick=time.perf_counter();normal=np.array(([2,-1,2],[1,2,3])[angle],float);normal/=np.linalg.norm(normal)
 b=.037+shift/N;g=np.array([.025,.030,-.010])*sign if law=='rotated' else np.zeros(3)
 q=.04*sign;end=.04 if transient else 0.
 D={i:t.tensor(v) if law=='rotated' else np.eye(3) for i,v in [(-1,[1,2,2]),(1,[2,-2,1])]}
 B={i:-(q+normal@d@g)/(normal@d@normal) for i,d in D.items()}
 k={i:(.023 if i<0 else -.017) if transient else 0. for i in D}
 def side(idx,s):return s or (1 if ((np.array(idx)+.5)/N-.5)@normal>b else -1)
 def mat(idx,s):
  i=side(idx,s);return D[i],i
 def phi(x,i):
  w=x@normal-b
  return x@g+B[i]*w+k[i]*w*w-(i>0)*res*q
 def bc(x,s,ns):return .5+phi(x,s or (1 if x@normal>b else -1))
 def vec(x,i):return -D[i]@(g+normal*(B[i]+2*k[i]*(x@normal-b)))
 K,free,cells,bound=t.solve(N,mat,bc,None if stair else (normal,b),res,res if stair else 0.,True)
 ids=np.array([a[2][0] for a in cells]);vol=np.array([a[7] for a in cells])
 sides=np.array([side(a[0],a[1]) for a in cells])
 amps=np.array([phi(a[5],s) for a,s in zip(cells,sides)])
 force=np.array([-2*amps[j]-2*k[s]*(normal@D[s]@normal) for j,s in enumerate(sides)])
 steps=N*(2 if half else 1) if transient else 1;dt=end/steps
 mass=np.zeros(len(free));mass[ids]=vol
 A=K[free][:,free]
 if transient:A=A+diags(mass[free]/dt)
 inv=1/A.diagonal();pre=LinearOperator(A.shape,matvec=lambda x:x*inv)
 v=np.full(len(free),.5);v[ids]=.5+amps
 worst=0.;balance=[];cmin=v[ids].min();cmax=v[ids].max()
 for m in range(1,steps+1):
  f=np.exp(-2*dt*m);v[~free]=.5+(bound[~free]-.5)*f
  prev=v[ids].copy();rhs=np.zeros_like(v)
  if transient:rhs[ids]=vol*(prev/dt+force*f)
  rhs-=K@np.where(free,0.,v)
  v[free],info=cg(A,rhs[free],x0=v[free],M=pre,rtol=3e-14,atol=1e-15,maxiter=4000)
  assert not info,info
  err=K@v
  storage=source=0.
  if transient:
   term=vol*(v[ids]-prev)/dt
   storage=term.sum();source=vol@force*f
   err[ids]+=term-vol*force*f
  worst=max(worst,abs(err[free]).max());external=-err[~free].sum()
  balance.append(abs(storage+external-source))
  cmin=min(cmin,v[ids].min());cmax=max(cmax,v[ids].max())
 assert abs(vol.sum()-1)<1e-9
 # Integrate exact outward transfer on both physical subvolumes, independent of the staircase labels.
 true_area=0.;exref=0.
 for i in [-1,1]:
  ids0,ar0,fp0,nr0,_,_=t.clipped(np.full(3,-.5),1.,normal,b,i)
  true_area=ar0[-1]
  exref+=sum(a*max(0.,n@vec(x,i)*f) for a,n,x in zip(ar0[:-1],nr0[:-1],fp0[:-1]))
 values=[];truth=[];faces={};outflow=0.;pixel=np.zeros((N,N,N,4));exact=np.zeros_like(pixel)
 for j,(idx,sg,nodes,H,G,c,d,V,ar,ns,fp) in enumerate(cells):
  i=sides[j];y=v[nodes];flux=-(H@y)[1:]/ar;gradient=G@y;J=-d@gradient
  xx=np.r_[y[0],J];ref=np.r_[.5+f*amps[j],vec(c,i)*f]
  values.append(xx);truth.append(ref);pixel[idx]+=V*xx*N**3;exact[idx]+=V*ref*N**3
  outside=np.max(np.abs(fp),axis=1)>.5-1e-11
  outflow+=ar[outside]@np.maximum(flux[outside],0.)
  for j0,(nf,pt,a) in enumerate(zip(ns,fp,ar)):
   if outside[j0]:continue
   if stair:
    nb=tuple(np.array(idx)+nf.astype(int))
    if side(nb,0)==i:continue
    key=tuple(sorted([idx,nb]))
   elif len(fp) and abs(nf@normal)>.999999:key=idx
   else:continue
   xp=pt-normal*(pt@normal-b)
   trace=y[1+j0];physical=trace+gradient@(xp-pt)
   target=.5+f*phi(xp,i)
   faces.setdefault(key,{})[i]=(a,flux[j0],trace,physical,physical-target,normal@J)
 x=np.array(values);y=np.array(truth)
 pair=np.array([[v[-1],v[1]] for v in faces.values()])
 a=pair[:,0,0];M=pair[:,0];P=pair[:,1]
 assert abs(M[:,0]-P[:,0]).max()<1.e-9
 rms=lambda z:np.sqrt(np.average(z*z,weights=a))
 r=dict(n=N,law=law,angle=angle,R=res,shift=shift,sign=sign,method='stair' if stair else 'cut',mode='transient' if transient else 'steady',steps=steps,dt=dt,t=end,offset=b,area=a.sum(),true_area=true_area,area_ratio=a.sum()/true_area,extraction=outflow,true_extraction=exref,extraction_error=abs(outflow/exref-1),through=a@M[:,1],true_through=true_area*f*q,through_error=abs((a@M[:,1])/(true_area*f*q)-1),continuity=max(abs(M[:,1]+P[:,1])),balance=max(balance),local=worst,law_residual=max(abs(M[:,2]-P[:,2]-res*M[:,1])),jump_target=f*q*res,jump_mean=np.average(M[:,3]-P[:,3],weights=a),jump_rms=rms(M[:,3]-P[:,3]-res*f*q),trace_minus=rms(M[:,4]),trace_plus=rms(P[:,4]),normal_minus=rms(M[:,5]-f*q),normal_plus=rms(P[:,5]-f*q),normal_face=rms(M[:,1]-f*q) if not stair else None,cmin=cmin,cmax=cmax,dofs=len(v),wall_s=time.perf_counter()-tick)
 for name,mask in [('both',sides!=0),('minus',sides<0),('plus',sides>0)]:
  r.update({name+'_'+k0:v0 for k0,v0 in compare(x[mask],y[mask],vol[mask]).items()})
 r['analytical_pass']=all(r[g+'_accuracy'] for g in ['both','minus','plus']) and max(balance)<1e-6 and worst<1e-6 and cmin>=0 and cmax<=1 and r['through_error']<.1 and r['continuity']<1e-6 and r['jump_rms']<max(1e-6,.1*abs(f*q*res))
 return r,pixel,exact
def movement(a,b):
 n=len(a);m=len(b)//n
 low=a.reshape(-1,4);high=b.reshape(n,m,n,m,n,m,4).mean((1,3,5)).reshape(-1,4)
 return dict(**compare(low,high,np.ones(len(low))),**deciles(low,high))
def full(small=False):
 result=[];move=[]
 for tr,law,angle,res,shift,sg,st in product([False,True],['isotropic','rotated'],[0,1],[0.,.4],[0.,.5],[1,-1],[False,True]):
  if tr and (law!='rotated' or shift or sg==-1):continue
  if small and (law!='rotated' or shift or sg<0 or not res or angle):continue
  lower=None
  for n in ([4,8] if small else [4,8,16]):
   r,pix,ref=solve(n,law,angle,res,shift,sg,st,tr)
   result.append(r)
   meta={k:r[k] for k in ['mode','law','angle','R','sign','method','shift','n']}
   if not shift and lower is not None:
    move.append(dict(**meta,change='mesh',**movement(lower,pix)))
   if tr:
    v,y,_=solve(n,law,angle,res,shift,sg,st,tr,True)
    result.append(v);move.append(dict(**meta,change='step',**movement(pix,y)))
   lower=pix
   if tr and n==16 and angle==0 and res:
    np.savez_compressed(R/f'Plane_{r["method"]}.npz',state=pix,truth=ref)
  print(*meta.values(),r['both_J'],r['jump_rms'],r['balance'])
  key='Trial' if small else 'Plane'
  table(R/(key+'.csv'),result);table(R/(key+'_moves.csv'),move)
if __name__=='__main__':full('trial' in sys.argv)
