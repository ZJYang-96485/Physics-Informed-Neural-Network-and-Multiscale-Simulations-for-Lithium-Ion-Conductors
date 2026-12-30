"""Causal measured-current interfaces. Native rows, committed states, no voltage samples."""
from pathlib import Path
import sys,os,numpy as np,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from legacy import par,N,C,F,L,TD,U0,arms,hashf
from scipy.optimize import brentq
from functools import lru_cache
from types import SimpleNamespace as NS
HERE=Path(__file__).resolve().parent
STORE=Path(os.environ.get('O24_STORE',str(HERE/'solutions')))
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
def geo(arm):
 a=par[arm]
 p=json.loads((N/'solver/parameters.json').read_text())['arms'][arm]
 return p['V_m3'],p['A_ext_m2']+p['A_slot_wet_m2']
def g(x):
 if np.min(x)<=0 or np.max(x)>=1:raise ArithmeticError('lithiation outside open domain')
 return 2*np.sqrt(x*(1-x))
def uniform(cfg,q,I,area,x=None):
 if x is None:x=U0-q
 _,io=scales(cfg,q)
 return 4000.+1e3*(cfg.slope*(U0-x)+cfg.B*np.arcsinh((I/(cfg.vol*area))/(2*io*g(x))))
def make_clock(r,sub=1):
 # Split only using elapsed time, a completed native interval or prescribed zero-current time.
 z=len(r['t']);nr=len(r['r'])
 t=np.r_[r['prev'],r['t'],r['zero']+r['r'],r['final']]
 I=np.r_[0.,r['i'],np.zeros(nr+1)];q=np.r_[r['pre'],r['q'],np.full(nr+1,r['qzero'])]*3.6
 assert (np.diff(t)>0).all() and max(abs(np.diff(q)-.5*(I[:-1]+I[1:])*np.diff(t)))<1e-10
 ix=[0];nparts=[]
 def extend(j,n):
  ix.append(j);nparts.append(n)
 for j in range(1,z+1):
  gap=t[j]-t[j-1];age=t[j]-t[2]
  if j<=2:extend(j,1)
  elif age<=2.01:extend(j,4)
  elif age<=20.01 or gap<.9 or t[j]-t[ix[-1]]>=14.99:extend(j,1)
 assert ix[-1]==z,'unresolved last loaded clock'
 extend(z+1,1)
 for j in range(z+2,len(t)-1):extend(j,1)
 a=ix[-1];b=t[a];end=t[-1]
 # Finish rest +120 s before advancing the remaining measured pause.
 extras=[]
 for seconds,step in [(240,10),(960,30),(1800,60),(np.inf,180)]:
  stop=min(end,r['zero']+seconds)
  if stop>b:
   count=int(np.ceil((stop-b)/step-1.e-9))
   extras.extend(np.linspace(b,stop,count+1)[1:]);b=stop
 assert extras and abs(extras[-1]-end)<1.e-8
 # No forward interpolation at observed clocks. All substeps within a measured segment are resolved when its right sample arrives.
 aidx=np.array(ix);ne=np.array(nparts)*sub
 basic=np.r_[t[aidx],extras];parts=np.r_[ne,np.full(len(extras),sub)]
 ii=np.repeat(np.arange(len(parts)),parts);f=(np.arange(len(ii))-(np.cumsum(parts)-parts)[ii]+1.)/parts[ii]
 st=basic[ii]+np.diff(basic)[ii]*f
 step_t=np.r_[basic[0],st];dts=np.diff(step_t)
 left=np.searchsorted(t,step_t,'right').clip(1,len(t)-1)-1
 h=step_t-t[left];cur=I[left]+h*np.diff(I)[left]/np.diff(t)[left]
 qs=q[left]+.5*h*(I[left]+cur)
 pos=np.cumsum(parts)-1;pos=pos[:len(ix)-1]
 qs[pos+1]=q[aidx[1:]]
 # indices above refer to ends of steps
 cur=np.interp(step_t,t,I)
 assert np.min(dts)>0 and abs(qs[-1]-q[-1])<1.e-9
 return NS(dt=dts,step_t=step_t[1:],dq=np.diff(qs),q=qs[1:],instant=cur[1:],take=pos,
  selected=aidx,hold=np.searchsorted(aidx,np.arange(len(t)-1),'right')-1,readQ=q[:-1],readI=I[:-1],t=t[:-1],z=z)
def trajectory_sha(records):
 h=hashlib.sha256()
 for r in records:
  for k in ('t','q','i','prev','pre','zero','final','qzero','r'):h.update(np.asarray(r[k],dtype='<f8').tobytes())
 return h.hexdigest()
@lru_cache(None)
def roots(m):return np.array([brentq(lambda z:np.tan(z)-z,i*np.pi,(i+.5)*np.pi-1e-9) for i in range(1,m+1)])
def lag_response(clocks,config,radius=None,arm=None,m=256):
 if radius is None:
  tau=np.asarray(par[arm]['tau_s']);weight=np.asarray(par[arm]['b']);tail=0.
 else:
  omega=D/radius**2;tau=1/(omega*roots(m)**2);weight=2*tau/(3*TD);tail=1/(15*omega*TD)-weight.sum()
 z=np.zeros(len(weight));carry=0.;out=[]
 for a in clocks:
  q=a.q/(config.vol*F*C);factor,_=scales(config,q)
  dtau=a.dt*factor
  force=a.dq*TD/(config.vol*F*C*dtau)
  x=np.empty(len(a.dt))
  for j,(s,c)in enumerate(zip(dtau,force)):
   z+=s/(s+tau)*(c-z)
   x[j]=z@weight
  x+=tail*a.instant*TD/(config.vol*F*C*factor)
  out.append(np.r_[carry,x[a.take]])
  carry=x[-1]
 return out
def read_direct(records,tag,name,arm):
 path=STORE/f'{tag}_{name}_{arm}.npz'
 if not path.is_file():return
 with np.load(path,allow_pickle=False)as f:
  assert str(f['forcing'])==trajectory_sha(records) and len(records)==int(f['count'])
  assert str(f['law'])==name and str(f['tag'])==tag and str(f['arm'])==arm
  return [a.copy()for a in np.split(f['excess'],f['offsets'][:-1])]
def physical(records,scenario='base'):
 cfg=setting(scenario);clocks=[make_clock(r,cfg.sub)for r in records]
 data={};memo={}
 for arm in arms:
  v,a=geo(arm)
  for name in ('sphereA','sphereV','m37','robin','coupled'):
   rad=3*v/a if name=='sphereA'else (3*v/(4*np.pi))**(1/3)if name=='sphereV'else None
   area=3/rad if rad else a/v
   if name in ('robin','coupled'):
    lags=read_direct(records,scenario,name,arm)
    if lags is None:continue
   else:
    if scenario in ('placement','mesh'):continue
    key=rad if rad else arm
    if key not in memo:memo[key]=lag_response(clocks,cfg,rad,arm)
    lags=memo[key]
   out=[]
   for c,x in zip(clocks,lags,strict=True):
    assert len(x)==len(c.selected)
    q=c.readQ/(cfg.vol*F*C);ia=c.readI
    uniformV=uniform(cfg,q,ia,area)
    if name in ('robin','coupled'):volts=uniformV+x[c.hold]
    else:volts=uniform(cfg,q,ia,area,U0-q-x[c.hold])
    out.append((volts,uniformV))
   data.setdefault(name,[]).append(out)
 return {k:[(np.stack([a[0]for a in pulse]),np.stack([a[1]for a in pulse]))for pulse in zip(*v,strict=True)]for k,v in data.items()if len(v)==4}
if __name__=='__main__':
 sys.path.insert(0,str(HERE.parent/'electrode'))
 from e24 import inputs
 records=inputs(Path(sys.argv[1]))
 cs=[make_clock(r)for r in records]
 print(sum(len(c.dt)for c in cs),sum(len(c.take)for c in cs),trajectory_sha(records))
 x=physical(records)
 for n,z in x.items():print(n,len(z),z[0][0].shape,np.mean([(y[0][:,-119]-y[0][:,-1]).mean()for y in z[24:]]))
