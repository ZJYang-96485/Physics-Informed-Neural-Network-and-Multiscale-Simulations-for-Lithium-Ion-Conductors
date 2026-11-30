"""Read-only physical-target handoff. No estimator or fit operation is imported.

Review flags summarize scientific acceptance; they are not inferred from a
filename, hash or formula. A hash proves file identity, not physical validity.
The consumer must also audit the linked calculation/uncertainty evidence.
"""
import hashlib
from pathlib import Path
import numpy as np
from .checkpoint18_transport_ontology import charge_diffusion_to_mobility,scalarize_full_space

GATES=('phase_verified','protocol_verified','structural_family_verified',
       'complete_rate_network_verified','endpoint_minima_verified','saddle_modes_verified',
       'phonon_convergence_verified','detailed_balance_verified','configuration_model_verified',
       'KMC_converged','strict_DFT_feature_geometry_accepted')
EVIDENCE_ROLES=('DFT_protocol','phase_and_configuration','complete_rate_network',
                'IS_TS_modes_and_rates','KMC_convergence_and_uncertainty','independent_features')
IDENTITY_FIELDS=('observation_id','material_id','phase_identity','formula','mobile_ion',
                 'protocol_id','structural_family','configuration_or_ensemble_id',
                 'target_physics_model_id','target_harmonic_approximation')
CARRIER_BASIS='all explicitly modeled mobile ions; collective Einstein normalization'


def true_flag(value):
    """Do not accept strings, integers or NaN as scientific approval."""
    return isinstance(value,(bool,np.bool_)) and bool(value)


def artifact_check(item,root):
    root=Path(root).resolve()
    path=(root/item['relative_path']).resolve()
    if not path.is_relative_to(root):raise ValueError('Evidence path must remain within the project')
    if not path.is_file():raise ValueError('Missing physical evidence artifact')
    actual=hashlib.sha256(path.read_bytes()).hexdigest()
    if actual!=item.get('sha256'):raise ValueError('Physical evidence hash mismatch')
    if item.get('role') not in EVIDENCE_ROLES:raise ValueError('Unknown physical evidence role')
    return item['role']


def validate_physical_target(record,feature_row,root):
    """Validate one independently accepted phase/SOC/T target against its inputs.

    Returns recomputed mobility from the supplied charge tensor. It never
    invents a target from a barrier, prefactor, tracer coefficient or metadata.
    Uncertainty here is the reported statistical interval, with physical-systematic
    limitations documented separately; agreement does not validate those assumptions.
    """
    for name in IDENTITY_FIELDS:
        if not isinstance(record.get(name),str) or not record[name].strip():
            raise ValueError('Missing target identity: '+name)
        if str(feature_row.get(name,''))!=record[name]:raise ValueError('Target/feature identity mismatch: '+name)
    if record.get('fidelity')!='DFT':raise ValueError('Primary physical target must be DFT-aligned')
    if record['configuration_or_ensemble_id'].upper().startswith(('PLANNED','UNRESOLVED','UNKNOWN','PENDING')):
        raise ValueError('Accepted vacancy configuration or physical ensemble identity required')
    if (record['target_harmonic_approximation'] not in ['classical','quantum_harmonic'] or
        record['target_physics_model_id'].upper().startswith(('UNSELECTED','UNKNOWN','PENDING'))):
        raise ValueError('Explicit accepted target physics model and harmonic approximation required')
    if true_flag(record.get('synthetic_only',True)):raise ValueError('Synthetic targets cannot enter the material cohort')
    if not isinstance(record.get('synthetic_only'),(bool,np.bool_)):
        raise ValueError('Explicit boolean synthetic_only=False required')
    for name in GATES:
        if not true_flag(record.get(name)):raise ValueError('Physical target acceptance missing: '+name)
    if record.get('carrier_basis')!=CARRIER_BASIS:
        raise ValueError('Target must use all modeled ions in the collective normalization')
    if record.get('mobile_ion') not in ['Li','Na'] or isinstance(record.get('charge_number'),(bool,np.bool_)) or record.get('charge_number')!=1:
        raise ValueError('This primary cohort requires explicitly identified monovalent Li or Na')
    count=record.get('modeled_mobile_ion_count')
    if isinstance(count,(bool,np.bool_)) or not isinstance(count,(int,np.integer)) or count<1:
        raise ValueError('Positive integer modeled-ion count required')
    T=float(record.get('temperature_K',np.nan));vf=float(record.get('vacancy_fraction',np.nan))
    if not np.isfinite([T,vf]).all() or T<=0 or not 0<vf<1:
        raise ValueError('Positive temperature and explicit vacancy-model fraction in(0,1) required')
    if not np.isclose(T,float(feature_row.get('f_temperature_K',np.nan)),rtol=0,atol=1e-9):
        raise ValueError('Target and feature temperatures differ')
    if not np.isclose(vf,float(feature_row.get('f_vacancy_fraction',np.nan)),rtol=0,atol=1e-12):
        raise ValueError('Target and feature vacancy fractions differ')
    if int(feature_row.get('atom_count',0))<count:
        raise ValueError('Modeled mobile-ion count exceeds feature-structure atom count')
    feature_mobile_fraction=float(feature_row.get('f_mobile_atom_fraction',np.nan))
    feature_count=feature_mobile_fraction*float(feature_row.get('atom_count',np.nan))
    if not np.isclose(feature_count,count,rtol=0,atol=1e-6):
        raise ValueError('Modeled carrier count does not match feature-structure composition')
    roles={artifact_check(item,root) for item in record.get('evidence_artifacts',[])}
    if not set(EVIDENCE_ROLES).issubset(roles):raise ValueError('Physical evidence bundle is incomplete')
    tensor=charge_diffusion_to_mobility(record['D_charge_tensor_m2_s'],T)
    target=scalarize_full_space(tensor)
    if target['log10_mobility_cm2_Vs'] is None:
        raise ValueError('Zero mobility has no finite regression log target; preserve bounded/censored status')
    reported=float(record.get('target_log10_mobility_cm2_Vs',np.nan))
    if not np.isfinite(reported) or not np.isclose(reported,target['log10_mobility_cm2_Vs'],rtol=0,atol=1e-10):
        raise ValueError('Reported log mobility disagrees with tensor, units or normalization')
    uncertainty=record.get('statistical_uncertainty',{})
    lo=float(uncertainty.get('log10_lower',np.nan));hi=float(uncertainty.get('log10_upper',np.nan))
    level=float(uncertainty.get('confidence_level',np.nan))
    if not np.isfinite([lo,hi,level]).all() or not lo<=reported<=hi or not 0<level<1:
        raise ValueError('Finite documented statistical interval containing target required')
    if not isinstance(uncertainty.get('method'),str) or not uncertainty['method'].strip():
        raise ValueError('Statistical uncertainty method required')
    if not isinstance(record.get('physical_systematic_limitations'),str) or not record['physical_systematic_limitations'].strip():
        raise ValueError('Physical systematic limitations must be stated separately')
    return dict(target_log10_mobility_cm2_Vs=reported,
                target_mobility_cm2_Vs=target['mobility_cm2_Vs'],
                target_mu_tensor_cm2_Vs=tensor.tolist(),target_valid=True,
                warning='contract checks provenance and consistency; scientific review flags require independent evidence review')


def prepare_numeric_handoff(frame,features,registry,physical_records,root):
    """Return approved numeric arrays/family labels only; never fit or impute.

    Missing targets are rejected rather than silently dropped. A caller must
    explicitly select and report its population before using this function.
    Preprocessing, optional model selection and metrics remain future work.
    """
    from results.ml.checkpoint18_training_design import check_feature_names,readiness_level
    check_feature_names(features,registry)
    if frame.empty:raise ValueError('No accepted material target population')
    if not frame.observation_id.is_unique:raise ValueError('Duplicate phase/SOC/T observation IDs')
    if frame.protocol_id.nunique(dropna=False)!=1 or frame.protocol_id.isna().any():
        raise ValueError('One accepted same-protocol cohort required')
    for field in ['target_physics_model_id','target_harmonic_approximation']:
        if field not in frame or frame[field].isna().any() or frame[field].nunique(dropna=False)!=1:
            raise ValueError('One explicitly identified target physics cohort required: '+field)
    if frame.structural_family.isna().any() or frame.structural_family.eq('').any():
        raise ValueError('Missing structural family assignment')
    if not frame.primary_cathode_population_eligible.map(true_flag).all():
        raise ValueError('Non-cathode or provisional identity excluded from primary handoff')
    targets=[]
    for row in frame.to_dict(orient='records'):
        if not true_flag(row.get('target_valid')):raise ValueError('Explicit missing or invalid target remains')
        if row['observation_id'] not in physical_records:raise ValueError('Missing physical target record')
        verified=validate_physical_target(physical_records[row['observation_id']],row,root)
        if not np.isclose(float(row['target_log10_mobility_cm2_Vs']),verified['target_log10_mobility_cm2_Vs'],rtol=0,atol=1e-10):
            raise ValueError('Dataset target differs from accepted physical record')
        targets.append(verified['target_log10_mobility_cm2_Vs'])
    families=frame.structural_family.nunique()
    gate=readiness_level(families)
    if families<10:raise ValueError('Training blocked: '+gate)
    X=frame.loc[:,features].to_numpy(float)
    if not np.isfinite(X).all():raise ValueError('Incomplete features: choose a reported available block; no silent imputation')
    return dict(X=X,y=np.asarray(targets),groups=frame.structural_family.to_numpy(),
                observation_ids=frame.observation_id.to_numpy(),feature_names=list(features),
                protocol_id=str(frame.protocol_id.iloc[0]),
                target_physics_model_id=str(frame.target_physics_model_id.iloc[0]),
                target_harmonic_approximation=str(frame.target_harmonic_approximation.iloc[0]),
                gate=gate,models_constructed=0,models_fitted=0)
