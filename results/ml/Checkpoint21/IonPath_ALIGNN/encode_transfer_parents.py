"""Bounded pilot parent encoder; published/random states are both frozen."""
from pathlib import Path
import sys,os,json,time
OUT=Path(__file__).resolve().parents[1];HERE=OUT/'IonPath_ALIGNN';ROOT=OUT.parents[2]
sys.dont_write_bytecode=True;os.environ['MPLCONFIGDIR']=str(HERE/'.mpl_cache');os.environ['XDG_CACHE_HOME']=str(HERE/'.cache');os.environ['DGL_DOWNLOAD_DIR']=str(HERE/'.cache');os.environ['DGLBACKEND']='pytorch';sys.path[:0]=[str(HERE),str(OUT)]
import torch,numpy as np
from extract_embeddings import run_model,graph_pair,atoms_from_input,load_encoder,ALIGNN
from preflight import verify,sha,log

def main():
    verify();start=time.monotonic();dest=HERE/'TransferPilot';request=json.loads((dest/'parent_encoder_requests_v1.json').read_text());model=load_encoder();torch.manual_seed(2101);random=ALIGNN(n_outputs=7,n_hidden=2);random.eval();values={}
    for p in random.parameters():p.requires_grad_(False)
    for n,r in enumerate(request['structures'],1):
        g,l=graph_pair(atoms_from_input(r['structure']));a=run_model(model,g,l);b=run_model(random,g,l)
        for name,value in [('nodes',a['node']),('global',a['global']),('random_nodes',b['node']),('random_global',b['global'])]:values[r['key']+'::'+name]=value
        if n%25==0:print('Transfer pilot parents',n,'/',len(request['structures']),flush=True)
    np.savez_compressed(dest/'parent_embeddings_v1.npz',**values);report=dict(status='complete',parents=len(request['structures']),seconds=time.monotonic()-start,backbone_supervised_updates=0,random_control_frozen=True,sha256=sha(dest/'parent_embeddings_v1.npz'))
    (dest/'parent_embedding_manifest.json').write_text(json.dumps(report,indent=2)+'\n');verify();log('pilot_parent_embeddings_complete',**report);print(report)
if __name__=='__main__':main()
