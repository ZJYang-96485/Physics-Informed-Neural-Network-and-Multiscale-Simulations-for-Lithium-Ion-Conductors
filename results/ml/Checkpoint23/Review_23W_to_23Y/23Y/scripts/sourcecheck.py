"""Read-only cross checks for the startup reference and unpacked conservative fields."""
from quality import *
from late_start import finejob
from core import *
def main():
 out=[];b=finejob('R06_12',128,.0003125)
 r=read(path(b));f=pd.read_csv(R/b['name']/'history.csv')
 for n in (32,64):
  for raw in (True,False):
   a=job('R06_12',n,.0003125,end=.01,raw=raw)
   h=pd.read_csv(R/a['name']/'history.csv')
   for state,t in [('start',.00125),('early',.0025)]:
    q=compare(a,b,state)
    u=h[h.time==t].iloc[0];v=f[f.time==t].iloc[0]
    out.append(dict(n=n,raw=raw,t=t,integrated=u.integrated,reference=v.integrated,relative=u.integrated/v.integrated-1,admissible=row(a)['passed'],ref_admissible=r['result']['passed'],ref_repair=r['result']['fraction'],**q))
 pd.DataFrame(out).to_csv(D/'startup_against_128.csv',index=False)
 print(pd.DataFrame(out).query('t==.00125')[['n','raw','relative','J_L2','c_L2','ref_repair']].round(6))
def inspect():
 for p in sorted((X/'fields').glob('*.npz'))[:1]:
  with np.load(p) as u:print({k:u[k].shape for k in u.files})
if __name__=='__main__':main();inspect()

