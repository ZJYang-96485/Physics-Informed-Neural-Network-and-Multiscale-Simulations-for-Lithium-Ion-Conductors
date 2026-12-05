"""Identical-population metrics, paired group bootstrap and uncertainty audits."""
import numpy as np,pandas as pd
from scipy.stats import norm,spearmanr
from sklearn.metrics import r2_score
from common import *
environment()
def work():
    frames=[pd.read_csv(p) for p in sorted((OUT/'jobs').glob('*/predictions.csv')) if not p.parent.name.startswith('deployment')]
    raw=pd.concat(frames,ignore_index=True);raw=pd.concat([raw,pd.read_csv(OUT/'historical_fixed_GP_new_splits.csv')],ignore_index=True)
    # A residual intercept plus observed BVSE is a different baseline from a DFT median.
    # Retain it explicitly, and use the identical constant-DFT baseline in every task comparison.
    residual_baseline=raw.task.eq('P_delta') & raw.model.isin(['Median','Mean'])
    raw.loc[residual_baseline,'model']='Residual_'+raw.loc[residual_baseline,'model']
    common=raw[raw.task.eq('P_structural') & raw.model.isin(['Median','Mean'])].copy()
    common['task']='P_delta';common['evaluation_kind']='same DFT fold-constant baseline, reused on identical outer population'
    raw=pd.concat([raw,common],ignore_index=True)
    raw.to_csv(OUT/'outer_predictions_per_seed.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    groupcols=['scheme','outer_fold','task','model','source_record_id','validation_group']
    p=raw.groupby(groupcols,dropna=False).agg(actual_eV=('actual_eV','first'),prediction_eV=('prediction_eV','mean'),seed_SD_eV=('prediction_eV','std'),
        seed_count=('prediction_eV','size'),GP_SD_eV=('GP_SD_eV','first')).reset_index()
    d=pd.read_csv(OUT/'data/Dataset_P_Qualified_Profile_Ranges_v1.csv').set_index('source_record_id')
    for n in ['candidate_id','family','structure_group','mobile_ion']:p[n]=p.source_record_id.map(d[n])
    p['error_eV']=p.prediction_eV-p.actual_eV;p['absolute_error_eV']=abs(p.error_eV)
    p['negative_prediction']=p.prediction_eV<0;p['uncertainty_calibrated_externally']=False
    p.to_csv(OUT/'outer_predictions_seed_mean.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    def metrics(q):
        e=q.error_eV.to_numpy();return dict(paths=len(q),groups=q.validation_group.nunique(),MAE_eV=float(np.mean(abs(e))),RMSE_eV=float(np.sqrt(np.mean(e*e))),
            median_absolute_error_eV=float(np.median(abs(e))),R2=float(r2_score(q.actual_eV,q.prediction_eV)) if len(q)>1 and q.actual_eV.var()>1e-12 else None,
            bias_prediction_minus_actual_eV=float(e.mean()),group_macro_MAE_eV=float(q.groupby('validation_group').absolute_error_eV.mean().mean()),negative_predictions=int((q.prediction_eV<0).sum()))
    summary=[];folds=[];group_rows=[];boot=[]
    for (scheme,task,model),q in p.groupby(['scheme','task','model']):
        s=dict(scheme=scheme,task=task,model=model,**metrics(q));g=q.groupby('validation_group').absolute_error_eV.mean()
        rng=np.random.default_rng(22190);b=g.to_numpy()[rng.integers(0,len(g),(1000,len(g)))].mean(axis=1);s.update(group_MAE_bootstrap_low_eV=float(np.quantile(b,.025)),group_MAE_bootstrap_high_eV=float(np.quantile(b,.975)),bootstrap_unit='validation group; same-source uncertainty only')
        summary.append(s)
        for f,a in q.groupby('outer_fold'):folds.append(dict(scheme=scheme,task=task,model=model,fold=f,**metrics(a)))
        for group,v in g.items():group_rows.append(dict(scheme=scheme,task=task,model=model,validation_group=group,MAE_eV=v,paths=int(q.validation_group.eq(group).sum())))
        median=p[(p.scheme==scheme)&(p.task==task)&(p.model=='Median')].groupby('validation_group').absolute_error_eV.mean()
        if set(g.index)==set(median.index):
            diff=g-median.reindex(g.index);values=diff.to_numpy()[rng.integers(0,len(g),(1000,len(g)))].mean(axis=1)
            boot.append(dict(scheme=scheme,task=task,model=model,paired_groups=len(g),macro_MAE_difference_vs_median_eV=float(diff.mean()),
                low_95_eV=float(np.quantile(values,.025)),high_95_eV=float(np.quantile(values,.975)),negative_favors_model=True,
                caveat='Group resampling of cross-validated errors; does not capture all training/split/source uncertainty'))
    pd.DataFrame(summary).to_csv(OUT/'model_metrics.csv',index=False);pd.DataFrame(folds).to_csv(OUT/'fold_metrics.csv',index=False)
    pd.DataFrame(group_rows).to_csv(OUT/'per_group_errors.csv.gz',index=False,compression={'method':'gzip','mtime':0});pd.DataFrame(boot).to_csv(OUT/'paired_bootstrap_vs_median.csv',index=False)
    specific=[]
    for (scheme,task,model,cid),q in p.dropna(subset=['candidate_id']).groupby(['scheme','task','model','candidate_id']):specific.append(dict(scheme=scheme,task=task,model=model,candidate_id=cid,**metrics(q),independent_external_test=False))
    pd.DataFrame(specific).to_csv(OUT/'per_annotated_material_errors.csv',index=False)
    families=[]
    for key,q in p.dropna(subset=['family']).groupby(['scheme','task','model','family']):families.append(dict(zip(['scheme','task','model','family'],key))|metrics(q))
    pd.DataFrame(families,columns=['scheme','task','model','family','paths','groups','MAE_eV','RMSE_eV','median_absolute_error_eV','R2','bias_prediction_minus_actual_eV','group_macro_MAE_eV','negative_predictions']).to_csv(OUT/'annotated_family_descriptive_errors.csv',index=False)
    uncertainty=[];association=[]
    for (scheme,task),q in p[(p.model=='GP')].groupby(['scheme','task']):
        for level in [.5,.68,.8,.9,.95]:
            width=norm.ppf((1+level)/2)*q.GP_SD_eV;covered=(q.absolute_error_eV<=width)
            uncertainty.append(dict(scheme=scheme,task=task,nominal_coverage=level,paths=len(q),groups=q.validation_group.nunique(),
                path_coverage=float(covered.mean()),group_macro_coverage=float(pd.DataFrame({'g':q.validation_group,'c':covered}).groupby('g').c.mean().mean()),
                mean_interval_width_eV=float((2*width).mean()),conditional_GP_gaussian=True,external_calibration=False))
        a=q.groupby('validation_group').agg(error=('absolute_error_eV','mean'),SD=('GP_SD_eV','mean'));corr=spearmanr(a.error,a.SD)
        association.append(dict(scheme=scheme,task=task,groups=len(a),group_error_SD_Spearman_r=float(corr.statistic),calibration_claim=False))
    pd.DataFrame(uncertainty).to_csv(OUT/'GP_nominal_interval_calibration.csv',index=False);pd.DataFrame(association).to_csv(OUT/'GP_error_uncertainty_association.csv',index=False)
    # Input support is measured from each outer training population only.
    splits=pd.read_csv(OUT/'locked_outer_splits.csv');domain=[];blocks=js(OUT/'feature_blocks.json')
    for (scheme,fold,task),q in p[p.model.isin(['XGBoost','GP','AIGINN'])].groupby(['scheme','outer_fold','task']):
        sp=splits[(splits.scheme==scheme)&(splits.outer_fold==fold)].set_index('source_record_id');tr=d.loc[sp[sp.role=='train'].index]
        names=blocks['structural']+(['BVSE_input_eV'] if task!='P_structural' else [])
        low=tr[names].min().to_numpy();high=tr[names].max().to_numpy();x=d.loc[q.source_record_id,names].to_numpy(float)
        outside=((x<low-1e-8)|(x>high+1e-8)).sum(axis=1)
        for (row,n) in zip(q.itertuples(),outside):domain.append(dict(scheme=scheme,outer_fold=fold,task=task,model=row.model,source_record_id=row.source_record_id,
            applicability='OUT_OF_DOMAIN' if n else 'IN_DOMAIN',outside_training_scalar_ranges=int(n),absolute_error_eV=row.absolute_error_eV,range_support_is_accuracy_guarantee=False))
    pd.DataFrame(domain).to_csv(OUT/'outer_applicability.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    importance=[]
    for file in sorted((OUT/'jobs').glob('*/training_SHAP_importance.csv')):
        q=pd.read_csv(file)
        if q.empty:continue
        scheme,fold,task=file.parent.name.split('_',2) if file.parent.name.startswith('framework') else (None,None,None)
        # Recover unambiguous context from the job result rather than underscore parsing.
        meta=js(file.parent/'job_result.json');q['scheme']=meta['scheme'];q['outer_fold']=meta['outer_fold'];q['task']=meta['task'];importance.append(q)
    pd.concat(importance,ignore_index=True).to_csv(OUT/'training_SHAP_by_fold.csv',index=False)
    fits=[];replay=[]
    for file in (OUT/'jobs').glob('*/fit_lineage.json'):fits.extend(js(file))
    for file in (OUT/'jobs').glob('*/persistence_replay.csv'):
        q=pd.read_csv(file);q['job']=file.parent.name;replay.append(q)
    fits.extend(js(OUT/'additional_fit_lineage.json'))
    dump('all_fit_lineage.json',fits)
    pd.concat(replay,ignore_index=True).to_csv(OUT/'all_persistence_replay.csv',index=False)
    gp=[r for r in fits if r.get('family')=='GP' and 'optimizer_result' in r]
    summary_table=pd.DataFrame(summary)
    best=summary_table[summary_table.model.isin(['XGBoost','GP','AIGINN'])].sort_values('group_macro_MAE_eV').groupby(['scheme','task']).first().reset_index()
    best.to_csv(OUT/'descriptive_model_leaders.csv',index=False)
    dump('analysis_summary.json',dict(records=1681,framework_groups=826,host_components=594,schemes=['framework','host_chemistry'],tasks=3,
        nested_jobs=18,deployment_jobs=3,completed_fit_calls=len(fits),failed_pilot_completed_fits_not_in_final_population=24,
        GP_optimized_fits=len(gp),GP_optimizer_converged=sum(r['optimizer_result']['converged'] for r in gp),
        uncertainty_external_calibration=False,independent_external_validation_paths=0,
        strict_directional_barrier_model_trained=False,profile_models_trained=True,Na_transfer='NO-GO',
        family_holdout='NO-GO: no complete qualified topology labels',publication_holdout='NO-GO: one compatible source'))
INPUTS=[OUT/n for n in ['data/Dataset_P_Qualified_Profile_Ranges_v1.csv','historical_fixed_GP_new_splits.csv','additional_fit_lineage.json','group_registry.csv','locked_outer_splits.csv','feature_blocks.json','common.py']]
INPUTS+=sorted(p for p in (OUT/'jobs').rglob('*') if p.is_file() and p.name in ['predictions.csv','fit_lineage.json','persistence_replay.csv','training_SHAP_importance.csv','job_result.json'])+[Path(__file__)]
OUTPUTS=['outer_predictions_per_seed.csv.gz','outer_predictions_seed_mean.csv.gz','model_metrics.csv','fold_metrics.csv','per_group_errors.csv.gz','paired_bootstrap_vs_median.csv',
 'per_annotated_material_errors.csv','annotated_family_descriptive_errors.csv','GP_nominal_interval_calibration.csv','GP_error_uncertainty_association.csv','outer_applicability.csv.gz',
 'training_SHAP_by_fold.csv','all_fit_lineage.json','all_persistence_replay.csv','descriptive_model_leaders.csv','analysis_summary.json']
if __name__=='__main__':stage('05_model_evaluation_and_uncertainty',INPUTS,OUTPUTS,work)
