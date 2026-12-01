"""Read fitted CP19 models for paired errors, applicability and explanations.

No model fitting or feature-selection feedback. Permutations are diagnostic
perturbations, never material candidates. Bootstrap ranges condition on saved
predictions and exclude estimator-refit and DFT-systematic uncertainty.
"""
from __future__ import annotations
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from xgboost import Booster,DMatrix
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint19_preflight import verify,sha


def block(feature):
    if feature.startswith('cp19_initial_'):return 'Local site geometry'
    if 'hop_length' in feature:return 'Hop distance'
    if 'density' in feature or 'volume_per_atom' in feature:return 'Global density/volume'
    return 'Composition/ion identity'


def stump_shap_proof(model,features,frame,native):
    raw=model.get_dump(dump_format='json',with_stats=True)
    trees=[json.loads(text) for text in raw]
    config=json.loads(model.save_config())
    base=float(np.atleast_1d(json.loads(config['learner']['learner_model_param']['base_score']))[0])
    leaves=np.asarray(model.predict(DMatrix(frame[features]),pred_leaf=True))
    if leaves.ndim==1:leaves=leaves[:,None]
    manual=np.zeros((len(frame),len(features)));bias=base
    for k,tree in enumerate(trees):
        if 'leaf' in tree:
            bias+=tree['leaf'];continue
        children=tree['children']
        if len(children)!=2 or not all('leaf' in child for child in children):
            return dict(status='not_applicable_nonstump_tree',no_claim_of_independent_full_tree_proof=True)
        expected=sum(child['cover']*child['leaf'] for child in children)/sum(child['cover'] for child in children)
        bias+=expected
        index=features.index(tree['split'])
        scores={child['nodeid']:child['leaf'] for child in children}
        manual[:,index]+=np.array([scores[int(node)] for node in leaves[:,k]])-expected
    feature_difference=float(np.max(abs(manual-native[:,:-1])))
    bias_difference=float(np.max(abs(bias-native[:,-1])))
    if max(feature_difference,bias_difference)>1e-5:raise ValueError('Independent stump-cover SHAP proof failed')
    return dict(status='passed',trees=len(trees),maximum_feature_contribution_difference_eV=feature_difference,
        maximum_bias_difference_eV=bias_difference,
        definition='For each fitted stump: phi_j=leaf(x)-cover_weighted_mean_leaf; bias=base_score+sum(mean_leaves). Saved leaf scores already include shrinkage.',
        interpretation='Algebra under fitted cover weights, not causal effects or independently calibrated uncertainty.')


def main():
    verify()
    data=pd.read_csv(R/'checkpoint19_modeling_dataset.csv').set_index('canonical_path_id',drop=False)
    pred=pd.read_csv(R/'checkpoint19_oof_predictions.csv')
    comparisons=pd.read_csv(R/'checkpoint19_model_comparison.csv')
    primary=pred[pred.population=='B']
    bootstrap=[];rng=np.random.default_rng(404)
    for scheme,section in primary.groupby('validation_protocol'):
        groups=sorted(section.connected_group.unique());draws=rng.integers(0,len(groups),size=(5000,len(groups)))
        for model,part in section.groupby('model_id'):
            if model=='M0':continue
            actual=part.actual_barrier_eV.to_numpy();candidate=abs(actual-part.prediction_eV.to_numpy())
            baseline=abs(actual-part.training_fold_median_eV.to_numpy())
            difference=pd.DataFrame(dict(group=part.connected_group.to_numpy(),delta=candidate-baseline)).groupby('group').delta.agg(['mean','sum','count']).loc[groups]
            equal_group=difference['mean'].to_numpy()[draws].mean(axis=1)
            pooled=difference['sum'].to_numpy()[draws].sum(axis=1)/difference['count'].to_numpy()[draws].sum(axis=1)
            bootstrap.append(dict(population='B',validation_protocol=scheme,model_id=model,groups=len(groups),bootstrap_replicates=5000,
                equal_group_candidate_minus_median_eV=float(difference['mean'].mean()),
                equal_group_resampling_low_eV=float(np.quantile(equal_group,.025)),equal_group_resampling_high_eV=float(np.quantile(equal_group,.975)),
                pooled_candidate_minus_median_eV=float(candidate.mean()-baseline.mean()),
                pooled_resampling_low_eV=float(np.quantile(pooled,.025)),pooled_resampling_high_eV=float(np.quantile(pooled,.975)),
                scope='Nominal95% paired group-bootstrap range conditional on saved predictions; not refit/systematic uncertainty or guaranteed coverage.'))
    pd.DataFrame(bootstrap).to_csv(R/'checkpoint19_paired_group_bootstrap.csv',index=False)
    ion=[]
    for (scheme,model,mobile),part in primary.groupby(['validation_protocol','model_id','mobile_ion']):
        ion.append(dict(validation_protocol=scheme,model_id=model,mobile_ion=mobile,paths=len(part),groups=part.connected_group.nunique(),
            mean_actual_minus_prediction_eV=float(part.residual_eV.mean()),mae_eV=float(part.absolute_error_eV.mean()),
            rmse_eV=float(np.sqrt(part.squared_error_eV2.mean())),interpretation='Ion and source/framework effects are confounded; no causal Li/Na attribution.'))
    pd.DataFrame(ion).to_csv(R/'checkpoint19_ion_error_summary.csv',index=False)
    variability=[]
    for (pop,scheme,model),part in comparisons[comparisons.aggregation_level=='outer_fold'].groupby(['population','validation_protocol','model_id']):
        variability.append(dict(population=pop,validation_protocol=scheme,model_id=model,folds=len(part),
            fold_mae_mean_eV=float(part.mae_eV.mean()),fold_mae_std_eV=float(part.mae_eV.std(ddof=1)),
            fold_mae_min_eV=float(part.mae_eV.min()),fold_mae_max_eV=float(part.mae_eV.max()),
            interpretation='Descriptive fold variability, not an independent-sample standard error.'))
    pd.DataFrame(variability).to_csv(R/'checkpoint19_fold_variability.csv',index=False)
    nested=primary[primary.model_id=='XGB_nested_selection'].copy()
    issues=pd.read_csv(R/'checkpoint19_source_geometry_audit.csv')
    errors=nested.merge(issues[['canonical_path_id','same_endpoint_cell','unique_shortest_image']],on='canonical_path_id',validate='many_to_one')
    errors.sort_values(['validation_protocol','absolute_error_eV'],ascending=[True,False]).to_csv(R/'checkpoint19_residual_investigation.csv',index=False)
    shap_rows=[];gain_rows=[];perm_rows=[];block_rows=[];domain=[];additivity=[]
    fold_dir=R/'checkpoint19_models'
    for path in sorted(fold_dir.glob('B_threefold_fold_*.json')):
        if path.name.endswith('.schema.json'):continue
        schema=json.loads(path.with_suffix('.schema.json').read_text())
        if sha(path)!=schema['model_sha256']:raise ValueError('CV model hash mismatch')
        model=Booster();model.load_model(path);features=schema['features']
        train=data.loc[schema['train_ids']];test=data.loc[schema['test_ids']]
        split_id=path.stem.removeprefix('B_threefold_')
        observed=nested[(nested.validation_protocol=='threefold')&(nested.split_id==split_id)].set_index('canonical_path_id').loc[test.canonical_path_id]
        dm=DMatrix(test[features]);prediction=np.asarray(model.predict(dm),float)
        if not np.allclose(prediction,observed.prediction_eV,atol=1e-12,rtol=0):raise ValueError('Saved CV estimator differs from reported OOF predictions')
        contributions=np.asarray(model.predict(dm,pred_contribs=True,approx_contribs=False),float)
        difference=float(np.max(abs(contributions.sum(axis=1)-prediction)))
        if difference>1e-5:raise ValueError('OOF native SHAP additivity failure')
        additivity.append(dict(split_id=split_id,max_absolute_additivity_difference_eV=difference))
        for i,row in enumerate(test.itertuples()):
            for j,feature in enumerate(features):
                shap_rows.append(dict(scope='held_out_threefold_selection_procedure',split_id=split_id,canonical_path_id=row.canonical_path_id,
                    connected_group=row.connected_group,feature_name=feature,feature_value=float(getattr(row,feature)),
                    shap_value_eV=float(contributions[i,j]),bias_eV=float(contributions[i,-1]),prediction_eV=float(prediction[i])))
        gains=model.get_score(importance_type='gain');total=sum(gains.values())
        for feature in features:gain_rows.append(dict(scope='outer_fold_selected_model',split_id=split_id,feature_name=feature,
            normalized_gain=float(gains.get(feature,0.)/total) if total else 0.,selected=True))
        base_errors=abs(test.migration_barrier_eV.to_numpy()-prediction)
        group_positions={group:np.flatnonzero(test.connected_group.to_numpy()==group) for group in test.connected_group.unique()}
        for feature in features:
            deltas=[]
            for repeat in range(40):
                permuted=test[features].copy();permuted[feature]=rng.permutation(permuted[feature].to_numpy())
                changed=abs(test.migration_barrier_eV.to_numpy()-model.predict(DMatrix(permuted)))
                deltas.append(np.mean([np.mean(changed[pos]-base_errors[pos]) for pos in group_positions.values()]))
            perm_rows.append(dict(split_id=split_id,feature_name=feature,test_paths=len(test),test_groups=len(group_positions),
                held_out_feature_unique_values=test[feature].nunique(),estimable_variation=test[feature].nunique()>1,
                mean_delta_group_mae_eV=float(np.mean(deltas)),permutation_sd_eV=float(np.std(deltas,ddof=1)),permutations=40,
                scope='Held-out diagnostic; may violate conditional feature/chemistry relationships; never used for selection.'))
        for label in sorted({block(feature) for feature in features}):
            selected=[feature for feature in features if block(feature)==label];deltas=[]
            for repeat in range(40):
                order=rng.permutation(len(test));permuted=test[features].copy()
                permuted.loc[:,selected]=test[selected].to_numpy()[order]
                changed=abs(test.migration_barrier_eV.to_numpy()-model.predict(DMatrix(permuted)))
                deltas.append(np.mean([np.mean(changed[pos]-base_errors[pos]) for pos in group_positions.values()]))
            block_rows.append(dict(split_id=split_id,block=label,features=';'.join(selected),
                mean_delta_group_mae_eV=float(np.mean(deltas)),permutation_sd_eV=float(np.std(deltas,ddof=1)),
                scope='Joint block shuffle preserves within-block associations, not a real physical intervention.'))
        train_values=train[features].to_numpy(float);test_values=test[features].to_numpy(float)
        scales=np.std(train_values,axis=0);scales=np.where(scales>1e-12,scales,1.)
        between=np.sqrt(np.mean(((train_values[:,None,:]-train_values[None,:,:])/scales)**2,axis=2))
        other=train.connected_group.to_numpy()[:,None]!=train.connected_group.to_numpy()[None,:]
        threshold=float(np.quantile(np.min(np.where(other,between,np.inf),axis=1),.95))
        test_dist=np.sqrt(np.mean(((test_values[:,None,:]-train_values[None,:,:])/scales)**2,axis=2))
        for i,row in enumerate(test.itertuples()):
            nearest=int(np.argmin(test_dist[i]));distance=float(test_dist[i,nearest])
            outside=(test_values[i]<train_values.min(axis=0)-1e-10)|(test_values[i]>train_values.max(axis=0)+1e-10)
            domain.append(dict(split_id=split_id,canonical_path_id=row.canonical_path_id,source_record_id=row.source_record_id,
                connected_group=row.connected_group,mobile_ion=row.mobile_ion,nearest_training_record=train.iloc[nearest].source_record_id,
                nearest_training_group=train.iloc[nearest].connected_group,nearest_standardized_distance=distance,
                training_only_distance_threshold=threshold,distance_to_threshold_ratio=distance/threshold,
                outside_training_range_count=int(outside.sum()),outside_features=';'.join(np.array(features)[outside]),
                actual_barrier_eV=row.migration_barrier_eV,prediction_eV=float(prediction[i]),absolute_error_eV=float(base_errors[i]),
                known_family_in_training=False,scope='Frozen outer-held-out record; domain scales/threshold use outer training rows only.'))
    pd.DataFrame(shap_rows).to_csv(R/'checkpoint19_oof_shap_values.csv',index=False)
    pd.DataFrame(gain_rows).to_csv(R/'checkpoint19_fold_gain_importance.csv',index=False)
    pd.DataFrame(perm_rows).to_csv(R/'checkpoint19_permutation_importance.csv',index=False)
    pd.DataFrame(block_rows).to_csv(R/'checkpoint19_block_permutation_importance.csv',index=False)
    pd.DataFrame(domain).to_csv(R/'checkpoint19_heldout_domain_diagnostics.csv',index=False)
    gains=pd.DataFrame(gain_rows);stability=[]
    for feature in sorted(gains.feature_name.unique()):
        row=gains[gains.feature_name==feature]
        allfold=np.array([float(row.loc[row.split_id==fold,'normalized_gain'].iloc[0]) if (row.split_id==fold).any() else 0. for fold in ['fold_1','fold_2','fold_3']])
        stability.append(dict(feature_name=feature,folds_selected=len(row),folds_total=3,
            folds_nonzero_gain=int((row.normalized_gain>0).sum()),mean_normalized_gain=float(allfold.mean()),
            std_normalized_gain=float(allfold.std(ddof=1)),absent_features_are_not_evidence_of_zero_physical_effect=True))
    pd.DataFrame(stability).to_csv(R/'checkpoint19_feature_stability.csv',index=False)
    final_schema=json.loads((R/'checkpoint19_prediction_schema.json').read_text())
    final=Booster();final.load_model(ROOT/final_schema['model_artifact']);features=final_schema['feature_names']
    reference=pd.read_csv(R/'checkpoint19_prediction_domain_reference.csv')
    dm=DMatrix(reference[features]);shap=np.asarray(final.predict(dm,pred_contribs=True,approx_contribs=False),float)
    final_prediction=np.asarray(final.predict(dm),float)
    if np.max(abs(shap.sum(axis=1)-final_prediction))>1e-5:raise ValueError('Final native SHAP additivity failed')
    proof=stump_shap_proof(final,features,reference,shap)
    rows=[]
    for i,row in enumerate(reference.itertuples()):
        for j,feature in enumerate(features):rows.append(dict(scope='final_full_B_model_in_sample_explanation_only',canonical_path_id=row.canonical_path_id,
            source_record_id=row.source_record_id,connected_group=row.connected_group,feature_name=feature,
            feature_value=float(getattr(row,feature)),shap_value_eV=float(shap[i,j]),bias_eV=float(shap[i,-1]),prediction_eV=float(final_prediction[i])))
    pd.DataFrame(rows).to_csv(R/'checkpoint19_final_model_shap_values.csv',index=False)
    raw=final.get_score(importance_type='gain');total=sum(raw.values())
    pd.DataFrame([dict(feature_name=name,raw_gain=raw.get(name,0.),normalized_gain=raw.get(name,0.)/total if total else 0.,
        scope='Final full-B fitted model structure; not held-out importance or causation') for name in features]).to_csv(R/'checkpoint19_final_gain_importance.csv',index=False)
    summary=dict(status='complete',paired_bootstrap_replicates=5000,bootstrap_groups=10,
        permutation_repeats=40,outer_CV_explanation_models=3,held_out_domain_records=len(domain),
        native_OOF_SHAP_additivity_checks=additivity,final_stump_SHAP_independent_proof=proof,
        model_fit_calls=0,source_code_sha256=sha(Path(__file__)),
        final_model_sha256=sha(ROOT/final_schema['model_artifact']),
        interpretation='Descriptive model diagnostics only; no feature-selection feedback, causal claims, calibrated individual intervals or new material candidates.')
    (R/'checkpoint19_diagnostics_summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    verify();print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
