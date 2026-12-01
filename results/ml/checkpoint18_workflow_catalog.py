"""Offline reproducibility catalog; records commands but never executes them."""
import json,sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha


def main():
    verify();nodes=[]
    def add(key,script,deps=(),args=(),scope='offline derived-data audit',inputs=(),outputs=()):
        p=R/script
        if not p.is_file():raise FileNotFoundError(p)
        nodes.append(dict(id=key,command=['.venv/bin/python',str(p.relative_to(ROOT)),*args],
            script_sha256=sha(p),depends_on=list(deps),execution_scope=scope,
            essential_inputs=list(inputs),principal_outputs=list(outputs),automatic_execution=False))
    add('preserve','checkpoint18_preflight.py',outputs=['checkpoint18_input_manifest.json'])
    add('reconcile','checkpoint18_litraj_reconciliation.py',['preserve'],inputs=['/tmp/checkpoint17_nebDFT2k.zip'],outputs=['checkpoint18_litraj_barrier_reconciliation.csv','checkpoint18_litraj_count_reconciliation.json'])
    add('parents','checkpoint18_parent_phase_audit.py',['reconcile'],inputs=['data/raw/litraj_BVEL13k.zip'],outputs=['checkpoint18_parent_structures.json','checkpoint18_parent_structure_crosswalk.csv'])
    for key,script in [('phase','checkpoint18_experimental_phase_match.py'),('phosphate_phase','checkpoint18_backup_phase_match.py'),
        ('nitride_phase','checkpoint18_nitride_phase_match.py'),('sulfide_phase','checkpoint18_sulfide_phase_audit.py')]:add(key,script,['parents'])
    add('path_motion','checkpoint18_path_mechanism_audit.py',['parents','reconcile'])
    add('energy_convention','checkpoint18_energy_reference_audit.py',['reconcile'])
    add('equivalence','checkpoint18_structure_equivalence_audit.py',['parents'])
    add('family_proposals','checkpoint18_structural_family_proposal.py',['equivalence'])
    add('pilot_networks','checkpoint18_network_reconstruction.py',['parents'],outputs=['checkpoint18_complete_network_registry.csv','checkpoint18_missing_path_manifest.csv'])
    add('all_parent_graphs','checkpoint18_all_parent_network_screen.py',['pilot_networks'])
    add('clearance_certificate','checkpoint18_geometric_clearance_audit.py',['pilot_networks'])
    add('source_report','checkpoint18_source_report.py',['path_motion','energy_convention','equivalence'],outputs=['checkpoint18_litraj_source_integrity_report.md'])
    add('features','checkpoint18_feature_preparation.py',['pilot_networks','phase','phosphate_phase','nitride_phase'],outputs=['checkpoint18_dft_structure_candidate_features.csv','checkpoint18_dft_mobility_feature_dataset.csv'])
    add('shape_v2','checkpoint18_descriptor_shape_correction.py',['features'])
    add('feature_registry_refresh','checkpoint18_feature_preparation.py',['shape_v2'],args=['--refresh-conditions-only'])
    add('invariance','checkpoint18_descriptor_invariance_audit.py',['feature_registry_refresh'])
    add('endpoint_sensitivity_v1','checkpoint18_endpoint_feature_sensitivity.py',['features'])
    add('endpoint_shape_v2','checkpoint18_endpoint_shape_v2_audit.py',['endpoint_sensitivity_v1','shape_v2'])
    add('optional_endpoint_network','checkpoint18_endpoint_network_feasibility.py',['pilot_networks'])
    add('cell_basis','checkpoint18_pilot_basis_audit.py',['phase','nitride_phase'])
    add('state_consistency','checkpoint18_pilot_state_consistency.py',['pilot_networks'])
    add('source_cell_graph','checkpoint18_source_cell_state_graph.py',['pilot_networks','cell_basis','state_consistency'],
        outputs=['checkpoint18_source_cell_vacancy_states.csv','checkpoint18_source_cell_vacancy_events.csv','checkpoint18_source_cell_DFT_event_crosswalk.csv'])
    add('source_cell_symmetry','checkpoint18_source_cell_symmetry_audit.py',['source_cell_graph'])
    add('relaxed_endpoint_comparison','checkpoint18_relaxed_endpoint_correspondence.py',['source_cell_symmetry','state_consistency'])
    add('cutoff_closure','checkpoint18_cutoff_closure_audit.py',['source_cell_graph','source_cell_symmetry'])
    add('integer_periodic_lift','checkpoint18_periodic_lift_audit.py',['source_cell_graph','cutoff_closure'],scope='exact integer winding-lattice and finite-torus aliasing audit; geometry only')
    add('conditional_truncation_bounds','checkpoint18_network_truncation_readiness.py',['source_cell_graph','cutoff_closure'],scope='synthetic variational-bound demonstration plus explicitly blocked real-pilot readiness; no rates inferred from distance')
    add('missing_path_proposals','checkpoint18_missing_path_input_proposals.py',['pilot_networks'])
    add('IDPP_geometry_only','checkpoint18_idpp_input_preparation.py',['missing_path_proposals'],scope='analytic pair-distance initialization only; no electronic-energy/force calculation, barriers or target features')
    add('vacancy_configuration_proposals','checkpoint18_vacancy_configuration_plan.py',['pilot_networks'])
    add('supercell_shape_controls','checkpoint18_supercell_shape_controls.py',['source_cell_graph','cell_basis'],scope='14commensurate geometric cell shapes and4unrelaxed controls; no force/DFT calculation or primary feature/target addition')
    add('magnetic_initializations','checkpoint18_magnetic_protocol_proposals.py',['parents'])
    add('vacancy_class_initializers','checkpoint18_vacancy_class_input_proposals.py',['pilot_networks'])
    add('calculation_manifest','checkpoint18_calculation_preparation.py',['missing_path_proposals','IDPP_geometry_only','vacancy_configuration_proposals','supercell_shape_controls','vacancy_class_initializers','magnetic_initializations','state_consistency','source_cell_symmetry'])
    add('local_phonon_benchmarks','checkpoint18_local_phonon_plan.py',['calculation_manifest'])
    add('conditional_resource_counts','checkpoint18_calculation_resource_audit.py',['calculation_manifest'],scope='unreduced conditional force-grid counts only; no timing estimate or calculation launch')
    add('conditional_spectral_error_budget','checkpoint18_phonon_error_readiness.py',['calculation_manifest'],scope='classical synthetic spectral-error bounds and21blocked real requests; no unknown error inferred from EDIFF/residual force')
    add('topological_acquisition','checkpoint18_network_acquisition_priority.py',['pilot_networks'])
    add('MP_ID_links','checkpoint18_mp_linkage_audit.py',['parents'],inputs=['data/processed/mp_li_na_insertion_electrode_summary.csv'])
    add('future_cathode_triage','checkpoint18_cathode_expansion_triage.py',['MP_ID_links','all_parent_graphs','family_proposals','features'])
    add('training_design','checkpoint18_training_design.py',['feature_registry_refresh','family_proposals'],scope='feature sets, gates and index definitions only; no estimator construction or fitting')
    add('optional_electronic_specification','checkpoint18_optional_electronic_preparation.py',['training_design'],scope='separate definitions and explicitly missing electronic values; no DFT, population-analysis dependency or fidelity substitution')
    add('individual_candidate_readiness','checkpoint18_candidate_readiness_reports.py',['training_design','calculation_manifest','optional_electronic_specification'],scope='seven separate evidence/readiness notes; no new labels or modeling')
    add('family_feature_coverage','checkpoint18_family_feature_coverage.py',['training_design'])
    add('handoff_contract','checkpoint18_training_handoff_audit.py',['training_design'],scope='read-only blocked target handoff plus static model-interface inspection')
    add('references_offline','checkpoint18_reference_preparation.py',['parents'],scope='rebuild from cached explicit DOI metadata; NO fetch flags')
    add('resource_relationships','checkpoint18_reference_relationships.py',['references_offline'])
    add('cathode_activation_context','checkpoint18_cathode_transport_context.py',['references_offline'])
    add('surface_paper_arithmetic','checkpoint18_gurmesa_arithmetic_audit.py',['references_offline'],
        inputs=['/tmp/checkpoint18_Gurmesa2021_surface.pdf'],
        scope='render-reviewed primary-paper arithmetic only; preserve table/prose mismatches and assumed-prefactor scope; no material labels')
    add('literature_evidence','checkpoint18_literature_evidence.py',['references_offline','surface_paper_arithmetic','conditional_spectral_error_budget'])
    for key,args in [('initial_homogeneous',['--tier','extended']),('independent_confirmation',['--tier','confirmation'])]:
        add(key,'checkpoint18_kmc_validation.py',['preserve'],args=args,scope='LONG synthetic-only stochastic verification; opt-in, never material labels')
    add('initial_diagnostics','checkpoint18_kmc_diagnostics.py',['initial_homogeneous'],args=['--tier','extended'])
    add('confirmation_diagnostics','checkpoint18_kmc_diagnostics.py',['independent_confirmation'],args=['--tier','confirmation'])
    add('deterministic_replay','checkpoint18_kmc_replay_audit.py',['initial_homogeneous'],scope='LONG exact replay; adds zero independent samples')
    add('tracer_finite_time','checkpoint18_tracer_finite_time_diagnostics.py',['initial_diagnostics','confirmation_diagnostics'])
    add('trapping_v2','checkpoint18_heterogeneous_kmc_clock_v2_validation.py',['preserve'],scope='LONG fresh192-seed compensated-clock synthetic verification; original failed v1 cohort retained separately')
    add('trapping_diagnostics','checkpoint18_heterogeneous_kmc_diagnostics.py',['trapping_v2'])
    add('interacting_exclusion','checkpoint18_interacting_kmc_validation.py',['preserve'],args=['--tier','extended'],scope='LONG fresh384-seed global-Hamiltonian finite-concentration synthetic verification')
    add('interacting_diagnostics','checkpoint18_interacting_kmc_diagnostics.py',['interacting_exclusion'])
    add('harmonic_assembly_checks','checkpoint18_harmonic_network_validation.py',['preserve'],args=['--tier','check'],scope='synthetic supplied spectra only; exact Poisson, finite-time and stationary-field checks')
    add('harmonic_validation_scope','checkpoint18_harmonic_validation_scope_audit.py',['harmonic_assembly_checks'],scope='deterministic verification-scope audit; zero local drift of current cohort explicitly limits its stress-test interpretation')
    add('harmonic_assembly_KMC','checkpoint18_harmonic_network_validation.py',['harmonic_assembly_checks'],args=['--tier','extended'],scope='LONG prespecified128-seed synthetic verification of unequal-prefactor classical/quantum rate assembly; no material labels')
    add('event_probability_certificate','checkpoint18_event_resolution_audit.py',['initial_homogeneous','trapping_v2','interacting_exclusion'],scope='deterministic numerical bounds on declared rate ranges, no new KMC trajectories')
    add('figures','checkpoint18_figures.py',['initial_diagnostics','confirmation_diagnostics','training_design'],args=['--include-kmc'],outputs=['figures/checkpoint18/'])
    add('tests','checkpoint18_run_transport_tests.py',['handoff_contract','invariance'])
    add('notebook_build','checkpoint18_build_notebook.py',['figures','handoff_contract','literature_evidence','conditional_truncation_bounds',
        'source_cell_graph','conditional_spectral_error_budget','calculation_manifest','MP_ID_links',
        'trapping_diagnostics','interacting_diagnostics','harmonic_assembly_KMC','tracer_finite_time'])
    add('review_runtime_manifest','checkpoint18_review_bundle.py',['notebook_build'],args=['--build'],scope='pin derived notebook runtime inputs; original full preservation remains separately mandatory')
    add('clean_notebook','checkpoint18_execute_notebook.py',['review_runtime_manifest'],scope='clean local kernel; table checks/small synthetic examples; full historical audit outside kernel; no ML/DFT/network; loopback ports required')
    add('isolated_review','checkpoint18_execute_notebook.py',['clean_notebook'],args=['--isolated-review'],scope='fresh local kernel in a copied runtime-only tree with no raw archives; original notebook unchanged')
    add('report_draft','checkpoint18_prepare_report.py',['clean_notebook','isolated_review','conditional_resource_counts',
        'source_cell_symmetry','relaxed_endpoint_comparison','integer_periodic_lift','supercell_shape_controls',
        'harmonic_validation_scope','event_probability_certificate','invariance','endpoint_shape_v2',
        'family_feature_coverage','future_cathode_triage','deterministic_replay','tests','optional_electronic_specification','individual_candidate_readiness'],scope='offline draft report/run inventory; final flag only after separate verification')
    add('format_integrity','checkpoint18_format_integrity.py',['report_draft'],scope='strict JSON, full-width CSV, Python syntax, local Markdown links and notebook schema; does not execute source Python')
    add('final_verification','checkpoint18_verify_artifacts.py',['report_draft','format_integrity','trapping_diagnostics','interacting_diagnostics','harmonic_assembly_KMC','harmonic_validation_scope','integer_periodic_lift','supercell_shape_controls','tests'],scope='read-only current-code/source/output checks plus requested work-window check; no model or DFT execution')
    add('report_final','checkpoint18_prepare_report.py',['final_verification'],args=['--final'],scope='final verified preparation inventory; still NOT_READY_TARGET_GENERATION_INCOMPLETE')
    known=set()
    for node in nodes:
        if not set(node['depends_on']).issubset(known):raise ValueError('Catalog ordering is not dependency-safe: '+node['id'])
        known.add(node['id'])
    manifest=dict(checkpoint=18,scope='catalog only, not an execution launcher',stages=nodes,
        default_review_reproduction=['preserve','tests','clean_notebook','isolated_review'],
        verify_existing_review_inputs_command=['.venv/bin/python','results/ml/checkpoint18_review_bundle.py'],
        review_hash_policy='verify the provided runtime manifest for review; --build is an intentional authoring operation after independently reviewed changes, not a way to approve changed data',
        dependency_catalog_policy='stages describe raw regeneration/authoring order; this is not an automatic execution launcher and review commands reuse provided outputs',
        cached_reference_policy='offline default; use only one explicitly validated named DOI batch when separately acquiring new metadata; no full unresolved-list resend',
        required_external_archives=[dict(path=p,sha256=h) for p,h in verify().get('source_archives',{}).items()],
        temporary_source_warning='original /tmp archives and author-review PDFs are not guaranteed persistent; hash-pinned inputs may need explicit restoration for full raw regeneration; notebook needs no archive',
        original_driver_warning='NEVER execute results/ml/checkpoint18_sources/scripts__ase_run_vasp.py: pinned original source evidence has a top-level job loop',
        original_failed_study='checkpoint18_heterogeneous_kmc_validation.py --tier extended deliberately stops on the diagnosed v1 clock limit; preserve53-seed partial result, do not pool/relabel as fresh v2 data',
        probe_seed_addendum='interacting probe uses3900000 base; extended384-seed study uses3800000, per executed code and explicit CSV seed columns',
        finalization='complete long diagnostics, full current-code tests, clean notebook and4PDF render QA; then verify artifacts and generate report --final',
        documentation_followup=dict(
            scope='post-sprint Markdown/inventory update; original code cells, physical outputs and sprint timing retained',
            authoring_script='results/ml/checkpoint18_notebook_documentation.py',
            order=['snapshot','checkpoint18_build_notebook.py','checkpoint18_execute_notebook.py',
                   'checkpoint18_execute_notebook.py --isolated-review','validate',
                   'checkpoint18_format_integrity.py','checkpoint18_verify_artifacts.py','refresh-manifest'],
            no_runtime_dependency_added=True),
        commits_pushes_or_DFT_launches=0,ML_training_in_this_workflow=False)
    (R/'checkpoint18_workflow_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    verify();print('Cataloged',len(nodes),'dependency-ordered preparation steps; commands executed:0')


if __name__=='__main__':main()
