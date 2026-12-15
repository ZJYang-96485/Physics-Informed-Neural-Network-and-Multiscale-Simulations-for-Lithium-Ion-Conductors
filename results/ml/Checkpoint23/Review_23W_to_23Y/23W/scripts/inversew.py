"""Explicitly synthetic. Dimensionless inventory and blurred radial averages."""
from loading import *
import itertools
times=np.array([.04,.08,.12,.18,.24,.32,.40])
scales=np.arange(15,26)/20
def simulate(beta,Bi,tau,k):
 p=params(beta=beta,tau=tau,exchange=Bi)
 dt=.01 if k==2 else .005
 op=op_for(refine(base(9548),k),p,bc='reservoir',dt=dt,exchange=Bi)
 # radial bins on common 8^3 parent cells, conserving active volume after restriction
 x=(op.ix//k+.5)/8-.5;rb=np.digitize(np.linalg.norm(x,axis=1),[.26,.4,.5])
 old=np.zeros(len(rb));rows=[np.zeros(5)];checks=[]
 for j in range(1,round(.5/dt)+1):
    op.rhs(old,1.);f=op.recover(op.solve('direct'));old=f['c']
    ck=rw.check(op,f);checks.append(ck)
    rows.append(np.r_[old.mean(),np.bincount(rb,weights=old)/np.bincount(rb)])
 v=np.array(rows);x=np.arange(len(v))*dt
 z=np.stack([np.interp(times[None,:]*scales[:,None],x,b) for b in v.T],axis=-1)
 a=pd.DataFrame(checks)
 return dict(beta=beta,Bi=Bi,tau=tau,k=k,valid=a.strict.all(),balance=a.balance.max(),local=a.local.max(),constit=a.constitutive.max(),bound=max(0.,-a.low.min(),a.high.max()-1),observations=z.tolist())
def job(args):return timejob('recovery/'+'_'.join(map(str,args)),simulate,*args)
def estimate(x,y):
 q=pd.DataFrame([{k:r[k] for k in ['beta','Bi','tau']}|dict(scale=s) for r in x for s in scales]);P=np.concatenate([a['observations'] for a in x])
 rng=np.random.default_rng(81237);noise=np.array([.005,.01,.01,.01,.01])
 obs=[];out=[];examples=[];grid=[]
 for replicate in range(32):
    e=rng.normal(size=(len(times),5))*noise
    for tag,r in y.items():
        truth=np.array(r['observations'])[5];z=truth+e
        if replicate==0:
            for i,t in enumerate(times):obs.append(dict(mesh=tag,t=t,**{f'sim{j}':v for j,v in enumerate(truth[i])},**{f'synthetic{j}':v for j,v in enumerate(z[i])}))
        residual=((P-z)/noise)**2
        for mode in ['inventory','profile','profile+clock','profile+exchange','profile+beta']:
            sse=residual[:,:,:1 if mode=='inventory' else 5].sum(axis=(1,2))
            if '+' in mode:
                par,ref={'clock':('scale',1.),'exchange':('Bi',1.),'beta':('beta',.06)}[mode.split('+')[-1]]
                sse=sse+(np.log(q[par].values/ref)/.05)**2
            logL=-.5*(sse-sse.min());w=np.exp(logL);w/=w.sum()
            a=q.values;mean=w@a;u=a-mean;cov=(u*w[:,None]).T@u;sd=np.sqrt(cov.diagonal());cor=cov/np.maximum(1e-20,np.outer(sd,sd))
            ix=sse.argmin();good=sse<=sse.min()+4
            o=dict(mesh=tag,replicate=replicate,mode=mode,loss=sse.min(),eligible=good.sum(),beta_Bi_corr=cor[0,1],Bi_clock_corr=cor[1,3],beta_clock_corr=cor[0,3],beta_tau_corr=cor[0,2])
            for j,k in enumerate(q.columns):
                o.update({k+'_best':a[ix,j],k+'_sd':sd[j],k+'_mean':mean[j],k+'_lo':a[good,j].min(),k+'_hi':a[good,j].max()})
            out.append(o)
            if replicate==0:
                for j in [ix,np.argmin(np.where(good,q.beta,np.inf)),np.argmax(np.where(good,q.beta,-np.inf))]:
                    examples.append(dict(mesh=tag,mode=mode,delta_sse=sse[j]-sse.min(),**q.iloc[j].to_dict()))
                if mode in ['inventory','profile']:
                    v=q.copy();v['delta_sse']=sse-sse.min();v['mode']=mode;v['mesh']=tag;grid.append(v)
 tab('Synthetic_Observations',obs);tab('Recovery',out);tab('Indistinguishable',examples);tab('Recovery_Grid',pd.concat(grid))
 a=pd.DataFrame(out)
 for k,t in zip(q.columns,[.06,1,.003,1.]):a[k+'_error']=abs(a[k+'_mean']-t)
 tab('Recovery_Summary',a.groupby(['mesh','mode']).median(numeric_only=True).reset_index())
def main():
 t=timer()
 jobs=list(itertools.product([.005,.015,.03,.045,.06,.075,.09,.12,.15,.18],[.6,.7,.8,.9,.95,1.,1.05,1.1,1.2,1.3,1.5],[.0015,.003,.006],[2]))
 jobs.append((.06,1.,.003,3))
 with ProcessPoolExecutor(2) as pool:
    rows=[]
    for a in pool.map(job,jobs):
        rows.append(a)
        if len(rows)%50==0:print(len(rows),flush=True)
 tab('Inverse_Runs',[{k:v for k,v in r.items() if k!='observations'} for r in rows])
 valid=[r for r in rows if r['valid']]
 y={8*r['k']:r for r in valid if (r['beta'],r['Bi'],r['tau'])==(.06,1.,.003)}
 assert len(y)==2
 estimate([r for r in valid if r['k']==2],y)
 done('Inverse',t,workers=sum(r['cpu_s'] for r in rows),n=len(rows),qualified=len(valid))
if __name__=='__main__':main()
