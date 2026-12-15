from solver import *
from controls import violations
import pandas as pd
def run(k):
 t=time.time();a=time.process_time();key='R00_'+str(k);ev=[];stats=[]
 for dt in [.00125,.000625,.0025]:
  guard();op=make(key,32,dt);op.rhs(0.,1.);f=op.recover(op.solve());z=snapshot(op,f,key);stats.append(z)
  print(k,dt,z['trace_min'],z['cell_min'],z['positive_offdiag'],flush=True)
  if dt!=.00125:continue
  counts,items=violations(op,f)
  for e in items:
   j=e['cell'];i=e['face'];a0=e['side']
   e.update(case=key,step=1,dt=dt,ix=' '.join(map(str,op.ix[j])),normal='cell' if i<0 else ' '.join(map(str,N[a0])),neighbour=' '.join(map(str,op.adj[i])) if i>=0 else '',c=f['c'][j],**{f'q_{m}':v for m,v in zip(['xm','xp','ym','yp','zm','zp'],f['q'][j])})
   ev.append(e)
  p=R/(key+'_first_bad.npz')
  np.savez_compressed(p,ix=op.ix,fc=op.fc,adj=op.adj,F=op.F,gb=op.gb,ext=op.ext,wall=walls(op,f),**f)
  z.update(counts)
 out=R/(key+'_fail.csv');write(out,pd.DataFrame(ev).to_csv(index=False))
 ref=pd.read_csv(D/'cases.csv').set_index('case').loc[key]
 save(A/(key+'_diagnosis.json'),dict(key=key,revision=sha(S/'solver.py'),inputs=ref.sha,grid=32,dt=.00125,status='expected failure',step=1,reason='bound',stats=stats,prior=ref.old_bound,files={p.name:sha(p),out.name:sha(out)},wall_s=time.time()-t,cpu_s=time.process_time()-a,utc=stamp()))
for k in [9430,9548,12]:run(k)

