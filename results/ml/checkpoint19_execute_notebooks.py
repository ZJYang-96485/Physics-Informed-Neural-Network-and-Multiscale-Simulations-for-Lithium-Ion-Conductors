"""Execute both CP19 notebooks in separate fresh project kernels; no fitting."""
from pathlib import Path
import ast
import hashlib
import json
import os
import sys
import time
from datetime import datetime,timezone
os.environ.setdefault('IPYTHONDIR','/tmp/checkpoint19_ipython')
os.environ.setdefault('JUPYTER_RUNTIME_DIR','/tmp/checkpoint19_jupyter_runtime')
os.environ.setdefault('MPLCONFIGDIR','/tmp/checkpoint17_mpl')
import nbformat
from nbclient import NotebookClient
from jupyter_client import KernelManager
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path.insert(0,str(R))
from checkpoint19_preflight import verify,sha

def main():
    verify();records=[]
    pinned={str(p.relative_to(ROOT)):sha(p) for p in list(R.glob('checkpoint19_*.csv'))+
        [R/'checkpoint19_final_xgboost.json',R/'checkpoint19_prediction_schema.json']}
    for name in ['XGBoost_Highlights.ipynb','XGBoost_Appendix.ipynb']:
        path=ROOT/name;nb=nbformat.read(path,as_version=4)
        for cell in nb.cells:
            if cell.cell_type!='code':continue
            for node in ast.walk(ast.parse(cell.source)):
                if isinstance(node,ast.Call):
                    f=node.func;called=f.attr if isinstance(f,ast.Attribute) else f.id if isinstance(f,ast.Name) else ''
                    if called in {'fit','fit_transform','partial_fit','train','GridSearchCV','RandomizedSearchCV'}:
                        raise ValueError('Presentation notebook contains a fitting call: '+called)
            cell.outputs=[];cell.execution_count=None
        km=KernelManager(kernel_name='python3')
        km.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}']
        client=NotebookClient(nb,km=km,timeout=300,resources={'metadata':{'path':str(ROOT)}})
        began=time.monotonic()
        try:client.execute()
        finally:
            if km.has_kernel:km.shutdown_kernel(now=True)
        errors=[o for c in nb.cells if c.cell_type=='code' for o in c.get('outputs',[]) if o.output_type=='error']
        if errors:raise RuntimeError(name+' contains errors')
        nbformat.write(nb,path)
        row=dict(notebook=name,status='success',fresh_kernel=True,python=sys.executable,
            code_cells=sum(c.cell_type=='code' for c in nb.cells),error_outputs=0,
            model_fit_calls=0,seconds=time.monotonic()-began,sha256=sha(path),
            finished_UTC=datetime.now(timezone.utc).isoformat())
        records.append(row);print(json.dumps(row),flush=True)
    for name,digest in pinned.items():
        if sha(ROOT/name)!=digest:raise RuntimeError('Notebook changed an experiment artifact: '+name)
    verify()
    result=dict(status='passed',notebooks=records,experiment_artifacts_unchanged=True,
       frozen_history_verified=True,executor_sha256=sha(Path(__file__)))
    (R/'checkpoint19_notebook_execution.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':main()
