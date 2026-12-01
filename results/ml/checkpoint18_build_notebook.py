"""Build a concise, separately versioned CP18 preparation notebook. No ML fits."""
import ast,sys,textwrap
from pathlib import Path
import nbformat as nbf

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path.insert(0,str(R))
from checkpoint18_preflight import verify
from checkpoint18_notebook_documentation import change_log, inventory


def main():
    verify();cells=[]
    def md(s):cells.append(nbf.v4.new_markdown_cell(textwrap.dedent(s).strip()))
    def code(s):cells.append(nbf.v4.new_code_cell(textwrap.dedent(s).strip()))
    md(r'''
    # Checkpoint 18 · Ionic mobility preparation
    **Decision: target generation remains incomplete.** We have verified source
    pathways and extracted structural inputs; we do not yet have material-level
    charge-mobility labels. This notebook prepares the physics, data and future
    grouped XGBoost design without fitting a model or launching DFT.

    The preferred cathode preparation pilot is **Pmn2₁ Li₂MnSiO₄**. A verified
    **Pa–3 Li₂CaSi₂N₄** phase serves only as a **non-cathode methodology backup**.
    Checkpoints 1–17 and `Ionic_Mobility_XGBoost.ipynb` are preserved.

    Run all cells with the project Python environment. This notebook checks
    versioned preparation tables and reruns small synthetic physics examples;
    full raw-data regeneration uses the accompanying `checkpoint18_*.py` scripts
    and the separately retained source archives. No network access is needed here.
    ''')
    for entry in change_log():
        md(entry)
    code('''
    from pathlib import Path
    import json, sys
    import numpy as np
    import pandas as pd
    from IPython.display import display, Image, Markdown
    ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents]
                if (p / 'results/ml/checkpoint18_input_manifest.json').exists())
    R = ROOT / 'results/ml'
    sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(R))
    from checkpoint18_review_bundle import verify_review_inputs as verify
    review_inputs = verify()
    frozen = json.loads((R / 'checkpoint18_input_manifest.json').read_text())
    pd.set_option('display.max_colwidth', 65)
    def table(name): return pd.read_csv(R / name)
    def figure(name): display(Image(filename=str(R / 'figures/checkpoint18' / name), width=900))
    print(f"Notebook runtime inputs verified: {review_inputs['files_verified']}; raw archives required: False")
    print(f"Recorded historical baseline: {len(frozen['frozen_files'])} files; full preservation audited separately.")
    print('Execution scope: preparation and synthetic numerical validation only.')
    ''')
    md(r'''
    ## 1. Reconcile the distributed data
    The LiTraj DFT archive contains **1,681 paths and 867 parent MP identifiers**.
    The paper reports **876 structures**; index, filenames, source metadata and
    reconstructed parents agree on 867, but the nine-structure publication gap
    remains unresolved. Structural-equivalence components are a different count
    and are not automatically independent transport families.
    ''')
    code('''
    barriers = table('checkpoint18_litraj_barrier_reconciliation.csv')
    identity = table('checkpoint18_path_geometry_integrity.csv')
    equivalence = json.loads((R / 'checkpoint18_structure_equivalence_summary.json').read_text())
    assert barriers.edge_id.is_unique and len(barriers) == 1681
    assert identity.exact_source_hop_verified.all()
    display(pd.DataFrame({'Quantity': ['Archived paths', 'Distributed parent MP IDs', 'Paper-reported structures'],
                          'Count': [len(barriers), barriers.material_id.nunique(), 876]}))
    print('All path IDs reproduce original parent indices, periodic offsets and mover geometry.')
    print('Equivalence audit:', equivalence)
    ''')
    md(r'''
    ## 2. Explain the 262 barrier differences
    The official source defines its label as the range of **all** image energies:
    $E_{\rm index}=\max_kE_k-\min_kE_k$. The 262 differences arise because an
    internal image lies below both endpoints. Keep that source label separate from
    $E_f=E_{\max}-E_i$, $E_r=E_{\max}-E_j$ and
    $E_{\rm KRA}=E_{\max}-(E_i+E_j)/2$.

    These are discrete-image quantities. A maximum is not automatically a
    converged saddle, and an internal basin can require splitting a pathway.

    All 9,261 images also contain `energy` and `free_energy`. Their reconstructed
    forward barriers differ by >0.01 eV in 303 paths. Preserve both conventions:
    Gaussian electronic-smearing free energy is **not ionic Gibbs free energy**
    at an experimental temperature, and the source labels are not replaced.
    ''')
    code('''
    assert np.max(np.abs(barriers.original_minus_image_range_eV)) < 1e-8
    assert int(barriers.minimum_is_internal.sum()) == 262
    display(barriers.groupby('discrepancy_classification').size().rename('paths').to_frame())
    figure('checkpoint18_01_barrier_reconciliation.png')
    ''')
    md(r'''
    ## 3. Verify phases before selecting a material
    Li₂MnSiO₄ (`mp-559240`) matches Sato's experimental **full atomic coordinates**,
    not just its formula or space group. The nitride backup similarly matches
    Zeuner's numerical structure tables; it is not a verified cathode or a
    measured ion conductor. Neither candidate yet meets every mobility-label gate.

    Existing Devi olivine barriers also match Morgan's original table, and the
    LiFePO₄ prototype is supported by Nishimura's experimental coordinates.
    However, its reconstructed 16-formula-unit endpoints differ from the original
    eight-unit NEB configurations. It remains a practical future cathode lead,
    outside the primary LiTraj protocol cohort.

    The cached MP electrode identifiers use Emmet's reversible alphabetical
    encoding. Canonicalization recovers 180 exact endpoint-ID links, including
    this cathode. Its computed voltage/capacity/stability values remain separate
    annotations: they do not describe the exact vacancy SOC or measured performance.
    ''')
    code('''
    candidates = table('checkpoint18_cathode_pilot_candidates.csv')
    display(candidates[['rank','material_id','parent_formula','parent_experimental_coordinates_verified',
                        'DFT_path_count','selection_status']])
    phase = table('checkpoint18_experimental_phase_match.csv')
    phase_view = phase[(phase.material_id == 'mp-559240') & (phase.site_tolerance_normalized == .1)]
    display(phase_view[['material_id','species_preserving_structure_match',
                        'normalized_RMS_displacement','normalized_max_displacement']]
            .rename(columns={'species_preserving_structure_match':'Full species match',
                'normalized_RMS_displacement':'Normalized RMS','normalized_max_displacement':'Normalized max'}).round(6))
    print('Devi snapshot: 619 local records exactly match the current repository blob; publication says 621.')
    print('No reconstructed olivine barrier is merged into the LiTraj mobility cohort.')
    MP_links = table('checkpoint18_mp_electrode_identity_crosswalk.csv')
    display(MP_links[MP_links.material_id == 'mp-559240']
            [['formula_charge','formula_discharge','MP_average_voltage_V','MP_capacity_mAh_g']]
            .rename(columns={'formula_charge':'Charged formula','formula_discharge':'Discharged formula',
                'MP_average_voltage_V':'Voltage (V)','MP_capacity_mAh_g':'Capacity (mAh/g)'}).round(3))
    ''')
    md(r'''
    ## 4. Enumerate the Li sublattice and exact composition
    The preferred parent has **eight fully occupied Li sites**. The archived
    2×2×1 supercell removes one of 32 Li atoms: **Li₃₁Mn₁₆Si₁₆O₆₄**, or
    Li₁.₉₃₇₅MnSiO₄, with a formal parent-relative Li removal fraction of 1/32.
    This is a specified finite periodic vacancy concentration, not arbitrary SOC
    or a calibrated experimental charge state. Parent symmetry must be rechecked
    for the actual defect configuration.

    The distributed parent contains 32 atoms, while Sato's experimental cell
    contains 16. Their axes are permuted and one direction doubled; the archived
    127-atom defect cell is built from the **source parent**, not a 2×2×1
    multiplication of the experimental cell.
    ''')
    code('''
    sites = table('checkpoint18_pilot_parent_sites.csv')
    display(sites[(sites.material_id == 'mp-559240') & (sites.symmetry_tolerance_A == .01)]
            [['Li_sublattice_index','symmetry_orbit_representative','orbit_multiplicity',
              'fractional_a','fractional_b','fractional_c','site_occupancy_parent']].round(6))
    dataset = table('checkpoint18_dft_mobility_feature_dataset.csv')
    display(dataset[dataset.material_id == 'mp-559240']
            [['observation_id','formula','Li_per_parent_reduced_formula','f_vacancy_fraction','f_temperature_K','target_status']])
    ''')
    md(r'''
    ## 5. Reconstruct a periodic candidate network
    Each edge stores its initial/final site **and integer periodic image**.
    Connectivity is assessed using cycle winding vectors for each connected
    component; finite-cell adjacency alone cannot establish long-range transport.
    These graphs use the distributed MP-derived parent geometry, kept separate
    from the strict DFT-relaxed feature matrix.
    ''')
    code('''
    from pymatgen.core import Structure
    from src.transport.checkpoint18_geometry import enumerate_edges, graph_topology
    assert Path(sys.modules[enumerate_edges.__module__].__file__).resolve().is_relative_to(ROOT)
    parents = {mid: Structure.from_dict(s) for mid,s in
               json.loads((R / 'checkpoint18_parent_structures.json').read_text()).items()}
    for mid in ['mp-559240','mp-1199122']:
        mobile, edges = enumerate_edges(parents[mid], cutoff_A=4.)
        topology = graph_topology(len(mobile), edges)
        print(mid, ': sites =', len(mobile), '; directed candidate edges =', len(edges),
              '; maximum component dimension =', topology['max_component_dimension'])
    ''')
    md(r'''
    ## 6. Audit coverage and the missing mechanisms
    At 4 Å the cathode graph has **three symmetry-distinct hop types, two archived**.
    The missing representative is Li0→Li2, image (0,0,0), length ≈3.177 Å.
    The graph expands to six hop types by 4.5 Å; additional mechanisms and cutoff
    convergence require review. The nitride covers both 4 Å hop types, but two
    more appear by 4.5 Å. **Neither is a complete, rate-validated kinetic network.**

    Source forward/reverse barriers refer to the original trajectory direction;
    parent-orbit coverage does not automatically assign a directed edge rate.

    Among the four missing 4.5 Å orbits, Li0→Li6 with image (0,−1,0), length
    4.399 Å, supplies the missing winding direction. It is a topology-priority
    question, not proof that its rate dominates. Four hashed seven-image linear
    initializers are supplied as **unrelaxed proposals**, with no energies.

    The full source cell has **32 possible vacancy locations**. At 4 Å it has
    two disconnected rank-2 components; the 4.5 Å candidate graph connects them.
    Ideal symmetry gives one vacancy class at 0.01 Å tolerance and eight at
    0.001 Å. Relaxed basins and electronic states must justify any rate/spectrum
    reuse. Additional candidate hop types appear beyond 4.5 Å.

    A separate variational helper can bound omitted-hop effects **only** when
    the same states/equilibrium weights and independent missing-rate upper
    limits are verified. Both real pilots lack those inputs; their truncation
    error remains unknown. A distance cutoff alone cannot supply a rate bound.
    An exact integer-cycle check also verifies connectivity of both 4.5 Å
    infinite periodic lifts; directional rank alone would not establish it.
    ''')
    code('''
    network = table('checkpoint18_network_summary.csv')
    source_cell = table('checkpoint18_source_cell_network_summary.csv')
    truncation = table('checkpoint18_network_truncation_readiness.csv')
    assert not truncation.truncation_bound_ready.any()
    assert truncation[['D_lower_m2_s','D_upper_m2_s']].isna().all().all()
    print('Real-pilot kinetic truncation bounds: unavailable; no rates inferred from distance.')
    display(source_cell[['material_id','cutoff_A','source_cell_Li_sites',
        'candidate_directed_vacancy_events','candidate_components','candidate_dimension']]
        .rename(columns={'source_cell_Li_sites':'Li sites','candidate_directed_vacancy_events':'Directed events',
                         'candidate_components':'Components','candidate_dimension':'Periodic rank'}))
    print('Exact archived event references: four directions per material; no accepted rates.')
    missing = table('checkpoint18_missing_path_manifest.csv')
    display(missing[(missing.material_id == 'mp-559240') & (missing.cutoff_A == 4.)]
            [['source_Li_index','target_Li_index','periodic_a','periodic_b','periodic_c','hop_length_A']])
    figure('checkpoint18_02_periodic_candidate_networks.png')
    ''')
    md(r'''
    ## 7. Check harmonic transition-state theory
    For ordinary frequencies $\nu$ in Hz, the classical Vineyard prefactor is
    $\nu^*=\prod\nu_i^{\rm IS}/\prod\nu_j^{\rm TS,stable}$ and
    $k=\nu^*e^{-\Delta E^\ddagger/k_BT}$. Angular frequencies require conversion
    $\nu=\omega/(2\pi)$; do not add another factor for ordinary Hz.

    Use the mass-weighted dynamical matrix
    $\mathcal D=M^{-1/2}HM^{-1/2}$, where $H=\partial^2E/\partial x^2$.
    Its eigenvalues give $\omega^2$ after consistent unit conversion.
    Verify translations from eigenvectors, a stable minimum and exactly one
    reaction-coordinate imaginary mode at the saddle. Full-supercell Γ spectra
    still need displacement-size and supercell convergence. **No real prefactors
    are available.** The following numbers are deliberately synthetic.

    Each selected five-image path spans only four independent displacement
    directions, while the cathode cell has 381 Cartesian coordinates. Those
    path forces cannot determine the full transverse Hessian or prefactor.
    ''')
    code('''
    from src.transport.checkpoint18_tst import (HarmonicSpectrum, vineyard_prefactor,
        log_vineyard_prefactor, log_rate, classical_vibrational_delta_G,
        detailed_balance_residual, barriers_from_kra)
    exclusions = ((0,'translation_x'),(1,'translation_y'),(2,'translation_z'))
    def spectrum(values):
        return HarmonicSpectrum(tuple(values),'THz','synthetic_same_two_atoms',True,exclusions)
    initial = spectrum([0,0,0,2,3,4])
    final = spectrum([0,0,0,1,2.5,4.5])
    saddle = spectrum([0,0,0,-1,2.5,3.5])
    print('Synthetic initial Vineyard prefactor (s^-1):', vineyard_prefactor(initial,saddle))
    print('Actual candidate prefactors: MISSING. No universal value is adopted.')
    spectral_readiness = table('checkpoint18_phonon_error_readiness.csv')
    assert not spectral_readiness.material_prefactor_interval_available.any()
    print('Conditional classical spectral-error helper: prepared; real accepted intervals: 0 /',len(spectral_readiness))
    ''')
    md(r'''
    ## 8. Enforce detailed balance
    Use $E_f=E_{\rm KRA}+(E_j-E_i)/2$ and
    $E_r=E_{\rm KRA}-(E_j-E_i)/2$. Consistent harmonic rates must satisfy
    $k_f/k_r=\exp[-(G_j-G_i)/k_BT]$, including vibrational free-energy differences.
    For explicitly enumerated edges, count each event once; add no extra orbit
    multiplicity. Lumped state classes require a separate degeneracy audit.
    ''')
    code('''
    T = 300.
    forward, reverse = barriers_from_kra(.215,.03)
    lf = log_rate(forward,T,log_vineyard_prefactor(initial,saddle))
    lr = log_rate(reverse,T,log_vineyard_prefactor(final,saddle))
    delta_G = .03 + classical_vibrational_delta_G(initial,final,T)
    residual = detailed_balance_residual(lf,lr,delta_G,T)
    assert abs(residual) < 1e-12
    print('Synthetic forward/reverse barriers (eV):', forward,reverse)
    print('Synthetic harmonic detailed-balance log residual:', residual)
    from src.transport.checkpoint18_geometry import PeriodicEdge
    from src.transport.checkpoint18_harmonic_network import HarmonicNode, CommonSaddle, harmonic_configuration_rates
    forward_events = [PeriodicEdge(0,1,(0,0,0)), PeriodicEdge(1,2,(0,0,0)), PeriodicEdge(2,0,(1,0,0))]
    events = tuple(forward_events + [e.reverse() for e in forward_events])
    states = {i:HarmonicNode(E,s,'synthetic one cohort','hypothetical node')
              for i,(E,s) in enumerate([(0.,initial),(.03,final),(.01,initial)])}
    saddles = {e.canonical_undirected():CommonSaddle(.25,saddle,'synthetic one cohort','hypothetical saddle')
               for e in forward_events}
    assembly = harmonic_configuration_rates(3,events,states,saddles,T,provenance='synthetic harmonic ring')
    assert assembly['global_balance_audit']['rate_ratios_integrable']
    print('Synthetic full-network cycle log residual:',assembly['global_balance_audit']['maximum_cycle_log_affinity'])
    ''')
    md(r'''
    ## 9. Validate collective KMC transport
    Event probabilities are $k_e/\sum k_e$ and physical waiting times are
    $-\ln U/\sum k_e$. For $N$ explicitly modeled ions,
    $D_{\rm tr}=\langle\sum_i\Delta r_i\otimes\Delta r_i\rangle/(2Nt)$,
    while $D_{\sigma}=\langle(\sum_i\Delta r_i)\otimes(\sum_i\Delta r_i)\rangle/(2Nt)$.
    The cross correlations therefore matter.

    A finite one-vacancy ring has $H=D_{\rm tr}/D_\sigma=1/N$ asymptotically,
    rather than one. This fast example and the larger independent-seed study
    validate numerical implementation only; they do not label real materials.
    ''')
    code('''
    from src.transport.checkpoint18_kmc import cubic_exclusion_network, block_displacements
    from src.transport.checkpoint18_kmc_numeric_v3 import simulate
    assert Path(sys.modules[simulate.__module__].__file__).resolve().is_relative_to(ROOT)
    from src.transport.checkpoint18_markov_validation import exact_exclusion_diffusion
    ring = cubic_exclusion_network((4,1,1))
    exact_charge = exact_exclusion_diffusion(ring,3)['D_tensor_m2_s'][0,0]
    exact_tracer = exact_exclusion_diffusion(ring,3,tagged=True)['D_tensor_m2_s'][0,0]
    assert np.isclose(exact_tracer/exact_charge,1/3,rtol=1e-12)
    synthetic = simulate(ring,np.array([0,1,2,-1]),np.linspace(0,10000,1001),seed=404)
    small = block_displacements(synthetic,20)
    print('Exact synthetic ring Haven ratio:',exact_tracer/exact_charge)
    print('Finite-run synthetic ratio:',small['D_tracer_tensor_m2_s'][0,0]/small['D_charge_tensor_m2_s'][0,0])
    print('Fixed physical horizon:',synthetic['physical_horizon_s'],'s; events:',synthetic['events'])
    studies = []
    for name,label,seed_key,error_key,coverage_key,checks_key in [
        ('checkpoint18_kmc_uncertainty_summary.json','Initial homogeneous','completed_independent_replicas',
         'primary_largest_absolute_charge_relative_error','primary_exact_charge_CI_coverage_fraction','primary_nonzero_charge_axis_checks'),
        ('checkpoint18_kmc_confirmation_uncertainty_summary.json','Fresh 3D confirmation','completed_independent_replicas',
         'primary_largest_absolute_charge_relative_error','primary_exact_charge_CI_coverage_fraction','primary_nonzero_charge_axis_checks'),
        ('checkpoint18_heterogeneous_kmc_validation_summary.json','Fresh trapping','independent_seeds',
         'primary_maximum_absolute_relative_error_to_finite_time','primary_CI_coverage_vs_finite_time','primary_nonzero_axis_checks'),
        ('checkpoint18_interacting_kmc_validation_summary.json','Interacting ions','independent_seeds',
         'primary_largest_absolute_relative_error_vs_finite_time','primary_CI_coverage_vs_finite_time','primary_nonzero_axis_checks'),
        ('checkpoint18_harmonic_network_validation_summary.json','Harmonic rate assembly','independent_seeds',
         'primary_maximum_absolute_relative_error_to_finite_time','primary_CI_coverage_vs_finite_time','primary_axis_checks')]:
        p = R / name
        if p.exists():
            s = json.loads(p.read_text()); checks = s[checks_key]
            studies.append({'Synthetic study':label,'Independent seeds':s[seed_key],
                'Largest charge-D difference (%)':round(100*s[error_key],2),
                'Nominal 95% intervals':f'{round(s[coverage_key]*checks)}/{checks}'})
    display(pd.DataFrame(studies))
    print('All cohorts are synthetic. Blocking views and deterministic replay add no independent samples.')
    finite_time = json.loads((R / 'checkpoint18_tracer_finite_time_summary.json').read_text())
    print('Finite-time tracer audit: <0.15% exact finite-block bias; <0.36% simulation difference.')
    print('A trapping stress test exposed binary64 clock loss; the versioned compensated clock preserves sub-ULP waits.')
    print('The v3 event-probability guard certifies the current synthetic rate ranges and rejects unresolvable positive events.')
    figure('checkpoint18_03_synthetic_kmc_validation.png')
    ''')
    md(r'''
    ## 10. Define the target and remaining calculations
    The intended target is $y=\log_{10}\mu_\sigma$, with
    $\mu_\sigma=|q|D_\sigma/(k_BT)$ in **cm²/(V·s)**. Tensors are retained;
    the scalar is their trace divided by three. Missing graph directions are
    **unknown**, rather than assumed blocked. A true zero mobility has no finite
    logarithm and is not replaced with a chosen floor.

    Ionic conductivity additionally requires a consistent carrier density.
    Tracer diffusion requires a Haven-ratio convention; chemical diffusion
    requires a thermodynamic factor and appropriate electronic/ambipolar assumptions.
    Neither a single barrier nor an assumed attempt frequency supplies this target.

    For the verified one-vacancy exchange state model,
    $\sum_i\Delta r_{Li,i}=-\Delta r_v$, so the physical cathode cell uses
    $D_{\sigma,Li}=D_v/31$. The smaller eight-site parent does not change the
    number of modeled Li ions. One full IS+TS phonon reference at two displacement
    sizes requires 3,048 unreduced displaced-force evaluations; hardware time is
    not known. See the staged first-pilot execution brief before a broad campaign.
    ''')
    code('''
    calculations = table('checkpoint18_calculation_manifest.csv')
    print('Dependency-aware calculation/review requests:',len(calculations))
    print('Mobility rows with valid labels:',int(dataset.target_valid.sum()))
    assert not dataset.target_valid.any()
    assert dataset.target_log10_mobility_cm2_Vs.isna().all()
    display(table('checkpoint18_prefactor_identifiability.csv')
            [['material_id','total_Cartesian_DOF','archived_image_displacement_rank',
              'unprobed_displacement_dimensions_at_least']].head().rename(columns={
                'total_Cartesian_DOF':'Total DOF','archived_image_displacement_rank':'Path rank',
                'unprobed_displacement_dimensions_at_least':'Unprobed DOF ≥'}))
    print('Required: aligned endpoint minima, missing NEB mechanisms, strict saddles, IS/TS phonons,')
    print('finite-size/configuration convergence, detailed-balance rates and real-material KMC convergence.')
    print('Execution order: results/ml/checkpoint18_first_pilot_execution_brief.md')
    ''')
    md(r'''
    ## 11. Prepare structural inputs and quantify availability
    Composition, nominal vacancy concentration, global cell measures and local
    coordination are derived from the same archived DFT-atomic-relaxation cohort.
    Point Voronoi volumes are **not ionic free volume**. Anion identity is an
    explicit element-based proxy, not an inferred oxidation state.

    Complete-site network geometry remains missing in the strict DFT cohort;
    the parent proposal graph is not silently substituted. Across all 3,362
    endpoints, feature sensitivity is documented separately, without creating
    extra independent materials or claiming equilibrium ensemble averages.

    Temperature transforms 1/T and log₁₀(T/1 K) represent known operating
    conditions. They do not enforce Arrhenius behavior or add observations.
    Optional endpoint-conditioned hybrid geometry remains a separate block;
    it cannot fill the equilibrium-only feature set.

    An integrity test found that an arbitrary nearest-four angular shape changes
    under atom reordering when neighbors tie in distance. The original values
    are retained for audit and excluded; a versioned tie-averaged definition
    replaces them. All 867 structures passed four equivalent-representation
    checks for proposed primary features, including certified point Voronoi cells.
    ''')
    code('''
    registry = table('checkpoint18_mobility_feature_registry.csv')
    selected = ['f_mobile_count_per_host_atom','f_vacancy_fraction','f_volume_per_atom_A3',
                'f_mass_density_g_cm3','f_nearest_anion_distance_mean_A','f_anion_CN_3A_mean',
                'f_Li_point_Voronoi_volume_mean_A3','f_four_nearest_anion_tie_averaged_angle_variance_deg2_mean',
                'f_network_dimension_DFT_aligned','f_temperature_K']
    display(registry[registry.feature_name.isin(selected)]
            [['feature_name','units','candidate_availability_percent','scientific_caveat']])
    figure('checkpoint18_04_feature_and_target_readiness.png')
    ''')
    md(r'''
    ## 12. Audit leakage and define a future model
    Exclude barriers, transition-state structures/energies, target phonons,
    prefactors, rates, KMC outputs, identifiers and source/group information from
    predictive inputs. Electronic descriptors form a separate optional block.
    Preprocessing and feature selection must be learned within training folds.

    A **decision tree** asks threshold questions, such as whether the nearest
    Li–anion distance is below a chosen value, and predicts a constant log
    mobility in each final region. This is an illustration; no split has been
    learned. The future XGBoost model sums small trees,
    $\hat y(x)=b+\sum_m\eta f_m(x)$; conservative complexity and controlled feature
    ablations are prespecified. Median and Ridge comparisons are also planned.
    **No estimator is constructed or fitted here.**

    These are physics-informed inputs and targets, not hard transport-equation
    constraints on a regressor. Reciprocal/log temperature inputs do not make
    trees extrapolate an Arrhenius law outside observed conditions.
    ''')
    code('''
    from checkpoint18_training_design import check_feature_names
    assert Path(sys.modules[check_feature_names.__module__].__file__).resolve().is_relative_to(ROOT)
    design = json.loads((R / 'checkpoint18_feature_set_manifest.json').read_text())
    for names in design['feature_sets'].values(): check_feature_names(names,registry)
    display(table('checkpoint18_feature_leakage_classification.csv')[['variable','classification']].head(8))
    print('Full exclusions: results/ml/checkpoint18_feature_leakage_classification.csv')
    config = design['models_to_compare']['XGBoost']
    print('Planned XGBoost: depth',config['max_depth'],';',config['n_estimators'],'trees; seed',config['random_state'])
    assert design['training_executed'] is False
    ''')
    md(r'''
    ## 13. Apply the grouped training gate
    Keep related structural families, polymorphs, SOC and temperature rows in the
    same fold. The plan uses grouped three-fold evaluation, leave-one-family-out
    sensitivity and family-level uncertainty. Fewer than ten independent labeled
    families blocks training; 10–19 allows only an exploratory fixed model.
    These are planning gates, not accuracy guarantees.

    Family bootstrap intervals will be conditional on held-out predictions;
    they do not include estimator-refit or physical-systematic uncertainty.
    Compare models using paired errors on the same held-out families.

    **Current result: zero valid labeled cathode families.** The preparation
    tables cannot be used to fit a mobility predictor yet. Literature values
    reviewed here are context, not a blind external test, and none is currently
    a phase/SOC/temperature-matched charge-mobility comparison.
    ''')
    code('''
    readiness = table('checkpoint18_xgboost_training_readiness.csv')
    display(readiness[['material_id','planned_condition_rows','valid_target_rows','primary_cathode_eligible']])
    print('Gate:',readiness.training_gate.iloc[0])
    print('Configuration/ensemble identity remains planned; target harmonic approximation remains unselected.')
    assert design['independent_valid_families'] == 0
    assert len(table('checkpoint18_grouped_validation_assignments.csv')) == 0
    verify()
    print('NOT_READY_TARGET_GENERATION_INCOMPLETE')
    print('Next: close and validate one same-protocol kinetic network before scaling to independent families.')
    ''')
    md('''
    **Primary sources and review files.** Source labels and archive:
    [LiTraj](https://doi.org/10.1038/s41524-025-01571-z);
    endpoint provenance: [Devi et al.](https://doi.org/10.1038/s41597-025-06196-x);
    transport definitions/KRA: [Van der Ven et al.](https://doi.org/10.1103/PhysRevB.64.184307);
    prefactors: [Vineyard](https://doi.org/10.1016/0022-3697(57)90059-8);
    clock: [Gillespie](https://doi.org/10.1021/j100540a008);
    cathode structure: [Sato et al.](https://doi.org/10.1107/S1600536812035040);
    nitride synthesis: [Zeuner et al.](https://doi.org/10.1002/ejic.201000671);
    olivine pathways: [Morgan et al.](https://doi.org/10.1149/1.1633511) and
    [Nishimura et al.](https://doi.org/10.1038/nmat2251).
    Independent transport corrector: [Trinkle](https://doi.org/10.1103/PhysRevLett.121.235901);
    electronic-smearing conventions: [VASP documentation](https://vasp.at/wiki/index.php/Smearing_technique).

    Exact evidence locations, claim limits, metadata verification and full versioned
    references are in `references/checkpoint18/`. Detailed source, calculation,
    feature and uncertainty provenance accompanies the CSVs under `results/ml/`.
    ''')
    md(inventory())
    nb=nbf.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'Python (project environment)','language':'python','name':'python3'},
        'language_info':{'name':'python'},'checkpoint':18,'ML_training_enabled':False,'preserves_checkpoints':'1–17'})
    banned={'fit','fit_transform','partial_fit','GridSearchCV','RandomizedSearchCV','cross_val_score','cross_validate'}
    for cell in nb.cells:
        if cell.cell_type!='code':continue
        for node in ast.walk(ast.parse(cell.source)):
            if isinstance(node,ast.Call):
                name=node.func.attr if isinstance(node.func,ast.Attribute) else node.func.id if isinstance(node.func,ast.Name) else ''
                if name in banned:raise ValueError('Forbidden training call in preparation notebook: '+name)
    path=ROOT/'Checkpoint18_Complete_Network_Preparation.ipynb';nbf.write(nb,path)
    verify();print('Created',path.name,'with',sum(c.cell_type=='code' for c in cells),'code cells; no ML fit calls')


if __name__=='__main__':main()
