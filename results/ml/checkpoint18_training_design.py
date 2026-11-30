"""Prespecify future grouped modeling, while NEVER importing/constructing a model.

Only feature contracts, eligibility gates and index assignments are executed.
There are no model-fitting or hyperparameter-search calls in this script.
"""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold,LeaveOneGroupOut

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path.insert(0,str(R))
from checkpoint18_preflight import verify

FORBIDDEN_FRAGMENTS=('barrier','kra','saddle','transition_state','prefactor','phonon','frequency',
    'kmc','diffusiv','mobility','target','source','paper','doi','group','family','material_id','edge_id')


def check_feature_names(names,registry):
    if not names or len(names)!=len(set(names)):
        raise ValueError('A nonempty, duplicate-free feature list is required')
    known=set(registry.feature_name)
    for name in names:
        if name not in known or not name.startswith('f_') or any(word in name.lower() for word in FORBIDDEN_FRAGMENTS):
            raise ValueError('Unknown or potentially leaking feature: '+name)
        record=registry.set_index('feature_name').loc[name]
        if record.leakage_class!='pre_target_structural_or_condition' or bool(record.target_NEB_path_or_transition_state_required) or bool(record.target_KMC_required):
            raise ValueError('Target-dependent feature rejected: '+name)
    return True


def readiness_level(families):
    if families<10:return 'BLOCKED_fewer_than_10_independent_families'
    if families<20:return 'exploratory_fixed_configuration_only'
    if families<30:return 'exploratory_grouped_model_selection'
    return 'preferred_initial_grouped_modeling_gate'


def split_indices(groups):
    groups=np.asarray(groups)
    unique=np.unique(groups)
    if len(unique)<3:return []
    assignments=[]
    for method,splitter in [('GroupKFold3',GroupKFold(n_splits=3)),('LeaveOneFamilyOut',LeaveOneGroupOut())]:
        for fold,(train,test) in enumerate(splitter.split(np.zeros((len(groups),1)),groups=groups)):
            if set(groups[train])&set(groups[test]):raise AssertionError('Family leakage')
            for role,indices in [('train',train),('test',test)]:
                assignments.extend(dict(method=method,fold=fold,row_index=int(i),family=str(groups[i]),role=role) for i in indices)
    return assignments


def main():
    verify();data=pd.read_csv(R/'checkpoint18_dft_mobility_feature_dataset.csv')
    registry=pd.read_csv(R/'checkpoint18_mobility_feature_registry.csv')
    blocks={name:registry[(registry.block==name)&registry.primary_proposed].feature_name.tolist()
            for name in ['composition','global_structure','mobile_sublattice','local_geometry','network_topology','operating_conditions']}
    # Composition closure and occupancy-vacancy redundancy are explicit. The
    # fine elemental schema remains an ablation, not a requirement to include
    # every sparse element in the first small-family model.
    core_composition=[f for f in ['f_mobile_is_Na','f_mobile_count_per_host_atom','f_vacancy_fraction',
        'f_host_fraction_O','f_host_fraction_F','f_host_fraction_S','f_host_fraction_P','f_host_fraction_Si',
        'f_host_transition_metal_fraction','f_TM_atomic_number_mean'] if f in set(registry.feature_name)]
    sets={'composition_core':core_composition,'composition_full_ablation':blocks['composition'],
        'global_structure_addition':blocks['global_structure'],'mobile_sublattice_addition':blocks['mobile_sublattice'],
        'local_geometry_addition':blocks['local_geometry'],
        'network_topology_PLANNED_NOT_AVAILABLE':registry[registry.block=='network_topology'].feature_name.tolist(),
        'operating_conditions_raw_T_ablation':['f_temperature_K'],
        'operating_conditions_Arrhenius_coordinates':['f_inverse_temperature_Kinv','f_log10_temperature_K'],
        'combined_available_structural_proposal':sorted(set(core_composition+blocks['global_structure']+blocks['mobile_sublattice']+blocks['local_geometry']+['f_inverse_temperature_Kinv','f_log10_temperature_K']))}
    for names in sets.values():check_feature_names(names,registry)
    # The following optional electronic variables are NOT in any primary set.
    electronic=dict(feature_names=['optional_DFT_band_gap_eV','optional_DFT_DOS_at_Fermi','optional_DFT_charge_redistribution'],
        status='not available in archived cohort; separate calculation/protocol block',
        Materials_Project_values='external annotations only; not silently mixed with primary DFT feature cohort')
    eligible=data[data.target_valid & data.primary_cathode_population_eligible].copy()
    families=int(eligible.structural_family.nunique())
    assignments=split_indices(eligible.structural_family.to_numpy())
    assignment_columns=['method','fold','row_index','family','role']
    pd.DataFrame(assignments,columns=assignment_columns).to_csv(R/'checkpoint18_grouped_validation_assignments.csv',index=False)
    statuses=[]
    for mid,group in data.groupby('material_id'):
        row=group.iloc[0]
        proposed=sets['combined_available_structural_proposal']
        numeric=group[proposed].apply(pd.to_numeric,errors='coerce').replace([np.inf,-np.inf],np.nan)
        missing=sorted(numeric.columns[numeric.isna().any()].tolist())
        statuses.append(dict(material_id=mid,structural_family=row.structural_family,planned_condition_rows=len(group),
            valid_target_rows=int(group.target_valid.sum()),primary_cathode_eligible=bool(row.primary_cathode_population_eligible),
            complete_kinetic_network=False,verified_prefactors=False,validated_material_KMC=False,
            DFT_complete_site_geometry=False,uniform_DFT_cell_protocol_accepted=False,
            feature_structural_block_available=True,network_feature_block_complete=False,
            combined_proposed_numeric_features_complete=not missing,
            missing_combined_proposed_features=';'.join(missing),
            structural_feature_provenance_accepted_for_final_physical_target=False,
            independent_cathode_families_with_valid_labels=families,training_gate=readiness_level(families),
            decision='NOT_READY_TARGET_GENERATION_INCOMPLETE',
            exact_next_requirement='aligned equilibrium cell/configuration; complete mechanism graph; verified IS/TS phonons and rates; KMC convergence; then independent families'))
    pd.DataFrame(statuses).to_csv(R/'checkpoint18_xgboost_training_readiness.csv',index=False)
    manifest=dict(target=dict(primary='log10(mu_charge_cm2_Vs)',units='cm^2/(V*s)',
        conversion='mu_charge_cm2_Vs = abs(q)*D_charge_m2_s/(kB*T)*1e4',
        carrier_basis='all modeled Li+ or Na+ ions; same N as collective Einstein expression',
        scalarization='trace(mu_tensor)/3 in full 3D Cartesian space, including nonpercolating zero directions; directional tensors retained',
        incomplete_graph_directions='unknown, never set to zero merely because paths are missing; true blocked directions require a validated network',
        zero_mobility='log target undefined; retain censored/bounded status rather than inserting an arbitrary floor',
        missing_target_imputation='forbidden'),
        target_physics_cohort='one explicit accepted target_physics_model_id and harmonic approximation in addition to electronic protocol_id; classical/quantum labels never silently mixed; currently unselected',
        feature_sets=sets,optional_electronic_block=electronic,
        preprocessing=dict(fit_scope='training fold only',numeric_imputation='disabled in the prepared handoff: require a complete explicitly reported feature block; any later imputation requires a separately reviewed fold-only procedure; no target imputation',
            scaling='training-fold StandardScaler for Ridge only',categorical_encoding='training-fold one-hot with unknown categories handled explicitly',
            missingness='scientific missingness audited; no source-specific acquisition indicators used as proxy targets',
            constants='remove using training-fold variance only; Li/Na identity currently constant in LiTraj',
            selection='no target-driven global feature selection; elemental closure and algebraic duplicates handled in declared ablations'),
        validation=dict(primary='three-fold structural-family GroupKFold; all SOC/T observations grouped',
            sensitivity='leave-one-family-out where feasible',
            structural_family_rule='union related polymorphs/SOC and verified prototype-equivalent substituted compositions; MP ID alone is insufficient',
            source_family_proposal='checkpoint18_structural_family_proposal.csv:305 conservative grouping proposals across867 parents; none counted as a family with accepted mobility labels',
            current_assignments='none: zero eligible labels; no fictitious material folds generated',
            nested_selection='outer grouped evaluation; inner grouped selection only when family gate permits',
            group_bootstrap='2000 bootstrap resamples of held-out families; aggregate family-level MAE with uncertainty; not row bootstrap',
            bootstrap_scope='conditional on the saved out-of-family predictions; no estimator refits, target-systematic uncertainty or full learning-procedure uncertainty included; fold overlap is not independent evidence',
            baseline_comparison='compare paired errors on identical held-out families; report equal-family error differences, not only overlapping marginal confidence intervals',
            aggregation='report pooled OOF MAE/RMSE/R2 and equal-family MAE; all log10 mobility units',
            external_holdout='prospective independent phase/SOC/T-matched literature set; none currently conversion-ready; reviewed values are context, not a blind test'),
        models_to_compare=dict(training_fold_median={'strategy':'median'},
            Ridge={'alphas':[.1,1.,10.,100.],'fit_scope':'training folds only; not executed'},
            XGBoost={'objective':'reg:squarederror','learning_rate':.03,'max_depth':2,'n_estimators':200,
                'min_child_weight':5,'subsample':.8,'colsample_bytree':.8,'reg_alpha':0.,'reg_lambda':10.,
                'random_state':404,'n_jobs':1,'tree_method':'hist','not_executed':True}),
        search_design=dict(families_under_10='blocked',families_10_19='one fixed configuration; exploratory only',
            families_20_29={'n_estimators':[100,200],'max_depth':[2,3],'max_trials':4},
            families_30_plus={'n_estimators':[100,200],'max_depth':[2,3],'min_child_weight':[3,5],'max_trials':8},
            caveat='planning thresholds, not guarantees of accuracy or statistical power'),
        thermal_representation=dict(reason='log(mu) has both activated-rate 1/T and Einstein -log(T) terms under fixed-phase harmonic assumptions',
            caveat='known condition transforms, not learned activation-energy inputs or a hard physical constraint; phases, rates and prefactors can depend on temperature',
            experiment='compare raw T against 1/T + log10(T) with identical grouped folds; do not optimize temperature representations against an external holdout',
            domain='planned300/400/500K only after each phase/configuration/model is accepted at those conditions; extra temperatures do not add families',
            extrapolation='tree ensembles are piecewise constant outside observed numeric split ranges; reciprocal/log transforms do not create Arrhenius extrapolation or hard physical constraints',
            evaluation_scope='family-grouped tests assess unseen chemistry at supported conditions; a within-family temperature interpolation study is separate and cannot establish new-family generalization'),
        ablations=['composition','+global','+sublattice','+local','+DFT-aligned geometric network when available',
            'combined geometry without raw supercell axes','optional electronic block evaluated separately'],
        training_executed=False,valid_target_rows=len(eligible),independent_valid_families=families,
        status='NOT_READY_TARGET_GENERATION_INCOMPLETE')
    (R/'checkpoint18_feature_set_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    leakage=[]
    excluded=['migration_barrier_eV','KRA_barrier_eV','transition_state_energy','transition_state_geometry',
        'Vineyard_prefactor_used_in_target','IS_TS_phonon_frequencies','KMC_rates','KMC_diffusivity','KMC_mobility',
        'target_derived_statistics','material_id','edge_id','source_member','paper_DOI','structural_family','official_dataset_split',
        'MP_parent_graph_features_in_strict_DFT_matrix','raw_supercell_lattice_axes','numeric_spacegroup_as_ordinal']
    excluded+=['rate_sensitivity_of_same_target','state_free_energy_used_in_target_rates',
        'optional_hybrid_endpoint_geometry_in_equilibrium_only_feature_set','NEB_energy_reference_barrier_shift',
        'target_derived_network_truncation_bound','target_derived_classical_prefactor_uncertainty']
    for variable in excluded:
        leakage.append(dict(variable=variable,classification='excluded_predictive_input',
            reason='target construction/post-target information' if variable in ['rate_sensitivity_of_same_target','state_free_energy_used_in_target_rates'] or any(x in variable for x in ['barrier','KRA','transition','prefactor','phonon','KMC','target_derived']) else
                'identifier/group/source shortcut' if any(x in variable for x in ['id','source','DOI','family','split']) else
                'mixed structural fidelity or representation artifact',available_for_audit_only=True))
    pd.DataFrame(leakage).to_csv(R/'checkpoint18_feature_leakage_classification.csv',index=False)
    verify();print('Prespecified future design; models imported/constructed/trained: 0; eligible independent families:',families)


if __name__=='__main__':main()
