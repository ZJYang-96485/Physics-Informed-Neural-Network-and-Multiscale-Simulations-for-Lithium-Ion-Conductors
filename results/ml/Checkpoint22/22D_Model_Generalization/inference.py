"""Independent research interfaces;raw target outputs and unmatched BVSE rejected."""
import sys,json,os,tempfile,subprocess,argparse
from pathlib import Path
sys.dont_write_bytecode=True
from preflight import OUT,ROOT,CP21
sys.path[:0]=[str(CP21),str(CP21/'XGBoost')]
import numpy as np,pandas as pd
from feature_rules import add_symmetry
from inference_inputs import physical_frame,validate

def encode_request(request,task):
    a,b,mover,vector=validate(request,task)
    from src.transport.checkpoint18_geometry import certified_batch_image_search
    midpoint=a.cart_coords[mover]+np.asarray(vector)/2;structures=[]
    for key,s in [('initial',a),('final',b)]:
        v,_,proof=certified_batch_image_search(s.lattice.matrix,(s.cart_coords-midpoint)@np.linalg.inv(s.lattice.matrix));assert proof['certified_complete']
        distance=np.linalg.norm(v,axis=1);host=np.array([i for i in range(len(s)) if i!=mover]);order=host[np.argsort(distance[host],kind='stable')];threshold=distance[order[min(11,len(order)-1)]];bank=host[distance[host]<=threshold+1e-8]
        if len(bank)>32:bank=np.array([],int)
        structures.append(dict(key=key,structure=request[key],mover_index=mover,bank_indices=bank.tolist(),bank_distances_A=distance[bank].tolist()))
    runtime=OUT/'runtime/inference';runtime.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=runtime) as name:
        folder=Path(name);(folder/'input.json').write_text(json.dumps(dict(structures=structures)))
        env=os.environ.copy();env.update(PYTHONDONTWRITEBYTECODE='1',MPLCONFIGDIR=str(OUT/'runtime/encoder_cache'),XDG_CACHE_HOME=str(OUT/'runtime/encoder_cache'),DGL_DOWNLOAD_DIR=str(OUT/'runtime/encoder_cache'))
        subprocess.run([str(ROOT/'results/ml/Checkpoint20B/IonPath_ALIGNN/.venv/bin/python'),str(OUT/'encode_candidate.py'),'--input',str(folder/'input.json'),'--output',str(folder/'arrays.npz')],check=True,capture_output=True,text=True,env=env,timeout=120)
        with np.load(folder/'arrays.npz') as r:
            g0,g1=r['initial::global'],r['final::global'];h0,h1=r['initial::local'],r['final::local'];z=np.r_[(g0+g1)/2,abs(g1-g0),(h0+h1)/2,abs(h1-h0)][None,:]
            arrays={'combined':z}
            for k in ['bank','bank_distance','bank_mask']:arrays[k]=np.concatenate([r['initial::'+k],r['final::'+k]],axis=0)[None,:]
    return arrays

def scale(x,state):return (x-np.array(state['mean']))/np.array(state['scale'])
def project(x,state,prefix=''):
    if prefix:return scale((scale(x,state['node_scaler'])-np.array(state['node_pca_mean']))@np.array(state['node_pca_components']).T,state['node_pc_scale'])
    return scale((scale(x,state['scaler'])-np.array(state['pca_mean']))@np.array(state['pca_components']).T,state['pc_scale'])

def neural_from_features(frame,arrays,folder):
    import torch
    sys.path.insert(0,str(CP21/'IonPath_ALIGNN'))
    from heads import Head
    state=json.loads((folder/'readout_v1.json').read_text());tr=state['transform'];names=tr['phys_names']
    if any(k not in frame or not np.isfinite(frame[k].to_numpy(float)).all() for k in names):raise ValueError('Required independent physical inputs missing;no silent inference imputation')
    z=np.asarray(arrays['combined']);assert z.shape==(len(frame),1024) and np.isfinite(z).all()
    p=frame[names].to_numpy(float);p=scale(p,tr['phys_scaler']) if names else p
    batch=dict(z=torch.tensor(project(z,tr),dtype=torch.float32),p=torch.tensor(p,dtype=torch.float32))
    if tr['virtual']:
        raw=np.asarray(arrays['bank']);mask=np.asarray(arrays['bank_mask']);distance=np.asarray(arrays['bank_distance'])
        if raw.shape!=(len(frame),64,256) or mask.shape!=(len(frame),64) or not mask.any(1).all():raise ValueError('Verified nonempty real-node bank required')
        nodes=project(raw.reshape(-1,256),tr,'node').reshape(len(frame),64,-1);rbf=np.exp(-(distance[:,:,None]-np.linspace(0,8,8))**2/2)
        batch.update(bank=torch.tensor(np.concatenate([nodes,rbf],axis=-1),dtype=torch.float32),mask=torch.tensor(mask,dtype=torch.bool))
    if 'weight_file' in state:
        weights=torch.load(folder/state['weight_file'],map_location='cpu',weights_only=True);model=Head(**weights['spec']);model.load_state_dict(weights['state_dict'],strict=True);model.eval()
        with torch.no_grad():return model(batch).numpy().astype(float)
    return torch.cat([batch['z'],batch['p']],1).numpy()@np.array(state['coefficients'])+state['intercept']

def predict_features(frame,task='B',family='XGBoost',arrays=None,folder=None):
    if task not in ['B','C']:raise ValueError('New22D interfaces are LiTrajB/C only;TaskA remains the original separate exploratory interface')
    folder=Path(folder) if folder else OUT/'models'/('Task'+task)/family;frame=add_symmetry(frame)
    if family=='XGBoost':
        from learning import predict_export
        state=json.loads((folder/'model.state.json').read_text());required=state['transform']['names']
        if any(k not in frame or not np.isfinite(frame[k].to_numpy(float)).all() for k in required):raise ValueError('Required pre-target inputs missing;no silent inference imputation')
        return predict_export(frame,folder,'model')
    if family=='AIGINN':return neural_from_features(frame,arrays,folder)
    raise ValueError('Choose independent XGBoost or AIGINN')

def predict(request,task='B',family='XGBoost',arrays=None):
    frame,certificate=physical_frame(request,task)
    if family=='AIGINN' and arrays is None:arrays=encode_request(request,task)
    values=predict_features(frame,task,family,arrays)
    return dict(task=task,family=family,prediction_eV=float(values[0]),target='original PBE DFT profile energy range;not automatically directional activation barrier',status='exploratory all-data inner-selected research refit;not an OOF score',negative_prediction_retained=bool(values[0]<0),uses_target_DFT_path=False,uses_microstructure_data=False,backbone_updated=False,uncertainty_calibrated_for_this_candidate=False,not_mobility_or_conductivity=True,geometry=certificate)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--request',type=Path,required=True);parser.add_argument('--task',choices=['B','C'],default='B');parser.add_argument('--family',choices=['XGBoost','AIGINN'],default='XGBoost');a=parser.parse_args();print(json.dumps(predict(json.loads(a.request.read_text()),a.task,a.family),indent=2))
