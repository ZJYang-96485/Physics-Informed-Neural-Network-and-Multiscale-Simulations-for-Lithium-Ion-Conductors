"""Read-only verification of the final source/output manifests and notebook."""
import sys,json
sys.dont_write_bytecode=True
import pandas as pd,nbformat
from preflight import OUT,ROOT,sha,verify

def main():
    verify();summary=json.loads((OUT/'execution_summary.json').read_text())
    for filename,key in [('input_provenance_manifest.csv','input_manifest_sha256'),('artifact_provenance_manifest.csv','artifact_manifest_sha256')]:
        assert sha(OUT/filename)==summary['source_and_output_provenance'][key]
        d=pd.read_csv(OUT/filename)
        assert d.path.is_unique
        for row in d.itertuples():
            p=ROOT/row.path;assert p.is_file() and p.stat().st_size==row.bytes and sha(p)==row.sha256,row.path
    nb=nbformat.read(OUT/'Checkpoint22C_RVE_Qualification.ipynb',as_version=4);nbformat.validate(nb)
    assert all(c.execution_count for c in nb.cells if c.cell_type=='code')
    assert not [o for c in nb.cells if c.cell_type=='code' for o in c.outputs if o.output_type=='error']
    for name in ['analytical_test_results.json','qualification_test_results.json','resume_verification.json']:
        assert json.loads((OUT/name).read_text())['successful']
    assert summary['attempted']==132 and summary['accepted']==132 and summary['new_ML_training_rows']==0
    print('Final source/output hashes,previous-file preservation,tests and executed notebook verified.')
if __name__=='__main__':main()
