"""Fit the previously selected exploratory XGBoost exactly once on Population B."""
import json,sys,platform
from datetime import datetime,timezone
from importlib.metadata import version
from pathlib import Path
import numpy as np
import pandas as pd
from xgboost import Booster,DMatrix
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint19_preflight import verify,sha,git
from checkpoint19_model_discovery import guard,populations
from src.models.checkpoint19_training import SelectionEngine
from src.models.checkpoint19_geometry import REPRESENTATION


def main():
    data,decisions,protocol,registry,gate=guard()
    choice=json.loads((R/'checkpoint19_selected_configuration.json').read_text())
    if choice['training_dataset_sha256']!=sha(R/'checkpoint19_modeling_dataset.csv') or choice['protocol_sha256']!=sha(R/'checkpoint19_preregistered_protocol.json'):
        raise ValueError('Selected configuration does not match the frozen discovery inputs')
    if (R/'checkpoint19_final_xgboost.json').exists():raise FileExistsError('Final estimator already exists; do not silently refit it.')
    primary=dict(populations(data))['B']
    engine=SelectionEngine(decisions['feature_sets'],protocol)
    fitted=engine.fit(primary,choice['selected_feature_set'],choice['selected_parameter_id'],'final_population_B_fit')
    model_path=R/'checkpoint19_final_xgboost.json';fitted.estimator.save_model(model_path)
    reloaded=Booster();reloaded.load_model(model_path)
    original=fitted.predict(primary)
    restored=np.asarray(reloaded.predict(DMatrix(primary[fitted.features])),float)
    if not np.array_equal(original,restored):raise ValueError('Native model serialization changed predictions')
    reference=primary[['canonical_path_id','source_record_id','connected_group','framework_key','crystal_class',
        'mobile_ion','migration_barrier_eV',*fitted.features]].copy()
    reference_path=R/'checkpoint19_prediction_domain_reference.csv';reference.to_csv(reference_path,index=False)
    values=primary[fitted.features].to_numpy(float)
    scales=np.std(values,axis=0);scales=np.where(scales>1e-12,scales,1.)
    distances=np.sqrt(np.mean(((values[:,None,:]-values[None,:,:])/scales)**2,axis=2))
    other_group=primary.connected_group.to_numpy()[:,None]!=primary.connected_group.to_numpy()[None,:]
    between=np.min(np.where(other_group,distances,np.inf),axis=1)
    threshold=float(np.quantile(between,.95))
    domain=pd.DataFrame(dict(canonical_path_id=primary.canonical_path_id,connected_group=primary.connected_group,
        nearest_other_group_distance=between,distance_threshold=threshold,
        use='training-only applicability heuristic; not a prediction interval'))
    domain.to_csv(R/'checkpoint19_training_domain_diagnostics.csv',index=False)
    fields=[]
    for order,feature in enumerate(fitted.features,1):
        row=registry.loc[feature]
        fields.append(dict(feature_order=order,feature_name=feature,units=row.units,definition=row.definition,
            source=row.source,physical_hypothesis=row.physical_hypothesis,
            training_min=float(primary[feature].min()),training_max=float(primary[feature].max()),
            training_mean=float(primary[feature].mean()),training_std=float(primary[feature].std(ddof=0)),
            input_type='finite_real_numeric',required=True,
            feature_schema_version='CP19_barrier_input_schema_v1'))
    final_features=pd.DataFrame(fields);final_features.to_csv(R/'checkpoint19_final_feature_manifest.csv',index=False)
    scores=pd.read_csv(R/'checkpoint19_model_comparison.csv')
    logo=scores[(scores.population=='B')&(scores.validation_protocol=='LOGO')&(scores.model_id=='XGB_nested_selection')&(scores.aggregation_level=='overall')].iloc[0]
    warning=f"Grouped LOGO selection-procedure MAE {logo.mae_eV:.3f} eV versus median {logo.training_fold_median_mae_eV:.3f} eV; reliable superiority is not established."
    schema=dict(feature_schema_version='CP19_barrier_input_schema_v1',structural_representation_version=REPRESENTATION,
        target='migration_barrier_eV',target_units='eV',model_artifact=str(model_path.relative_to(ROOT)),model_sha256=sha(model_path),
        domain_reference_csv=str(reference_path.relative_to(ROOT)),domain_reference_sha256=sha(reference_path),
        feature_names=fitted.features,feature_units=final_features.set_index('feature_name').units.to_dict(),
        feature_definitions=final_features.set_index('feature_name').definition.to_dict(),
        training_ranges={name:dict(min=float(primary[name].min()),max=float(primary[name].max())) for name in fitted.features},
        training_scales=dict(zip(fitted.features,map(float,scales))),
        known_connected_family_ids=sorted(primary.connected_group.unique()),
        family_definition='Frozen framework/paper connected dependency groups. Metadata only, not a universal structural ontology or a formula match.',
        distance_warning_threshold=threshold,distance_definition='RMS of per-feature training-std standardized differences; zero-variance scale1. Threshold is95th percentile of training nearest-other-group distances.',
        generalization_warning=warning,uncertainty_calibrated=False,selected_feature_set=choice['selected_feature_set'],
        selected_parameter_id=choice['selected_parameter_id'],training_rows=61,training_groups=10,
        target_protocol_scope='Literature-reported DFT-NEB barriers; heterogeneous protocols and source geometry limitations remain.',
        original_source_labels_unchanged=True)
    (R/'checkpoint19_prediction_schema.json').write_text(json.dumps(schema,indent=2,allow_nan=False)+'\n')
    manifest=dict(checkpoint=19,status='final_exploratory_estimator_fitted_presentation_pending',
        fitted_UTC=datetime.now(timezone.utc).isoformat(),git_commit=git('rev-parse','HEAD'),
        input_file_hashes=gate['input_sha256'],frozen_history_manifest_sha256=sha(R/'checkpoint19_frozen_inputs.json'),
        population='B',training_paths=61,connected_groups=10,
        training_dataset_sha256=sha(R/'checkpoint19_modeling_dataset.csv'),
        training_path_ids=primary.canonical_path_id.tolist(),training_dataset_is_not_generalization_test=True,
        selected_configuration=choice,actual_feature_names=fitted.features,training_only_feature_exclusions=fitted.exclusions,
        final_estimator_fit_calls=engine.fit_count,model_artifact=str(model_path.relative_to(ROOT)),model_sha256=sha(model_path),
        native_serialization_roundtrip_predictions_exact=True,
        final_feature_manifest_sha256=sha(R/'checkpoint19_final_feature_manifest.csv'),prediction_schema_sha256=sha(R/'checkpoint19_prediction_schema.json'),
        source_code_sha256={str(p.relative_to(ROOT)):sha(p) for p in [Path(__file__),ROOT/'src/models/checkpoint19_training.py',ROOT/'src/models/migration_barrier_predictor.py']},
        reference_versions={'reference_master_sha256':sha(ROOT/'references/checkpoint19/reference_master.csv')},
        random_seed=404,validation_assignments='Original frozen CP16 threefold and connected-group LOGO; inner grouped selection',
        Python=platform.python_version(),package_versions={name:version(name) for name in ['numpy','pandas','scipy','scikit-learn','xgboost']},
        evaluation_manifest_sha256=sha(R/'checkpoint19_evaluation_manifest.json'),
        generalization_warning=warning,predictive_uncertainty_calibrated=False,
        no_DFT_MD_NN=True,no_commit_push=True)
    (R/'checkpoint19_final_model_run_manifest.json').write_text(json.dumps(manifest,indent=2,allow_nan=False)+'\n')
    verify();print('Finalized',choice['selected_feature_set'],choice['selected_parameter_id'],len(fitted.features),'features;61 training paths; native serialization exact. No training-set performance is reported as generalization.')


if __name__=='__main__':main()
