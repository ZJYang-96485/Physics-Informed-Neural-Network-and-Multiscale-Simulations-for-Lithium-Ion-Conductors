"""Execute the22B review notebook with local caches and the existing .venv."""
import sys,os,json,time
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;runtime=OUT/'runtime';runtime.mkdir(exist_ok=True)
for var,sub in [('MPLCONFIGDIR','matplotlib'),('XDG_CACHE_HOME','cache'),('IPYTHONDIR','ipython'),('JUPYTER_RUNTIME_DIR','jupyter')]:
    p=runtime/sub;p.mkdir(exist_ok=True);os.environ[var]=str(p)
os.environ.update(JUPYTER_PATH=str(runtime),PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
k=runtime/'kernels/cp22b';k.mkdir(parents=True,exist_ok=True);(k/'kernel.json').write_text(json.dumps({'argv':[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}'],'display_name':'Python (project .venv)','language':'python'}))
import nbformat
from nbclient import NotebookClient
nb=nbformat.read(OUT/'Checkpoint22B_Physics_Feasibility.ipynb',as_version=4);start=time.monotonic();NotebookClient(nb,timeout=180,kernel_name='cp22b',resources={'metadata':{'path':str(OUT)}}).execute();nbformat.validate(nb);nbformat.write(nb,OUT/'Checkpoint22B_Physics_Feasibility.ipynb')
cells=[c for c in nb.cells if c.cell_type=='code'];errors=[o for c in cells for o in c.outputs if o.output_type=='error'];assert not errors and all(c.execution_count for c in cells)
(OUT/'notebook_execution.json').write_text(json.dumps(dict(executed_code_cells=len(cells),errors=len(errors),seconds=time.monotonic()-start,calculation_mode='reviews saved physical results;does not rerun69case pilot',interpreter=sys.executable),indent=2)+'\n');print('Executed',len(cells),'code cells without errors')
