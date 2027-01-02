"""Rebuild motion, residence and phase-field diagnostics from archived scientific arrays."""
from common24 import *
import remap
def residence(x,base,dt):
 u=x@np.linalg.inv(base)
 near=np.rint(u)
 best=np.full(u.shape[:2],np.inf)
 q=np.zeros_like(u,dtype=int)
 for i,j in itertools.product(range(-1,2),repeat=2):
  v=near+[i,j,0]
  d=np.linalg.norm((u-v)@base,axis=2)
  ok=d<best;q[ok]=v[ok];best[ok]=d[ok]
 counts=[]
 for r in (.75,.90,1.05):
  bad=best>r
  z=q.copy();z[bad]=999
  for dwell in (.075,.15,.30):
   hops=0;layer=0;right=[];visited=0
   for tr in z.transpose(1,0,2):
    b=np.r_[0,1+np.flatnonzero((np.diff(tr,axis=0)!=0).any(1)),len(tr)]
    last=None;last_time=0
    for a,f in zip(b[:-1],b[1:]):
     if tr[a,0]==999 or (f-a)*dt<dwell:continue
     if last is None:visited+=1;last_time=a
     elif np.any(last!=tr[a]):
      hops+=1;layer+=int(last[-1]!=tr[a,-1]);last_time=a
     last=tr[a]
    if last is not None:right.append((len(tr)-1-last_time)*dt)
   counts.append(dict(radius_A=r,dwell_ps=dwell,outside=bad.mean(),hops=hops,interlayer=layer,assigned=visited,
                      censored_min_ps=min(right) if right else None))
 return counts

def md(path,base,entry):
 need(sha(path)==entry['sha256'],'MD hash')
 z=np.load(path,allow_pickle=False)
 dt=z['dt_fs'].item()/1000;Z=z['atomic_numbers'];H=z['cell_A'];x=z['xyz_A'].astype(float)
 N=len(x)-1
 need(N==20000 and (Z==3).sum()==24 and (Z==27).sum()==32 and (Z==8).sum()==64,'composition')
 inc=np.diff(x,axis=0)@np.linalg.inv(H)
 wrapped=int(np.sum(abs(inc)>.5))
 inc-=np.rint(inc)
 peak=abs(inc).max();need(peak<.35,'ambiguous unwrap')
 delta=np.empty_like(x);delta[0]=0;np.cumsum(inc@H,axis=0,out=delta[1:])
 host=np.average(delta[:,Z!=3],axis=1,weights=np.where(Z[Z!=3]==27,58.933,15.999))
 d=delta[:,Z==3]-host[:,None,:]
 hops=residence(d+x[0,Z==3],base,dt)
 need(hops[4]['hops']==int(entry['hops']) and abs(hops[4]['outside']-float(entry['fraction_outside']))<1e-7,'hop check')
 def moment(dr,lag):
  r=dr[lag:]-dr[:-lag]
  z=r.reshape(-1,3);j=r.sum(axis=1)
  return z.T@z/len(z),j.T@j/len(z)
 blocks=[np.diag(moment(v,len(v)//2)[0]) for v in np.array_split(d,4)]
 b=np.std(np.sum(blocks,axis=1))
 lag=np.unique(np.rint(np.geomspace(1,N//2,80)).astype(int))
 mat=np.array([moment(d,k)for k in lag]);t=dt*lag
 m=mat[:,0];ab=m[:,0,0]+m[:,1,1];cc=m[:,2,2]
 win=[]
 for l,h in ((.05,.15),(.15,.30),(.30,.50)):
  v=(t>=N*dt*l)&(t<=N*dt*h)
  slopes=np.polyfit(t[v],np.stack([ab[v],cc[v]],1),1)[0]
  win.append(dict(limits_ps=[min(t[v]),max(t[v])],ab_exponent=np.polyfit(np.log(t[v]),np.log(ab[v]),1)[0],
   slopes_A2_ps=slopes))
 need(abs(win[-1]['ab_exponent']-float(entry['late_alpha']))<1e-5,'MSD exponent')
 return dict(seed=int(z['seed']),sha256=sha(path),set_K=int(z['Tset']),mean_K=z['T_K'].mean(),sd_K=z['T_K'].std(),
  dt_fs=1000*dt,duration_ps=dt*N,N_Li=len(d[0]),max_fractional_step=peak,periodic_steps=wrapped,
  max_host_drift_A=np.linalg.norm(host,axis=1).max(),energy_drift_meV_atom_ps=np.polyfit(dt*np.arange(len(x)),z['total_eV'],1)[0]*1000/len(Z),
  msd_10ps_A2=m[-1],collective_10ps_A2=mat[-1,1],blocks_2p5ps_diag_A2=blocks,block_sd_xyz=np.std(blocks,axis=0),
  trace_block_sd_A2=b,archived_block_sd=float(entry['block_MSD_sd']),windows=win,residence=hops)

def pfm(v,tag):
 f=v/'fields'/(tag+'.npz');z=np.load(f,allow_pickle=False)
 s=z['states'];t=z['time']
 need(s.shape==(9,48,48,48) and abs(z['cell_nm'].item()-.625)<1e-10)
 m=s.mean((1,2,3));native=max(abs(m-m[0]))
 count=m*(30e-9)**3*4/(291.76e-30)
 results=[]
 for i,c in enumerate(s):
  rec=remap.test(c)
  for d in rec:
   n=d['n'];k=48//n
   u=c.reshape(n,k,n,k,n,k).mean(axis=(1,3,5))
   delta=float(abs(u.sum()/n**3-m[i]));need(delta<=1e-12)
   d.update(mean_change=delta,rich_fraction_native=(c>.5).mean(),rich_fraction_restricted=(u>.5).mean(),
            mol_change=(u.sum()/n**3-m[i])*(30e-9)**3*4/(291.76e-30)/6.02214076e23)
  results.append(dict(frame=i,time=t[i],mean=m[i],Li_sites_filled=count[i],minimum=c.min(),maximum=c.max(),remap=rec))
 a=next(k for k in table(v/'data/Phase_Field_Simulation_Manifest.csv')if k['tag']==tag)
 return dict(sha256=sha(f),sample_mean_drift=native,all_steps_drift=float(a['mass_error']),max_dE=float(a['max_dE']),
   inputs={k:a[k] for k in ('dt','theta','kap','omega','kappa','T','seed','mean','axis','ratio','L_nm')},frames=results)

def main(D):
 v=next((D/'results/ml/Checkpoint23').glob('23V*'));F=v/'fields'
 raw=F/'CI5.npz'
 with np.load(raw,allow_pickle=False)as z:
  path=z['X_A'];e=z['E_eV']
  b=np.load(F/'vacancy.npz',allow_pickle=False)['cell_A']/np.array([2,2,1])[:,None]
  rise=float(max(e)-e[0]);back=float(max(e)-e[-1])
  neb=dict(sha256=sha(raw),forward_eV=rise,reverse_eV=back,climbing=int(np.argmax(e))+1,
      translation_A=path[-1,0]-path[0,0],max_error_eVA=max(z['err']))
  need(abs(rise-.6633777543)<1e-7 and np.linalg.norm(neb['translation_A']-[2.815,0,0])<1e-4,'saddle')
 files=table(v/'data/MD_Trajectory_Manifest.csv')
 # Known positive and negative controls for dwell counting.
 test=np.zeros((600,1,3));test[200:400]=b[0]
 need(residence(test,b,.001)[4]['hops']==2)
 test[235:400]=0
 need(residence(test,b,.001)[4]['hops']==0)
 a=[md(v/entry['path'],b,entry) for entry in files if entry['stage']=='production']
 need(len(a)==4)
 tags=['baseline_3D_48_100','baseline_3D_48_50']
 pf=[pfm(v,k)for k in tags]
 diff=[np.load(F/(k+'.npz'),allow_pickle=False)['states'][-1]for k in tags]
 emit(dict(neb=neb,trajectories=a,phase=pf,dt_endpoint_rms=np.mean((diff[0]-diff[1])**2)**.5,
  receipts={x.name:sha(x)for x in [F/'vacancy.npz',v/'data/MD_Trajectory_Manifest.csv',v/'data/Phase_Field_Simulation_Manifest.csv']}))
if __name__=='__main__':main(Path(sys.argv[1]))
