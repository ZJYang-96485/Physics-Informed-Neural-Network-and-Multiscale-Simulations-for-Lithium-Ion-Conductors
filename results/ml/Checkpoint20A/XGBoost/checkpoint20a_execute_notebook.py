"""Fresh-kernel execution of the new CP20A notebook only, without fitting."""
from pathlib import Path
import ast,json,os,sys,time
from datetime import datetime,timezone
os.environ.setdefault('IPYTHONDIR','/tmp/checkpoint20a_ipython')
os.environ.setdefault('JUPYTER_RUNTIME_DIR','/tmp/checkpoint20a_jupyter_runtime')
import nbformat
from nbclient import NotebookClient
from jupyter_client import KernelManager
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3];sys.path.insert(0,str(HERE))
from checkpoint20a_preflight import verify,sha

def main():
    verify();path=ROOT/'Checkpoint20A_XGBoost_Investigation.ipynb';nb=nbformat.read(path,as_version=4)
    for cell in nb.cells:
        if cell.cell_type!='code':continue
        for node in ast.walk(ast.parse(cell.source)):
            if isinstance(node,ast.Call):
                f=node.func;name=f.attr if isinstance(f,ast.Attribute) else f.id if isinstance(f,ast.Name) else ''
                if name in {'fit','fit_transform','train','update','partial_fit'}:raise ValueError('Unexpected training/mutation call')
        cell.outputs=[];cell.execution_count=None
    began=time.monotonic();km=KernelManager(kernel_name='python3');km.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}']
    try:NotebookClient(nb,km=km,timeout=180,resources={'metadata':{'path':str(ROOT)}}).execute()
    finally:
        if km.has_kernel:km.shutdown_kernel(now=True)
    errors=[o for c in nb.cells if c.cell_type=='code' for o in c.outputs if o.output_type=='error']
    if errors:raise RuntimeError('Notebook errors')
    nbformat.write(nb,path);verify()
    result=dict(status='passed',fresh_kernel=True,code_cells=sum(c.cell_type=='code' for c in nb.cells),errors=0,new_model_fits=0,
      notebook_sha256=sha(path),python=sys.executable,wall_seconds=time.monotonic()-began,finished_UTC=datetime.now(timezone.utc).isoformat())
    (HERE/'Checkpoint20A_XGB_Notebook_Execution.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

if __name__=='__main__':main()
