"""Read-only final integrity checks; creates a separate verification record.

No model construction, training, DFT, downloads, commits or pushes. A preliminary
mode lists unfinished evidence without declaring a final pass. Statistical
interval coverage is reported, never used to discard unfavorable diagnostics.
"""
import argparse,ast,json,subprocess,sys
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
import pandas as pd
import nbformat

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify,sha


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--preliminary',action='store_true');args=ap.parse_args()
    checks=[]
    def check(name,condition,detail=''):
        checks.append(dict(check=name,passed=bool(condition),detail=detail))
    def load(name):
        p=R/name
        return json.loads(p.read_text()) if p.is_file() else {}
    frozen=verify();check('692frozen historical files unchanged',len(frozen['frozen_files'])==692)
    for name,digest in frozen.get('source_archives',{}).items():
        p=Path(name);check('original local source archive hash '+p.name,p.is_file() and sha(p)==digest)
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    revision=load('checkpoint18_notebook_documentation_revision.json')
    if revision.get('baseline_commit'):
        check('documentation checkout commit unchanged',head==revision['baseline_commit'])
        tracked=set(subprocess.check_output(['git','diff','--name-only','HEAD'],cwd=ROOT,text=True).splitlines())
        check('tracked changes confined to documentation follow-up',
            tracked<=set(revision.get('permitted_documentation_paths',[]))
            and revision.get('scientific_output_changes')==0,
            'Original completed sprint verification is preserved separately; no commits are made by this follow-up.')
    else:
        check('input commit unchanged',head==frozen['git_commit'])
        check('no tracked file changes',not subprocess.check_output(['git','diff','--name-only','HEAD'],cwd=ROOT,text=True).strip())
    required=['Day16_Pre_XGBoost_Ionic_Mobility_Preparation.md','checkpoint18_run_manifest.json',
        'checkpoint18_litraj_barrier_reconciliation.csv','checkpoint18_litraj_source_integrity_report.md',
        'checkpoint18_cathode_pilot_candidates.csv','checkpoint18_complete_network_registry.csv',
        'checkpoint18_missing_path_manifest.csv','checkpoint18_mobility_feature_registry.csv',
        'checkpoint18_dft_mobility_feature_dataset.csv','checkpoint18_external_literature_validation.csv',
        'checkpoint18_xgboost_training_readiness.csv','checkpoint18_calculation_manifest.csv','checkpoint18_reference_audit.csv']
    check('required deliverables exist',all((R/n).is_file() for n in required))
    candidate_notes=pd.read_csv(R/'checkpoint18_candidate_target_readiness_manifest.csv')
    check('seven separate candidate target-readiness reports verified',len(candidate_notes)==7 and candidate_notes.material_id.is_unique and candidate_notes.valid_material_targets.eq(0).all() and all((R/row.report).is_file() and sha(R/row.report)==row.report_sha256 for row in candidate_notes.itertuples()))
    barriers=pd.read_csv(R/'checkpoint18_litraj_barrier_reconciliation.csv')
    check('all1681 source labels retain official range',len(barriers)==1681 and barriers.edge_id.is_unique and bool(barriers.original_equals_source_range.all()))
    check('262internal-minimum discrepancies retained',int(barriers.minimum_is_internal.sum())==262)
    identities=pd.read_csv(R/'checkpoint18_path_geometry_integrity.csv')
    check('every source hop exact parent/periodic mapping',len(identities)==1681 and identities.exact_source_hop_verified.all())
    count=load('checkpoint18_litraj_count_reconciliation.json')
    check('867/876definitions separately preserved',count.get('index_unique_material_ids')==867 and count.get('publication_reported_structures')==876)
    energy=load('checkpoint18_litraj_energy_reference_summary.json')
    check('both named energy fields audited across9261images',energy.get('images')==9261 and energy.get('paths_with_both_named_fields')==1681 and energy.get('original_source_labels_changed')==0)
    source_cell=load('checkpoint18_source_cell_state_graph_summary.json')
    check('56explicit source-cell vacancy states;8exact directional archive links',source_cell.get('state_rows')==56 and source_cell.get('exact_directional_source_references')==8 and source_cell.get('accepted_free_energies_or_rates')==0)
    full_events=pd.read_csv(R/'checkpoint18_source_cell_vacancy_events.csv')
    check('source-cell event vectors verified; all736candidate rates missing',len(full_events)==736 and full_events.accepted_rate_s.isna().all() and full_events.source_cell_vector_lift_error_A.max()<1e-7)
    symmetry=load('checkpoint18_source_cell_symmetry_summary.json')
    check('finite source-cell geometric symmetry audited without kinetic reuse',symmetry.get('full_species_operations_verified') is True and symmetry.get('accepted_rate_or_phonon_equivalence_classes')==0)
    tolerance=pd.read_csv(R/'checkpoint18_source_cell_symmetry_tolerance.csv')
    cathode=tolerance[tolerance.material_id=='mp-559240'].set_index('symmetry_tolerance_A')
    check('cathode symmetry tolerance dependence explicitly retained',int(cathode.loc[.001,'ideal_vacancy_site_classes'])==8 and int(cathode.loc[.01,'ideal_vacancy_site_classes'])==1)
    closure=load('checkpoint18_cutoff_closure_summary.json')
    check('14cutoff sensitivity cases without kinetic completeness claim',closure.get('cutoff_rows')==14 and closure.get('accepted_rates')==0 and closure.get('physical_labels_generated')==0)
    lifts=load('checkpoint18_periodic_lift_summary.json')
    check('75periodic graphs audited with exact winding-lattice arithmetic',lifts.get('graphs_audited')==75 and lifts.get('exact_integer_arithmetic') is True and lifts.get('full_source4p5A_geometric_lifts_connected') is True and lifts.get('material_labels_generated')==0)
    truncation=load('checkpoint18_network_truncation_summary.json')
    check('conditional truncation tool creates no real bounds or labels',truncation.get('synthetic_only') is True and truncation.get('real_pilot_truncation_bounds_generated')==0 and truncation.get('material_mobility_labels_generated')==0)
    check('conditional truncation implementation hashes current',bool(truncation.get('code_sha256')) and all((ROOT/p).is_file() and sha(ROOT/p)==h for p,h in truncation.get('code_sha256',{}).items()))
    truncation_readiness=pd.read_csv(R/'checkpoint18_network_truncation_readiness.csv')
    check('both real-pilot truncation bounds explicitly unavailable',len(truncation_readiness)==2 and not truncation_readiness.truncation_bound_ready.any() and truncation_readiness[['D_lower_m2_s','D_upper_m2_s']].isna().all().all())
    endpoint_pairs=load('checkpoint18_relaxed_endpoint_correspondence_summary.json')
    check('12relaxed endpoint comparisons without basin/spectrum promotion',endpoint_pairs.get('source_endpoint_pairs')==12 and endpoint_pairs.get('all_basin_and_spectrum_reuse_approvals_remain_false') is True)
    shape_controls=load('checkpoint18_supercell_shape_summary.json')
    check('14commensurate cell shapes independently checked;4unrelaxed controls',shape_controls.get('commensurate_shape_candidates')==14 and shape_controls.get('new_unrelaxed_inputs')==4 and shape_controls.get('independent_Minkowski_checks_passed') is True and shape_controls.get('valid_material_labels')==0)
    data=pd.read_csv(R/'checkpoint18_dft_mobility_feature_dataset.csv');registry=pd.read_csv(R/'checkpoint18_mobility_feature_registry.csv')
    check('21planned rows;0valid real targets',len(data)==21 and not data.target_valid.any() and data.target_log10_mobility_cm2_Vs.isna().all() and data.target_mobility_cm2_Vs.isna().all())
    check('physical target approximation explicitly unselected',data.target_physics_model_id.str.startswith('UNSELECTED').all() and data.target_harmonic_approximation.str.startswith('UNSELECTED').all())
    check('vacancy configuration identity stays a planned source reference',data.configuration_or_ensemble_id.str.startswith('PLANNED').all())
    check('no invented strict DFT network values',data[['f_network_dimension_DFT_aligned','f_network_degree_mean_DFT_aligned','f_network_straight_line_clearance_mean_A']].isna().all().all())
    from checkpoint18_training_design import check_feature_names
    design=load('checkpoint18_feature_set_manifest.json')
    for names in design['feature_sets'].values():check_feature_names(names,registry)
    check('no actual model fits/folds with0families',not design['training_executed'] and design['independent_valid_families']==0 and len(pd.read_csv(R/'checkpoint18_grouped_validation_assignments.csv'))==0)
    legacy=registry.set_index('feature_name').loc['f_four_nearest_anion_tetra_angle_variance_deg2_mean']
    check('legacy ordering-dependent shape excluded',not legacy.primary_proposed and legacy.leakage_class=='representation_dependent_audit_only')
    available=pd.read_csv(R/'checkpoint18_feature_availability.csv')
    check('availability covers every planned row and registered feature',len(available)==len(data)*len(registry) and not available.duplicated(['observation_id','feature_name']).any())
    optional_electronic=load('checkpoint18_optional_electronic_summary.json')
    optional_values=pd.read_csv(R/'checkpoint18_optional_electronic_availability.csv')
    check('optional electronic block separate;63missing values without MP substitution',len(optional_values)==63 and not optional_values.available.any() and optional_values.value.isna().all() and optional_electronic.get('Materials_Project_values_substituted') is False and optional_electronic.get('primary_feature_registry_unchanged') is True)
    check('optional electronic registry preserves current primary schema',optional_electronic.get('primary_registry_sha256')==sha(R/'checkpoint18_mobility_feature_registry.csv') and optional_electronic.get('primary_feature_manifest_sha256')==sha(R/'checkpoint18_feature_set_manifest.json') and optional_electronic.get('primary_variables')==85 and optional_electronic.get('primary_combined_feature_count')==27 and optional_electronic.get('script_sha256')==sha(R/'checkpoint18_optional_electronic_preparation.py'))
    invariant=load('checkpoint18_descriptor_invariance_full_summary.json');endpoint=load('checkpoint18_endpoint_shape_v2_summary.json')
    check('867parents,4representations,0primary tolerance failures',invariant.get('completed_parents')==867 and invariant.get('primary_comparison_failures')==0 and invariant.get('all_Voronoi_certified') is True)
    check('3362endpoint v2 shapes invariant',endpoint.get('endpoint_rows')==3362 and endpoint.get('all_new_shapes_permutation_invariant') is True and endpoint.get('maximum_primary_representative_shape_disagreement_deg2',1)<1e-6)
    calc=pd.read_csv(R/'checkpoint18_calculation_manifest.csv').fillna('');known=set(calc.calculation_id);deps={r.calculation_id:set(filter(None,r.dependencies.split(';'))) for r in calc.itertuples()}
    check('unique calculation IDs and resolved dependencies',calc.calculation_id.is_unique and all(d<=known for d in deps.values()))
    pending=dict(deps);finished=set()
    while pending:
        ready={key for key,d in pending.items() if d<=finished}
        if not ready:break
        finished|=ready;pending={key:d for key,d in pending.items() if key not in ready}
    check('calculation dependency graph acyclic',not pending)
    ancestry=pd.read_csv(R/'checkpoint18_calculation_dependency_audit.csv')
    check('all94downstream requests require the accepted common cell',len(ancestry)==len(calc) and int(ancestry.accepted_equilibrium_required.sum())==94 and ancestry.cell_dependency_passed.all() and ancestry.loc[ancestry.accepted_equilibrium_required,'accepted_equilibrium_is_ancestor'].all())
    check('old-cell proposals remain unapproved after dependency refinement',not ancestry.original_source_initializer_is_execution_ready.any() and calc.plan_version.eq('CP18_cell_cohort_dependencies_v2').all())
    for mid,g in calc.groupby('material_id'):
        rate=g[g.calculation_kind=='rate_and_state_balance_validation'].iloc[0]
        required_spectra=set(g[g.calculation_kind.isin(['initial_state_full_hessian','transition_state_full_hessian','phonon_supercell_and_sampling_check'])].calculation_id)
        check('rate validation waits for all IS/TS spectra and convergence: '+mid,required_spectra<=deps[rate.calculation_id])
    check('all calculation requests remain unlaunched',calc.launch_status.eq('not launched').all())
    resources=load('checkpoint18_calculation_resource_summary.json')
    check('conditional force counts retain unapproved reuse and0launches',resources.get('conditional_Hessian_requests')==21 and resources.get('conditional_displaced_force_evaluations')==31284 and resources.get('completed_DFT_jobs')==0 and resources.get('scientific_equivalence_and_spectrum_reuse_approved') is False)
    check('conditional resource audit bound to current manifest/script',resources.get('source_manifest_sha256')==sha(R/'checkpoint18_calculation_manifest.csv') and resources.get('script_sha256')==sha(R/'checkpoint18_calculation_resource_audit.py'))
    arithmetic=load('checkpoint18_gurmesa_arithmetic_summary.json')
    check('primary-paper arithmetic discrepancies preserved outside targets',arithmetic.get('table_rows')==10 and arithmetic.get('table_rate_formula_disagreements_under_display_rounding')==5 and arithmetic.get('source_values_corrected') is False and arithmetic.get('material_labels_created')==0)
    check('primary-paper arithmetic audit implementation current',arithmetic.get('script_sha256')==sha(R/'checkpoint18_gurmesa_arithmetic_audit.py'))
    spectral=load('checkpoint18_phonon_error_summary.json')
    check('conditional spectral tool retains21blocked real requests',spectral.get('conditional_Hessian_requests')==21 and spectral.get('accepted_material_spectral_intervals')==0 and spectral.get('physical_matrix_error_bounds_inferred')==0 and spectral.get('material_mobility_labels_created')==0)
    check('spectral-bound scripts/source bound to current manifest',spectral.get('source_calculation_manifest_sha256')==sha(R/'checkpoint18_calculation_manifest.csv') and all(sha(ROOT/p)==h for p,h in spectral.get('code_sha256',{}).items()))
    source_files=[]
    for name,pathcol,hashcol in [('checkpoint18_missing_path_input_proposal_manifest.csv','relative_input_path','input_sha256'),
        ('checkpoint18_proposed_vacancy_structure_manifest.csv','relative_structure_path','sha256'),
        ('checkpoint18_vacancy_class_input_proposal_manifest.csv','relative_input_path','input_sha256'),
        ('checkpoint18_supercell_shape_input_manifest.csv','relative_input_path','input_sha256'),
        ('checkpoint18_IDPP_initializer_manifest.csv','IDPP_only_initializer','IDPP_initializer_sha256')]:
        manifest=pd.read_csv(R/name)
        for row in manifest.to_dict('records'):
            p=ROOT/row[pathcol];source_files.append(p)
            check('unrelaxed proposal hash '+p.name,p.is_file() and sha(p)==row[hashcol])
    for row in calc[calc.input_file_sha256!=''].to_dict('records'):
        p=ROOT/row['input_provenance'].split('#')[0]
        check('linked calculation input hash '+row['calculation_id'],p.is_file() and sha(p)==row['input_file_sha256'])
    for row in calc[calc.optional_IDPP_only_initializer!=''].to_dict('records'):
        p=ROOT/row['optional_IDPP_only_initializer']
        check('optional geometric initializer hash '+row['calculation_id'],p.is_file() and sha(p)==row['optional_IDPP_initializer_sha256'])
    for row in calc[calc.optional_shape_control_input!=''].to_dict('records'):
        p=ROOT/row['optional_shape_control_input']
        check('optional source-cell shape control hash '+row['calculation_id'],p.is_file() and sha(p)==row['optional_shape_control_sha256'])
    from ase.io import read
    idpp=pd.read_csv(R/'checkpoint18_IDPP_initializer_manifest.csv')
    for row in pd.read_csv(R/'checkpoint18_supercell_shape_input_manifest.csv').to_dict('records'):
        a=read(ROOT/row['relative_input_path'],format='extxyz')
        check('shape proposal is unrelaxed, energy-free and correctly counted '+row['proposal_name']+row['material_id'],
            a.calc is None and a.pbc.all() and len(a)==int(row['atom_count']) and int(sum(a.numbers==3))==int(row['modeled_Li_ions']) and not row['DFT_relaxed'] and not row['primary_material_label'])
    for row in idpp.to_dict('records'):
        frames=read(ROOT/row['IDPP_only_initializer'],index=':',format='extxyz')
        check('IDPP proposal has no physical energies/labels '+row['proposal_id'],len(frames)==7 and all(a.calc is None and a.pbc.all() for a in frames) and not row['DFT_barrier_available'] and not row['primary_material_label'])
    replay=load('checkpoint18_kmc_replay_provenance.json')
    check('all344old seeds deterministically reproduced',replay.get('status')=='complete' and replay.get('replayed_replicas')==344 and replay.get('all_event_counts_match') is True and replay.get('all_saved_tensor_estimates_match') is True and replay.get('original_study_files_unchanged') is True)
    confirmation=load('checkpoint18_kmc_confirmation_uncertainty_summary.json')
    check('all576prespecified independent confirmation seeds complete',confirmation.get('study_complete') is True and confirmation.get('completed_independent_replicas')==576)
    hetero=load('checkpoint18_heterogeneous_kmc_validation_summary.json')
    check('fresh192seed trapping study complete',hetero.get('study_complete') is True and hetero.get('independent_seeds')==192)
    interacting=load('checkpoint18_interacting_kmc_validation_summary.json')
    check('fresh384seed interacting study complete',interacting.get('study_complete') is True and interacting.get('independent_seeds')==384)
    harmonic=load('checkpoint18_harmonic_network_validation_summary.json')
    check('128prespecified harmonic-assembly synthetic seeds complete',harmonic.get('study_complete') is True and harmonic.get('independent_seeds')==128 and harmonic.get('material_targets_created')==0)
    seen_seeds=set();unique_event_total=0
    for prefix,expected in [('checkpoint18_kmc_extended',344),('checkpoint18_kmc_confirmation',576),
        ('checkpoint18_heterogeneous_kmc_clock_v2',192),('checkpoint18_interacting_kmc_extended',384),
        ('checkpoint18_harmonic_network',128)]:
        replicas=pd.read_csv(R/(prefix+'_replicas.csv'));unique=replicas.drop_duplicates(['case','seed'])
        fields=['events','wall_seconds','physical_horizon_s']
        repeated_views_consistent=bool((replicas.groupby(['case','seed'])[fields].nunique()==1).all().all())
        block_sets=replicas.groupby(['case','seed']).blocks.apply(lambda x:tuple(sorted(x)))
        expected_blocks=tuple(sorted(replicas.blocks.unique()))
        unique_runs=(len(unique)==expected and unique.seed.is_unique and all(x==expected_blocks for x in block_sets))
        seed_set=set(unique.seed)
        check('fresh seed namespace and repeated-block views '+prefix,
            unique_runs and repeated_views_consistent and not seen_seeds&seed_set and replicas.synthetic_only.all(),
            f'{len(unique)}unique trajectories; {len(replicas)}correlated blocking views; not extra material observations')
        seen_seeds|=seed_set;unique_event_total+=int(unique.events.sum())
    check('1624disjoint seed IDs; replay/failed partial cohort excluded',len(seen_seeds)==1624 and unique_event_total==1978339343,
        'distinct seeds are a bookkeeping check, not a proof of PRNG independence or permission to pool different synthetic processes')
    check('replay original-study and implementation hashes still current',all(sha(ROOT/p)==h for p,h in replay.get('original_study_input_sha256',{}).items()) and all(sha(ROOT/p)==h for p,h in replay.get('current_code_sha256',{}).items()))
    for prefix,summary_name in [('checkpoint18_heterogeneous_kmc_clock_v2','checkpoint18_heterogeneous_kmc_validation_summary.json'),
        ('checkpoint18_interacting_kmc_extended','checkpoint18_interacting_kmc_validation_summary.json'),
        ('checkpoint18_harmonic_network','checkpoint18_harmonic_network_validation_summary.json')]:
        spec=load(prefix+'_specification.json');summary=load(summary_name)
        check('launch source hashes current '+prefix,bool(spec.get('code_sha256')) and all(sha(ROOT/name)==digest for name,digest in spec.get('code_sha256',{}).items()))
        check('raw replica CSV matches verified summary '+prefix,summary.get('raw_replicas_sha256')==sha(R/(prefix+'_replicas.csv')))
    confirm_spec=load('checkpoint18_kmc_confirmation_specification.json')
    confirm_hashes=confirm_spec.get('source_code_sha256',{})
    check('independent confirmation launch script/core hashes retained',confirm_hashes.get('script')==sha(R/'checkpoint18_kmc_validation.py') and confirm_hashes.get('KMC')==sha(ROOT/'src/transport/checkpoint18_kmc.py'))
    scope=load('checkpoint18_harmonic_validation_scope_summary.json')
    check('harmonic verification scope limitation documented',scope.get('cases')==4 and scope.get('all_current_cases_have_zero_local_drift') is True and scope.get('material_labels_created')==0)
    event=load('checkpoint18_event_probability_resolution_summary.json')
    check('all27synthetic rate ranges pass event-resolution policy',event.get('all_current_rate_ranges_certified') is True and event.get('current_synthetic_cases')==27 and event.get('guard_source_sha256')==sha(ROOT/'src/transport/checkpoint18_kmc_numeric_v3.py'))
    tests=load('checkpoint18_transport_test_results.json');tested=tests.get('tested_file_sha256',{})
    current=list((ROOT/'src/transport').glob('*.py'))+list((ROOT/'tests/transport').glob('test_*.py'))
    current_hashes=all(tested.get(str(p.relative_to(ROOT)))==sha(p) for p in current)
    check('full tests passed for every CURRENT source/test file',tests.get('status')=='passed' and tests.get('failures')==0 and tests.get('errors')==0 and current_hashes)
    nbpath=ROOT/'Checkpoint18_Complete_Network_Preparation.ipynb';execution=load('checkpoint18_notebook_execution.json')
    nb=nbformat.read(nbpath,as_version=4);cells=[c for c in nb.cells if c.cell_type=='code']
    documentation=load('checkpoint18_notebook_documentation_revision.json')
    from checkpoint18_notebook_documentation import artifacts,code_hashes
    markdown='\n'.join(c.source for c in nb.cells if c.cell_type=='markdown')
    check('notebook documents every CP18 artifact and detailed physics changes',
        documentation.get('status')=='verified' and documentation.get('notebook_sha256')==sha(nbpath)
        and 'Detailed physics changes and versioned corrections' in markdown
        and all(f']({p.relative_to(ROOT)})' in markdown for p in artifacts()))
    check('documentation follow-up preserves original code cells and completion evidence',
        code_hashes(nb)==documentation.get('original_code_cell_sha256')
        and len(cells)==14 and bool(documentation.get('preserved_files'))
        and all(sha(ROOT/item['snapshot'])==item['sha256'] for item in documentation.get('preserved_files',{}).values()))
    forbidden={'fit','fit_transform','partial_fit','GridSearchCV','RandomizedSearchCV','cross_validate','cross_val_score'};calls=[]
    for c in cells:
        for n in ast.walk(ast.parse(c.source)):
            if isinstance(n,ast.Call):calls.append(n.func.attr if isinstance(n.func,ast.Attribute) else n.func.id if isinstance(n.func,ast.Name) else '')
    check('clean notebook:14cells,0errors/no fitting calls',execution.get('status')=='success' and execution.get('notebook_sha256')==sha(nbpath) and len(cells)==14 and all(c.execution_count is not None for c in cells) and not set(calls)&forbidden and not any(o.output_type=='error' for c in cells for o in c.outputs))
    check('notebook uses guarded event-selection entry',any('checkpoint18_kmc_numeric_v3' in c.source for c in cells))
    from checkpoint18_review_bundle import verify_review_inputs
    review=verify_review_inputs(ROOT)
    check('notebook runtime closure verified without raw archive dependencies',review['status']=='verified' and review['raw_archives_required'] is False)
    isolated=load('checkpoint18_isolated_review_execution.json')
    check('isolated archive-free clean-kernel review passed',isolated.get('status')=='success' and isolated.get('code_cells_executed')==14 and isolated.get('error_outputs')==0 and isolated.get('raw_archives_in_review_tree')==0 and isolated.get('source_notebook_unchanged') is True and isolated.get('notebook_sha256')==sha(nbpath) and isolated.get('review_input_manifest_sha256')==sha(R/'checkpoint18_review_input_manifest.json'))
    check('full original history audited outside both notebook kernels',execution.get('full_historical_preservation_verified_externally') is True and isolated.get('full_historical_preservation_verified_externally') is True)
    handoff=load('checkpoint18_training_interface_audit.json');populations=handoff.get('actual_population_handoff_checks',[])
    check('actual three-row cathode-only handoff remains blocked',any(p.get('population')=='preferred_cathode_only' and p.get('rows')==3 and p.get('valid_targets')==0 and p.get('blocked') is True for p in populations))
    qa=load('checkpoint18_figure_QA.json');check('4current figure sets visually inspected',qa.get('status')=='passed' and qa.get('figure_count')==4)
    for row in qa.get('figures',[]):
        check('figure reviewed '+row['name'],row['visually_inspected'] and all((ROOT/item['path']).is_file() and sha(ROOT/item['path'])==item['sha256'] for item in row['files'].values()))
    external=pd.read_csv(R/'checkpoint18_external_literature_validation.csv')
    check('external context not converted to training/holdout targets',not external.direct_charge_mobility_comparison_eligible.any() and not external.used_in_training.any() and not external.used_in_model_selection.any())
    raw_refs=pd.read_csv(R/'checkpoint18_reference_audit.csv')
    check('all1030raw original reference identifiers preserved',int((raw_refs.origin=='frozen_CP17_index').sum())==1030)
    format_audit=load('checkpoint18_format_integrity.json')
    check('serialization/syntax/local-link review passed without CSV truncation',format_audit.get('status')=='passed' and not format_audit.get('issues') and format_audit.get('script_sha256')==sha(R/'checkpoint18_format_integrity.py') and format_audit.get('preserved_long_reference_fields') is True)
    # Only new requested artifacts are inspected for review visibility. Original
    # data may intentionally remain ignored under historical repository rules.
    artifacts=[R/n for n in required]+source_files+[nbpath]
    for directory,pattern in [(R,'checkpoint18*'),(ROOT/'src/transport','checkpoint18*'),(ROOT/'tests/transport','test_checkpoint18*')]:
        for p in directory.glob(pattern):
            if p.is_file():artifacts.append(p)
            elif p.is_dir():artifacts.extend(x for x in p.rglob('*') if x.is_file() and '__pycache__' not in x.parts)
    artifacts.extend(p for p in (ROOT/'references/checkpoint18').rglob('*') if p.is_file())
    artifacts.extend(p for p in (R/'figures/checkpoint18').rglob('*') if p.is_file())
    ignored=subprocess.run(['git','check-ignore','--stdin'],cwd=ROOT,input='\n'.join(str(p.relative_to(ROOT)) for p in artifacts)+'\n',text=True,capture_output=True)
    check('all CP18 review artifacts/figures/supplements visible to git',ignored.returncode==1 and not ignored.stdout.strip(),ignored.stdout.strip())
    now=datetime.now(timezone.utc);elapsed=(now-datetime.fromisoformat(frozen['sprint_start_UTC'].replace('Z','+00:00'))).total_seconds()/3600
    check('approximately8hour preparation window completed',elapsed>=7.75,
        f'elapsed_hours={elapsed:.4f}; '+('requested approximate work window met' if elapsed>=7.75 else 'final work continues to the requested approximate end'))
    passed=all(row['passed'] for row in checks)
    result=dict(status='passed' if passed else 'pending' if args.preliminary else 'failed',preliminary=args.preliminary,
        checked_UTC=now.isoformat(),elapsed_hours=elapsed,checks=checks,passed_checks=sum(c['passed'] for c in checks),total_checks=len(checks),
        scientific_training_readiness='NOT_READY_TARGET_GENERATION_INCOMPLETE',valid_real_material_targets=0,
        no_ML_training=True,no_DFT_jobs=True,no_commit_or_push=True,
        interpretation='artifact/software preparation integrity only; never a claim of material mobility-target readiness')
    output=R/('checkpoint18_verification_draft.json' if args.preliminary else 'checkpoint18_final_verification.json')
    output.write_text(json.dumps(result,indent=2)+'\n');verify()
    print(json.dumps({k:result[k] for k in ['status','passed_checks','total_checks','elapsed_hours']},indent=2))
    for row in checks:
        if not row['passed']:print('PENDING:',row['check'],row['detail'])
    if not passed and not args.preliminary:raise SystemExit(1)


if __name__=='__main__':main()
