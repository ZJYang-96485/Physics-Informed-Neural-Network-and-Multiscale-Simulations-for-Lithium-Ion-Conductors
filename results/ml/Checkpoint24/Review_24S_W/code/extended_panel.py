"""Post-lock 25 nm timestep and 16.67 nm spatial stress test, unchanged predictions."""
from extra_fields import *
import run_panel as rp
if __name__=='__main__':
 q=Path(sys.argv[1]);path=Path(sys.argv[2]);seed=int(sys.argv[3]);h=sys.argv[4]
 import panel
 cohort=panel.cohort(seed);need(cohort in ('blind','shift'))
 expected=rp.read(path,str(seed)+'_fine.rcpt')
 old=ps.specimen
 def choose(a,eb):
  a.kind=expected['kind']
  return old(a,eb)
 ps.specimen=choose
 result=job(q,'P'+str(seed)+'m',h,True)
 need(result['fingerprint']==expected['grid_sha'])
 for k in panel.METRICS:
  v,w=[panel.endpoint(z,k)for z in (expected['arms'][h]['fine'],result['runs']['fine'])]
  need(abs(v-w)<1e-9,k)
 result['case']=str(seed);result['cohort']=cohort
 emit(result)