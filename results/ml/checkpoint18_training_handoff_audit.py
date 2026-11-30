"""Audit actual pending targets and the frozen/new training interfaces, no fit."""
import ast,json,sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify,sha
from checkpoint18_training_design import check_feature_names
from src.transport.checkpoint18_target_contract import GATES,EVIDENCE_ROLES,CARRIER_BASIS,IDENTITY_FIELDS,prepare_numeric_handoff


def main():
    verify();data=pd.read_csv(R/'checkpoint18_dft_mobility_feature_dataset.csv')
    registry=pd.read_csv(R/'checkpoint18_mobility_feature_registry.csv')
    design=json.loads((R/'checkpoint18_feature_set_manifest.json').read_text())
    for names in design['feature_sets'].values():check_feature_names(names,registry)
    old=ROOT/'src/transport/mobility_xgboost.py';tree=ast.parse(old.read_text())
    future=ROOT/'src/transport/checkpoint18_future_modeling.py';ast.parse(future.read_text())
    fit_calls=[node.lineno for node in ast.walk(tree) if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr=='fit']
    # Static parsing does not import or invoke frozen model functions.
    old_fields=['log10_mu_charge_cm2_Vs','temperature_K','soc','fidelity','network_complete',
        'attempt_frequency_verified','kmc_converged','phase_verified','structural_family_verified',
        'protocol_verified','detailed_balance_verified','physical_tests_passed']
    records=[]
    for row in data.to_dict(orient='records'):
        records.append(dict(observation_id=row['observation_id'],material_id=row['material_id'],
            structural_family=row['structural_family'],target_valid=bool(row['target_valid']),
            finite_log_target=bool(np.isfinite(row['target_log10_mobility_cm2_Vs'])),
            accepted_physical_record_available=False,eligible_for_training_handoff=False,
            disposition='retain planned row; physical network/modes/rates/KMC target not generated',
            no_target_imputation=True))
    pd.DataFrame(records).to_csv(R/'checkpoint18_training_handoff_audit.csv',index=False)
    blocks=[]
    for scope,population in [('all_planned_rows',data),('preferred_cathode_only',data[data.primary_cathode_population_eligible])]:
        reason=''
        try:prepare_numeric_handoff(population,['f_temperature_K'],registry,{},ROOT)
        except ValueError as error:reason=str(error)
        if not reason:raise AssertionError('Pending material targets incorrectly passed the handoff: '+scope)
        blocks.append(dict(population=scope,rows=len(population),valid_targets=int(population.target_valid.sum()),
            blocked=True,block_reason=reason,estimator_imports_or_fits=0))
    blocked_reason=blocks[0]['block_reason']
    schema=dict(schema_version='CP18_physical_target_handoff_v3',
        intended_unit='one accepted material phase and exact vacancy/SOC at one temperature',
        identity_fields=list(IDENTITY_FIELDS),
        target_physics_identity=dict(target_physics_model_id='one accepted common physical generation model, separate from electronic DFT protocol; unselected placeholders forbidden',
            target_harmonic_approximation='classical OR quantum_harmonic; no silent mixing in one modeling population',
            pending_dataset_status='all21 rows explicitly UNSELECTED_REQUIRES_PHYSICAL_PROTOCOL_REVIEW; no physical label inferred'),
        condition_fields=dict(temperature_K='positive kelvin, exactly matches feature row',
            configuration_or_ensemble_id='explicit accepted defect ordering or independently justified physical ensemble; phase/formula/SOC alone are insufficient; planned placeholders forbidden',
            vacancy_fraction='strictly between0and1 for current vacancy model, matches feature row',
            modeled_mobile_ion_count='integer, matches feature-structure composition',charge_number=1),
        physical_fields=dict(fidelity='DFT',synthetic_only=False,carrier_basis=CARRIER_BASIS,
            D_charge_tensor_m2_s='finite symmetric positive-semidefinite3x3 collective tensor in all-modeled-ion convention',
            target_log10_mobility_cm2_Vs='recomputed as log10(trace(e*D/kBT*1e4)/3); true zero retains bounded status',
            statistical_uncertainty='confidence_level, log10_lower, log10_upper, method; independent-seed/time-convergence evidence',
            physical_systematic_limitations='state separately from statistical interval'),
        required_acceptance_flags=list(GATES),
        evidence_artifacts=dict(required_roles=list(EVIDENCE_ROLES),
            per_artifact_fields=['relative_path','sha256','role'],
            caveat='file hashes establish identity, not physical correctness; scientific flags require independent review'),
        import_procedure='explicitly select/report a same-protocol verified cathode population; validate each physical record; apply family gate; then prepare arrays/folds',
        automatic_label_conversion=False,synthetic_targets_allowed=False,missing_target_imputation=False)
    (R/'checkpoint18_target_generation_schema.json').write_text(json.dumps(schema,indent=2)+'\n')
    audit=dict(status='interface_checked_no_training',planned_rows=len(data),accepted_physical_records=0,
        valid_material_targets=int(data.target_valid.sum()),frozen_checkpoint17_model_module_sha256=sha(old),
        checkpoint17_fit_call_sites_statically_inspected=fit_calls,
        checkpoint17_fields_absent_from_new_table=[x for x in old_fields if x not in data],
        old_feature_allowlist_compatible_with_new_f_prefix=False,
        direct_automatic_call_of_old_training_workflow=False,
        new_pre_fit_entry='src.transport.checkpoint18_target_contract.prepare_numeric_handoff',
        prepared_future_evaluation_entry='src.transport.checkpoint18_future_modeling.grouped_evaluate_accepted_population',
        future_entry_default='execute_training=False; raises before physical validation or estimator imports',
        future_entry_sha256=sha(future),future_fit_branch_validation='statically inspected only; never executed during CP18',
        current_expected_block=blocked_reason,estimator_imports_or_construction=0,model_fit_calls_executed=0,
        actual_population_handoff_checks=blocks,
        future_training_action='use the CP18 feature-set/configuration manifest after this physical handoff passes; retain frozen CP17 as historical, do not rename new features into its old allowlist',
        future_training_scope='prepared fixed median/Ridge/XGBoost grouped evaluation body exists; actual fitting/evaluation remain disabled during this sprint')
    (R/'checkpoint18_training_interface_audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    verify();print(json.dumps(audit,indent=2))


if __name__=='__main__':main()
