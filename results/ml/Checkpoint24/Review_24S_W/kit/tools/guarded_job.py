"""Run one kit diagnostic with the same resource and deadline checks as the 24S panel.
Invoke it alone. The child writes to stdout, forwarded only on completion.
"""
import argparse,sys,os
from pathlib import Path
from run_panel import guard,supervise,production_deadline
from verify import ROOT,check,manifest
from space_guard import path_spec

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run',required=True)
    p.add_argument('--token',required=True)
    p.add_argument('--deadline',required=True)
    p.add_argument('job',choices=['verify','screen','remap','morphology','sections','fields',
                                'paired_ml','panel','pulse24s','report','test_workflow'])
    p.add_argument('args',nargs=argparse.REMAINDER)
    a=p.parse_args()
    check(os.name=='nt' and __debug__,'Windows only. Use ordinary Python.')
    deadline=production_deadline(a.deadline)
    run=Path(path_spec(a.run,'')[0])
    inspect=lambda:guard(run,a.token,deadline)
    inspect()
    import msvcrt
    with (run/'panel.lock').open('a+b') as f:
        f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        inspect()
        scratch=run/'temp'
        scratch.mkdir(exist_ok=True)
        for k in ('TMPDIR','TEMP','TMP','XDG_CACHE_HOME','MPLCONFIGDIR'):
            os.environ[k]=str(scratch)
        os.environ.update(PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1')
        manifest(ROOT)
        path=ROOT/('tests' if a.job=='test_workflow' else 'tools')/(a.job+'.py')
        print(supervise([sys.executable,'-B',str(path),*a.args],inspect,as_text=True),end='')
if __name__=='__main__':
    try:main()
    except Exception as e:
        print('STOP. '+str(e),file=sys.stderr)
        sys.exit(2)
