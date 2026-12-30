"""Reconstruct flat and matched-end Robin trajectories from the prior pinned solver, no archived fields required."""
import sys,os,hashlib,time,json,csv
from pathlib import Path
DIR=Path(__file__).resolve().parent
N=Path(os.environ.get('N24_ROOT','N_W'))
def hashf(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
expected=json.loads((DIR.parent/'lock.json').read_text())['reference']
assert hashf(N/'SHA256SUMS.txt')==expected
md={s[66:]:s[:64]for s in (N/'SHA256SUMS.txt').read_text().splitlines()}
for k in ['solver/shape.py','solver/physics.py','solver/direct.py','solver/parameters.json','solver/geometry_index.json','numerics/model.json','numerics/tables/refit.csv','commands/flat.csv','commands/matched_end.csv']:assert hashf(N/k)==md[k]
sys.path.insert(0,str(N/'solver'))
from direct import graph,command,Audit,np,C,F,L,TD,U0,Q,get,dump,arms
par=get(N/'numerics/model.json')
def run(arm,drive,d,n,sub,folder):
 op,info=graph(arm,n,d);aud=Audit(op)
 t,k=command(drive)
 z=np.zeros(37);tau=np.array(par[arm]['tau_s']);b=np.array(par[arm]['b']);err=0;em=0
 with open(N/'numerics/tables/refit.csv')as src:
  rows=[r for r in csv.DictReader(src)if r['arm']==arm and r['drive']==drive and float(r['shift'])==.5*d]
 assert len(rows)==450
 ref='direct64' if n==64 else 'half48'if sub==2 else 'direct48'
 for dt,cmd,r in zip(np.diff(np.r_[0.,t]),k,rows,strict=True):
  z+=dt/(dt+tau)*(C*cmd-z)
  for _ in range(sub):m=aud.step(dt/sub,cmd)
  em=max(em,abs(b@z-float(r['pred'])))
  err=max(err,abs(m['lag']-float(r[ref])))
 assert err<1e-6 and em<1e-8
 ret=dict(arm=arm,drive=drive,d=d,n=n,sub=sub,geometry=info['geometry'],max_lag_error=err,max_modes_error=em,**aud.stats())
 dump(Path(folder)/f'{arm}_{drive}_{d}_{n}_{sub}.json',ret);print(ret)
if __name__=='__main__':
 a,w,d,n,s,f=sys.argv[1:]
 run(a,w,int(d),int(n),int(s),f)
