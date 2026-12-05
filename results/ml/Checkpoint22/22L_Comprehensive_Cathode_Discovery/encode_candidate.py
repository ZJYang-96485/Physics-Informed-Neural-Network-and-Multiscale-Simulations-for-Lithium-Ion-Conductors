"""Existing published frozen ALIGNN graph/forward code;new22D-only runtime."""
import os,sys,json,argparse
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3]
for variable in ['MPLCONFIGDIR','XDG_CACHE_HOME','DGL_DOWNLOAD_DIR']:os.environ[variable]=str(OUT/'runtime/encoder_cache')
os.environ.update(DGLBACKEND='pytorch',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
sys.path.insert(0,str(ROOT/'results/ml/Checkpoint20B/IonPath_ALIGNN'))
import numpy as np,torch
from encoder import load_encoder,graph_pair,atoms_from_input

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--input',required=True);parser.add_argument('--output',required=True);a=parser.parse_args();request=json.loads(Path(a.input).read_text());model=load_encoder();values={}
    for row in request['structures']:
        graph,line=graph_pair(atoms_from_input(row['structure']));captured={}
        def hook(module,args,output):captured.update(node=args[1].detach().cpu().numpy().copy(),global_value=output.detach().cpu().numpy()[0].copy())
        handle=model.readout.register_forward_hook(hook)
        try:
            with torch.inference_mode():model((graph,line,torch.ones((1,7),dtype=torch.float32)))
        finally:handle.remove()
        key=row['key'];nodes=captured['node'];bank=np.zeros((32,256),np.float32);distance=np.zeros(32,np.float32);mask=np.zeros(32,bool);indices=row['bank_indices'];n=len(indices)
        if n:bank[:n]=nodes[indices];distance[:n]=row['bank_distances_A'];mask[:n]=True
        values.update({key+'::global':captured['global_value'],key+'::local':nodes[row['mover_index']],key+'::bank':bank,key+'::bank_distance':distance,key+'::bank_mask':mask})
    np.savez(a.output,**values)
if __name__=='__main__':main()
