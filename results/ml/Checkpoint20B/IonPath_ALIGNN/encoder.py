"""Independent frozen bulk-MPT encoder, using the published DGL forward pass.

Run with this directory's isolated Python. No barrier-fine-tuned weights or target
energies are accepted. The graph adapter only adds a numerical kth-shell tie
tolerance; published edge multiplicity, features, line graph and forward remain.
"""
from pathlib import Path
from collections import defaultdict
import os,sys,json,hashlib,time,argparse
HERE=Path(__file__).resolve().parent
os.environ.setdefault('DGLBACKEND','pytorch')
os.environ.setdefault('MPLCONFIGDIR',str(HERE/'.mpl_cache'))
os.environ.setdefault('XDG_CACHE_HOME',str(HERE/'.cache'))
os.environ.setdefault('DGL_DOWNLOAD_DIR',str(HERE/'.dgl_cache'))
import numpy as np
import torch,dgl
from jarvis.core.atoms import Atoms
from jarvis.core.specie import get_node_attributes
sys.path[:0]=[str(HERE/'third_party/transfer-learning-material-properties/alignn-src'),str(HERE/'third_party/transfer-learning-material-properties/MULTI-PROPERTY/TRAINING-FILES/alignn_files')]
from alignn_multi import ALIGNN
from graphs_multi import Graph,build_undirected_edgedata,compute_bond_cosines
torch.set_num_threads(1);torch.manual_seed(404)
MODEL=None

def load_encoder():
    global MODEL
    if MODEL is None:
        compatibility=json.loads((HERE/'weight_compatibility.json').read_text());path=HERE/'weights/bulk_mpt_tensor_state.pt'
        if hashlib.sha256(path.read_bytes()).hexdigest()!=compatibility['tensor_state_sha256']:raise ValueError('Frozen bulk tensor-state checksum mismatch')
        model=ALIGNN(n_outputs=7,n_hidden=2)
        model.load_state_dict(torch.load(path,map_location='cpu',weights_only=True),strict=True)
        model.eval()
        for p in model.parameters():p.requires_grad_(False)
        MODEL=model
    return MODEL

def atoms_from_input(raw):
    if any(k in raw for k in ['migration_barrier_eV','energy_total_eV','forces_eV_per_angstrom','highest_energy_image_index']):raise ValueError('Target information is prohibited in encoder input')
    matrix=np.asarray(raw['lattice_mat'],float);coords=np.asarray(raw['coords'],float);elements=list(raw['elements'])
    if matrix.shape!=(3,3) or coords.shape!=(len(elements),3) or not np.isfinite(matrix).all() or not np.isfinite(coords).all() or abs(np.linalg.det(matrix))<1e-8:raise ValueError('Invalid periodic structure')
    if raw.get('cartesian',False):coords=coords@np.linalg.inv(matrix)
    # JARVIS neighbor search assumes unit-cell representatives. Canonicalize
    # before graph construction; independent integer image choices are gauge.
    coords=np.mod(coords,1.);coords[np.isclose(coords,1.,rtol=0,atol=1e-12)]=0.
    return Atoms(lattice_mat=matrix.tolist(),coords=coords.tolist(),elements=elements,cartesian=False)

def graph_pair(atoms,robust_ties=True):
    if not robust_ties:return Graph.atom_dgl_multigraph(atoms,cutoff=8.,max_neighbors=12,atom_features='cgcnn',use_canonize=False)
    radius=8.
    for attempt in range(6):
        neighbors=atoms.get_all_neighbors(r=radius)
        if min(map(len,neighbors))>=12:break
        radius=max(radius*2,max(atoms.lattice.abc))
    else:raise ValueError('Insufficient periodic neighbors after bounded search')
    edges=defaultdict(set)
    for index,near in enumerate(neighbors):
        near=sorted(near,key=lambda x:x[2]);threshold=near[11][2]
        for neighbor in near:
            if neighbor[2]<=threshold+1e-8:
                edges[(index,int(neighbor[1]))].add(tuple(int(v) for v in neighbor[3]))
    u,v,r=build_undirected_edgedata(atoms,edges)
    graph=dgl.graph((u,v),num_nodes=atoms.num_atoms)
    graph.ndata['atom_features']=torch.tensor(np.array([get_node_attributes(x,atom_features='cgcnn') for x in atoms.elements]),dtype=torch.float32)
    graph.edata['r']=r
    graph.ndata['V']=torch.full((atoms.num_atoms,),float(atoms.volume))
    graph.ndata['coords']=torch.tensor(atoms.cart_coords,dtype=torch.float32)
    line=graph.line_graph(shared=True);line.apply_edges(compute_bond_cosines)
    if not torch.isfinite(line.edata['h']).all():raise ValueError('Nonfinite angular graph features')
    return graph,line

def encode_structure(raw,mover,robust_ties=True):
    atoms=atoms_from_input(raw)
    if not isinstance(mover,int) or not 0<=mover<atoms.num_atoms:raise ValueError('Explicit mover index required')
    graph,line=graph_pair(atoms,robust_ties=robust_ties);model=load_encoder();captured={}
    def capture(module,args,output):captured['node']=args[1].detach().cpu().numpy().copy();captured['global']=output.detach().cpu().numpy().copy()
    handle=model.readout.register_forward_hook(capture)
    try:
        with torch.inference_mode():out=model((graph,line,torch.ones((1,7),dtype=torch.float32)))
    finally:handle.remove()
    global_features=captured['global'][0];local_features=captured['node'][mover]
    if global_features.shape!=(256,) or local_features.shape!=(256,) or not np.isfinite(global_features).all() or not np.isfinite(local_features).all():raise ValueError('Invalid pretrained features')
    return dict(global_features=global_features,local_features=local_features,raw_property_heads=out.detach().cpu().numpy()[0],nodes=graph.num_nodes(),edges=graph.num_edges(),line_edges=line.num_edges())

def endpoint_representation(initial,final):
    gi,gf=initial['global_features'],final['global_features'];li,lf=initial['local_features'],final['local_features']
    return np.concatenate([(gi+gf)/2,gf-gi,(li+lf)/2,lf-li])

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--input',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    if args.output.exists():raise FileExistsError('Refuse to overwrite frozen embeddings')
    request=json.loads(args.input.read_text());began=time.monotonic();values={};manifest=[]
    for i,row in enumerate(request['structures']):
        result=encode_structure(row['structure'],int(row['mover_index']))
        values[row['key']+'::global']=result['global_features'];values[row['key']+'::local']=result['local_features']
        manifest.append(dict(key=row['key'],nodes=result['nodes'],edges=result['edges'],line_edges=result['line_edges'],finite=True))
        if (i+1)%20==0:print('Frozen MPT structures:',i+1,'/',len(request['structures']),flush=True)
    np.savez_compressed(args.output,**values)
    (args.output.parent/(args.output.stem+'_manifest.json')).write_text(json.dumps(dict(status='complete',structures=manifest,seconds=time.monotonic()-began,
      barrier_supervised_encoder_updates=0,hidden_features=256,graph_policy='fractional coordinates wrapped before author kNN12 cutoff8Å; numerical kth-shell tie tolerance1e-8Å',
      property_head_units='raw pretraining output space; head order/scalers not independently verified, not interpreted as barriers',torch=torch.__version__,dgl=dgl.__version__,seed=404),indent=2)+'\n')

if __name__=='__main__':main()
