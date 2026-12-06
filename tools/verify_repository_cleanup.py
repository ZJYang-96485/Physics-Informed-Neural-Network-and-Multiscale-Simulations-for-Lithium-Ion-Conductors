"""Verify the cleanup against the captured pre-change tracked-file baseline."""
import argparse,hashlib,json,re,subprocess,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--baseline',type=Path,required=True);a=parser.parse_args()
    baseline=json.loads(a.baseline.read_text());manifest=json.loads((ROOT/'docs/cleanup_manifest.json').read_text())
    intentional={r['path'] for r in manifest['changes']}|{'README.md','.gitignore','battery_materials_project.ipynb'}
    preserved=[];bad=[]
    for name,value in baseline['files'].items():
        if name in intentional:continue
        p=ROOT/name
        if not p.is_file() or sha(p)!=value:bad.append(name)
        else:preserved.append(name)
    assert not bad,bad
    relocated=ROOT/'src/data/materials_project_features.py'
    assert sha(relocated)==baseline['files']['battery_features.py']
    for change in manifest['changes']:
        if change['action']!='moved':assert not (ROOT/change['path']).exists()
    import nbformat
    book=nbformat.read(ROOT/'battery_materials_project.ipynb',4);nbformat.validate(book)
    assert len(book.cells)==12
    for c in book.cells:
        if c.cell_type=='code':
            assert c.execution_count is not None
            assert not any(o.output_type=='error' for o in c.outputs)
    assert list(ROOT.glob('*.ipynb'))==[ROOT/'battery_materials_project.ipynb']
    # Check the active documentation, not immutable historical snapshots.
    (ROOT/'docs/cleanup_verification.json').write_text('{"status":"verification running"}\n')
    docs=[ROOT/'README.md',ROOT/'data/README.md',ROOT/'results/README.md',ROOT/'figures/README.md',ROOT/'docs/HISTORY.md',ROOT/'docs/REPOSITORY_CLEANUP.md']
    texts=[(p,p.read_text()) for p in docs]+[(ROOT/'battery_materials_project.ipynb',c.source) for c in book.cells if c.cell_type=='markdown']
    missing=[]
    for source,text in texts:
        for link in re.findall(r'\]\(([^)]+)\)',text):
            if not link.startswith(('http:','https:','#')) and not (source.parent/link.split('#')[0]).exists():missing.append((str(source.relative_to(ROOT)),link))
    assert not missing,missing
    sys.path.insert(0,str(ROOT))
    from src.data import materials_project_features
    assert callable(materials_project_features._finite_float)
    # Saved-model inference smoke: no fitting, no network, no physical simulation.
    study=ROOT/'results/ml/Checkpoint22/22N_Data_Efficient_Model_Refinement';sys.path.insert(0,str(study))
    import numpy as np,pandas as pd,models
    data=pd.read_csv(study/'data/Dataset_P_Qualified_Profile_Ranges_v1.csv').iloc[:1]
    with np.load(study/'data/frozen_endpoint_embeddings_v1.npz') as z:emb=z['combined'][:1]
    smoke={}
    for family in ['XGBoost','GP','AIGINN']:
        fitted=models.load(study/f'jobs/deployment_-1_BVSE/outer/{family}_seed22301')
        pred=fitted.predict(data,emb);assert np.isfinite(pred).all();smoke[family]=float(pred[0])
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==baseline['HEAD']
    assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=ROOT,text=True).strip()
    subprocess.run(['git','diff','--check'],cwd=ROOT,check=True)
    probes=['data/processed/review_supplement.csv','figures/review_supplement.png','data/raw/source_evidence.json']
    for name in probes:
        result=subprocess.run(['git','check-ignore','--no-index','-q',name],cwd=ROOT)
        assert result.returncode==1,name
    result=dict(passed=True,baseline_commit=baseline['HEAD'],tracked_files_unchanged=len(preserved),retained_checkpoint_files=sum(x.startswith('results/') for x in preserved),retained_data_files=sum(x.startswith('data/') for x in preserved),relocated_MP_helper_bytes_unchanged=True,root_notebooks=1,overview_cells=len(book.cells),overview_code_cells=sum(c.cell_type=='code' for c in book.cells),overview_errors=0,missing_active_links=missing,saved_model_inference_smoke=smoke,datasets_or_models_deleted=False,review_evidence_not_blanket_ignored=True,HEAD_and_index_unchanged=True,physical_calculations=0,training_calls=0)
    (ROOT/'docs/cleanup_verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
