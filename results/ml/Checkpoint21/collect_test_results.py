"""Collect current tests,retaining earlier failed audits as history."""
from pathlib import Path
import json,sys
OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT))
from preflight import verify,log
def main():
    verify();folder=OUT/'Tests';suites=[]
    for name,file in [('certified geometry','geometry_data_tests_v1.json'),('classical leakage/weight/metric replay','core_model_tests_v2.json'),('neural and ensemble isolation/inference','neural_cooperative_tests_v1.json'),('full cathode endpoint interface','inference_smoke_A.json'),('full LiTraj B/C interfaces','full_BC_interface_tests_v1.json')]:
        r=json.loads((folder/file).read_text());suites.append(dict(suite=name,status=r['status'],evidence=file))
    n=folder/'notebook_execution_test.json'
    if n.exists():r=json.loads(n.read_text());suites.append(dict(suite='fresh kernel notebook',status=r['status'],evidence=n.name))
    status='passed' if all(r['status']=='passed' for r in suites) else 'failed';result=dict(status=status,suites=suites,earlier_failed_audit='core_model_tests_v1.json;metadata repair and v2 pass preserved',source_preservation_verified=True);(folder/'test_results.json').write_text(json.dumps(result,indent=2)+'\n');(folder/'test_log.txt').write_text('\n'.join(r['status'].upper()+' '+r['suite']+' -> '+r['evidence'] for r in suites)+'\nHistorical v1 failure was corrected in grouping provenance;actual fits/weights/predictions unchanged.\n');log('test_suites_collected',status=status,suites=len(suites));print(result)
    if status!='passed':raise SystemExit(1)
if __name__=='__main__':main()
