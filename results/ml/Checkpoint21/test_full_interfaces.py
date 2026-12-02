"""Raw independent endpoints -> descriptors/encoder -> A/B/C interfaces."""
from pathlib import Path
import sys,json,importlib.util
import numpy as np
import pandas as pd
OUT=Path(__file__).resolve().parent;sys.path[:0]=[str(OUT),str(OUT/'XGBoost'),str(OUT/'IonPath_ALIGNN')]
from preflight import verify,log
from inference_inputs import endpoint_embedding,physical_frame
from learning import predict_export

def module(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def main():
    verify();x=module('cp21_xgb_raw',OUT/'XGBoost/predictor_interface.py');n=module('cp21_nn_raw',OUT/'IonPath_ALIGNN/predictor_interface.py');r=json.loads((OUT/'Data/independent_endpoint_inputs_v1.json').read_text())['records'][0];meta=pd.read_csv(OUT/'Data/LiTraj_Path_Manifest.csv').set_index('source_record_id').loc[r['source_record_id']];req=dict(initial=r['initial'],final=r['final'],mover_index=0,mobile_ion='Li',specified_edge_vector_A=r['specified_edge_vector_A'],lattice_units='angstrom',final_endpoint_independently_available=True);result=[]
    for task in ['B','C']:
        q=dict(req)
        if task=='C':q.update(BVSE_input_eV=float(meta.em_bvse),BVSE_units='eV',BVSE_is_independently_computed=True,BVSE_same_structure_and_edge_verified=True,BVSE_input_contract='paired_independent_preconditioner_range')
        (OUT/'Tests'/('inference_request_'+task+'.json')).write_text(json.dumps(q,indent=2)+'\n');a=x.predict(q,task);z=endpoint_embedding(q,task);b=n.predict_from_embedding(z,task,q.get('BVSE_input_eV'));frame=pd.read_csv(OUT/'Data/LiTraj_Physics_Features_v1.csv');frame=frame[frame.source_record_id==r['source_record_id']];expected=float(predict_export(frame,OUT/'XGBoost'/('Task'+task)/'models','xgboost_v1')[0]);assert abs(a['prediction_eV']-expected)<1e-6
        requests=json.loads((OUT/'IonPath_ALIGNN/encoder_requests_v1.json').read_text());p=next(p for p in requests['paths'] if p['source_record_id']==r['source_record_id']);raw=np.load(OUT/'IonPath_ALIGNN/frozen_migration_embeddings_v1.npz');gi,gf=raw[p['initial_key']+'::global'],raw[p['final_key']+'::global'];li,lf=raw[p['initial_key']+'::local'],raw[p['final_key']+'::local'];reference=np.r_[(gi+gf)/2,abs(gf-gi),(li+lf)/2,abs(lf-li)][None,:];assert np.allclose(z,reference,atol=2e-5,rtol=1e-5);expected_nn=n.predict_from_embedding(reference,task,q.get('BVSE_input_eV'));assert abs(b-expected_nn)<1e-5;result.append(dict(task=task,source_record_id=r['source_record_id'],raw_XGB_prediction_eV=a['prediction_eV'],raw_neural_prediction_eV=b,source_features_replayed=True,frozen_encoder_replayed=True))
    report=dict(status='passed',checks=result,all_previous_files_preserved=True);(OUT/'Tests/full_BC_interface_tests_v1.json').write_text(json.dumps(report,indent=2)+'\n');verify();log('full_BC_prediction_interfaces_verified',**report);print(report)
if __name__=='__main__':main()
