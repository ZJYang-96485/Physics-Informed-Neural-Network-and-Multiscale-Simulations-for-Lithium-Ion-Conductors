"""Frozen bulk/random MPT encoders; migration-local and virtual query readouts.

Execute with the preserved CP20B isolated CPU interpreter, without installing
into or modifying that environment. Published weights are read-only.
"""
from pathlib import Path
import sys,os,json,time,hashlib,resource
HERE=Path(__file__).resolve().parent;OUT=HERE.parent;ROOT=OUT.parents[2]
os.environ['MPLCONFIGDIR']=str(HERE/'.mpl_cache');os.environ['XDG_CACHE_HOME']=str(HERE/'.cache');os.environ['DGL_DOWNLOAD_DIR']=str(HERE/'.cache');os.environ['DGLBACKEND']='pytorch'
sys.dont_write_bytecode=True;sys.path[:0]=[str(ROOT/'results/ml/Checkpoint20B/IonPath_ALIGNN'),str(OUT)]
import numpy as np
import torch
from encoder import graph_pair,atoms_from_input,load_encoder,ALIGNN
from preflight import verify,log,sha

def run_model(model,graph,line):
    captured={}
    def hook(module,args,output):captured['node']=args[1].detach().cpu().numpy().copy();captured['global']=output.detach().cpu().numpy()[0].copy()
    handle=model.readout.register_forward_hook(hook)
    try:
        with torch.inference_mode():model((graph,line,torch.ones((1,7),dtype=torch.float32)))
    finally:handle.remove()
    return captured

def main():
    verify();destination=HERE/'frozen_migration_embeddings_v1.npz'
    if destination.exists():raise FileExistsError('Preserve frozen encodings')
    request=json.loads((HERE/'encoder_requests_v1.json').read_text());model=load_encoder();torch.manual_seed(2101);random=ALIGNN(n_outputs=7,n_hidden=2);random.eval()
    for p in random.parameters():p.requires_grad_(False)
    values={};records=[];started=time.monotonic()
    for n,row in enumerate(request['structures'],1):
        graph,line=graph_pair(atoms_from_input(row['structure']));result=run_model(model,graph,line);control=run_model(random,graph,line)
        nodes=result['node'];weight=np.array(row['virtual_midpoint_weights'],dtype=np.float32);bank=np.array(row['bank_indices'],int);distance=np.zeros(32,np.float32);mask=np.zeros(32,bool);bank_values=np.zeros((32,256),np.float32)
        if len(bank):
            bank_values[:len(bank)]=nodes[bank];distance[:len(bank)]=row['bank_distances_A'];mask[:len(bank)]=True
        key=row['key'];values[key+'::global']=result['global'];values[key+'::local']=nodes[int(row['mover_index'])];values[key+'::midpoint']=weight@nodes
        values[key+'::bank']=bank_values;values[key+'::bank_distance']=distance;values[key+'::bank_mask']=mask
        values[key+'::random_global']=control['global'];values[key+'::random_local']=control['node'][int(row['mover_index'])]
        if any(not np.isfinite(v).all() for k,v in values.items() if k.startswith(key+'::')):raise ValueError('Nonfinite frozen representation')
        records.append(dict(key=key,nodes=graph.num_nodes(),edges=graph.num_edges(),line_edges=line.num_edges(),bank_count=len(bank),finite=True))
        if n%100==0:
            print('Frozen bulk/random endpoint encodings',n,'/',len(request['structures']),'seconds',round(time.monotonic()-started,1),flush=True)
            (HERE/'embedding_progress.json').write_text(json.dumps(dict(completed=n,total=len(request['structures']),seconds=time.monotonic()-started))+'\n')
    np.savez_compressed(destination,**values)
    compatibility=json.loads((ROOT/'results/ml/Checkpoint20B/IonPath_ALIGNN/weight_compatibility.json').read_text())
    report=dict(status='complete',paths=len(request['paths']),structures=len(records),seconds=time.monotonic()-started,peak_RSS_MiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024**2,
      encoder='exact verified bulk MPT;frozen,eval mode',random_control='same architecture random initialization seed2101;frozen,eval mode',barrier_supervised_backbone_updates=0,
      virtual_query_is_chemical_atom=False,geometry_labels_used=False,source_tensor_sha256=compatibility['tensor_state_sha256'],embeddings_sha256=sha(destination),request_sha256=sha(HERE/'encoder_requests_v1.json'),records=records)
    (HERE/'embedding_manifest_v1.json').write_text(json.dumps(report,indent=2)+'\n')
    (HERE/'weight_compatibility.json').write_text(json.dumps(dict(status='strict_frozen_bulk_state_reused',original_compatibility_sha256=sha(ROOT/'results/ml/Checkpoint20B/IonPath_ALIGNN/weight_compatibility.json'),tensor_state_sha256=compatibility['tensor_state_sha256'],original_weights_modified=False,random_seed=2101,torch=torch.__version__),indent=2)+'\n')
    log('migration_embeddings_extracted',command=' '.join(sys.argv),**{k:v for k,v in report.items() if k!='records'});verify();print(json.dumps({k:v for k,v in report.items() if k!='records'},indent=2))

if __name__=='__main__':main()
