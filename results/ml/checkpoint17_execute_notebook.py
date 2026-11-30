"""Execute CP17 from a fresh project-Python kernel, then refresh output hashes."""
import hashlib,json,subprocess,sys
from pathlib import Path
import nbformat
from nbclient import NotebookClient
from jupyter_client import KernelManager

ROOT=Path(__file__).resolve().parents[2]
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    path=ROOT/'Ionic_Mobility_XGBoost.ipynb'
    nb=nbformat.read(path,as_version=4)
    km=KernelManager(kernel_name='python3')
    km.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}']
    client=NotebookClient(nb,km=km,timeout=300,resources={'metadata':{'path':str(ROOT)}})
    try:
        client.execute()
    finally:
        if km.has_kernel: km.shutdown_kernel(now=True)
    errors=[o for c in nb.cells if c.cell_type=='code' for o in c.get('outputs',[]) if o.output_type=='error']
    if errors: raise RuntimeError('Notebook contains error outputs')
    nbformat.write(nb,path)
    tests=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests/transport','-v'],cwd=ROOT,capture_output=True,text=True)
    if tests.returncode: raise RuntimeError(tests.stdout+tests.stderr)
    manifest_path=ROOT/'results/ml/checkpoint17_run_manifest.json'
    manifest=json.loads(manifest_path.read_text())
    for p,old in manifest['frozen_input_hashes'].items():
        if digest(ROOT/p)!=old: raise RuntimeError('Frozen input changed: '+p)
    manifest['notebook_execution']={'status':'success','fresh_kernel':True,'python_executable':sys.executable,
        'code_cells_executed':sum(c.cell_type=='code' for c in nb.cells),'error_outputs':len(errors)}
    manifest['physics_tests']={'status':'success','summary':tests.stderr[-350:]}
    for folder in ['src/transport','tests/transport','references']:
        for p in (ROOT/folder).rglob('*'):
            if p.is_file() and '__pycache__' not in str(p): manifest['output_hashes'][str(p.relative_to(ROOT))]=digest(p)
    for key in list(manifest['output_hashes']):
        p=ROOT/key
        if p.exists(): manifest['output_hashes'][key]=digest(p)
    manifest_path.write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    print('Notebook executed successfully:',manifest['notebook_execution'])
    print(tests.stderr[-350:])

if __name__=='__main__': main()
