"""Descriptive outer evaluation;never changes any fitted recipe or split."""
import sys,json
sys.dont_write_bytecode=True
import numpy as np,pandas as pd
from preflight import OUT,CP21,dump,verify,log
from common import data_table,score,learning,BLOCKS

def main():
    verify();state=json.loads((OUT/'run_state.json').read_text());primary=[];stress=[];selection=[];importance=[];reverse=[];interval=[]
    for name in state['completed_jobs']:
        folder=OUT/'jobs'/name
        if not (folder/'outer_predictions.csv').exists():continue
        d=pd.read_csv(folder/'outer_predictions.csv')
        if '_outer' in name:
            primary.append(d);selection.append(pd.read_csv(folder/'model_selection.csv'));importance.append(pd.read_csv(folder/'feature_importance.csv'));reverse.append(pd.read_csv(folder/'endpoint_reversal_checks.csv'));interval.append(pd.read_csv(folder/'calibrated_GP_intervals.csv'))
        else:stress.append(d)
    assert primary,'No completed primary jobs'
    p=pd.concat(primary,ignore_index=True);meta=pd.read_csv(OUT/'analysis_metadata.csv')
    p=p.merge(meta[['source_record_id','host_element_family','crystal_system','coordination_stratum','composition_group']],on='source_record_id',validate='many_to_one')
    p.to_csv(OUT/'cross_validated_predictions.csv.gz',index=False,compression='gzip')
    for family,names in [('xgboost',p.model_id.str.contains('XGB')|p.model_id.isin(['Median','RF','GP','Raw_BVSE','Linear_BVSE','Residual_RF','Classical_selected'])),('aiginn',p.model_id.isin(['Frozen_Ridge','Regularized_MLP','Virtual_Attention','Gated_Physics','Path_MLP','AIGINN_selected'])),('cooperative',p.model_id=='Inner_selected_ensemble')]:
        p[names].to_csv(OUT/(family+'_fold_predictions.csv.gz'),index=False,compression='gzip')
    pd.concat(selection,ignore_index=True).to_csv(OUT/'model_selection_manifest.csv',index=False)
    pd.concat(importance,ignore_index=True).to_csv(OUT/'feature_importance_stability.csv',index=False)
    pd.concat(reverse,ignore_index=True).to_csv(OUT/'endpoint_reversal_checks.csv',index=False)
    rows=[];foldrows=[];groups=[];families=[]
    for (task,model,seed),g in p.groupby(['task','model_id','seed']):
        prefix=dict(task=task,model_id=model,seed=int(seed));rows.append(prefix|score(g.actual_eV,g.prediction_eV,g.evaluation_group)|dict(complete_primary_population=bool(g.source_record_id.nunique()==1681 and g.evaluation_group.nunique()==826 and g.outer_fold.nunique()==5)))
        for fold,h in g.groupby('outer_fold'):foldrows.append(prefix|dict(outer_fold=int(fold))|score(h.actual_eV,h.prediction_eV,h.evaluation_group))
        for group,h in g.groupby('evaluation_group'):groups.append(prefix|dict(evaluation_group=group,n_paths=len(h),MAE_eV=float(h.absolute_error_eV.mean()),mean_bias_eV=float(h.mean_error_eV.mean()),target_mean_eV=float(h.actual_eV.mean()),target_max_eV=float(h.actual_eV.max()),predicted_mean_eV=float(h.prediction_eV.mean())))
        for field in ['host_element_family','crystal_system','coordination_stratum']:
            for family,h in g.groupby(field):families.append(prefix|dict(stratum_type=field,stratum=family)|score(h.actual_eV,h.prediction_eV,h.evaluation_group))
    metrics=pd.DataFrame(rows);metrics.to_csv(OUT/'model_metrics_by_seed.csv',index=False);pd.DataFrame(foldrows).to_csv(OUT/'fold_metrics.csv',index=False);group=pd.DataFrame(groups);group.to_csv(OUT/'per_group_errors.csv.gz',index=False,compression='gzip');pd.DataFrame(families).to_csv(OUT/'family_error_analysis.csv',index=False)
    agg=[]
    for (task,model),g in metrics.groupby(['task','model_id']):
        r=dict(task=task,model_id=model,seeds=len(g),complete=bool(g.complete_primary_population.all() and len(g)==3))
        for k in ['mae_eV','group_balanced_mae_eV','rmse_eV','r2','mean_bias_eV','max_group_mae_eV','high_ge1_MAE_eV','high_ge2_MAE_eV']:
            r[k+'_mean']=float(g[k].mean());r[k+'_seed_SD']=float(g[k].std(ddof=1))
        agg.append(r)
    metric_summary=pd.DataFrame(agg);metric_summary.to_csv(OUT/'model_metrics_summary.csv',index=False)
    seed=[]
    for (task,model),g in p.groupby(['task','model_id']):
        q=g.pivot(index='source_record_id',columns='seed',values='prediction_eV');sd=q.std(axis=1,ddof=1)
        seed.append(dict(task=task,model_id=model,n_paths=len(q),seeds=q.shape[1],mean_prediction_seed_SD_eV=float(sd.mean()),maximum_prediction_seed_SD_eV=float(sd.max()),interpretation='algorithmic seed sensitivity;not calibrated prediction uncertainty'))
    pd.DataFrame(seed).to_csv(OUT/'seed_sensitivity.csv',index=False)
    policy=json.loads((OUT/'analysis_policy_v2.json').read_text());boot=[]
    for task in ['B','C']:
        g=group[group.task==task];means=g.groupby(['evaluation_group','model_id']).MAE_eV.mean().unstack('model_id')
        for comparison in policy['primary_comparisons']:
            a,b=comparison.split('-',1)
            if a not in means or b not in means:continue
            delta=(means[a]-means[b]).dropna().to_numpy();rng=np.random.default_rng(policy['bootstrap_seed']);draws=np.array([rng.choice(delta,len(delta),replace=True).mean() for _ in range(policy['bootstrap_replicates'])]);lo,hi=np.quantile(draws,[.025,.975])
            aa=metrics[(metrics.task==task)&(metrics.model_id==a)].set_index('seed').group_balanced_mae_eV;bb=metrics[(metrics.task==task)&(metrics.model_id==b)].set_index('seed').group_balanced_mae_eV
            stable=bool(((aa-bb)<0).all())
            boot.append(dict(task=task,model_A=a,model_B=b,delta_group_MAE_eV=float(delta.mean()),lower95_eV=float(lo),upper95_eV=float(hi),n_paired_groups=len(delta),bootstrap_replicates=2000,seeds_averaged_before_group_resampling=3,A_better_each_seed=stable,improvement_gate=bool(delta.mean()<=-.005 and hi<0 and stable),interpretation='paired held-out errors across represented structure groups;fixed fitted models,not new experimental specimens or external validation'))
    boot=pd.DataFrame(boot);boot.to_csv(OUT/'paired_group_bootstrap_comparisons.csv',index=False)
    complement=[]
    for (task,fold,seed),g in p.groupby(['task','outer_fold','seed']):
        q=g.pivot(index='source_record_id',columns='model_id',values='prediction_eV');y=g.drop_duplicates('source_record_id').set_index('source_record_id').loc[q.index].actual_eV
        a=q.XGB_selected-y;b=q.AIGINN_selected-y
        complement.append(dict(task=task,outer_fold=int(fold),seed=int(seed),signed_error_correlation=float(a.corr(b)),absolute_error_correlation=float(abs(a).corr(abs(b))),neural_smaller_absolute_error_fraction=float((abs(b)<abs(a)).mean()),mean_model_disagreement_eV=float(abs(q.XGB_selected-q.AIGINN_selected).mean()),disagreement_is_calibrated_uncertainty=False))
    pd.DataFrame(complement).to_csv(OUT/'error_complementarity.csv',index=False)
    if stress:
        s=pd.concat(stress,ignore_index=True);s.to_csv(OUT/'generalization_stress_predictions.csv.gz',index=False,compression='gzip');r=[]
        for (task,split,model),g in s.groupby(['task','outer_fold','model_id']):r.append(dict(task=task,split_id=split,model_id=model)|score(g.actual_eV,g.prediction_eV,g.evaluation_group))
        pd.DataFrame(r).to_csv(OUT/'generalization_stress_metrics.csv',index=False)
    intervals=pd.concat(interval,ignore_index=True)
    # Seed-isolated jobs repeat the identical fixed GP calibration recipe.
    # Retain originals per job;count each unique calibration/test result once.
    for _,same in intervals.groupby(['task','outer_fold','source_record_id']):
        assert np.allclose(same.lower_eV,same.lower_eV.iloc[0]) and np.allclose(same.upper_eV,same.upper_eV.iloc[0])
    intervals=intervals.drop_duplicates(['task','outer_fold','source_record_id'])
    intervals.to_csv(OUT/'calibrated_GP_intervals.csv',index=False);unc=[]
    for task in ['B','C']:
        g=p[(p.task==task)&(p.model_id=='GP')];covered=abs(g.prediction_eV-g.actual_eV)<=1.96*g.GP_SD_eV
        unc.append(dict(task=task,method='full-training GP mean +/-1.96conditionalSD',nominal_coverage=.95,row_coverage=float(covered.mean()),whole_group_coverage=float(pd.DataFrame(dict(group=g.evaluation_group,seed=g.seed,covered=covered)).groupby(['group','seed']).covered.all().mean()),mean_width_eV=float((2*1.96*g.GP_SD_eV).mean()),coverage_basis='row nominal;conditional GP SD not empirically calibrated',exchangeability_external_verified=False))
        q=intervals[intervals.task==task];unc.append(dict(task=task,method='proper-train GP + group-max split-conformal',nominal_coverage=.9,row_coverage=float(q.covered.mean()),whole_group_coverage=float(q.groupby('evaluation_group').covered.all().mean()),mean_width_eV=float((q.upper_eV-q.lower_eV).mean()),coverage_basis='simultaneous within a new exchangeable structure group;single-source external exchangeability unverified',exchangeability_external_verified=False))
    pd.DataFrame(unc).to_csv(OUT/'uncertainty_calibration_summary.csv',index=False)
    # Redundancy is quantified on each outer training partition,not all targets.
    d=data_table();assignment=pd.read_csv(OUT/'validation_assignments.csv');correlation=[];missing=[]
    for fold in range(5):
        train=d[assignment.outer_fold!=fold];corr=train[BLOCKS['Sym_Combined']].corr().abs()
        for i,a in enumerate(corr.columns):
            for b in corr.columns[i+1:]:
                if corr.loc[a,b]>=.9:correlation.append(dict(outer_fold=fold,feature_A=a,feature_B=b,training_abs_Pearson_r=float(corr.loc[a,b]),action='diagnostic only;no outer-selected feature removal'))
    pd.DataFrame(correlation).to_csv(OUT/'training_feature_redundancy.csv',index=False)
    for (group_id,g) in d.groupby('fit_group'):
        for name in BLOCKS['Sym_Combined']:missing.append(dict(evaluation_group=group_id,feature_name=name,n_paths=len(g),valid_pct=100*np.isfinite(g[name]).mean()))
    pd.DataFrame(missing).to_csv(OUT/'group_feature_coverage.csv.gz',index=False,compression='gzip')
    # Missing-feature simulation is a retrospective robustness diagnostic only.
    missing_effect=[]
    for job in [n for n in state['completed_jobs'] if '_outer' in n]:
        folder=OUT/'jobs'/job;task=job[0];jr=json.loads((folder/'job_result.json').read_text());fold=int(jr['outer_fold']);test=d[assignment.outer_fold==fold]
        for seed in ([jr['seed']] if jr.get('seed') is not None else [22041,22042,22043]):
            modeldir=folder/f'models_seed{seed}/XGBoost';base=learning.predict_export(test,modeldir,'model');baseerr=score(test.target_eV,base,test.fit_group)['group_balanced_mae_eV']
            for block,names in [('Voronoi',[k for k in BLOCKS['Sym_Combined'] if 'voro' in k.lower() or 'face_effective' in k]),('Neighbor_chemistry',[k for k in BLOCKS['Sym_Combined'] if 'solid_angle' in k])]:
                changed=test.copy();changed.loc[:,names]=np.nan;predicted=learning.predict_export(changed,modeldir,'model');err=score(test.target_eV,predicted,test.fit_group)['group_balanced_mae_eV'];missing_effect.append(dict(task=task,outer_fold=fold,seed=seed,masked_block=block,reference_group_MAE_eV=baseerr,imputed_missing_block_group_MAE_eV=err,change_eV=err-baseerr,scope='diagnostic median substitution only;prospective interface rejects missing required inputs'))
    pd.DataFrame(missing_effect).to_csv(OUT/'missing_feature_sensitivity.csv',index=False)
    support=[dict(investigation='composition-family holdout',status='executed',definition='three largest explicit host-element sets,frozen without targets;whole touching coordinate groups purged'),dict(investigation='host-framework-family holdout',status='unavailable beyond exact826blocking groups',definition='no verified framework-topology family labels;spacegroup/element similarity is not structural identity'),dict(investigation='structural environment',status='executed bounded strata',definition='two spacegroup-derived crystal systems and one predefined endpoint coordination stratum;not claimed to exhaust environments'),dict(investigation='high-barrier extrapolation',status='executed deliberate stress',definition='target>=2eV held out,all touching coordinate groups purged;not representative CV'),dict(investigation='external source/protocol',status='unavailable',definition='LiTraj is one PBE source;published train/test is not independent protocol or paper'),dict(investigation='Li versus Na',status='TaskA descriptive only',definition='LiTrajB/C containLi only;TaskA61records,4components cannot validateNa transfer'),dict(investigation='experimental cathode performance',status='unavailable',definition='no accepted atomic-particle-electrode tuple,kinetic closure or experimental conductivity target')]
    pd.DataFrame(support).to_csv(OUT/'generalization_support_registry.csv',index=False)
    decisions=[]
    for task in ['B','C']:
        taskboot=boot[boot.task==task]
        for model in ['XGB_selected','AIGINN_selected','Inner_selected_ensemble']:
            comparators=['GP','RF']+(['Residual_RF'] if task=='C' else [])+(['XGB_selected','AIGINN_selected'] if model=='Inner_selected_ensemble' else [])
            rows=taskboot[(taskboot.model_A==model)&taskboot.model_B.isin(comparators)]
            passed=len(rows)==len(comparators) and rows.improvement_gate.all()
            decisions.append(dict(task=task,model=model,comparator_set=';'.join(comparators),promote_as_reproducibly_better=bool(passed),scope='single-source unseen-coordinate-group research model only;never cathode design or conductivity qualification'))
    pd.DataFrame(decisions).to_csv(OUT/'model_promotion_assessment.csv',index=False)
    # Strict JSON summary excludes NaN,which remains explicit missingness in CSVs.
    def records(frame):return json.loads(frame.to_json(orient='records'))
    summary=dict(status='complete' if not state['not_completed_jobs'] else 'incomplete_budget_or_resource',completed_jobs=len(state['completed_jobs']),planned_jobs=state['planned_jobs'],incomplete_jobs=state['not_completed_jobs'],primary_prediction_rows=len(p),resource_state=state,metrics_summary=records(metric_summary),promotion_assessment=decisions,bootstrap_comparisons=records(boot),new_experimental_samples=0,new_conductivity_labels=0,microstructure_atomistic_merges=0,all_previous_files_preserved=True)
    dump(OUT/'scientific_summary.json',summary);log('outer_analysis_complete',primary_rows=len(p),completed_jobs=len(state['completed_jobs']),model_selection_changed=False)
    print('Analyzed',len(p),'primary predictions;',len(boot),'paired group-bootstrap comparisons.')
    print(metric_summary[metric_summary.model_id.isin(['XGB_selected','AIGINN_selected','RF','GP','Residual_RF','Inner_selected_ensemble'])][['task','model_id','group_balanced_mae_eV_mean','mae_eV_mean','r2_mean']].to_string(index=False))
if __name__=='__main__':main()
