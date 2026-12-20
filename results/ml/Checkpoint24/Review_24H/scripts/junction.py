"""Cut an actual Cartesian grid by two independent planes. All variables nondimensional."""
from common import *
import poly as p
from planes import compare,deciles
import numpy as np
from scipy.sparse import diags,coo_matrix
from scipy.sparse.linalg import splu
verify(B/'junction.json')
unit=lambda a:np.array(a)/np.linalg.norm(a)
def geometry(inclined,shift):
 m,b=(unit([2,-1,2]),unit([1,2,0])) if inclined else np.eye(3)[:2]
 l=np.cross(m,b);g=m+.5*b+.4*l
 D=np.array([p.tensor(v) for v in [m+2*b-l,np.cross(g,l),np.cross(g,m+l)]])
 grad=np.array([g+m*(1-m@D[0]@g)/(m@D[0]@m),g,g])
 J=np.einsum('ijk,ik->ij',D,grad)
 assert np.allclose(J@m,1) and np.allclose(J[1:]@b,.5)
 v=.031+shift;w=-.043-.6*shift
 return m,b,v,w,m*v+b*w,D,grad,J
def cut(polys,n,d):
 s=np.vstack([x[1] for x in polys])@n-d
 if s.min()>0:return [(1,polys)]
 if s.max()<0:return [(-1,polys)]
 assert abs(s).min()>1e-10
 ret=[]
 for side in [-1,1]:
  new=[];edges=[]
  for normal,vs in polys:
   a=side*(vs@n-d);q=[]
   for va,vb,sa,sb in zip(vs,np.roll(vs,-1,0),a,np.roll(a,-1)):
    if sa>0:q.append(va)
    if sa*sb<0:
     pt=va+sa/(sa-sb)*(vb-va);edges.append(pt);q.append(pt)
   if len(q)>=3:new.append((normal,np.array(q)))
  z=np.unique(np.round(edges,14),axis=0);ctr=z.mean(0);r=z[0]-ctr
  z=z[np.argsort(np.arctan2((z-ctr)@np.cross(n,r),(z-ctr)@r))]
  new.append((-side*n,z));ret.append((side,new))
 return ret
def cells(N,m,b,d,e):
 h=1/N
 for idx in np.ndindex(N,N,N):
  org=np.array(idx)*h-.5;pts=org+p.corners*h
  if min(abs(pts@m-d))>0 and (max(pts@m)<d or min(pts@m)>d) and (max(pts@b)<e or min(pts@b)>e):
   c=org+h/2
   yield idx,0 if c@m<d else 1+int(c@b>e),c,h**3,c+p.normals*h/2,p.normals,np.full(6,h*h)
   continue
  base=[(a,org+q*h) for a,q in zip(p.normals,p.faces)]
  for s,pa in cut(base,m,d):
   for u,pb in cut(pa,b,e):
    ns=np.array([x[0] for x in pb]);f=[p.poly(x[1]) for x in pb];ar=np.array([x[0] for x in f]);fp=np.array([x[1] for x in f])
    r=fp.mean(0);vol=ar*((fp-r)*ns).sum(1)/3;v=vol.sum()
    assert vol.min()>0 and max(abs(ns.T@ar))<1e-11
    yield idx,0 if s<0 else 1+int(u>0),np.average(.25*r+.75*fp,axis=0,weights=vol),v,fp,ns,ar
def build(N,inc,delta,R0):
 m,b,d,e,origin,D,grad,J=geometry(inc,delta)
 ctr=[0];local=[];ext={};pairs=[];pending={};i=[];j=[];w=[]
 def node():
  ctr[0]+=1;return ctr[0]-1
 def put(ids,k):
  i.extend(np.repeat(ids,len(ids)));j.extend(np.tile(ids,len(ids)));w.extend(k.ravel())
 xi=lambda x,grain:(x-origin)@grad[grain]+[0,R0,1.5*R0][grain]
 for idx,g,x,v,fp,ns,ar in cells(N,m,b,d,e):
  H0,G0=p.local(x,v,fp,ns,ar,D[g]);ids=[node()]
  for f,(q,a,nn) in enumerate(zip(fp,ar,ns)):
   if max(abs(q))>.5-1e-11:
    r=node();ext[r]=xi(q,g)
   else:
    key=tuple(np.rint(q*1e10).astype(int))
    if key not in pending:
     r=node();pending[key]=g,r,len(local),f,a,nn
    else:
     gg,s,cn,ff,a0,n0=pending.pop(key)
     assert abs(a-a0)<1e-10 and max(abs(nn+n0))<1e-10
     r=s
     if g!=gg:
      low,high=sorted([g,gg]);res=R0*(1.5 if (low,high)==(0,2) else 1.)
      if res:
       r=node();put([s,r],a/res*np.array([[1,-1],[-1,1]]))
      v0,v1=sorted([(g,len(local),f),(gg,cn,ff)])
      pairs.append((v0,v1,a,res))
   ids.append(r)
  put(ids,H0)
  local.append((idx,g,ids,H0,G0,v,ar,ns,fp,xi(x,g)))
 assert not pending
 K=coo_matrix((w,(i,j)),shape=(ctr[0],)*2).tocsc()
 free=np.ones(ctr[0],bool);free[list(ext)]=False
 mass=np.zeros(ctr[0]);shape=np.zeros(ctr[0]);shape[list(ext)]=list(ext.values())
 for idx,g,ids,H0,G0,v,ar,ns,fp,a in local:
  mass[ids[0]]=v;shape[ids[0]]=a
  shape[ids[1:]]=xi(fp,g)
 assert abs(mass.sum()-1)<1e-10
 return local,ext,pairs,K,free,mass,shape,D,J
def solve(mesh,N,inc,delta,res,step,sign):
 loc,ext,pairs,K,free,mass,shape,D,J=mesh
 amp=.04*sign
 z=.5-amp*shape;lo=z.min();hi=z.max()
 worst=balance=0.
 A=K+diags(mass/step) if step else K
 lu=splu(A[free][:,free].tocsc(),permc_spec='MMD_AT_PLUS_A')
 storage=source=external=0.
 for k in range(1,1+(round(.04/step) if step else 1)):
  prev=z;val=amp*np.exp(-k*step);z=.5-val*shape
  z[free]=0
  s=mass*val*shape if step else np.zeros_like(shape)
  rhs=s+mass*prev/step if step else s
  z[free]=lu.solve((rhs-A@z)[free])
  err=A@z-rhs
  worst=max(worst,abs(err[free]).max())
  stor=mass@(z-prev)/step if step else 0
  outer=-sum(err[~free])
  balance=max(balance,abs(stor+outer-s.sum()))
  storage+=stor*step;source+=s.sum()*step;external+=outer*step
  lo=min(lo,z.min());hi=max(hi,z.max())
 out=[];true=[];wt=[];qs=[];px=np.zeros((N,N,N,4));outer=target=0.
 for idx,g,ids,H0,G0,v,ar,ns,fp,a in loc:
  u=z[ids];flux=-(H0@u)[1:]/ar;qs.append(flux)
  out.append(np.r_[u[0],-D[g]@G0@u]);true.append(np.r_[.5-val*a,val*J[g]]);wt.append(v)
  px[idx]+=v*out[-1]*N**3
  mask0=np.max(abs(fp),axis=1)>.5-1e-11
  outer+=ar[mask0]@np.maximum(flux[mask0],0)
  target+=ar[mask0]@np.maximum(ns[mask0]@(J[g]*val),0)
 both=compare(np.array(out),np.array(true),np.array(wt)) if sign else {}
 delta_field=np.max(abs(np.array(out)-true),axis=0)
 key=dict(n=N,tilted=inc,placement=delta,R=res,step=step,sign=sign)
 sides=[]
 for (g,k,i),(gg,kk,j),ar,rr in pairs:
  ids=loc[k][2];n=loc[k][7][i];a,b=ids[i+1],loc[kk][2][j+1]
  qm=qs[k][i];qp=qs[kk][j];qtrue=n@(val*J[g])
  # Two exact traces at the same centroid. Never use the shared-node shape at a jump.
  ex1=.5-val*shape[a];ex2=.5-val*shape[b]
  sides.append(dict(interface=['AB','AC','BC'][g+gg-1],area=ar,trace_m=z[a]-ex1,trace_p=z[b]-ex2,normal_m=qm-qtrue,normal_p=qp+qtrue,continuity=qm+qp,law=z[a]-z[b]-rr*qm,jump=z[a]-z[b]-rr*qtrue,I=ar*qm,Iref=ar*qtrue))
 faces=[]
 for name in ['AB','AC','BC']:
  use=[x for x in sides if x['interface']==name]
  a=dict(key,interface=name)
  for col in use[0]:
   if col=='interface':continue
   y=[r[col] for r in use]
   a[col]=sum(y) if col in ('area','I','Iref') else max(map(abs,y))
  a['integral_error']=abs(a['I']-a['Iref'])
  faces.append(a)
 peak=max(max(r[x] for x in ['trace_m','trace_p','normal_m','normal_p','continuity','law','jump','integral_error']) for r in faces)
 r=dict(key,**both,abs_c=delta_field[0],abs_flux=max(delta_field[1:]),ncell=len(loc),trace_test=peak,outgoing=outer,expected=target,local=worst,balance=balance,storage=storage,source=source,outflow_time_integral=external,cmin=lo,cmax=hi,dissipation=z@(K@z))
 r['analytic']=bool(max(worst,balance)<1e-6 and lo>=-1e-7 and hi<=1+1e-7 and (max(peak,abs(outer-target),max(delta_field))<1e-6 if not step else both['accuracy'] and peak<1e-6 and abs(outer/target-1)<.1))
 return r,faces,px
def run():
 results=[];interface=[];changes=[]
 for inc in [0,1]:
  for d in [0,.021]:
   for rr in [0.,.4]:
    prev={}
    for n in [4,8,16]:
     mesh=build(n,inc,d,rr)
     for step,sign in [(0,0),(0,1),(0,-1)]+([(.01,1),(.005,1)] if rr and not d else []):
      row,fl,px=solve(mesh,n,inc,d,rr,step,sign)
      results.append(row);interface.extend(fl)
      for mode,old in [('mesh',prev.get((step,sign))),('time',prev.get((.01,1)) if step==.005 else None)]:
       if old is None or not sign:continue
       x,y=old.reshape(-1,4),px.reshape(-1,4) if mode=='time' else px.reshape(n//2,2,n//2,2,n//2,2,4).mean((1,3,5)).reshape(-1,4)
       changes.append(dict(n=n,tilted=inc,placement=d,R=rr,step=step,sign=sign,comparison=mode,**compare(x,y,np.ones(len(x))),**deciles(x,y)))
      prev[step,sign]=px
     print(inc,d,rr,n,max(x['trace_test'] for x in results[-3:]),flush=True)
     for k,y in [('Junction',results),('Junction_sides',interface),('Junction_moves',changes)]:
      if y:table(R/(k+'.csv'),y)
if __name__=='__main__':run()
