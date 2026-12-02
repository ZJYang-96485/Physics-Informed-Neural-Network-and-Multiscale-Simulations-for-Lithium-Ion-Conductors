"""Neural/ensemble isolation,attention invariance and inference replay tests."""
from pathlib import Path
import sys,json,time,copy,importlib.util
import numpy as np
import pandas as pd
import torch
OUT=Path(__file__).resolve().parent;sys.path[:0]=[str(OUT),str(OUT/'XGBoost'),str(OUT/'IonPath_ALIGNN')]
from preflight import sha,verify,log
from learning import metrics
from readouts import Head,load_population
from inference_inputs import validate

def main():
    start=time.monotonic();checks=[]
    def check(name,fn):
        try:detail=fn();checks.append(dict(name=name,status='passed',detail=detail))
        except Exception as e:checks.append(dict(name=name,status='failed',detail=repr(e)))
    splits=pd.read_csv(OUT/'Data/Validation_Split_Manifest_v1.csv')
    for task in 'ABC':
        data=pd.read_csv(OUT/'Data'/('Cathode_Physics_Features_v1.csv' if task=='A' else 'LiTraj_Physics_Features_v1.csv')).set_index('source_record_id');data['structure_equivalence_group']=data.structure_group;population=splits[(splits.task_population==('A_cathode61' if task=='A' else 'LiTraj1681'))&(splits.inner_kind!='fixed_control_only')]
        def fit_isolation():
            fits=json.loads((OUT/'IonPath_ALIGNN'/('Task'+task)/'fit_lineage.json').read_text())
            for s in population.itertuples():
                training=set(s.train_ids.split(';'));test=set(s.test_ids.split(';'));prefix=task+':'+s.validation+':'+s.split_id+':'
                for r in [r for r in fits if r['context'].startswith(prefix)]:
                    assert set(r['training_ids'])==training;assert set(r['transformation_fit_ids'])==training;assert not set(r['training_ids'])&test;assert not r['outer_targets_used']
                    if 'epoch_selection_train_ids' in r:
                        a,b=set(r['epoch_selection_train_ids']),set(r['epoch_selection_validation_ids']);assert a|b==training and not a&b;assert not set(data.loc[list(a),s.group_field])&set(data.loc[list(b),s.group_field]);assert 20<=r['selected_epochs']<=200
            return dict(verified_neural_fit_calls=len(fits),outer_splits=len(population))
        check(task+'_neural_PCA_epoch_and_group_isolation',fit_isolation)
        def replay():
            for directory,comparison in [('IonPath_ALIGNN','neural_model_comparison.csv'),('Hybrid','hybrid_model_comparison.csv')]:
                folder=OUT/directory/('Task'+task);p=pd.read_csv(folder/'fold_predictions.csv');scores=pd.read_csv(folder/comparison)
                for (v,m),part in p.groupby(['validation','model_id']):
                    r=scores[(scores.validation==v)&(scores.model_id==m)].iloc[0];actual=metrics(part.actual_eV,part.prediction_eV,part.evaluation_group)
                    for k in ['mae_eV','rmse_eV','r2','group_balanced_mae_eV']:assert np.isclose(actual[k],r[k],atol=1e-10,rtol=1e-10)
                if directory=='IonPath_ALIGNN':assert (p[p.model_id=='Positive_MLP'].prediction_eV>=0).all()
                for s in population.itertuples():
                    for _,part in p[(p.validation==s.validation)&(p.split_id==s.split_id)].groupby('model_id'):assert set(part.source_record_id)==set(s.test_ids.split(';'))
            return 'all main neural/cooperative scores and matched populations reproduced;Softplus nonnegative'
        check(task+'_metrics_and_population_replay',replay)
        def ensembles():
            folder=OUT/'Hybrid'/('Task'+task);select=pd.read_csv(folder/'ensemble_selection.csv');inner=pd.read_csv(folder/'ensemble_inner_predictions.csv');p=pd.read_csv(folder/'fold_predictions.csv')
            for s in population.itertuples():
                trials=select[(select.validation==s.validation)&(select.split_id==s.split_id)];minimum=trials.group_balanced_mae_eV.min();alpha=trials[trials.group_balanced_mae_eV<=minimum+.005].neural_weight.min();chosen=trials[trials.selected].iloc[0];assert chosen.neural_weight==alpha and not chosen.outer_targets_used
                i=inner[(inner.validation==s.validation)&(inner.split_id==s.split_id)];assert set(i.source_record_id)==set(s.train_ids.split(';'));assert not set(i.source_record_id)&set(s.test_ids.split(';'))
                for r in trials.itertuples():assert np.isclose(metrics(i.actual_eV,(1-r.neural_weight)*i.xgb_eV+r.neural_weight*i.neural_eV,i.group)['group_balanced_mae_eV'],r.group_balanced_mae_eV)
                part=p[(p.validation==s.validation)&(p.split_id==s.split_id)].pivot(index='source_record_id',columns='model_id',values='prediction_eV');expect=(1-alpha)*part['physics_BVSE' if task=='C' else 'physics']+alpha*part.neural_Ridge;assert np.allclose(expect,part.inner_selected_ensemble,rtol=0,atol=1e-12)
            return 'all alphas reproduced from inner scores only;outer mixture exact'
        check(task+'_inner_only_ensemble_selection',ensembles)
    def attention():
        torch.manual_seed(2101);model=Head('Virtual_Attention',8,1,16,24);model.eval();batch=dict(z=torch.randn(3,8),p=torch.randn(3,1),bank=torch.randn(3,15,24),mask=torch.ones(3,15,dtype=torch.bool));batch['mask'][:,-3:]=False;order=torch.randperm(15);changed={**batch,'bank':batch['bank'][:,order],'mask':batch['mask'][:,order]}
        with torch.no_grad():assert torch.allclose(model(batch),model(changed),rtol=1e-5,atol=1e-6)
        changed['mask']=torch.zeros_like(batch['mask'])
        try:model(changed)
        except ValueError:return 'permutation-invariant real-node attention;empty bank rejected'
        raise AssertionError('Empty virtual bank accepted')
    check('virtual_attention_real_node_permutation_and_empty_bank',attention)
    def leakage_guard():
        r=json.loads((OUT/'Tests/inference_request_A.json').read_text());validate(r,'A')
        for mutation in [{'target_eV':.5},{'NEB_images':[]},{'mover_index':True},{'final_endpoint_independently_available':False}]:
            try:validate(r|mutation,'A')
            except ValueError:continue
            raise AssertionError('Invalid/target request accepted')
        for t in ['B','C']:
            try:validate(r,t)
            except ValueError:continue
            raise AssertionError('Unspecified B/C edge accepted')
        return 'recursive target rejection,explicit atom/edge/endpoint/units guards'
    check('independent_inference_contracts',leakage_guard)
    def interface_roundtrip():
        spec=importlib.util.spec_from_file_location('CP21_neural_predictor',OUT/'IonPath_ALIGNN/predictor_interface.py');api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api)
        for task in 'ABC':
            data,arrays=load_population(task);z=arrays['combined'][0:1];value=api.predict_from_embedding(z,task,float(data.iloc[0].get('BVSE_input_eV',0)));assert np.isfinite(value)
            state=json.loads((OUT/'IonPath_ALIGNN'/('Task'+task)/'models/readout_v1.json').read_text());w=torch.load(OUT/'IonPath_ALIGNN'/('Task'+task)/'models/head_v1.pt',map_location='cpu',weights_only=True);model=Head(**w['spec']);model.load_state_dict(w['state_dict'],strict=True);model.eval();frame=pd.DataFrame([{'BVSE_input_eV':float(data.iloc[0].get('BVSE_input_eV',0))}]);b=api.transform_saved(z,frame,state['transform'])
            with torch.no_grad():expect=float(model(b)[0])
            assert value==expect
        return 'independent neural weight/schema interfaces replay exactly on A/B/C embeddings'
    check('neural_native_export_and_prediction_roundtrip',interface_roundtrip)
    check('preservation_after_all_neural_runs',lambda:bool(verify()))
    report=dict(status='passed' if all(r['status']=='passed' for r in checks) else 'failed',checks=checks,seconds=time.monotonic()-start);(OUT/'Tests/neural_cooperative_tests_v1.json').write_text(json.dumps(report,indent=2)+'\n');log('neural_cooperative_tests',status=report['status'],seconds=report['seconds']);print(json.dumps(report,indent=2))
    if report['status']!='passed':raise SystemExit(1)
if __name__=='__main__':main()
