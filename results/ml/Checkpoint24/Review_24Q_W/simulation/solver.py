"""24P portable replica. Same 24N volume and area checks, 24O operator and coupled boundary iterations."""
from types import SimpleNamespace as NS
from fv import *
from scipy.sparse import csr_matrix
def graph(arm,n,d):
 sh=make(n,.5*d,48,*arm)
 p=FV(sh)
 assert abs(p.V*L**3/4.866523462787968e-17-1)<1e-10
 assert abs(p.area*L**2/(7.484315843209741e-11+1.4978108850165544e-11*(arm[1]=='O'))-1)<1.e-10
 return p,dict(geometry=sh.digest)
V=np.pi*.009**2*74e-6*.77*.92
D=4e-15;K0=F*C*D/L;Rg=8.31446261815324
SCENARIOS=('base','half','mesh','placement','temperature_lo','temperature_hi','slope_lo','slope_hi','exchange_lo','exchange_hi','loading_lo','loading_hi','diffusion_lo','diffusion_hi','state_D','state_i0')
def setting(tag):
 assert tag in SCENARIOS or tag in ('mesh_shift','fine','quarter','strict','clock')
 T=298.15+{'temperature_lo':-5.,'temperature_hi':5.}.get(tag,0.)
 return NS(tag=tag,T=T,B=2*Rg*T/F,vol=V*{'loading_lo':.8,'loading_hi':1.2}.get(tag,1.),
   slope={'slope_lo':.5,'slope_hi':2.}.get(tag,1.),io={'exchange_lo':.1,'exchange_hi':10.}.get(tag,1.),
   factor={'diffusion_lo':.5,'diffusion_hi':2.}.get(tag,1.)*np.exp(40000/Rg*(1/298.15-1/T)),
   sub=2 if tag=='half' else 4 if tag=='quarter' else 1)
def scales(cfg,q):
 h=1+.5*q/U0
 return (cfg.factor*(h if cfg.tag=='state_D'else 1.),cfg.io*(h if cfg.tag=='state_i0'else 1.))
def g(x):
 if np.min(x)<=0 or np.max(x)>=1:raise ArithmeticError('lithiation outside open domain')
 return 2*np.sqrt(x*(1-x))
def tangent():return K0*(2*Rg*298.15/F)/(2*g(.60))
class Particle:
 def __init__(self,arm='FB',n=32,d=0,law='coupled',cfg=None,parent=48,toy=False,strict=False):
  self.cfg=cfg or setting('base');self.law=law;self.toy=toy
  assert law in ('coupled','tangent','robin')
  if toy:
   vol=np.array([1.8e-17,3.2e-17])/L**3
   owner=np.arange(2);area=np.array([2e-11,4e-11])/L**2;half=np.array([.015,.03]);e=np.array([],int);z=np.array([])
   empty=e,e,z
   shape=NS(vol=vol,N=2,M=2,internal=empty,jump=empty,lateral=empty,gbhalf=z,gba=z,ext=(owner,area,None,half,np.ones(2),area/(1+half),np.zeros(2,bool)))
   self.op=FV(shape);self.info={'geometry':'manufactured'}
  elif parent==48:self.op,self.info=graph(arm,n,d)
  else:
   self.op=FV(make(n,d*.5,parent,*arm))
   self.info=dict(geometry=self.op.g.digest)
  o=self.op;sh=o.g;m=sh.M
  self.a,self.A,self.pt,self.h,self.eta,self.kR,self.slot=sh.ext
  self.area=o.area/o.V/L
  self.idx=o.sub[-1];self.rtol=3e-14 if strict or toy else 2e-12
  self.bvtol=5e-12 if toy else 2e-10 if strict else 2.e-8
  self.audit=dict.fromkeys('local sheet jump law kinetic balance rate inventory trace_current_A integral fixed_current_A max_abs_flux bounds event_current immobile'.split(),0.)
  self.audit.update(low=1.,high=0.,steps=0,rejected=0,worst_outer=0,cg_steps=0,net_extraction=0.,net_storage=0.)
  self.inner=o.k[:self.idx];self.i=o.i[:self.idx];self.j=o.j[:self.idx]
  self.bulk=csr_matrix((-self.inner,(self.i,self.j)),shape=(m+1,m+1))
  self.bulk=self.bulk+self.bulk.T
  self.d0=np.bincount(self.i,weights=self.inner,minlength=m+1)+np.bincount(self.j,weights=self.inner,minlength=m+1)
  self.rows=np.unique(self.a);self.uniq=np.unique(self.a,return_inverse=True)[1]
  self.weights=self.A*o.wet
  self.xshift=U0
  self.oldj=np.zeros_like(self.A)
 def maximum(self,**kw):
  for k,v in kw.items():self.audit[k]=max(self.audit[k],float(v))
 def coef(self,x,j,K,io):
  if self.law=='robin':return self.kR,0.
  r=K/(2*io*g(x));z=j*r
  t=(self.cfg.B/self.cfg.slope)*r/np.sqrt(1+z*z)
  shift=t*j-self.cfg.B/self.cfg.slope*np.arcsinh(z)
  return self.weights/(self.h+t),shift
 def defect(self,x,y,j,c,K,io):
  if self.law=='robin':return peak((x-c-y)*self.weights-j*self.A)
  return peak((2*io/K*g(x)*np.sinh((x-c-y)*self.cfg.slope/self.cfg.B)*self.weights)-j*self.A)
 def relative(self,u,y,j,K,io,c):
  # Subtract the moving mean analytically inside the affinity at very late times.
  t=u[self.a]-self.h*j
  if self.law=='robin':return peak((t-y)*self.weights-j*self.A)
  return peak(2*io/K*g(c+t)*np.sinh((t-y)*self.cfg.slope/self.cfg.B)*self.weights-j*self.A)
 def params(self,q):
  factor,io=scales(self.cfg,q)
  return factor,K0*factor,tangent() if self.law=='tangent'else io
 def fixed(self,I,store=False):
  # Layer current I. One algebraic solve with unchanged solid on the first zero.
  op=self.op;u=op.u;c=self.xshift-op.q
  fac,K,io=self.params(op.q);target=I*op.V*TD/(self.cfg.vol*F*C*fac)
  j=self.oldj
  for iteration in range(36):
   k,off=self.coef(c+u[self.a]-self.h*j,j,K,io)
   y=(k@(u[self.a]+off)-target)/k.sum()
   f=k*(u[self.a]-y+off);j=f/self.A
   tol=self.relative(u,y,j,K,io,c)/max(peak(f),1.e-14)
   if tol<self.bvtol:break
  else:raise ArithmeticError(('algebraic',tol))
  err=abs(f.sum()-target)/max(abs(target),abs(f).sum(),1e-12)
  assert err<1e-3 and not np.any(f[~op.wet])
  xf=c+u[self.a]-self.h*j
  assert min(xf)>0 and max(xf)<1
  avg=self.weights@xf/op.area;exchange=self.weights@g(xf)/op.area
  jm=I/(self.cfg.vol*self.area)
  if self.law=='robin':
   potential=4000+1e3*(self.cfg.slope*(U0-avg)+self.cfg.B*np.arcsinh(jm/(2*io*exchange)))
  else:potential=4000+1e3*self.cfg.slope*(U0-c-y)
  baseline=4000+1e3*(self.cfg.slope*(U0-c)+self.cfg.B*np.arcsinh(jm/(2*io*g(c))))
  self.maximum(event_current=err,fixed_current_A=abs(f.sum()-target)*F*Q*fac)
  return NS(mV=potential,uniform=baseline,excess=potential-baseline,lag=C*(c-avg),j=j*K,xf=xf,c=c,y=y,net=self.A@(j*K)*L**2,defect=tol)
 def solve(self,dt,dq):
  o=self.op;sh=o.g;M=sh.M;N=sh.N
  fac,K,io=self.params(o.q+dq)
  c=self.xshift-o.q-dq
  mass=TD/(dt*fac);target=o.V*dq*mass
  rhs0=(o.u+dq)*(o.vol*mass);rhs0[-1]=-target
  u=o.u;j=self.oldj;icg=[0]
  def count(y):icg[0]+=1
  for it in range(30):
   k,off=self.coef(c+u[self.a]-self.h*j,j,K,io)
   diag=self.d0+o.vol*mass
   diag[:-1]+=np.bincount(self.a,weights=k,minlength=M)
   diag[-1]=k.sum();S=1/np.sqrt(diag)
   rhs=rhs0.copy()
   if self.law!='robin':
    rhs[:-1]-=np.bincount(self.a,weights=k*off,minlength=M)
    rhs[-1]+=k@off
   # Fresh diagonal and conductances replace every exterior term.
   v=np.bincount(self.uniq,weights=k)
   ix=np.r_[self.rows,np.full(len(v),M)]
   A=self.bulk+csr_matrix((-np.r_[v,v],(ix,np.r_[np.full(len(v),M),self.rows])),shape=self.bulk.shape)
   A.setdiag(diag);A.sort_indices()
   A.data*=S[A.indices]*np.repeat(S,np.diff(A.indptr))
   z,code=cg(A,S*rhs,x0=u/S,rtol=self.rtol,maxiter=2500,callback=count)
   if code:raise ArithmeticError(('cg',code))
   u=z*S;y=u[-1]
   fout=k*(u[self.a]-y+off);j=fout/self.A
   defect=self.relative(u,y,j,K,io,c)/max(1.e-14,peak(fout))
   if defect<self.bvtol:break
  else:raise ArithmeticError(('bv',defect))
  f=self.inner*(u[self.i]-u[self.j])
  residual=np.bincount(self.i,weights=f,minlength=M).astype(float)-np.bincount(self.j,weights=f,minlength=M)
  residual[:N]+=np.bincount(self.a,weights=fout,minlength=N)
  storage=mass*sh.vol*(u[:N]-o.u[:N]-dq)
  residual[:N]+=storage
  scale=max(peak(f),peak(fout),1e-14)
  local=peak(residual[:N])/scale;sheet=peak(residual[N:])/scale
  gi,gj=sh.jump[:2];gb=f[o.sub[0]:o.sub[1]];ga=np.tile(sh.gba,2)
  jump=peak((u[gi]-u[gj]-gb*sh.gbhalf/ga)*ga/.03-gb)/scale
  law=peak(self.inner*(u[self.i]-u[self.j])-f)/scale
  bal=abs(storage.sum()+fout.sum())/max(abs(storage).sum(),abs(fout).sum(),1e-12)
  rate=abs(target-fout.sum())/max(abs(target),abs(fout).sum(),1e-12)
  inv=abs(sh.vol@u[:N])/o.V
  tr=u[self.a]-self.h*j
  low=c+min(tr.min(),u[:M].min());high=c+max(tr.max(),u[:M].max())
  net=self.audit['net_extraction']+fout.sum()/(mass*o.V)
  net2=self.audit['net_storage']-storage.sum()/(mass*o.V)
  integ=max(abs(net-o.q-dq),abs(net2-o.q-dq),abs(net-net2))
  if not (max(local,sheet,jump,law,defect,inv,integ)<1.e-6 and max(bal,rate)<1.e-3 and low>=-1e-7 and high<=1+1e-7 and not np.any(fout[~o.wet])):
   raise ArithmeticError(('audit',local,sheet,jump,defect,inv,bal,rate,integ,low,high))
  self.maximum(local=local,sheet=sheet,jump=jump,law=law,kinetic=defect,balance=bal,rate=rate,inventory=inv,integral=integ,trace_current_A=abs(target-fout.sum())*F*Q*fac,max_abs_flux=peak(j)*K,worst_outer=it+1,high=high)
  self.audit['low']=min(low,self.audit['low']);self.audit['steps']+=1
  self.audit.update(net_extraction=net,net_storage=net2);self.audit['cg_steps']+=icg[0]
  o.u=u;o.q+=dq;o.t+=dt;self.oldj=j
 def advance(self,dt,dq,depth=0):
  try:self.solve(dt,dq)
  except ArithmeticError as e:
   if depth>=4:raise
   if 'first_rejection' not in self.audit:self.audit['first_rejection']=(self.op.t,dt,dq,str(e))
   self.audit['rejected']+=1
   for _ in range(2):self.advance(dt/2,dq/2,depth+1)
def manufactured():
 p=Particle(toy=True)
 v=p.op.V*L**3
 p.xshift=np.average([.72,.58],weights=p.op.g.vol);p.op.u[:2]=np.array([.72,.58])-p.xshift
 out=[]
 for event,I,dt,V0,j0 in [('load',15e-12,20,4.168725528446534,3.519444935023735),('zero',0.,0,4.163393149848778,3.182267308501434),('rest',0.,20,4.164256342650239,2.685720580998723),('reverse',-15e-12,20,4.157751175716096,1.995884016276748)]:
  if dt:p.advance(dt,dt*I/(v*F*C))
  a=p.fixed(I*V/v)
  errs=[abs(a.mV/1e3-V0),abs(a.j[0]-j0),abs(a.net-I)]
  assert errs[0]<2.e-12 and errs[1]<2.e-10 and errs[2]<1e-23,(event,errs,a)
  if I==0:assert a.j[0]>0>a.j[1]and abs(a.j[0]+2*a.j[1])<1.e-10
  out.append(dict(event=event,V=a.mV/1e3,j1=a.j[0],j2=a.j[1],voltage_error=errs[0],j_error=errs[1],net_A_error=errs[2]))
 pair=[]
 for law in ('robin','tangent'):
  s=Particle(toy=True,law=law);s.xshift=.6;s.op.u[:2]=[1.e-6,-1.e-6]
  pair.append(s.fixed(0).j)
 assert peak(pair[1]/pair[0]-1)<2.e-6
 return dict(events=out,ratio_error=peak(pair[1]/pair[0]-1),tangent=tangent(),audit=p.audit)
def state(p,I,d):
 a=p.fixed(I);f=p.A*a.j*L**2
 assert abs(a.net-I*p.op.V*L**3/p.cfg.vol)<1.e-20 and np.all(f[~p.op.wet]==0.)
 return dict(event=d,I_A=I,particle_A=a.net,positive_A=f[f>0].sum(),negative_A=f[f<0].sum(),slot_A=f[p.slot].sum(),min_j=a.j.min(),max_j=a.j.max(),qfrac=p.op.q,lag=a.lag,mV=a.mV,uniform=a.uniform,bv=a.defect)
