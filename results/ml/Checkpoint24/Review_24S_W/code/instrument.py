"""Use the unmodified run_panel controller and add guarded diagnostics."""
import sys,time,json,hashlib
from pathlib import Path
def go(rp,inspect,S,A,K,q,token,deadline):
 raw,spawn=rp.guard,rp.supervise
 def admission(run,ident,deadline):
  inspect()
  return raw(run,ident,deadline)
 rp.guard=admission
 plan=json.loads((A/'plan.json').read_text('utf8'))
 for folder,files in [(A/'code',plan['analysis_before_panel']),(K,plan['kit'])]:
  for key,h in files.items():rp.check(rp.sha(folder/key)==h,key+' changed')
 pins={str(z['parent']):z['grid_sha'] for z in json.loads((A/'data/exposure.json').read_text())['records'][8:]}
 def timed(cmd,gate):
  inspect(True,'invoke')
  command=list(cmd);command[2]=str(A/'code/worker24.py')
  if '--expect' in cmd:
   lock=rp.read(S/'panel','lock.rcpt')
   rp.check(lock['lock_sha256']==cmd[cmd.index('--expect')+1],'lock before reference')
   rp.check(rp.read(S/'panel','additional.rcpt')['primary']==lock['lock_sha256'],'supplement lock')
  z=spawn(command,gate)
  if 'grid_sha'in z:rp.check(z['grid_sha']==pins[z['parent']],'changed grid')
  if '--receipts'in cmd and '--expect'not in cmd:
   extra=spawn([sys.executable,'-B',str(A/'code/lock_extra.py'),str(S/'panel')],gate)
   extra['primary']=z['lock_sha256']
   if not (S/'panel/additional.rcpt').exists():rp.commit(S/'panel','additional.rcpt',extra,gate)
   rp.check(rp.read(S/'panel','additional.rcpt')==extra,'secondary model mismatch')
  inspect(True,'issued')
  return z
 rp.supervise=timed
 sys.argv=['run_panel','--run',str(S),'--q',str(q),'--token',token,'--deadline',deadline]
 rp.main()
 inspect(True,'complete')
