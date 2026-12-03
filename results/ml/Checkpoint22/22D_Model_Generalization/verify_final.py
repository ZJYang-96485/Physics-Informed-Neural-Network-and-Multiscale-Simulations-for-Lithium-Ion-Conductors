"""Read-only final evidence verification;no fitting or artifact mutation."""
import sys,json,base64,hashlib
sys.dont_write_bytecode=True
import pandas as pd,nbformat
from preflight import OUT,ROOT,sha,verify

def main():
    verify();s=json.loads((OUT/'execution_summary.json').read_text())
    for name,key in [('input_provenance_manifest.csv','input_manifest_sha256'),('artifact_provenance_manifest.csv','artifact_manifest_sha256')]:
        assert sha(OUT/name)==s['provenance'][key]
        d=pd.read_csv(OUT/name);assert d.path.is_unique
        for row in d.itertuples():
            path=ROOT/row.path;assert path.is_file() and path.stat().st_size==row.bytes and sha(path)==row.sha256,row.path
    nb=nbformat.read(OUT/'Checkpoint22D_Model_Generalization.ipynb',as_version=4);nbformat.validate(nb)
    assert all(c.execution_count for c in nb.cells if c.cell_type=='code')
    assert not [o for c in nb.cells if c.cell_type=='code' for o in c.outputs if o.output_type=='error']
    for name in ['baseline_reproduction.json','test_results.json','inference_smoke_results.json','resume_verification.json']:
        assert json.loads((OUT/name).read_text())['successful']
    assert not s['incomplete_tasks'] and s['actual_worker_wall_seconds']<=7200 and s['actual_estimator_optimizer_fit_calls']<=3500
    assert s['new_microstructure_atomistic_training_tuples']==0 and s['commit_count']==0 and s['push_count']==0
    print('Verified final source/output hashes,executed notebook,tests,budget and prior-checkpoint preservation.')
if __name__=='__main__':main()
