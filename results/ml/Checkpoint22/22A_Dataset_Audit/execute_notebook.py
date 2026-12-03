"""Execute CP22A audit in the existing .venv with checkpoint-local caches."""
from pathlib import Path
import os,sys,json,time
OUT=Path(__file__).resolve().parent
runtime=OUT/'runtime';runtime.mkdir(exist_ok=True)
for var,sub in [('MPLCONFIGDIR','matplotlib'),('XDG_CACHE_HOME','cache'),('IPYTHONDIR','ipython'),('JUPYTER_RUNTIME_DIR','jupyter')]:
    path=runtime/sub;path.mkdir(exist_ok=True);os.environ[var]=str(path)
os.environ['JUPYTER_PATH']=str(runtime)
kernel=runtime/'kernels/cp22a';kernel.mkdir(parents=True,exist_ok=True)
(kernel/'kernel.json').write_text(json.dumps({'argv':[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}'],'display_name':'Python (project .venv)','language':'python'}))
import nbformat
from nbclient import NotebookClient
nb=nbformat.read(OUT/'Checkpoint22A_Dataset_Audit.ipynb',as_version=4);start=time.monotonic()
NotebookClient(nb,timeout=180,kernel_name='cp22a',resources={'metadata':{'path':str(OUT)}}).execute()
nbformat.validate(nb);nbformat.write(nb,OUT/'Checkpoint22A_Dataset_Audit.ipynb')
cells=[c for c in nb.cells if c.cell_type=='code'];errors=[o for c in cells for o in c.outputs if o.output_type=='error']
assert not errors and all(c.execution_count for c in cells)
(OUT/'notebook_execution.json').write_text(json.dumps(dict(executed_code_cells=len(cells),errors=len(errors),seconds=time.monotonic()-start,interpreter=sys.executable),indent=2)+'\n')
print('Executed',len(cells),'code cells without errors')
