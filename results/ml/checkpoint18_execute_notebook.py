"""Execute CP18 in a clean project-Python kernel; never touches CP17 outputs."""
import argparse,ast,json,os,shutil,sys,tempfile,time
from datetime import datetime,timezone
from pathlib import Path
os.environ.setdefault('IPYTHONDIR','/tmp/checkpoint18_ipython')
os.environ.setdefault('JUPYTER_RUNTIME_DIR','/tmp/checkpoint18_jupyter_runtime')
import nbformat
from nbclient import NotebookClient
from jupyter_client import KernelManager

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--isolated-review',action='store_true');args=parser.parse_args()
    verify();path=ROOT/'Checkpoint18_Complete_Network_Preparation.ipynb'
    original_sha=sha(path)
    nb=nbformat.read(path,as_version=4)
    forbidden={'fit','fit_transform','partial_fit','GridSearchCV','RandomizedSearchCV','cross_val_score','cross_validate'}
    for cell in nb.cells:
        if cell.cell_type!='code':continue
        for node in ast.walk(ast.parse(cell.source)):
            if not isinstance(node,ast.Call):continue
            name=node.func.attr if isinstance(node.func,ast.Attribute) else node.func.id if isinstance(node.func,ast.Name) else ''
            if name in forbidden:raise ValueError('Forbidden model fitting/search call: '+name)
    for cell in nb.cells:
        if cell.cell_type=='code':cell.outputs=[];cell.execution_count=None
    temporary=None;execution_root=ROOT
    if args.isolated_review:
        from checkpoint18_review_bundle import verify_review_inputs
        verify_review_inputs(ROOT)
        review=json.loads((R/'checkpoint18_review_input_manifest.json').read_text())
        temporary=tempfile.TemporaryDirectory(prefix='checkpoint18_review_',dir='/tmp');execution_root=Path(temporary.name)
        for name in list(review['files'])+['results/ml/checkpoint18_review_input_manifest.json']:
            source=ROOT/name;target=execution_root/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
        if list(execution_root.rglob('*.zip')):raise AssertionError('Isolated review accidentally copied a raw archive')
        verify_review_inputs(execution_root)
    km=KernelManager(kernel_name='python3')
    km.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}']
    client=NotebookClient(nb,km=km,timeout=300,resources={'metadata':{'path':str(execution_root)}})
    began=time.monotonic()
    try:client.execute()
    finally:
        if km.has_kernel:km.shutdown_kernel(now=True)
    errors=[o for c in nb.cells if c.cell_type=='code' for o in c.get('outputs',[]) if o.output_type=='error']
    if errors:raise RuntimeError('Notebook contains execution errors')
    if not args.isolated_review:nbformat.write(nb,path)
    verify()
    record=dict(status='success',fresh_kernel=True,python_executable=sys.executable,
        code_cells_executed=sum(c.cell_type=='code' for c in nb.cells),error_outputs=len(errors),
        prohibited_ML_calls_in_notebook=0,ML_training_executed=False,DFT_jobs_launched=False,
        notebook_sha256=sha(path),finished_UTC=datetime.now(timezone.utc).isoformat(),
        full_historical_preservation_verified_externally=True,
        wall_seconds=time.monotonic()-began,
        scope='reads versioned preparation outputs and reruns fast synthetic physics; full raw regeneration is separate')
    if args.isolated_review:
        if sha(path)!=original_sha:raise AssertionError('Isolated review changed the original notebook')
        record.update(isolated_review=True,raw_archives_in_review_tree=0,
            review_runtime_inputs_verified=True,source_notebook_unchanged=True,
            review_input_manifest_sha256=sha(R/'checkpoint18_review_input_manifest.json'),
            limitation='kernel ran copied runtime inputs; original full preservation audited externally, not asserted inside isolated tree')
    output='checkpoint18_isolated_review_execution.json' if args.isolated_review else 'checkpoint18_notebook_execution.json'
    (R/output).write_text(json.dumps(record,indent=2)+'\n')
    if temporary is not None:temporary.cleanup()
    print(json.dumps(record,indent=2))


if __name__=='__main__':main()
