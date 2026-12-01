"""Predict a DFT migration barrier from the frozen CP19 feature contract.

No model fitting, feature imputation, formula-only inference, conductivity
conversion or calibrated uncertainty. Family metadata never enters the model.
"""
from __future__ import annotations
from functools import lru_cache
import hashlib,json,math
from pathlib import Path
import numpy as np
import pandas as pd
from xgboost import Booster,DMatrix

ROOT=Path(__file__).resolve().parents[2]
ARTIFACT_DIRECTORY=ROOT/'results/ml'


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


@lru_cache(maxsize=1)
def _load():
    path=ARTIFACT_DIRECTORY/'checkpoint19_prediction_schema.json'
    if not path.is_file():raise FileNotFoundError('Finalize the CP19 model before using its prediction interface.')
    schema=json.loads(path.read_text())
    model_path=ROOT/schema['model_artifact'];reference_path=ROOT/schema['domain_reference_csv']
    if digest(model_path)!=schema['model_sha256'] or digest(reference_path)!=schema['domain_reference_sha256']:
        raise RuntimeError('Model/reference artifact hash does not match the prediction contract')
    model=Booster();model.load_model(model_path)
    if model.feature_names!=schema['feature_names']:raise RuntimeError('Serialized model feature order is incompatible')
    return schema,model,pd.read_csv(reference_path)


def feature_contract():
    """Return a copy of the required names, units and representation version."""
    schema,_,_=_load()
    return dict(feature_names=list(schema['feature_names']),units=dict(schema['feature_units']),
                feature_schema_version=schema['feature_schema_version'],
                definitions=dict(schema['feature_definitions']),
                known_family_ids=list(schema['known_connected_family_ids']))


def _rejected(status,message):
    return dict(status=status,predicted_migration_barrier_eV=None,warnings=[message],
                predictive_uncertainty_eV=None,uncertainty_status='not_calibrated')


def predict_migration_barrier(candidate_features):
    """Validate a payload and return a barrier in eV plus applicability warnings.

    Required payload: ``features``, ``units``, ``feature_schema_version``.
    Optional ``structural_family`` is an existing connected-family ID with
    nonempty ``family_evidence``. This is a declared applicability relation,
    not automatic phase verification; formula similarity cannot establish it.
    """
    if not isinstance(candidate_features,dict):return _rejected('incompatible','A structured feature payload is required.')
    schema,model,reference=_load()
    if not all(isinstance(key,str) for key in candidate_features):return _rejected('incompatible','Payload field names must be strings.')
    allowed={'features','units','feature_schema_version','structural_family','family_evidence'}
    unexpected=set(candidate_features)-allowed
    if unexpected:return _rejected('incompatible','Unknown payload fields: '+', '.join(sorted(unexpected)))
    if not isinstance(candidate_features.get('features'),dict):return _rejected('incomplete','Missing feature-value dictionary; formula-only input is unsupported.')
    features=candidate_features['features'];names=schema['feature_names']
    if not all(isinstance(key,str) for key in features):return _rejected('incompatible','Feature names must be strings.')
    missing=set(names)-set(features);extra=set(features)-set(names)
    if missing:return _rejected('incomplete','Missing features: '+', '.join(sorted(missing)))
    if extra:return _rejected('incompatible','Unknown or unused feature names: '+', '.join(sorted(extra)))
    if candidate_features.get('feature_schema_version')!=schema['feature_schema_version']:
        return _rejected('incompatible','Feature representation/version differs from the fitted contract.')
    units=candidate_features.get('units')
    if not isinstance(units,dict) or set(names)-set(units):return _rejected('incomplete','An explicit unit is required for every feature.')
    for key in ['structural_family','family_evidence']:
        if key in candidate_features and candidate_features[key] is not None and not isinstance(candidate_features[key],str):
            return _rejected('incompatible','Optional family metadata must be text: '+key)
    for name in names:
        value=features[name]
        if isinstance(value,(bool,np.bool_)) or not isinstance(value,(int,float,np.integer,np.floating)) or not math.isfinite(float(value)):
            return _rejected('incompatible','Feature must be a finite real numeric value: '+name)
        if units[name]!=schema['feature_units'][name]:return _rejected('incompatible','Incompatible unit for '+name+': expected '+schema['feature_units'][name])
        if name=='feat_mobile_ion_Na' and float(value) not in {0.,1.}:return _rejected('incompatible','Mobile-ion identity must encode Li=0 or Na=1.')
        if 'host_fraction_' in name and not 0<=float(value)<=1:return _rejected('incompatible','Host elemental fraction outside [0,1]: '+name)
        if name in {'robust_hop_length_A','feat_hop_length_A','feat_mobile_ion_density_1e22_cm3',
                    'feat_volume_per_atom_A3','cp19_initial_point_voronoi_A3','cp19_host_Z_mean'} and value<=0:
            return _rejected('incompatible','Positive physical descriptor required: '+name)
        if name in {'cp19_initial_radial_distortion','cp19_host_Z_std'} and value<0:return _rejected('incompatible','Nonnegative descriptor required: '+name)
        if name=='cp19_initial_anion_q4' and not 0<=value<=1+1e-10:return _rejected('incompatible','Q4 must lie within [0,1].')
    x=np.array([float(features[name]) for name in names])
    if np.any(abs(x)>np.finfo(np.float32).max):return _rejected('incompatible','Feature magnitude exceeds the finite numerical representation used by the model.')
    low=np.array([schema['training_ranges'][name]['min'] for name in names])
    high=np.array([schema['training_ranges'][name]['max'] for name in names])
    scale=np.array([schema['training_scales'][name] for name in names])
    out=[name for i,name in enumerate(names) if x[i]<low[i]-1e-10 or x[i]>high[i]+1e-10]
    training=reference[names].to_numpy(float)
    distances=np.sqrt(np.mean(((training-x)/scale)**2,axis=1))
    nearest=np.argsort(distances,kind='stable')[:3]
    family=candidate_features.get('structural_family')
    evidence=candidate_features.get('family_evidence')
    family_compatible=isinstance(family,str) and family in schema['known_connected_family_ids'] and isinstance(evidence,str) and bool(evidence.strip())
    warnings=['Exploratory DFT migration-barrier estimate; no calibrated prediction interval.',
              schema['generalization_warning']]
    if out:warnings.append('Outside training feature range: '+', '.join(out))
    if not family_compatible:warnings.append('Structural-family relation is absent/unverified; a formula match does not establish it.')
    else:warnings.append('Family compatibility uses the supplied evidence; this API does not verify crystal phase or DFT protocol.')
    distant=float(distances[nearest[0]])>schema['distance_warning_threshold']
    if distant:warnings.append('Feature-space distance exceeds the training-only between-group warning threshold.')
    prediction=float(model.predict(DMatrix(pd.DataFrame([x],columns=names)))[0])
    if not math.isfinite(prediction):return _rejected('incompatible','The model did not produce a finite barrier; no replacement value is supplied.')
    if prediction<0:
        result=_rejected('incompatible','Negative raw model output is not accepted as a physical migration barrier; no clipping applied.')
        result['raw_model_output_eV']=prediction
        return result
    status='extrapolative' if out or distant or not family_compatible else 'in_domain'
    nearest_records=[]
    for idx in nearest:
        row=reference.iloc[int(idx)]
        nearest_records.append(dict(source_record_id=row.source_record_id,connected_group=row.connected_group,
            observed_training_barrier_eV=float(row.migration_barrier_eV),
            standardized_feature_distance=float(distances[int(idx)])))
    return dict(status=status,predicted_migration_barrier_eV=prediction,target_units='eV',
        warnings=warnings,outside_training_range_features=out,
        nearest_training_records=nearest_records,nearest_feature_distance=float(distances[nearest[0]]),
        distance_warning_threshold=schema['distance_warning_threshold'],
        family_metadata_compatible=bool(family_compatible),phase_or_protocol_verified_by_interface=False,
        predictive_uncertainty_eV=None,uncertainty_status='not_calibrated',
        model_sha256=schema['model_sha256'],target_scope='individual already enumerated Li/Na DFT migration pathway')
