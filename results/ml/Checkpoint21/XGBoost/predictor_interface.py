"""Permanent independent XGBoost3 inference; no neural package is needed."""
from pathlib import Path
import sys,json,argparse
import numpy as np
OUT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(OUT),str(OUT/'XGBoost')]
from inference_inputs import physical_frame
from learning import predict_export

def predict(request,task='A'):
    frame,certificate=physical_frame(request,task);folder=OUT/'XGBoost'/('Task'+task)/'models';state=json.loads((folder/'xgboost_v1.state.json').read_text());required=state['transform']['names'];missing=[k for k in required if k not in frame or not np.isfinite(float(frame[k].iloc[0]))]
    if missing:raise ValueError('Required candidate features missing;no silent inference imputation: '+','.join(missing))
    value=float(predict_export(frame,folder,'xgboost_v1')[0]);return dict(task=task,prediction_eV=value,target='source-reported cathode Em' if task=='A' else 'LiTraj-like PBE full-profile energy range',family='XGBRegressor',feature_version='frozen_physics_v1;radius_v2 assessed separately',status='exploratory_not_design_qualified',negative_raw_prediction=value<0,uncertainty_calibrated=False,uses_target_DFT_path=False,barrier_is_not_conductivity=True,geometry=certificate)
def main():
    p=argparse.ArgumentParser();p.add_argument('--request',type=Path,required=True);p.add_argument('--task',choices=['A','B','C'],default='A');a=p.parse_args();print(json.dumps(predict(json.loads(a.request.read_text()),a.task),indent=2))
if __name__=='__main__':main()
