from parents import *
from scipy.spatial.distance import cdist
from scipy.stats import norm
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern
from sklearn.preprocessing import StandardScaler
import joblib
POLS=['EI','coarse','random','maximin','heuristic','hybrid']
FEAT=['G8','G8_stress','t8','sd8','fast_x','solid','gbx','turn','spans','c_flux_cv']
def geometry(i):
    g,m=design(i,shape=['equiaxed','axial','radial'][i%3],texture=['mixed','radial','random','aligned','transverse'][i%5],crack=0)
    g.L_um=4.;g.parent='V'+str(i)
    m.update(parent=g.parent,L_um=4.,beta=.06,tau=.003,split='prospective')
    return g,m,dict(beta=.06,tau=.003,ratio=8.,exchange=1.)
def utility(G,S,t,sd,solid):return .5*(G+S)-.5*(t+sd)+.3*(solid-.78)
def screen(i):
    guard();file=L/f'cheap_{i}.json'
    if file.exists():return json.loads(file.read_text())
    t=timer();g,m,p=geometry(i)
    v=coarse(g,p);h=operator(g,{**p,'beta':.18});f=h.steady()
    u=pulse(g,p,.02)[0]
    assert v['coarse_pass'] and check(h,f)['strict'] and u['pulse_pass']
    d=dict(**m,**v,G8_stress=f['G'],t8=u['t80'],sd8=u['peak_sd'],digest=g.digest(),score8=utility(v['G8'],f['G'],u['t80'],u['peak_sd'],v['solid']),cheap_s=time.perf_counter()-t[0],cheap_cpu_s=time.process_time()-t[1])
    atomic_json(file,d);return d
def evaluate(i):
    file=L/f'high_{i}.json'
    if file.exists():return json.loads(file.read_text())
    guard();t=timer();b=screen(i);g,m,p=geometry(i)
    ref=steady(g,p);s=steady(g,{**p,'beta':.18})
    u=pulse(refine(g,2),p,.01)[0]
    ok=bool(ref['scalar'] and s['scalar'] and u['pulse_pass'] and abs(u['t80']/b['t8']-1)<.1)
    d=dict(id=i,G=ref['fine_G'],stress=s['fine_G'],base_pass=ref['scalar'],stress_pass=s['scalar'],error=ref['effective_error'],stress_error=s['effective_error'],field_ok=ref['field'],stress_field_ok=s['field'],t80=u['t80'],sd=u['peak_sd'],uniform80=u['sd80'],uptake25=u['intake25'],balance=u['pulse_balance'],admitted=ok,score=utility(ref['fine_G'],s['fine_G'],u['t80'],u['peak_sd'],b['solid']),cost_s=time.perf_counter()-t[0],cpu_s=time.process_time()-t[1],stop=stamp())
    atomic_json(file,d)
    return d
def hv(x):
    # Dominated area using the reference G(stress)=0 and t80=.6
    a=x.sort_values('stress',ascending=False)
    return np.dot(-np.diff(np.r_[a.stress,0]),np.maximum.accumulate(np.maximum(.6-a.t80.to_numpy(),0)))
def pick(X,seen,pol,seed,step):
    t=timer()
    a=X.loc[seen].join(pd.DataFrame([evaluate(i) for i in seen]).set_index('id'))
    a=a[a.admitted];b=X.drop(seen)
    sc=StandardScaler().fit(X[FEAT]);z=sc.transform(a[FEAT]);w=sc.transform(b[FEAT])
    pred=b.score8.to_numpy();sigma=np.zeros(len(b))
    if pol in ['hybrid','EI']:
        assisted=pol=='hybrid'
        gp=GaussianProcessRegressor(kernel=Matern(length_scale=4.,nu=2.5),normalize_y=True,optimizer=None,alpha=.02).fit(z,a.score-(a.score8 if assisted else 0))
        pred,sigma=gp.predict(w,return_std=True)
        if assisted:pred+=b.score8.to_numpy()
        y=pred-a.score.max();r=y/np.maximum(sigma,1e-12)
        acq=y*norm.cdf(r)+sigma*norm.pdf(r)
        joblib.dump((sc,gp,list(a.index)),V/f'models/BO_{seed}_{pol}_{step}.pkl')
    elif pol=='maximin':acq=cdist(w,sc.transform(X.loc[seen,FEAT])).min(1)
    elif pol=='random':acq=np.random.default_rng(seed+step).random(len(b))
    elif pol=='coarse':acq=pred
    else:acq=b.voigt-.035*b.gbx+.035*b.spans-.012*b.turn
    j=np.argmax(np.array(acq))
    return dict(policy=pol,id=int(b.index[j]),round=step,forecast=pred[j],model_sd=sigma[j],acquisition=np.asarray(acq)[j],known=','.join(map(str,seen)),decision_s=time.perf_counter()-t[0])
def run(j):
    seed=9300+100*j;ids=list(range(seed,seed+50))
    root=L/f'pool{j}';root.mkdir(exist_ok=True)
    X=pd.DataFrame([screen(i) for i in ids]).set_index('id')
    init=[int(i) for i in np.random.default_rng(seed+71).choice(ids,6,replace=False)]
    record=[];known={pol:init.copy() for pol in POLS}
    cum={k:0. for k in POLS};T=X.cheap_s.sum()
    for step in range(11):
        f=root/f'forecast_{step:02d}.json'
        if not f.exists():
            a=[pick(X,known[k],k,seed,step) for k in POLS] if step else [dict(policy=k,initial=init,round=0,decision_s=0.) for k in POLS]
            atomic_json(f,dict(pool=j,at=stamp(),frozen=a))
        frozen=json.loads(f.read_text())
        for d in frozen['frozen']:
            k=d['policy']
            if step:
                assert d['known']==','.join(map(str,known[k]))
                known[k].append(d['id'])
            cum[k]+=d['decision_s']
            obs=pd.DataFrame([evaluate(i) for i in known[k]])
            good=obs.query('admitted');best=good.loc[good.score.idxmax()]
            r={**d,'pool':j,'n':len(obs),'frozen_sha':sha256(f),'best':best.score,'best_id':int(best.id),'hv':hv(good),'admitted_count':len(good),'full_cost_s':obs.cost_s.sum()+T+cum[k],'best_G':good.G.max()}
            record.append(r)
        tab(f'BO_Pool_{j}',record)
    return record
def pareto(x):
    M=x[['G','stress','t80','sd','solid']].values*[1,1,-1,-1,1]
    return [not np.any((M>=i).all(1)&(M>i).any(1)) for i in M]
if __name__=='__main__':
 t=timer()
 spec=dict(policies=POLS,features=FEAT,utility='(G+stress-t80-sd)/2+.3*(solid-.78)',reference=[0,.6],budgets='6 initial then 10',length_um=4,crack=0,pools=4)
 if not (L/'Search_Registration.json').exists():atomic_json(L/'Search_Registration.json',dict(**spec,at=stamp(),code=sha256(Path(__file__))))
 with ProcessPoolExecutor(2) as pool:
    tab('Bayesian_Optimization_History',[v for q in pool.map(run,range(4)) for v in q])
 b=pd.DataFrame([json.loads(f.read_text()) for f in sorted(L.glob('cheap_*.json'))]);tab('BO_Cheap',b)
 assert b.digest.is_unique and not set(b.digest)&set(df('Field_Qualification_Table').digest)
 y=b.merge(pd.DataFrame([json.loads(f.read_text()) for f in sorted(L.glob('high_*.json'))]))
 tab('BO_Reference',y)
 x=y[y.admitted].copy();x['pareto']=pareto(x);tab('Candidate_Pareto_Front',x.sort_values('score',ascending=False))
 done('Prospective',t,actual_cases=len(y),cpu_workers=b.cheap_cpu_s.sum()+y.cpu_s.sum())
