"""Native TreeSHAP diagnostics from newly trained trees; no causal claims."""
import numpy as np,pandas as pd
from xgboost import Booster,DMatrix
from common import *
environment()
def work():
    d=pd.read_csv(OUT/'data/Dataset_P_Qualified_Profile_Ranges_v1.csv');rows=[];inter=[];checks=[]
    for task in ['P_structural','P_BVSE_aux','P_delta']:
        folder=OUT/'jobs'/f'deployment_-1_{task}/models/XGBoost_seed22101';s=js(folder/'model.json');names=s['names']
        b=Booster();b.load_model(folder/'booster.json');indices=np.random.default_rng(22160).choice(len(d),128,replace=False)
        x=DMatrix(d.iloc[indices][names].to_numpy(float));c=b.predict(x,pred_contribs=True);v=b.predict(x)
        diff=float(abs(c.sum(1)-v).max());assert diff<5e-5
        interaction=b.predict(x,pred_interactions=True)[:,:-1,:-1]
        for name,value in zip(names,abs(c[:,:-1]).mean(0)):rows.append(dict(task=task,feature=name,mean_abs_SHAP_eV=float(value),n_reference_rows=128,fit_scope='all-data training explanation',causality=False))
        strength=abs(interaction).mean(0)
        for i in range(len(names)):
            for j in range(i+1,len(names)):inter.append(dict(task=task,feature_a=names[i],feature_b=names[j],mean_abs_pair_SHAP_eV=float(strength[i,j]),n_reference_rows=128,causality=False))
        checks.append(dict(task=task,max_additivity_error_eV=diff,passed=True,model_state_sha256=sha(folder/'model.json')))
    pd.DataFrame(rows).to_csv(OUT/'deployment_SHAP_values.csv',index=False);pd.DataFrame(inter).to_csv(OUT/'deployment_SHAP_interactions.csv',index=False)
    pd.DataFrame(checks).to_csv(OUT/'SHAP_integrity_checks.csv',index=False)
    folds=pd.read_csv(OUT/'training_SHAP_by_fold.csv');folds=folds[folds.scheme.eq('framework')]
    rank=[]
    for task,q in folds.groupby('task'):
        a=q.groupby('feature').mean_abs_training_SHAP_eV.agg(['mean','std']).reset_index().sort_values('mean',ascending=False)
        for i,r in enumerate(a.itertuples()):rank.append(dict(task=task,rank=i+1,feature=r.feature,fold_mean_abs_SHAP_eV=r.mean,fold_SD_abs_SHAP_eV=r.std,n_outer_folds=3,feature_importance_is_causal=False))
    pd.DataFrame(rank).to_csv(OUT/'feature_importance_stability.csv',index=False)
    pairs=pd.read_csv(OUT/'data/Dataset_C_Exact_Paired_BVSE_DFT_v1.csv');pairs['BVSE_minus_DFT_eV']=pairs.BVSE_input_eV-pairs.target_eV
    group=pairs.groupby('structure_group').agg(bias=('BVSE_minus_DFT_eV','mean'),absolute_error=('BVSE_minus_DFT_eV',lambda x:abs(x).mean()))
    dump('paired_fidelity_diagnostics.json',dict(paired_records=len(pairs),coordinate_groups=pairs.structure_group.nunique(),
        Pearson_r=float(pairs.BVSE_input_eV.corr(pairs.target_eV)),mean_BVSE_minus_DFT_eV=float(pairs.BVSE_minus_DFT_eV.mean()),
        median_BVSE_minus_DFT_eV=float(pairs.BVSE_minus_DFT_eV.median()),equal_group_raw_BVSE_MAE_eV=float(group.absolute_error.mean()),
        bias_corrected_arbitrarily=False,pooled_as_interchangeable_labels=False))
    oof=pd.read_csv(OUT/'outer_predictions_seed_mean.csv.gz');comparisons=[]
    for scheme in ['framework','host_chemistry']:
        q=oof[oof.scheme.eq(scheme)]
        contrasts=[('P_BVSE_aux',m,'P_structural',m) for m in ['XGBoost','GP','AIGINN']]
        contrasts += [('P_delta',m,'P_BVSE_aux',m) for m in ['XGBoost','GP','AIGINN']]
        contrasts += [('P_structural','Paired_two_stage_XGBoost','P_structural','XGBoost'),('P_BVSE_aux','AIGINN','P_BVSE_aux','GP')]
        for ta,ma,tb,mb in contrasts:
            a=q[(q.task==ta)&(q.model==ma)].groupby('validation_group').absolute_error_eV.mean()
            b=q[(q.task==tb)&(q.model==mb)].groupby('validation_group').absolute_error_eV.mean()
            assert set(a.index)==set(b.index);delta=(a-b.reindex(a.index)).to_numpy()
            rng=np.random.default_rng(22191);bootstrap=delta[rng.integers(0,len(delta),(1000,len(delta)))].mean(axis=1)
            lo,hi=np.quantile(bootstrap,[.025,.975])
            comparisons.append(dict(scheme=scheme,task_A=ta,model_A=ma,task_B=tb,model_B=mb,groups=len(delta),
                mean_MAE_A_minus_B_eV=float(delta.mean()),bootstrap_low_eV=float(lo),bootstrap_high_eV=float(hi),
                interpretation='A lower error within same-source group bootstrap' if hi<0 else ('A higher error within same-source group bootstrap' if lo>0 else 'difference unresolved by same-source group bootstrap'),
                independent_external_confirmation=False))
    pd.DataFrame(comparisons).to_csv(OUT/'multi_fidelity_paired_comparisons.csv',index=False)
INPUTS=[OUT/'data/Dataset_P_Qualified_Profile_Ranges_v1.csv',OUT/'data/Dataset_C_Exact_Paired_BVSE_DFT_v1.csv',OUT/'training_SHAP_by_fold.csv',OUT/'outer_predictions_seed_mean.csv.gz',Path(__file__),OUT/'common.py']
INPUTS+=sorted(p for p in (OUT/'jobs').glob('deployment_*/models/XGBoost_seed22101/*') if p.is_file())
OUTPUTS=['deployment_SHAP_values.csv','deployment_SHAP_interactions.csv','SHAP_integrity_checks.csv','feature_importance_stability.csv','paired_fidelity_diagnostics.json','multi_fidelity_paired_comparisons.csv']
if __name__=='__main__':stage('08_physical_representation_interpretation',INPUTS,OUTPUTS,work)
