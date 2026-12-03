"""Reuse the existing CP22B test classes without its obsolete preflight main."""
import sys,importlib.util,unittest,json,io,time
sys.dont_write_bytecode=True
from preflight import OUT,ROOT,B,verify,sha,log
from study_common import fvm

def main():
    verify();sys.path.insert(0,str(ROOT));sys.modules['pore_fvm']=fvm
    file=B/'test_physics.py';spec=importlib.util.spec_from_file_location('unchanged_CP22B_analytical_tests',file);module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module)
    suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(module.ContinuumPhysics),unittest.defaultTestLoader.loadTestsFromTestCase(module.ParticleAndAtomicContracts)])
    stream=io.StringIO();started=time.monotonic();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);result=dict(successful=r.wasSuccessful(),tests=r.testsRun,failures=len(r.failures),errors=len(r.errors),seconds=time.monotonic()-started,test_source=str(file.relative_to(ROOT)),test_source_sha256=sha(file),solver_sha256=sha(B/'pore_fvm.py'),old_main_and_old_HEAD_assertion_called=False,independent_reference='CP22B independent_linear_solver_check.csv retained and hash verified;no new solver implementation')
    (OUT/'analytical_test_results.json').write_text(json.dumps(result,indent=2)+'\n');(OUT/'analytical_test_log.txt').write_text(stream.getvalue());log('unchanged_analytical_tests',**result);print(json.dumps(result,indent=2));return r.wasSuccessful()
if __name__=='__main__':sys.exit(0 if main() else 1)
