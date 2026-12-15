from analyse import *
from scipy.special import ndtr
lock=L/'proposals.json'
def propose():
 assert not lock.exists()
 p=pd.read_csv(D/'paired_design.csv').query("quantity=='peak_sd' and stage=='primary' and group=='reserve' and beta==.06 and seed!=30000")
 assert len(p)==11
 p=p[p.qualified].sort_values('seed');assert len(p)>=5
 # Use only already-qualified reserved geometry pairs. A heuristic for similar refinement increments.
 z=pd.read_csv(D/'run_ledger.csv').set_index('name')
 feat=[]
 for _,r in p.iterrows():
  u,v=z.loc[r.plus_source],z.loc[r.minus_source]
  feat.append([r.gap,u.t80-v.t80,u.sd80-v.sd80,u.peak_sd+v.peak_sd])
 feat=np.array(feat);f=(feat-feat.mean(0))/np.maximum(feat.std(0),1e-8)
 dist=np.linalg.norm(f[:,None]-f[None,:],axis=2)*np.sqrt(3)/2
 kern=(1+dist)*np.exp(-dist);y=(p.gap-p.space_gap).to_numpy();a=[]
 for i,(_,r) in enumerate(p.iterrows()):
  m=np.arange(len(y))!=i
  scale=max(1e-6,np.std(y[m]));k=kern[i,m];K=kern[m][:,m]+.15**2*np.eye(m.sum());s=np.linalg.solve(K,k)
  mu=r.gap+np.mean(y[m])+s@(y[m]-np.mean(y[m]));sd=scale*np.sqrt(1+.15**2-k@s)
  # Anticipated movement shrinks by 1/2 for illustration, fixed before receiving high-level data.
  lower=ndtr((-.5*r.movement-mu)/sd);upper=ndtr((mu-.5*r.movement)/sd)
  same=upper if r.decision=='positive' else lower if r.decision=='negative' else 1.-lower-upper
  a.append(dict(seed=r.seed,gap=r.gap,budget=r.movement,old=r.decision,gp_mu=mu,gp_sd=sd,change_proxy=1.-same,abs_gap=abs(r.gap)))
 z=pd.DataFrame(a);v=int(z.loc[z.change_proxy.idxmax(),'seed']);w=int(z.loc[z.abs_gap.idxmin(),'seed'])
 table('proposal_inputs',z)
 jobs=[job(f'R{s-30000:02}_{i}',n,dt,full=n==48) for s in sorted(set([v,w])) for i in [9548,12] for n,dt in [(32,.000625),(48,.00125),(48,.000625)]]
 assert not any((A/(j['name']+'.json')).exists() for j in jobs)
 save(lock,dict(utc=stamp(),script=sha(__file__),inputs=sha(D/'proposal_inputs.csv'),GP=v,smallest=w,jobs=jobs,rule='One pair (6 solves) each. GP estimates a change proxy from leave-pair-out Matern 3/2 interpolation of qualified 24->32 gap increments using level 32 features, shared length 2, standardized inputs, 0.15 SD noise. Proxy assumes similar next increment and half last spread budget. No calibrated probability. Simple rule takes smallest absolute gap. Candidates 30001..30011 only. Neither targets fresh labels.'))
 print('GP',v,'smallest',w)
def summary():
 l=read(lock);p=pd.read_csv(D/'paired_design.csv').query("stage=='fine' & quantity=='peak_sd'")
 z=pd.read_csv(D/'proposal_inputs.csv').set_index('seed')
 rows=[]
 for s in sorted({l['GP'],l['smallest']}):
  g=p[p.seed==s].iloc[0];a=[read(A/(j['name']+'.json')) for j in l['jobs'] if j['key'].startswith(f'R{s-30000:02}_')]
  rows.append(dict(seed=s,method=' + '.join(k for k in ['GP','smallest'] if l[k]==s),before=z.loc[s,'old'],after=g.decision,old_gap=z.loc[s,'gap'],new_gap=g.gap,movement=g.movement,jobs=len(a),cpu_s=sum(r['cpu_s'] for r in a),summed_wall_s=sum(r['wall_s'] for r in a)))
 table('proposal_outcomes',pd.DataFrame(rows))
if __name__=='__main__':
 if sys.argv[1]=='propose':propose()
 elif sys.argv[1]=='execute':run('active',read(lock)['jobs'],2,1100)
 else:summary()

