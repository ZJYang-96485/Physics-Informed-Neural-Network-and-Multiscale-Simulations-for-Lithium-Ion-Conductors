"""Temporal refinement and independent continuum slab benchmark."""
from extra_fields import *
def slab(g,j,t,h):
 # Analytical averages and flux for Neumann load at x=L. Frozen interruption uses left limit in the bulk.
 L=8e-7;D=4e-15;va=np.pi*.009**2*74e-6*.77*.92
 F=96485.33212;C=63104.;X=.7949617296261753
 u=(np.arange(len(g))+.5)/len(g);w=1/len(g)
 fill=np.zeros_like(u)+X;J=np.zeros_like(u);xf=X
 for start,step in [(0,.001),(90,-.00075),(180,.00025),(240,-.0005)]:
  age=t-start
  if age<=0:continue
  q=step*L/(va*F)
  n=np.arange(1,81)[:,None];m=n*np.pi
  e=2*(-1.)**n*np.exp(-D*(m/L)**2*age)
  avg=np.sinc(.5*w*n)
  J+=q*1e6*(u+(e*avg*np.sin(m*u)/m).sum(0))
  fill-=q/C*(age/L+L/D*((u**2+w*w/12)/2-1/6-(e*avg*np.cos(m*u)/(m*m)).sum(0)))
  xf-=q/C*(age/L+L/D*(1/3-(e*np.cos(m)/(m*m)).sum()))
 err=np.sqrt(((g[...,1]-J[:,None,None])**2).mean())
 return dict(X_rms=np.sqrt(((g[...,0]-fill[:,None,None])**2).mean()),uniformity=np.ptp(g[...,0],axis=(1,2)).max(),
     Jx_rms=err,Jx_reference_rms=np.mean(J**2)**.5,Jyz_max=abs(g[...,2:]).max(),surface_X=xf,lag_exact=C*(fill.mean()-xf),
     lag_difference=h['lag_mol_m3']-C*(fill.mean()-xf),face_range=np.ptp(j))
def main(q,case):
 eb=ps.pin_solver(q);sys.path.insert(0,str(eb));import pulse
 o=load(DATA/('case_'+case+'A.json'));a=SimpleNamespace(q=q,**o['params'])
 p=ps.specimen(a,eb);runs={};checks={};change={};total=time.perf_counter()
 for l in [1,2]:
  previous=None
  for idx,dt in enumerate([.5,.25,.125]):
   k=f'L{l}d{idx}'
   z,f=ps.simulate(p,pulse,a,l,dt)
   if idx==0:need(abs(z['events']['240']['mV_rise']-o['runs']['base' if l==1 else 'fine']['events']['240']['mV_rise'])<1e-9)
   if case=='iso0':
    checks[k]={e:slab(f[e],f[e+'_j'],240 if e=='zero'else int(e),z['events'][e])for e in EVENTS}
   if previous:
    ii=compare_pair(previous,f,1,1)
    for e in EVENTS:ii[e]['hot_pct']=100*abs(runs[last]['events'][e]['top5_A_m2']/z['events'][e]['top5_A_m2']-1) if e=='240'else None
    change[k]=ii
   previous=f;last=k;runs[k]=z
 emit(dict(case=case,h='A',runs=runs,step=change,slab=checks,elapsed_s=time.perf_counter()-total,cpu_s=time.process_time()))
if __name__=='__main__':main(Path(sys.argv[1]),sys.argv[2])