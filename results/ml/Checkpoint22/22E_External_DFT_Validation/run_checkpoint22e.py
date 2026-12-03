"""Reproduce the bounded CP22E audit; never fits a model or launches physics."""
import argparse,os,subprocess,sys
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3]
STAGES=['audit_targets.py','cross_source_linkage.py','phase_path_diagnostics.py','feature_audit.py',
        'qualify_and_prioritize.py','build_review.py','run_verification.py','finalize.py']

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run',action='store_true',help='regenerate only the new CP22E artifacts;requires local Jupyter IPC permission')
    p.add_argument('--verify-only',action='store_true',help='run tests and preservation/provenance checks without regenerating data or notebook')
    a=p.parse_args()
    if not a.run and not a.verify_only:
        print('No work executed. Stages: '+', '.join(STAGES));return
    stages=STAGES[-2:] if a.verify_only else STAGES
    env=os.environ.copy();env.update(PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',
         MPLCONFIGDIR=str(OUT/'runtime/matplotlib'),IPYTHONDIR=str(OUT/'runtime/ipython'))
    for name in stages:
        print('CP22E stage: '+name,flush=True)
        subprocess.run([sys.executable,str(OUT/name)],cwd=ROOT,env=env,check=True)

if __name__=='__main__':main()
