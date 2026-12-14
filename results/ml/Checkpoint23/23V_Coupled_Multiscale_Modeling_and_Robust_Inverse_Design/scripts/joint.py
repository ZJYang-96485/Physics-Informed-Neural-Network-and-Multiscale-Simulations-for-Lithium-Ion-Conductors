from confirm import *
from scipy.stats import qmc
def simulate(item):
 i,j,vec=item;guard();t=timer();path=L/f'joint_{i}_{j}.json'
 if path.exists():return json.loads(path.read_text())
 g,p=geometry2(i,'base')
 p.update(ratio=2*12**vec[0],beta=.24*vec[1],tau=.0003*40**vec[2],exchange=.4*6.25**vec[3],tilt=3.*vec[4])
 g=family(g,p);b={}
 for k in [2,4]:
    op=operator(refine(g,k),p);f=op.steady()
    if k==2:lo=reduced(op,f)
    else:
        hi=reduced(op,f,2);b=assess(lo,hi)
        np.savez_compressed(F/f'joint_{i}_{j}.npz',c=hi['c'].astype('f'),J=hi['J'].astype('f'))
    del op,f
 u=pulse(g,p,.02)[0];v=pulse(refine(g,2),p,.01)[0]
 out=dict(id=i,sample=j,**p,**b,t80=v['t80'],sd=v['peak_sd'],util=v['intake25'],time_screen=bool(u['pulse_pass'] and v['pulse_pass'] and abs(u['t80']/v['t80']-1)<.1),cpu_s=time.process_time()-t[1],wall_s=time.perf_counter()-t[0])
 atomic_json(path,out);return out
if __name__=='__main__':
 t=timer();ids=[12,34,32,9430,9548]
 vec=qmc.Sobol(5,scramble=True,seed=3233).random_base2(6)
 tab('Joint_Plan',vec)
 jobs=[(i,j,q) for j,q in enumerate(vec) for i in ids]
 a=[]
 with ProcessPoolExecutor(2) as pool:
    for r in pool.map(simulate,jobs):
        a.append(r)
        if len(a)%10==0:tab('Joint_Stress',a)
 x=pd.DataFrame(a);x['ok']=x.scalar&x.time_screen
 q=x.groupby('sample').ok.sum();z=x[x['sample'].isin(q[q==len(ids)].index)].copy()
 for y in ['fine_G','t80','sd','util']:
    z['rank_'+y]=z.groupby('sample')[y].rank(ascending=y not in ('fine_G','util'),method='min')
 tab('Joint_Matched',z)
 a=z[z.field].groupby('sample').size();eligible=a[a==len(ids)].index
 for i in ids:
    g,p=geometry2(i,'base');u=refine(g,2)
    w=[read(F/f'joint_{i}_{j}.npz') for j in eligible]
    c=np.stack([r['c'] for r in w]);J=np.stack([r['J'] for r in w])
    np.savez_compressed(F/f'spread_{i}.npz',labels=u.labels,eligible=eligible,mean_c=c.mean(0),mean_J=J.mean(0),sd_c=c.std(0),sd_J=J.std(0),sd_norm=np.linalg.norm(J,axis=2).std(0),q=np.quantile(np.linalg.norm(J,axis=2),[.05,.95],axis=0))
 done('Joint',t,matched=len(z)//len(ids),fields=len(eligible),cpu_workers=x.cpu_s.sum())
