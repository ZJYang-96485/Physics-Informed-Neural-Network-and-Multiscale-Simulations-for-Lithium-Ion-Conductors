"""Execute the result-review notebook in a fresh CP21-scoped kernel."""
from pathlib import Path
import os,sys,json,time
OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT));os.environ['IPYTHONDIR']=str(OUT/'.ipython');os.environ['JUPYTER_RUNTIME_DIR']=str(OUT/'.jupyter_runtime');os.environ['MPLCONFIGDIR']=str(OUT/'.mpl_cache');os.environ['JUPYTER_PATH']=str(OUT/'.jupyter')
from preflight import verify,log,sha
import nbformat
from nbclient import NotebookClient
def main():
    verify();start=time.monotonic();kernel=OUT/'.jupyter/kernels/python3';kernel.mkdir(exist_ok=True,parents=True);(kernel/'kernel.json').write_text(json.dumps(dict(argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}'],display_name='CP21 isolated main Python',language='python'))+'\n');path=OUT/'Checkpoint21_Integrated_Analysis.ipynb';nb=nbformat.read(path,as_version=4);client=NotebookClient(nb,timeout=180,kernel_name='python3',resources={'metadata':{'path':str(OUT)}});client.execute();nbformat.validate(nb);nbformat.write(nb,path);report=dict(status='passed',code_cells=sum(c.cell_type=='code' for c in nb.cells),seconds=time.monotonic()-start,errors=[o for c in nb.cells if c.cell_type=='code' for o in c.outputs if o.output_type=='error'],fresh_kernel=True,python=sys.executable,notebook_sha256=sha(path));assert not report['errors'];(OUT/'Tests/notebook_execution_test.json').write_text(json.dumps(report,indent=2)+'\n');verify();log('fresh_notebook_executed',**report);print(report)
if __name__=='__main__':main()
