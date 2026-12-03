"""Run a bounded whitelist of existing CP18 tests without editing old outputs."""
import sys,subprocess,json,time,os
sys.dont_write_bytecode=True
from preflight import OUT,ROOT,verify,log

def main():
    verify();names=['test_checkpoint18_tst_kmc.py','test_checkpoint18_transport_ontology.py','test_checkpoint18_periodic_corrector.py','test_detailed_balance.py','test_checkpoint18_conversion_contract.py','test_checkpoint18_geometry.py'];rows=[];text=[];env=os.environ.copy();env.update(PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
    for name in names:
        start=time.monotonic();r=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests/transport','-p',name,'-v'],cwd=ROOT,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=120);text.append(name+'\n'+r.stdout);import re
        m=re.search(r'Ran (\d+) tests?',r.stdout);rows.append(dict(file=name,returncode=r.returncode,tests=int(m.group(1)) if m else None,seconds=time.monotonic()-start,successful=r.returncode==0));print(name,r.returncode,flush=True)
    (OUT/'existing_CP18_test_log.txt').write_text('\n\n'.join(text));summary=dict(successful=all(r['successful'] for r in rows),tests=sum(r['tests'] or 0 for r in rows),suites=rows,real_material_simulations=0);(OUT/'existing_CP18_test_results.json').write_text(json.dumps(summary,indent=2)+'\n');log('existing_CP18_tests',tests=summary['tests'],successful=summary['successful']);verify();return summary['successful']
if __name__=='__main__':sys.exit(0 if main() else 1)
