"""Read-only replay launcher. Runs only the packaged checks and one pulse pair."""
from pathlib import Path
import os,sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'kit'/'tools'))
import space_guard as sg
from run_panel import supervise
token=None
def gate():
 global token
 b=sg.system_snapshot()
 if token is None:token=b['volume_token']
 sg.require(b['volume_token']==token and token and b['resource_ok'],'Windows drive, AC or RAM hold')
 free={k:sg.free_mib(k)for k in ('C','D')}
 used=sg.tree_mib(root,True)
 snap=sg.assess(free,'D',used,True,'compact',32,True,{})
 sg.require(snap['status']=='OK',str(snap))
if __name__=='__main__':
 sg.require(__debug__ and os.name=='nt'and root.drive.upper()=='D:','Use ordinary Python on a Windows D drive')
 os.environ.update(PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
 gate()
 text=supervise([sys.executable,'-B',str(root/'code/verify_review.py'),'--all'],gate,as_text=True)
 gate()
 print(text.strip())
