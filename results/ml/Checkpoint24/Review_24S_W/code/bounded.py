"""Supplementary solver execution only. Symmetric ordering and narrow RHS batches."""
from extra_fields import *
import run_panel as rp,panel
from scipy.sparse.linalg import splu
def order(A):
 return splu(A,permc_spec='MMD_AT_PLUS_A',options={'SymmetricMode':True})
def response(A,f,factor):
 lu=order(A.tocsc());n=len(f)
 R=np.empty((A.shape[0],n),order='F')
 for k in range(0,n,8):
  idx=f[k:k+8];u=np.zeros((A.shape[0],len(idx)),order='F')
  u[idx,np.arange(len(idx))]=factor
  R[:,k:k+len(idx)]=lu.solve(u)
 Z=R[f]
 need(np.max(abs(Z-Z.T))<1e-10 and np.linalg.eigvalsh(Z)[0]>0,'trace response')
 return lu,R,Z
def main(q,path,seed,h,check=False):
 eb=ps.pin_solver(q);sys.path.insert(0,str(eb));import pulse
 cohort=panel.cohort(seed);need(cohort in ('blind','shift'))
 expected=rp.read(path,str(seed)+'_fine.rcpt')
 old=ps.specimen
 def choose(a,eb):
  a.kind=expected['kind']
  return old(a,eb)
 ps.specimen=choose
 pulse.splu=order;pulse.response=response
 result=job(q,'P'+str(seed)+'m',h,True)
 result.update(case=str(seed),cohort=cohort,ordering='MMD_AT_PLUS_A | 8 RHS')
 need(result['fingerprint']==expected['grid_sha'])
 def delta(x,y):
  if type(x)==dict:return max(delta(x[k],y[k])for k in x)
  if x is None or y is None:need(x==y);return 0.
  x=np.array(x);y=np.array(y)
  np.testing.assert_allclose(x,y,atol=1e-10,rtol=1e-8)
  return abs(x-y).max()
 result['fine_replay_max']=delta(result['runs']['fine']['events'],expected['arms'][h]['fine']['events'])
 if check:
  prev=load(DATA/('ref_'+str(seed)+h+'.json'))
  dif={k:delta(z['events'],prev['runs'][k]['events'])for k,z in result['runs'].items()}
  field={k:delta(z,prev['changes'][k])for k,z in result['changes'].items()}
  emit(dict(parent=seed,h=h,maximum_event_difference=dif,maximum_field_metric_difference=field,
   audit={k:z['audit']for k,z in result['runs'].items()},elapsed_s=result['elapsed_s'],cpu_s=result['cpu_s']))
 else:emit(result)
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]),sys.argv[4],len(sys.argv)>5)