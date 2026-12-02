"""Permanent independent frozen-ALIGNN plus trained neural readout inference."""
from pathlib import Path
import sys,json,argparse
import numpy as np
import pandas as pd
import torch
OUT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(OUT),str(OUT/'IonPath_ALIGNN')]
from inference_inputs import validate,endpoint_embedding
from heads import Head

def transform_saved(z,frame,state):
    x=(np.asarray(z,float)-np.array(state['scaler']['mean']))/np.array(state['scaler']['scale']);x=(x-np.array(state['pca_mean']))@np.array(state['pca_components']).T;x=(x-np.array(state['pc_scale']['mean']))/np.array(state['pc_scale']['scale']);names=state['phys_names'];p=frame[names].to_numpy(float)
    if names:p=(p-np.array(state['phys_scaler']['mean']))/np.array(state['phys_scaler']['scale'])
    return dict(z=torch.tensor(x,dtype=torch.float32),p=torch.tensor(p,dtype=torch.float32))

def predict_from_embedding(z,task='A',BVSE_input_eV=None,folder=None):
    if np.asarray(z).shape!=(1,1024) or not np.isfinite(z).all():raise ValueError('Finite1024-component task-compatible endpoint representation required')
    folder=Path(folder) if folder else OUT/'IonPath_ALIGNN'/('Task'+task)/'models';state=json.loads((folder/'readout_v1.json').read_text());frame=pd.DataFrame([dict(BVSE_input_eV=BVSE_input_eV)]);b=transform_saved(z,frame,state['transform'])
    if not all(torch.isfinite(v).all() for v in b.values()):raise ValueError('Nonfinite inference feature')
    if 'weight_file' in state:
        weights=torch.load(folder/state['weight_file'],map_location='cpu',weights_only=True);model=Head(**weights['spec']);model.load_state_dict(weights['state_dict'],strict=True);model.eval()
        with torch.no_grad():value=float(model(b)[0])
    else:value=float(torch.cat([b['z'],b['p']],1).numpy()@np.array(state['coefficients'])+state['intercept'])
    return value

def predict(request,task='A'):
    validate(request,task);z=endpoint_embedding(request,task);value=predict_from_embedding(z,task,request.get('BVSE_input_eV'));return dict(task=task,prediction_eV=value,family='frozen bulk ALIGNN plus trained Regularized_MLP',target='source-reported cathode Em' if task=='A' else 'LiTraj-like PBE full-profile energy range',status='exploratory_not_design_qualified',negative_raw_prediction=value<0,uncertainty_calibrated=False,backbone_changed=False,uses_XGBoost=False,uses_target_DFT_path=False,limitation='N1 endpoint view does not distinguish every different periodic winding with identical wrapped endpoints;N2 evaluates explicit edge conditioning separately')
def main():
    p=argparse.ArgumentParser();p.add_argument('--request',type=Path,required=True);p.add_argument('--task',choices=['A','B','C'],default='A');a=p.parse_args();print(json.dumps(predict(json.loads(a.request.read_text()),a.task),indent=2))
if __name__=='__main__':main()
