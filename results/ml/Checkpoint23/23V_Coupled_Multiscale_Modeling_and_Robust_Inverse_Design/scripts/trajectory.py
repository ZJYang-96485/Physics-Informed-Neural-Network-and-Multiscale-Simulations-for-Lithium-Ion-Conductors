"""Independent fixed-site residence and MSD analysis. All finite slopes are diagnostics."""
from common import *
from src.cathode_transport.design.kinetic import relative,tensors
def events(dx,dt,basis,seed,T,dwell=.15,radius=.9):
 # An ideal O3 sublattice expressed in Cartesian coordinates, including the stacking translation.
 pts=dx.reshape(-1,3);u=pts@np.linalg.inv(basis)
 nearest=np.rint(u);best=np.full(len(u),1.e6);site=np.zeros_like(u)
 for a in [-1,0,1]:
    for b in [-1,0,1]:
        v=nearest+np.array([a,b,0])
        dist=np.linalg.norm((u-v)@basis,axis=1);mask=dist<best
        site[mask]=v[mask];best[mask]=dist[mask]
 site[best>radius]=999;state=site.reshape(dx.shape).astype(int)
 rows=[];res=[]
 for i,w in enumerate(state.transpose(1,0,2)):
    starts=np.r_[0,np.flatnonzero((np.diff(w,axis=0)!=0).any(1))+1,len(w)]
    cur=None;last=0;old=None
    for a,b in zip(starts[:-1],starts[1:]):
        if w[a,0]==999 or (b-a)*dt<dwell:continue
        if cur is None:cur=w[a];last=a;continue
        if not np.array_equal(w[a],cur):
            v=w[a]-cur
            rows.append(dict(seed=seed,T=T,ion=i,ps=a*dt,residence=(a-last)*dt,length_A=np.linalg.norm(v@basis),reversal=bool(old is not None and (v==-old).all()),interlayer=bool(v[2]!=0)))
            res.append(dict(seed=seed,T=T,ion=i,residence_ps=(a-last)*dt,censored=False))
            cur=w[a];old=v;last=a
    res.append(dict(seed=seed,T=T,ion=i,residence_ps=(len(w)-1-last)*dt,censored=True))
 return rows,res,np.mean(best>radius)
def diagnostic(file):
 z=read(file);seed=int(z['seed']);T=int(z['Tset']);dt=float(z['dt_fs'])/1.e3
 x=z['xyz_A'];H=z['cell_A'];Z=z['atomic_numbers'];N=len(x)-1
 temp=z['T_K'];E=z['total_eV'];tt=dt*np.arange(len(E))
 d,host=relative(x,H,Z);n=d.shape[1]
 init=read(F/'vacancy.npz');basis=init['cell_A']/np.array([2,2,1])[:,None]
 flag=file.stem.startswith('pilot')
 v=np.diff(x,axis=0)@np.linalg.inv(H);v-=np.rint(v)
 host_change=np.cumsum(v[:,Z!=3]@H,axis=0)-host[1:,None,:]
 rms=np.sqrt(np.mean((host_change**2).sum(2),axis=1))
 a=x[:,Z==3][0]
 hops,res,away=events(d+a,dt,basis,seed,T)
 for r in hops:r['other_within_0p2ps']=sum(abs(w['ps']-r['ps'])<.2 and w['ion']!=r['ion'] for w in hops)
 # Sample the Co oxygen first shell every 50 fs as a structural integrity check.
 shells=[]
 for frame in x[::round(.05/dt)]:
    y=(frame[Z==27,None]-frame[None,Z==8])@np.linalg.inv(H);y-=np.rint(y)
    shells.append((np.linalg.norm(y@H,axis=2)<2.42).sum(1))
 windows=[];table=[]
 for lag in np.unique(np.geomspace(1,N//2,80).round().astype(int)):
    M,Q=tensors(d,lag)
    table.append(dict(label=file.stem,T=T,lag=lag*dt,ab=M[0,0]+M[1,1],c=M[2,2],collective=np.trace(Q),**{'m'+str(i)+str(j):M[i,j] for i in range(3) for j in range(3)}))
 q=pd.DataFrame(table)
 for low,high in [(.05,.15),(.15,.30),(.30,.50)]:
    r=q[(q.lag>=N*dt*low)&(q.lag<=N*dt*high)]
    norm=np.polyfit(r.lag,r.ab,1)[0]/4
    alpha=np.polyfit(np.log(r.lag),np.log(r.ab),1)[0]
    windows.append(dict(label=file.stem,T=T,window=low,low_ps=r.lag.min(),high_ps=r.lag.max(),alpha=alpha,ab_A2_ps=norm,c_A2_ps=np.polyfit(r.lag,r.c,1)[0]/2,**{'s'+str(i)+str(j):np.polyfit(r.lag,r['m'+str(i)+str(j)],1)[0]/2 for i in range(3) for j in range(3)},status='diagnostic only'))
 eq=read(F/f'equil_{seed}.npz')
 blocks=[]
 for u in np.array_split(d,4):
    M,_=tensors(u,len(u)//2);blocks.append(np.trace(M))
 a=dict(label=file.stem,seed=seed,T=T,dt_fs=dt*1.e3,stage='pilot' if flag else 'production',n_li=n,steps=N,ps=N*dt,ion_ps=N*dt*n,mean_T=temp.mean(),sd_T=temp.std(),late_eq_K=eq['T_K'][-500:].mean(),E_span_meV_atom=np.ptp(E)*1000/len(Z),drift_meV_atom_ps=np.polyfit(tt,E,1)[0]*1000/len(Z),host_drift_A=np.max(np.linalg.norm(host,axis=1)),max_host_rms_A=rms.max(),CoO6_frac=(np.array(shells)==6).mean(),largest_step_A=np.max(np.linalg.norm(v@H,axis=2)),max_Li_A=np.max(np.linalg.norm(d,axis=2)),block_MSD_sd=np.std(blocks),hops=len(hops),fraction_outside=away,late_alpha=windows[-1]['alpha'],path=file.relative_to(V).as_posix(),sha256=sha256(file))
 return a,table,windows,hops,res
if __name__=='__main__':
 t=timer()
 rows=[];tabs=[];est=[];events_all=[];cens=[]
 for path in sorted(F.glob('pilot*.npz'))+sorted(F.glob('rep_*.npz')):
    m,q,r,h,c=diagnostic(path);rows.append(m);tabs+=q;est+=r
    if m['stage']=='production':
        events_all+=h;cens+=c
 tab('MD_Trajectory_Manifest',rows);tab('MSD_Tensors',tabs);tab('Window_Diagnostics',est)
 if events_all:tab('Committed_Hops',events_all)
 tab('Site_Residence',cens)
 frame=pd.DataFrame(rows)
 summaries=[]
 for T,q in frame.query("stage=='production'").groupby('T'):
    summaries.append(dict(phase='O3 model',x=.75,source='CHGNet 0.3.0',T=T,actual_K=q.mean_T.mean(),replicas=len(q),ps=q.ps.sum(),ion_ps=q.ion_ps.sum(),hops=q.hops.sum(),zero_count_limit_per_ion_ps=-np.log(.05)/q.ion_ps.sum() if q.hops.sum()==0 else None,late_alpha=q.late_alpha.mean(),mean_inter_replica_sd_K=q.mean_T.std(),admission='NO-GO',reason='Potential not validated on the complete defect ensemble. Window and residency diagnostics required.'))
 tab('MD_Exposure',summaries)
 done('MD_Analysis',t)
