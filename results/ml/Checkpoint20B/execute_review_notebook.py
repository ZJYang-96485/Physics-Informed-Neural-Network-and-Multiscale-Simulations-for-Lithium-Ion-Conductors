"""Fresh-kernel execution of the read-only analysis notebook."""
from pathlib import Path
import json,sys,os,time
import nbformat
from nbclient import NotebookClient
OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT))
from preflight import verify,log,sha

def main():
    verify();path=OUT/'Checkpoint20B_Integrated_Analysis.ipynb';book=nbformat.read(path,as_version=4)
    if any(c.get('execution_count') is not None for c in book.cells if c.cell_type=='code'):raise FileExistsError('Executed notebook already present')
    env=dict(os.environ,PATH=str(Path(sys.executable).parent)+os.pathsep+os.environ.get('PATH',''),IPYTHONDIR=str(OUT/'.ipython'),JUPYTER_RUNTIME_DIR=str(OUT/'.jupyter_runtime'),MPLCONFIGDIR=str(OUT/'.mpl_cache'),XDG_CACHE_HOME=str(OUT/'.cache'))
    started=time.monotonic();client=NotebookClient(book,timeout=90,kernel_name='python3',allow_errors=False)
    client.execute(cwd=str(OUT),env=env);nbformat.validate(book)
    code=[c for c in book.cells if c.cell_type=='code'];errors=[o for c in code for o in c.get('outputs',[]) if o.output_type=='error']
    if errors or any(c.execution_count is None for c in code):raise RuntimeError('Notebook execution incomplete')
    nbformat.write(book,path);result=dict(status='passed',fresh_kernel=True,model_training_executed=False,code_cells=len(code),errors=0,seconds=time.monotonic()-started,notebook_sha256=sha(path))
    (OUT/'Tests/notebook_execution.json').write_text(json.dumps(result,indent=2)+'\n');log('review_notebook_executed',command=' '.join(sys.argv),**result);verify();print(json.dumps(result,indent=2))

if __name__=='__main__':main()
