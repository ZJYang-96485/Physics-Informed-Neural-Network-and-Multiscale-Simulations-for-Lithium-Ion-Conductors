"""Uniform-rate 2D Li vacancy exchange on a periodic triangular lattice."""
from power import *
from numba import njit
from scipy.stats import t as student
DIRECTIONS=np.array([[1,0],[0,1],[1,1],[-1,0],[0,-1],[-1,-1]],np.int32)
@njit
def simulate(n,nv,seed,events):
 np.random.seed(seed)
 sites=n*n;perm=np.random.permutation(sites)
 ions=sites-nv
 lab=np.full(sites,-1,np.int64);lab[perm[:ions]]=np.arange(ions)
 edges=np.empty((sites,6),np.int64)
 for u in range(sites):
    for k in range(6):
        dy,dx=DIRECTIONS[k]
        edges[u,k]=((u//n+dy)%n)*n+(u%n+dx)%n
 active=np.empty(sites*6,np.int64);idx=np.full(6*sites,-1,np.int64);z=0
 for u in range(sites):
    for k in range(6):
        if lab[u]>=0 and lab[edges[u,k]]<0:
            code=u*6+k;active[z]=code;idx[code]=z;z+=1
 X=np.zeros((ions,2),np.int64)
 tt=0.;flips=0;last=np.full(ions,-1)
 rec=np.empty((events//500,8))
 for step in range(1,events+1):
    tt+=-np.log(np.random.random())/z
    e=active[np.random.randint(z)];u=e//6;k=e%6;v=edges[u,k];ion=lab[u]
    assert lab[v]==-1 and ion>=0
    if last[ion]>=0 and (last[ion]+3)%6==k:flips+=1
    last[ion]=k
    X[ion]+=DIRECTIONS[k];lab[v]=ion;lab[u]=-1
    for a in (u,v):
        for j in range(6):
            b=edges[a,j]
            for h in (a*6+j,b*6+(j+3)%6):
                ok=lab[h//6]>=0 and lab[edges[h//6,h%6]]<0
                r=idx[h]
                if ok and r==-1:active[z]=h;idx[h]=z;z+=1
                if not ok and r>=0:
                    z-=1
                    tail=active[z];active[r]=tail;idx[tail]=r;idx[h]=-1
    if step%500==0:
        assert z>0
        x=X[:,0]-.5*X[:,1];y=np.sqrt(.75)*X[:,1]
        rec[step//500-1]=np.array([float(step),tt,np.mean(x*x),np.mean(y*y),np.mean(x*y),x.sum(),y.sum(),flips/step])
 # Check identities and unwrapped displacements modulo the periodic domain.
 for site in range(sites):
    if lab[site]>=0:
        j=lab[site]
        assert (perm[j]//n+X[j,0])%n==site//n and (perm[j]%n+X[j,1])%n==site%n
 return rec
def campaign():
 t=timer();rows=[];paths=[]
 for n in (12,20):
    for pv in [.0625,.25]:
        for seed in range(12):
            guard();T=timer();nv=round(pv*n**2);events=120000
            w=simulate(n,nv,967+seed+n*100+nv,events)
            step,tt,xx,yy,xy,sx,sy,back=w[-1]
            a=(xx+yy)/(4*tt)
            rows.append(dict(n=n,pv=pv,replica=seed,events=events,time_k=tt,Dxx=xx/(2*tt),Dyy=yy/(2*tt),Dxy=xy/(2*tt),tracer=a,D0=1.5*nv/(n*n-1),correlation=a/(1.5*nv/(n*n-1)),back=back,Dcoll=(sx*sx+sy*sy)/(4*tt*(n*n-nv)),wall=time.perf_counter()-T[0]))
            paths.append(w)
 tab('KMC_Replicas',rows);np.savez_compressed(F/'KMC_paths.npz',curves=np.array(paths),cols=['events','time_k','xx','yy','xy','sx','sy','back_fraction'])
 stats=[]
 for (n,pv),q in pd.DataFrame(rows).groupby(['n','pv']):
    v=q.correlation;hw=student.ppf(.975,len(q)-1)*v.std()/np.sqrt(len(q))
    stats.append(dict(n=n,pv=pv,mean_D=q.tracer.mean(),f=v.mean(),lo=v.mean()-hw,hi=v.mean()+hw,back=q.back.mean(),mean_collective=q.Dcoll.mean(),winding_rank=np.linalg.matrix_rank(n*np.eye(2))))
 tab('KMC_Correlation',stats)
 done('KMC',t,events=sum(r['events'] for r in rows))
def links():
 z=json.loads((L/'Band_Frozen.json').read_text())['selected']
 q=df(z);s=q.iloc[q.eV.argmax()];E=s.eV
 assert q.converged.all() and s.image in [2,3,4]
 d=df('Static_Sensitivity')
 low=min(d.barrier_eV.min(),E);high=max(d.barrier_eV.max(),E)
 a=read(F/'vacancy.npz');r=a['final_A'][0]-a['initial_A'][0]
 take=df('KMC_Correlation').query('pv==.25 and n==20').iloc[0]
 rows=[];rates=[]
 for j,sign in enumerate([1,-1]):
    rows.append(dict(material='LiCoO2',phase='O3 ordered periodic',x=.75,branch='one vacancy per four Li sites',direction='basal',initial='AB'[j],final='BA'[j],dx_A=r[0]*sign,dy_A=r[1]*sign,dz_A=r[2]*sign,source=z,barrier_eV=E-j*q.eV.iloc[-1],scenario_min_eV=low,scenario_max_eV=high,kinetics='CONDITIONAL',prefactor='1e12 to 1e14 /s hypothetical',qualification='fixed model only'))
 tab('Migration_Path_Registry',rows)
 for T in (300,350,380):
    for nu in (1e12,1e13,1e14):
        for tag,h in [('min',low),('central',E),('max',high)]:
            thermal=8.617333262e-5*T;f=nu*np.exp(-h/thermal);b=nu*np.exp(-(h-q.eV.iloc[-1])/thermal)
            residual=abs(f/b-np.exp(-q.eV.iloc[-1]/thermal));assert residual<1e-9
            rates.append(dict(T=T,prefactor=nu,branch=tag,activation=h,forward=f,reverse=b,balance_error=residual,network_scale_m2_s=take.mean_D*f*(2.815e-10)**2,expected_in_1440_ion_ps=6*.25*1440e-12*f))
 tab('Rate_Scenarios',rates)
if __name__=='__main__':
 if '--links' in sys.argv:links()
 else:campaign()
