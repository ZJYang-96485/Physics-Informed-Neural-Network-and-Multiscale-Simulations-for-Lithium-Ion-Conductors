"""Consolidate CP18 preparation, with an explicit in-progress/final distinction.

Reads versioned outputs only. It never fits a model, invokes a calculator,
downloads data, or changes a historical checkpoint. Finalization requires the
separate verification record, not merely successful script execution.
"""
import argparse,json,platform,subprocess,sys
from datetime import datetime,timezone
from importlib.metadata import version,PackageNotFoundError
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';REF=ROOT/'references/checkpoint18'
sys.path.insert(0,str(R));from checkpoint18_preflight import verify,sha


def load(name,default=None):
    path=R/name
    return json.loads(path.read_text()) if path.exists() else (default if default is not None else {})


def records(frame):return json.loads(frame.to_json(orient='records'))


def md_table(frame):
    def value(x):
        if pd.isna(x):return '—'
        if isinstance(x,float):return f'{x:.6g}'
        return str(x).replace('|','/').replace('\n',' ')
    return '| '+' | '.join(frame.columns)+' |\n| '+' | '.join(['---']*len(frame.columns))+' |\n'+''.join('| '+' | '.join(value(x) for x in row)+' |\n' for row in frame.itertuples(index=False,name=None))


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--final',action='store_true');args=ap.parse_args();frozen=verify()
    now=datetime.now(timezone.utc);started=datetime.fromisoformat(frozen['sprint_start_UTC'].replace('Z','+00:00'))
    verification=load('checkpoint18_final_verification.json',{'status':'pending'})
    if args.final and verification.get('status')!='passed':raise RuntimeError('Complete final verification before labeling the preparation report final')
    rec=pd.read_csv(R/'checkpoint18_litraj_barrier_reconciliation.csv');counts=load('checkpoint18_litraj_count_reconciliation.json')
    candidates=pd.read_csv(R/'checkpoint18_cathode_pilot_candidates.csv');network=pd.read_csv(R/'checkpoint18_network_summary.csv')
    missing=pd.read_csv(R/'checkpoint18_missing_path_manifest.csv');calcs=pd.read_csv(R/'checkpoint18_calculation_manifest.csv')
    dataset=pd.read_csv(R/'checkpoint18_dft_mobility_feature_dataset.csv');registry=pd.read_csv(R/'checkpoint18_mobility_feature_registry.csv')
    readiness=pd.read_csv(R/'checkpoint18_xgboost_training_readiness.csv');design=load('checkpoint18_feature_set_manifest.json')
    refs=json.loads((REF/'audit_summary.json').read_text());families=load('checkpoint18_structural_family_proposal_summary.json')
    equivalence=load('checkpoint18_structure_equivalence_summary.json');MP=load('checkpoint18_mp_linkage_summary.json')
    replay=load('checkpoint18_kmc_replay_provenance.json',{'status':'not yet run'})
    KMC=load('checkpoint18_kmc_uncertainty_summary.json');confirmation=load('checkpoint18_kmc_confirmation_uncertainty_summary.json',{'status':'running'})
    heterogeneous=load('checkpoint18_heterogeneous_kmc_validation_summary.json',{'status':'running'})
    interacting=load('checkpoint18_interacting_kmc_validation_summary.json',{'status':'running'})
    energy=load('checkpoint18_litraj_energy_reference_summary.json')
    shape=load('checkpoint18_descriptor_shape_correction_summary.json')
    invariance=load('checkpoint18_descriptor_invariance_full_summary.json')
    endpoint_v2=load('checkpoint18_endpoint_shape_v2_summary.json')
    acquisition=load('checkpoint18_future_acquisition_summary.json')
    magnetic=load('checkpoint18_magnetic_protocol_summary.json')
    source_cell=load('checkpoint18_source_cell_state_graph_summary.json')
    source_cell_table=pd.read_csv(R/'checkpoint18_source_cell_network_summary.csv')
    source_symmetry=load('checkpoint18_source_cell_symmetry_summary.json')
    endpoint_correspondence=load('checkpoint18_relaxed_endpoint_correspondence_summary.json')
    cutoff_closure=load('checkpoint18_cutoff_closure_summary.json')
    periodic_lifts=load('checkpoint18_periodic_lift_summary.json')
    truncation_bound=load('checkpoint18_network_truncation_summary.json')
    IDPP=load('checkpoint18_IDPP_initializer_summary.json')
    event_resolution=load('checkpoint18_event_probability_resolution_summary.json')
    harmonic_assembly=load('checkpoint18_harmonic_network_validation_summary.json',{'status':'running'})
    harmonic_scope=load('checkpoint18_harmonic_validation_scope_summary.json')
    supercell_shapes=load('checkpoint18_supercell_shape_summary.json')
    resources=load('checkpoint18_calculation_resource_summary.json')
    surface_arithmetic=load('checkpoint18_gurmesa_arithmetic_summary.json')
    spectral_budget=load('checkpoint18_phonon_error_summary.json')
    optional_electronic=load('checkpoint18_optional_electronic_summary.json')
    resource_table=pd.read_csv(R/'checkpoint18_calculation_resource_accounting.csv')
    tests=load('checkpoint18_transport_test_results.json')
    external=pd.read_csv(R/'checkpoint18_external_literature_validation.csv')
    notebook=load('checkpoint18_notebook_execution.json',{'status':'pending'})
    isolated_review=load('checkpoint18_isolated_review_execution.json',{'status':'pending'})
    review_inputs=load('checkpoint18_review_input_manifest.json')
    selected=network[(network.material_id.isin(['mp-559240','mp-1199122']))&network.cutoff_A.isin([4.,4.5])]
    short=missing[(missing.material_id=='mp-559240')&(missing.cutoff_A==4.5)].copy()
    short['periodic image']=short[['periodic_a','periodic_b','periodic_c']].apply(lambda row:','.join(str(int(v)) for v in row),axis=1)
    short=short[['source_Li_index','target_Li_index','periodic image','hop_length_A']]
    state=pd.read_csv(R/'checkpoint18_pilot_state_consistency_summary.csv')
    cathode_span=float(state[state.material_id=='mp-559240'].endpoint_energy_span_eV.max())
    valid=int(dataset.target_valid.sum());family_count=int(design['independent_valid_families'])
    stage='FINAL PREPARATION REPORT' if args.final else 'IN-PROGRESS CONSOLIDATION; final scientific review remains active'
    text=f'''# Checkpoint 18 — Ionic mobility preparation before XGBoost

**Decision: `NOT_READY_TARGET_GENERATION_INCOMPLETE`.** There are **{valid} accepted material-level charge-mobility labels and {family_count} independent cathode families with valid labels**. The sprint has produced verified source/path mappings, phase checks, periodic graph proposals, a calculation manifest, versioned physics tools and leakage-audited feature preparation. It has not trained a model or launched DFT.

Status: {stage}. Generated {now.isoformat(timespec='seconds')}. Sprint began {frozen['sprint_start_UTC']}; planned end {frozen['planned_end_UTC']}.

## Main discoveries

- All **1,681** original LiTraj labels reproduce `max(image energies)−min(image energies)` within 1e-8 eV. The **262** previous discrepancies arise from internal images below both endpoints. Their original labels are preserved; physical basin/saddle verification remains necessary.
- Every archive view gives **867 parent MP IDs**, while the paper states **876 structures**. The nine-structure publication/distribution gap is still unresolved. Structural equivalence reduces independent identities and cannot explain nine additional IDs.
- **Pmn2₁ Li₂MnSiO₄ (`mp-559240`)** is the preferred cathode preparation pilot by full experimental-coordinate matching. **Pa–3 Li₂CaSi₂N₄ (`mp-1199122`)** is a verified **non-cathode methodology backup**, without an established measured ionic-mobility label. No candidate yet meets all physical target gates.
- Reversible MP identifier normalization recovers **{MP['canonical_identifier_links']} exact endpoint-ID links** from zero raw-string links. The cached `host_structure` is stripped from the **fully charged state** in the official Emmet source; it is not a discharged cathode structure or an exact source-vacancy geometry.
- Source Li₃NbS₄ (`mp-755309`, P–43m) fails the checked ordered I–43m experimental structure match. Another existing parent, `mp-769032`, matches that phase but has no DFT paths in this archive. Formula-based label transfer is therefore rejected.
- All **{energy['images']:,} images** carry both electronic energy conventions. Reconstructed forward barriers differ by >10 meV in **{energy['paths_absolute_forward_difference_above_0p01eV']} paths**, with maximum difference **{energy['maximum_absolute_forward_barrier_difference_eV']:.6f} eV**. Smearing free energy is not ionic Gibbs free energy; labels are preserved and a convergence review is required.
- An angular-shape integrity test exposed arbitrary atom-order dependence at equal-distance neighbors. A versioned tie-average corrects **{shape['source_parents_shape_change_over_1e_m6_deg2']} representative structures**. The old values/snapshots remain audit-only. All 867 structures pass four equivalent-representation checks for primary features.

## Source integrity and independence

Index, original trajectory filenames, centroid records and reconstructed parents agree on the distributed count. All 1,681 path IDs reproduce their original full-parent atom indices, integer periodic offsets, one-Li-vacancy construction and initial mover geometry; the maximum coordinate discrepancy is about 2.43e-8 Å. **903,966** image-interval atomic displacements agree between ASE and an independent singular-value-certified image search.

The archive has **651 compositions**, **{equivalence['species_aware_parent_equivalence_components']} species-aware structure-equivalence components**, and **{families['proposed_conservative_families']} conservative proposed structural families**. The latter grouping joins identical host chemistries and role-matched prototypes; it is not phase proof or a count of labeled mobility materials. **{equivalence['equivalent_components_spanning_official_splits']} equivalence components** and **{families['families_spanning_official_splits']} proposed families** cross official ID-based splits. Grouped validation must therefore go beyond MP identifiers. Conservative transitive closure can over-group and needs review before modeling.

The inspected source uses non-spin PBE, fixed MP-derived cell vectors, 520 eV and Gamma sampling. Exact PAW release and archived convergence logs remain absent. Reconstructed CI-NEB force norms exceed the nominal 0.1 eV/Å threshold for 37 paths; this is a reconstruction diagnostic, not an archived convergence decision. The 59 raw motion-review flags and 61 after host-translation removal are not proofs of a concerted mechanism.

The pinned utility, original source driver, all image energy fields, GitHub code-history comparison and publisher update status are separately retained. The repository's duplicate-key removal does not remove nine scientific structures. Neither history inspection nor structural deduplication identifies the missing nine publication records. The present data remain 867 distributed IDs, not an inferred 876-row dataset.

The existing Devi JSON has 619 records and matches its current repository blob, while the publication says 621. Original olivine barriers were checked against Morgan's table, but reconstructed 16-formula-unit endpoints differ from the original 8-unit concentrations. No Devi, UMA, experimental, MP or BVSE barrier/target is merged into the primary LiTraj cohort.

Details: [barrier reconciliation](checkpoint18_litraj_barrier_reconciliation.csv), [source integrity](checkpoint18_litraj_source_integrity_report.md), [count definitions](checkpoint18_litraj_count_reconciliation.json), [path geometry](checkpoint18_path_geometry_integrity.csv), [family proposals](checkpoint18_structural_family_proposal.csv).

## Pilot composition, cell basis and candidate networks

The preferred source parent contains 32 atoms and 8 Li, twice the 16-atom/4 Li experimental cell. Its archived 2×2×1 source supercell corresponds to an oriented 2×2×2 experimental cell. Removing one of 32 Li gives **Li₃₁Mn₁₆Si₁₆O₆₄ = Li₁.₉₃₇₅MnSiO₄**, with vacancy fraction 1/32. The exact basis transformation is recorded; input a/b/c labels are not assumed to be experimental axis labels.

{md_table(selected[['material_id','cutoff_A','symmetry_unique_candidate_orbits','DFT_covered_orbits','missing_orbits','candidate_max_dimension','covered_max_dimension']].rename(columns=dict(material_id='Material',cutoff_A='Cutoff (Å)',symmetry_unique_candidate_orbits='Hop orbits',DFT_covered_orbits='Archived orbits',missing_orbits='Missing',candidate_max_dimension='Candidate rank',covered_max_dimension='Covered rank')))}

These are **cutoff-defined geometric graphs and source-orbit coverage**, not complete configuration-resolved kinetic networks. Each edge preserves its periodic image and reverse. Candidate winding rank is computed separately for connected components. Parent symmetry does not authorize copying a source directional barrier to every defect configuration in an orbit.

The actual source-cell lift makes that distinction concrete. There are **32 cathode vacancy locations and 24 nitride vacancy locations**, with eight exact directional references to the four archived paths across the two materials. All state free energies and accepted rates remain missing. At 4 Å the cathode source-cell graph has two disconnected periodic rank-2 components; at 4.5 Å it connects into a rank-3 candidate graph. The exact archived event subset by itself has rank zero.

{md_table(source_cell_table[['material_id','cutoff_A','source_cell_Li_sites','candidate_directed_vacancy_events','candidate_components','candidate_dimension','exact_archived_directed_event_references']].rename(columns=dict(material_id='Material',cutoff_A='Cutoff (Å)',source_cell_Li_sites='Li sites',candidate_directed_vacancy_events='Directed events',candidate_components='Components',candidate_dimension='Rank',exact_archived_directed_event_references='Exact archive links')))}

At the declared 0.01 Å tolerance, ideal source-cell symmetry preserves the parent hop orbits. However, the cathode coordinates have **one ideal vacancy class and six 4.5 Å undirected event orbits at 0.01 Å, versus eight classes and 40 geometric orbits at 0.001 Å**. The largest full-species symmetry residual at the looser tolerance is about 0.002113 Å. This is numerical geometry sensitivity, not a new phase transition or proof that 40 physical saddles must be calculated. Re-relaxation and electronic/basin checks must establish actual equivalence; the single-class Hessian plan is a conditional lower bound.

A separate cutoff scan finds 12 cathode and nine nitride geometric hop orbits by 6 Å, compared with six and four at 4.5 Å. No partial symmetry orbit is silently selected. Dimensionality saturation does not bound omitted kinetics or make longer mechanisms irrelevant. These candidates do not automatically expand the original calculation requests.

A new conditional variational-bound helper can bracket omitted-hop effects when the same states/equilibrium weights, fixed retained rates and independent upper bounds on every missing pair's equilibrium conductance are established. Its nine synthetic tests check directional tensor ordering, asymmetric populations, winding events and geometric invariance. Neither real pilot has the required accepted rates or upper bounds, so **no numerical material truncation bound is produced**. Distance is not converted into a rate bound. This is a post-rate convergence tool, excluded from the prediction features. See [the derivation and assumptions](checkpoint18_physics_protocol_charter.md) and [pilot readiness](checkpoint18_network_truncation_readiness.csv).

An exact integer winding-lattice audit covers **{periodic_lifts['graphs_audited']} graphs and {periodic_lifts['quotient_components_audited']} quotient components**. It distinguishes finite quotient connectivity, directional rank and connectivity of the infinite periodic lift. Both full source-cell 4.5 Å candidate lifts are connected, without a hidden interleaved sublattice. Synthetic counterexamples and explicit finite periodic graphs verify the distinction: a three-dimensional winding rank alone would not establish it. This remains geometric evidence, not kinetic completeness.

Missing preferred-cathode orbit representatives within 4.5 Å (Li-sublattice indices):

{md_table(short.rename(columns=dict(source_Li_index='From Li',target_Li_index='To Li',hop_length_A='Hop length (Å)')))}

The 4.399 Å `(0→6;0,−1,0)` orbit raises the current source-covered winding rank from 2 to 3 in a geometry-only addition test. The 3.177 Å short hop closes a missing in-plane route without adding a direction. Neither result predicts its barrier. Longer paths, alternative stable sites and mechanisms must be checked before claiming kinetic truncation convergence.

The nitride backup has both 4 Å orbits archived and a 3D source-covered graph, but has no accepted prefactors or physical mobility target. Its vacancy fraction is 1/24. LiFePO₄ is a separate practical future cathode alternative: its experimental geometric graph is 1D at 4 Å, 2D at 4.75 Å and 3D at 5.75 Å, illustrating why geometric dimensionality alone is not kinetic dimensionality. It is outside the primary DFT cohort.

Details: [candidate ranking](checkpoint18_cathode_pilot_candidates.csv), [periodic registry](checkpoint18_complete_network_registry.csv), [missing paths](checkpoint18_missing_path_manifest.csv), [acquisition priorities](checkpoint18_missing_orbit_acquisition_priorities.csv), [cell-basis audit](checkpoint18_pilot_crystallographic_basis_audit.csv), [LiFePO4 alternative](checkpoint18_olivine_alternative_readiness.json).

## Exact missing calculations and cost evidence

The manifest contains **{len(calcs)} dependency-linked calculation/review requests** across the cathode, nitride backup and phosphate methodology alternative. For the preferred cathode, it includes independent protocol/cell review, endpoint refinements, two existing NEB refinements, four missing symmetry-unique proposed paths at 4.5 Å, stable-state and saddle Hessians, and vacancy/supercell/phonon convergence checks. The six planned saddle Hessians are conditional on confirming those six mechanisms and corresponding stable states.

A final dependency audit corrected the plan so that all **94 downstream requests** follow the accepted common-cell decision. Archived/proposed endpoint coordinates must be rebuilt with verified atom/site/supercell maps if the lattice changes; the independent full-site geometry also requires renewed symmetry and candidate-hop enumeration. The original CP18 plan is preserved under `checkpoint18_sources/calculation_plan_v1_before_cell_dependencies/`. Request counts, source labels and source files are unchanged; this corrects planning order rather than reporting new calculations. See [dependency audit](checkpoint18_calculation_dependency_audit.csv).

No complete IS/TS Hessian or justified Vineyard prefactor is available. A full 127-atom Hessian requires 762 unreduced central-difference force evaluations per displacement size; a 107-atom nitride Hessian requires 642. Two sizes double those counts. No GPU-day or wall-clock estimate is invented without measured SCF timings.

Each selected five-image trajectory spans only four independent displacement directions, versus 381 cathode or 321 nitride Cartesian coordinates. Its stored forces therefore do not determine a full transverse Hessian or Vineyard determinant. The [identifiability table](checkpoint18_prefactor_identifiability.csv) records these missing directions; fitting a one-dimensional force curve would not supply the missing many-body prefactor.

The full manifest currently assumes seven cathode, three nitride and eleven phosphate Hessians. At two displacement sizes these imply **10,668**, **3,852** and **16,764** unreduced displaced-force evaluations, respectively. These are conditional counts: state/spectrum reuse is unapproved, and extra basins or mechanisms can increase the work. They exclude relaxations, NEB iterations, reference forces, convergence calculations and restarts. No hardware duration is inferred. See [resource accounting](checkpoint18_calculation_resource_accounting.csv).

The optional local-phonon plan lists 16 actual endpoint-selected atom subsets for four source paths. It does not replace the full-Hessian requests. Freezing host motion can eliminate an unstable mode, and spectator modes do not automatically cancel. Frozen clusters do not have automatic free-cell translation exclusions. Path-specific constraints also require global state/free-energy consistency.

The larger-cell proposal enumerates 39 cathode and 87 nitride symmetry-distinct two-vacancy arrangements. Three separation-based configurations per phase plus one diluted one-vacancy configuration per phase are exported as **eight clearly labeled unrelaxed input proposals**, with hashes. Two vacancies in the doubled cell preserve the source vacancy fraction; one vacancy changes SOC. No proposed input has been relaxed or used as a training structure.

An additional geometry check exhausts the seven commensurate index-2 cell shapes for each source cell, independently verified against ASE Minkowski reduction. At the **same 255-atom cathode one-vacancy proposal size**, a tilted alternative raises same-defect image separation from 10.882910 to **14.845684 Å**; the nitride's 215-atom alternative gives 15.044788 versus 10.638271 Å. Four new unrelaxed controls are separate from the original eight proposals. One vacancy changes SOC; two exact source-pattern replicas preserve SOC but retain the original nearest vacancy separation. Cell shape does not eliminate distinct vacancy-pair interactions or prove physical/convergence/cost improvement. The manifest links the dilute alternatives without replacing the original inputs or adding job requests.

Four additional atom-order-preserving ExtXYZ files initialize the declared vacancy-site classes in the source cells. Four seven-image ExtXYZ files initialize the missing preferred-cathode hops. All are **unrelaxed geometric inputs**, with exact atom/site mappings and hashes, no energies or forces. Missing methodology-path initializers remain explicitly `NOT_CONSTRUCTED`; phonon requests point to required upstream accepted minima/saddles rather than substituting an archived trajectory. The dependency graph requires state and saddle phonons plus their convergence checks before rate validation.

The **{len(calcs)} preparation requests** include 36 for the preferred cathode, 20 for the nitride methodology case and 47 for the phosphate alternative. They are not 103 independent DFT jobs or 103 completed calculations. Source-cell magnetic benchmarking has **{magnetic['collinear_initialization_classes']} symmetry-reduced collinear seed classes**, based on high-spin Mn literature. Seed moments are initialization choices, not measured moments or ground-state assignments. A nonspin calculation is not a finite-temperature paramagnet, and a changed spin/U/cell cohort requires compatible recomputation of geometries, barriers and modes.

The preferred pilot's four endpoint energies span **{cathode_span:.6f} eV** within the approximate ideal class. Species/site-constrained endpoint comparisons, after the declared symmetry operation and a uniform translation, give cathode pair RMS differences of 0.000325–0.013616 Å and maximum atom residual about 0.039243 Å. These geometry/energy spreads are not measured uncertainty or proof of a common stable electronic basin. Independent refinement and basin/symmetry checks remain required before spectrum reuse.

Four additional seven-image IDPP alternatives minimize a geometric pair-distance objective between the same fixed unrelaxed endpoints. All four meet their declared geometric optimizer criterion; **one reduces the minimum atom-pair separation**. This global pair statistic is not a migration-channel clearance. The files contain no serialized physical energies/forces, are not accepted saddles and are not automatically preferred to the preserved linear proposals. Rebuild them after accepted endpoint relaxations. One full 127-atom IS+TS reference at two displacement sizes requires 3,048 unreduced displaced-force evaluations, excluding additional reference/convergence work; no hardware timing is known.

Details: [calculation manifest](checkpoint18_calculation_manifest.csv), [state ledger](checkpoint18_pilot_endpoint_state_ledger.csv), [optional local phonons](checkpoint18_optional_local_phonon_benchmark_plan.csv), [vacancy pairs](checkpoint18_vacancy_pair_configuration_manifest.csv), [proposed input structures](checkpoint18_proposed_vacancy_structure_manifest.csv), [physics/protocol charter](checkpoint18_physics_protocol_charter.md).

The [first-pilot execution brief](checkpoint18_first_pilot_execution_brief.md) orders the small protocol/state/saddle reference package before a broad calculation campaign. Parent synthesis does not verify the exact vacancy state's operating stability. A new open-reservoir stability calculation would require competing phases and chemical potentials; none is inferred from MP's parent annotations or transferred from phosphate literature.

## Physics implementation and numerical evidence

New versioned tools preserve Checkpoint 17. They distinguish ordinary and angular frequencies, mass weighting, explicit matched zero modes, the saddle's single unstable mode, classical Vineyard and quantum-harmonic partition ratios, and forward/reverse KRA barriers. Complex ASE frequencies cannot silently lose their imaginary component. General q-weighted determinants remain explicitly unsupported; finite-supercell Gamma support is not a convergence claim.

A full Cartesian force-grid assembler requires all 6N independent paired force records from one electronic protocol/branch, retains raw Hessian antisymmetry and exposes symmetrization only after explicit review. Synthetic tests distinguish O(displacement²) truncation from force-noise amplification, and identify translation modes from eigenvectors rather than a universal frequency threshold. No real force grid, Hessian-error bound or material mode acceptance is generated. These convergence requirements now appear explicitly in each phase's phonon review request.

A new classical spectral-error helper propagates independently justified total projected-matrix operator bounds into mode-sign checks and log-Vineyard limits. Its seven targeted tests verify dense symmetric perturbations, tight diagonal bounds, mass weighting and the single angular-to-ordinary frequency factor. All **21 real Hessian requests** lack accepted spectra and total error bounds; their intervals remain missing. Residual forces or EDIFF do not provide those bounds. This is numerical preparation, with no quantum, DFT-systematic or material-mobility uncertainty assigned.

Global detailed-balance checks include periodically winding cycles. The SSA uses explicit exclusion, fixed physical-time termination, a censored final wait, unwrapped collective/tracer displacements, residence weighting and diffusion tensors. Synthetic pair-interaction KRA tests exercise configuration-dependent rates. An independent periodic Poisson/variational solver handles parallel image-distinct paths and periodic self hops; finite-field stationary response independently checks the Einstein relation. These are numerical physics checks, not trained models.

The new explicit harmonic graph assembler uses one state record per configuration and one common saddle per undirected image-distinct event. It constructs classical or quantum-harmonic node free energies, directional rates and global cycle checks, with no extra orbit factor. A separate adapter reverses vacancy events into full-site ion exchanges and requires an explicit physical carrier count. For the cathode's one-vacancy state model, the vacancy-current Poisson tensor gives **all-Li charge diffusion Dcharge = Dvacancy / 31**. A smaller eight-site parent quotient does not change that denominator to seven. No real-material record is assembled without missing inputs.

The initial homogeneous study comprises 344 independent seeds and 13 cases, with five blockings per trajectory. Its primary 100-block diagnostic has 27/31 nonzero-axis nominal 95% intervals covering theory; the largest collective-D difference is 9.89%. These unfavorable observations are retained. A prespecified independent 64-seed confirmation for all nine 3D cases supplies 576 fresh seeds, with maximum 4.20% collective-D difference and 25/27 nominal intervals covering theory. There is no optional stopping or favorable-case selection. The independent tracer finite-time audit bounds the primary finite-block bias below 0.15%, with simulation estimates within 0.36% of the finite-time reference.

The first heterogeneous trapping study stopped after 53 completed seeds when a positive wait fell below the binary64 accumulated clock ULP. Those results/code are preserved, without pooling. A versioned compensated high/low clock reproduced the failing seed and preserved the problematic event. A fresh 192-seed study checks all eight trapping cases against independent stationary/finite-time references. Status: **{heterogeneous.get('status','running')}**. A separate 384-seed global-Hamiltonian interacting-ion study checks finite-concentration rates and collective current; status: **{interacting.get('status','running')}**. Counts, intervals and all unfavorable observations are retained in their own summaries. These are synthetic verification trajectories, never extra material observations or labels.

The completed fresh trapping cohort has 16/16 primary nominal intervals containing the finite-time reference and maximum 4.81% relative difference. It preserves one positive sub-ULP wait in the fresh cohort; all eight residence checks include their exact probability. The interacting cohort has 13/14 primary intervals containing the reference and maximum 5.01% difference. Exact complementary two-ion/25-ion current tensors agree to relative error below 5e−16 after their different carrier normalizations. Unfavorable intervals are retained; nominal coverage across correlated diagnostics is not a simultaneous accuracy guarantee.

A prespecified 128-seed synthetic classical/quantum harmonic-network study additionally checks the new assembly with unequal state prefactors at 300/500 K. Status: **{harmonic_assembly.get('status','running')}**. All 12 primary nominal intervals cover the finite-time reference; the maximum relative difference is **{100*harmonic_assembly.get('primary_maximum_absolute_relative_error_to_finite_time',float('nan')):.2f}%**. Hypothetical supplied spectra are not physical Hessians or material prefactors. Its deterministic Poisson, finite-time and stationary-field references are independently cross-checked.

The harmonic cohort has common absolute saddles within each axis, making its vacancy current a martingale. Its direct stationary jump-variance tensor agrees with the Poisson reference within 4.2e−15 relative error. It tests coherent rate construction, unequal prefactors, residence weighting and normalization, **not arbitrary spatial saddle disorder**. The heterogeneous/interacting cohorts and nonuniform-bond unit tests supply complementary evidence; none proves all real-material mechanisms valid.

The v3 event guard checks positive cumulative-rate bins and finite uniform-draw resolution, rejecting unsupported contrasts instead of clipping rates. All 27 declared original synthetic case ranges satisfy its numerical policy; the new harmonic cases have their own certificates. This does not pre-certify unknown physical rates. Conversion evidence likewise requires actual boolean approvals; strings, integers, NaN and complex transport tensors cannot silently pass.

The initial specification predates code-hash fields. Its original files are preserved; a full deterministic replay under a hashed current implementation checks all saved event counts and tensors. Replay results are **not additional independent samples**. Current replay status: **{replay.get('status','unknown')}**.

Synthetic one-vacancy finite-ring Haven ratios approach 1/N. An independent finite 48³ simple-cubic solver gives 0.653117, consistent with the reviewed ideal-lattice reference 0.6531. These values do not describe the real cathode. All real-material target columns remain missing.

Current full transport suite: **{tests.get('tests_run','pending')} tests**, {tests.get('failures','pending')} failures and {tests.get('errors','pending')} errors. Final verification additionally checks current code hashes, completed numerical studies, source preservation and notebook/figure outputs; a historical pass is not silently applied to changed code.

## Features, dataset and validation design

One representative relaxed vacancy endpoint for each of 867 source parents supplies the candidate structural table; selection is lexicographic by path ID, not energy. Every periodic point-Voronoi partition is certified. All 3,362 endpoint configurations were also audited for representation variation. Such configurations are not independent materials or automatically an equilibrium ensemble.

The corrected angular proxy averages every equally valid nearest-four subset at a distance tie using exact pair-inclusion probabilities and well-conditioned atan2 angles. Across **{invariance['comparisons']:,} comparisons**, proposed primary features have **{invariance['primary_comparison_failures']} tolerance failures** under atom reversal, unimodular shear, identical periodic replication and rigid rotation/translation. All 3,362 endpoint corrected shapes are permutation invariant; their representative values agree with the primary table to {endpoint_v2['maximum_primary_representative_shape_disagreement_deg2']:.3g} degree². The original order-dependent shape is excluded. Neither shape descriptor proves tetrahedral coordination or causal control of diffusion.

The feature registry contains **{len(registry)} variables**. Composition/occupancy, volume/density, mobile-ion geometry, local coordination/distortion and point-Voronoi features are traceable to their input, method and units. Raw supercell axes and numeric space-group codes are excluded from the primary proposal. Temperature, 1/T and log10(T / 1 K) are deterministic operating-condition representations for prespecified ablation, not enforced physical behavior.

The optional electronic block now has a [separate proposed-definition registry](checkpoint18_optional_electronic_registry.csv) and [63 explicitly unavailable entries](checkpoint18_optional_electronic_availability.csv). It specifies same-cohort Kohn–Sham gap, spin-summed DOS per atom at a declared Fermi convention, and a charge-redistribution proposal whose population method/reference remain unselected. None is implemented or filled from MP annotations, and none changes the primary registry or 27-feature proposal. Electronic DOS/gap and partial charges are not direct ionic-conductivity measurements.

Primary-registry availability percentages refer to the 21 planned condition rows, not independent materials. Its 72 missing entries have a stated cause: 63 strict full-site network entries and nine undefined transition-metal means in hosts without those elements. The separate optional electronic matrix has another 63 unavailable entries and is excluded from those primary counts. The preferred cathode's combined proposed numeric block is complete, while its feature geometry/protocol acceptance remains pending. Undefined elemental means are not silently imputed as zero.

The phase/SOC/T preparation dataset contains **{len(dataset)} planned rows for {dataset.material_id.nunique()} phases at 300, 400 and 500 K**. These are planned target-generation conditions, not 21 measurements or 21 independent materials. All targets are explicitly missing. Strict DFT-aligned equilibrium-network features are still missing; parent MP graph proposals and the optional endpoint-conditioned hybrid site geometry remain separate.

Barriers, KRA, saddle energy/geometry, target-construction phonons/prefactors, KMC rates/results, rate sensitivities, target-derived statistics and identifiers are excluded from prediction inputs. Optional electronic features are not silently added. Future preprocessing is fitted within training folds only.

The future primary target is `log10(mu_charge_cm2_Vs)`, with `mu=e*Dcharge/(kB*T)` and full 3D scalarization `trace(mu_tensor)/3`. The carrier basis is **all modeled Li+ ions**, not vacancy mobility. The same conductivity can have very different per-vacancy and per-ion mobility values; independently known concentrations and a proven shared current are required for conversion.

The design prespecifies median, Ridge and conservative XGBoost comparisons, controlled feature ablations, structural-family GroupKFold/leave-one-family-out, equal-family and pooled errors, and family bootstrap. **No actual folds are assigned with zero eligible labels, and no model/search is executed.** Project gates are <10 valid independent families: blocked; 10–19: exploratory fixed baseline; 20–29: exploratory grouped selection; ≥30: preferred initial gate. These are planning thresholds, not guarantees.

A new physical-target handoff checks exact phase/composition/SOC/T and protocol identity, all-modeled-ion normalization, charge-tensor units, scalar/log consistency, statistical intervals and hashed evidence roles. The future grouped median/Ridge/XGBoost evaluation body is prepared behind `execute_training=False`; the disabled branch and metric calculations are tested. **The fitted-estimator branch is statically reviewed but unexecuted and empirically unvalidated**, as required for this sprint. The incompatible frozen Checkpoint 17 input names/allowlist are not silently reused.

The target's physical generation model and harmonic approximation have separate explicit identity fields, in addition to the electronic DFT protocol. All planned rows currently mark both as unselected. Classical and quantum-harmonic targets cannot silently enter the same prepared modeling population, and choosing an approximation from predictive scores or relabeling alternatives as new observations is not part of this preparation.

The prepared XGBoost design uses physical features and targets; it does not impose differential transport equations on a fitted regressor. Reciprocal/log temperature transforms do not make tree ensembles extrapolate an Arrhenius law beyond the observed conditions. Family-grouped evaluation will assess unseen chemistry at supported conditions, while temperature interpolation within known families is a separate question. The planned family bootstrap is conditional on saved held-out predictions and does not include estimator-refit or physical-systematic uncertainty. Comparisons must use paired errors on the same held-out families.

Pure metric helpers now enforce identical observation/family/actual-value alignment before a paired candidate-minus-median comparison. Families are resampled jointly, preserving the error pairing and equal-family weighting; missing or duplicate records are rejected. Four tests use fixed hypothetical arrays without constructing an estimator. These tests verify metric arithmetic, not future predictive performance or the unexecuted fitting branch.

The blocking design applies the dependence-aware validation principle discussed by [Roberts et al.](https://doi.org/10.1111/ecog.02881). The uncertainty limitation follows the caution about correlated cross-validation errors in [Bates et al.](https://doi.org/10.1080/01621459.2023.2197686). These methodological sources do not establish coverage or accuracy for this project, and their recommended fitted evaluation procedures have not been run here.

Broader acquisition triage finds **{acquisition['unique_LiTraj_parent_IDs']} exact MP endpoint-ID leads in {acquisition['provisional_families']} proposed grouping families**. Only {acquisition['all_minimum_radius_geometric_orbits_covered']} have all orbits covered in their selected minimal geometric graphs, and none has an accepted rate network. LiFeSnO4's Imma source parent fails both transcribed 1981 experimental polymorph correspondences within the documented tolerances, including oxygen/anonymous-cation checks. A promising formula or coverage count is not exact cathode-phase evidence.

Details: [feature registry](checkpoint18_mobility_feature_registry.csv), [planned dataset](checkpoint18_dft_mobility_feature_dataset.csv), [availability](checkpoint18_feature_availability.csv), [leakage exclusions](checkpoint18_feature_leakage_classification.csv), [feature/validation manifest](checkpoint18_feature_set_manifest.json), [candidate readiness](checkpoint18_xgboost_training_readiness.csv).

Each of the seven candidates also has a separate target-readiness note. The [report manifest](checkpoint18_candidate_target_readiness_manifest.csv) lists their paths and hashes; the [preferred cathode note](checkpoint18_candidate_mp559240_target_readiness.md) distinguishes numerical feature coverage from missing physical target acceptance.

## Literature and external validation

All 1,030 original identifier strings are preserved and classified; they are not 1,030 publications. All 172 URL roles are audited, including 26 administrative locators that were not opened/invoked. Registered dataset versions, figure files, workflows, software and publication records remain distinct. The DOI totals below count verified registration metadata, not independent publications or material observations.

Current audit: **{refs['combined_distinct_metadata_verified_DOIs']} distinct metadata-verified DOIs**, from **{refs['CP18_explicit_metadata_requests']} explicitly selected requests** during this sprint, **{refs['CP18_metadata_verified']} verified**. One legacy DOI remains unresolved. A related 1965 Haven–Verkerk citation is documented from a reviewed 1975 primary article's reference list, without inventing a replacement DOI or claiming the 1965 text was reviewed. Metadata verification is not equation validation or full-paper review. The bibliography, raw strings, DOI batch records, resource-version relationships and claim-specific evidence matrix are separately versioned in `references/checkpoint18/`.

The **{len(external)} external rows** are context or exclusion evidence. They include apparent EIS diffusion, a different Li-rich phase's conductivity, electronic-dominant LMS transport, a pending-primary-value phosphate lead, a wrong-phase ionic upper bound, and Na cobaltate QENS/phase-ordering evidence. The Na 300 K QENS random-walk quantity is an upper limit; its reported random-walk correlation factor is **not the Haven ratio**. No phase/SOC/T/carrier-matched charge-mobility point is accepted. GITT/PITT conventions are not directly substituted for collective KMC diffusion. Reviewed context is not a blind prospective holdout; activation energies and protocol-comparison barriers remain separate context files.

The Na ordering literature illustrates why a single phase/network cannot be assumed across arbitrary temperatures. Its Na0.7 and Na0.8 compositions are different, and their reported transition temperatures are not averaged. The primary LiTraj cohort remains Li-only. The old 284-path DFT table has 175 Li/109 Na paths, but different provenance/structure completeness; those 109 paths are not merged or counted as new Na mobility targets.

A focused review of [Gurmesa et al.](https://doi.org/10.1039/D1RA00642H), printed pages 9724/9728, confirms that its bulk/slab path diffusion estimates use an assumed 10¹³ s⁻¹ prefactor and D=a²r. Five bulk rate entries fail to reproduce the paper's formula within conventional displayed rounding, and one diffusion exponent differs between its table and prose. Published values are retained in a separate arithmetic audit; no correction or mobility label is adopted. Our planned common-state/saddle spectra and collective network calculation address assumptions that those individual-path estimates do not establish.

## Final checkpoint questions

| Question | Answer |
| --- | --- |
|262 discrepancies explained? |Yes: source all-image range and internal minima; no label replacement. |
|867/876 resolved? |Distributed definitions verified; cause of the nine-structure publication gap remains unresolved. |
|Verified cathode phase selected? |Yes, experimental Pmn21 parent; vacancy-SOC stability and mobility are not verified. |
|Migration network complete? |No; source-orbit coverage and geometry are not a complete accepted rate network. |
|Missing DFT paths? |Four proposed unique cathode orbits within 4.5 Å, plus refinements and kinetic-truncation/mechanism checks. |
|Attempt frequencies available? |No accepted IS/TS spectra or prefactors. |
|Correct TST frequency convention? |Ordinary Hz after explicit conversion; no indiscriminate 2π factor. |
|KMC collective diffusion verified? |Synthetic benchmarks and independent solvers only; real-material validity remains gated. |
|Valid material mobility label? |No. |
|Valid independent cathode families? |0. |
|Features complete and leakage-safe? |Available blocks audited; strict equilibrium-network block remains incomplete. |
|External comparison ready? |No matched, conversion-ready independent mobility holdout. |
|Before training? |Generate coherent complete physical targets, then reach the independent-family gate and assign grouped folds. |

## Recommended Checkpoint 19

Complete one **physical target-generation pilot**, not an ML fit: settle the cathode-appropriate DFT protocol; independently relax the defined phase/vacancy configurations; refine the existing paths and calculate the missing short/cross-layer mechanisms; establish stable IS and first-order TS modes; verify one global state/free-energy and rate network; demonstrate finite-time/size/SOC convergence; and retain target uncertainty/provenance. Start with the identified topology-critical calculation questions and one full IS/TS phonon reference before considering a local approximation.

A successful single pilot validates the workflow but still supplies one family, below the modeling gate. Broader modeling requires additional independent, phase-verified complete networks at compatible fidelity. Bare MP entries, extra temperatures, extra paths in the same framework, assumed attempt frequencies and reconstructed literature labels do not satisfy that requirement.

Use [the new preparation notebook](../../Checkpoint18_Complete_Network_Preparation.ipynb) and [artifact index](checkpoint18_artifact_index.md) for review. Checkpoints 1–17 remain frozen; **no ML fitting, DFT job, commit or push** is part of this sprint.

The notebook ran all **{notebook.get('code_cells_executed','pending')} code cells** from a fresh kernel with **{notebook.get('error_outputs','pending')} errors**. A second clean execution passed in an isolated temporary tree containing only **{len(review_inputs.get('files',{}))} hash-pinned runtime inputs**, approximately **{sum(x['bytes'] for x in review_inputs.get('files',{}).values())/1e6:.1f} MB**, and no raw archives. The runtime manifest verifies those review inputs; the full **{len(frozen['frozen_files'])}-file historical-preservation audit** runs separately in the original workspace before and after execution. This makes review portable while keeping the distinction between notebook review and full raw-data regeneration explicit. Isolated review status: **{isolated_review.get('status','pending')}**.
'''
    (R/'Day16_Pre_XGBoost_Ionic_Mobility_Preparation.md').write_text(text)
    software={'Python':platform.python_version()}
    for package in ['numpy','pandas','scipy','ase','pymatgen','spglib','scikit-learn','xgboost','matplotlib','nbformat','nbclient','ipykernel','emmet-core']:
        try:software[package]=version(package)
        except PackageNotFoundError:software[package]='not installed'
    artifacts=set([ROOT/'Checkpoint18_Complete_Network_Preparation.ipynb',R/'Day16_Pre_XGBoost_Ionic_Mobility_Preparation.md'])
    for directory,pattern in [(R,'checkpoint18*'),(ROOT/'src/transport','checkpoint18*'),(ROOT/'tests/transport','test_checkpoint18*')]:
        for p in directory.glob(pattern):
            if p.is_file():artifacts.add(p)
            elif p.is_dir():artifacts.update(x for x in p.rglob('*') if x.is_file() and '__pycache__' not in x.parts)
    artifacts.update(p for p in REF.rglob('*') if p.is_file())
    artifacts.update(p for p in (R/'figures/checkpoint18').rglob('*') if p.is_file())
    artifacts.discard(R/'checkpoint18_run_manifest.json')
    primary_copies={}
    for name in ['checkpoint17_litraj.pdf','checkpoint17_transport.pdf','checkpoint17_gillespie.pdf','checkpoint18_Dong2019.pdf',
                 'checkpoint18_Schied2021.pdf','checkpoint18_Morgan2004.pdf','checkpoint18_Nishimura2008_SI.pdf',
                 'checkpoint18_Hatz2021.pdf','checkpoint18_Trinkle2018.pdf','checkpoint18_Koza1999.pdf',
                 'checkpoint18_Amin_defect_poster.pdf','checkpoint18_Malik2010.pdf','checkpoint18_Devi2022_protocol.pdf',
                 'checkpoint18_Choisnet1981.pdf','checkpoint18_Medarde2013.pdf','checkpoint18_Ong2008_stability.pdf',
                 'checkpoint18_Gurmesa2021_surface.pdf']:
        p=Path('/tmp')/name
        if p.exists() and p.read_bytes()[:5]==b'%PDF-':primary_copies[str(p)]=dict(sha256=sha(p),bytes=p.stat().st_size,scope='primary-literature local review copy; citations in evidence registry')
    manifest=dict(checkpoint=18,preparation_status='final' if args.final else 'in_progress',scientific_training_readiness='NOT_READY_TARGET_GENERATION_INCOMPLETE',
        sprint_start_UTC=frozen['sprint_start_UTC'],planned_end_UTC=frozen['planned_end_UTC'],generated_UTC=now.isoformat(),
        elapsed_wall_hours=(now-started).total_seconds()/3600,
        git_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),git_branch=frozen['git_branch'],
        frozen_historical_inputs_sha256=frozen['frozen_files'],frozen_input_manifest_sha256=sha(R/'checkpoint18_input_manifest.json'),
        source_archives=frozen.get('source_archives',{}),source_dataset_versions=dict(LiTraj=counts,MP_existing_cache=MP,
            Devi=load('checkpoint18_sources/Devi_snapshot_version_evidence.json')),
        DFT_protocol='LiTraj_PBE_nonspin_520_Gamma_v1',DFT_protocol_definition='fixed MP-derived cell; no verified new physical rate cohort',
        protocol_limitations='source PAW release, convergence logs, stable-state/saddle phonons and cathode spin/protocol acceptance missing',
        candidate_material_identity=records(candidates),selected_networks=records(selected),missing_cathode_orbit_requests=records(short),
        exact_source_cell_networks=records(source_cell_table),source_cell_graph=source_cell,
        source_cell_symmetry=source_symmetry,source_cell_cutoff_closure=cutoff_closure,
        exact_integer_periodic_lifts=periodic_lifts,
        conditional_network_truncation=truncation_bound,
        relaxed_endpoint_correspondence=endpoint_correspondence,geometric_IDPP_alternatives=IDPP,
        commensurate_supercell_shape_controls=supercell_shapes,
        conditional_force_evaluation_accounting=resources,
        missing_calculation_requests=records(calcs),feature_definitions=records(registry),target_rows=len(dataset),valid_material_mobility_targets=valid,
        separate_optional_electronic_preparation=optional_electronic,
        independent_valid_cathode_families=family_count,feature_and_validation_design=design,
        literature_audit=refs,primary_literature_review_copies=primary_copies,
        primary_surface_paper_arithmetic_audit=surface_arithmetic,
        physics_validation=dict(initial_homogeneous=KMC,independent_confirmation=confirmation,heterogeneous=heterogeneous,
            interacting_finite_concentration=interacting,deterministic_replay=replay,
            harmonic_rate_assembly=harmonic_assembly,event_probability_resolution=event_resolution,
            harmonic_validation_scope=harmonic_scope,
            conditional_classical_spectral_budget=spectral_budget,
            descriptor_shape_v2=shape,descriptor_invariance=invariance,endpoint_shape_v2=endpoint_v2,
            energy_convention=energy,transport_tests=tests,notebook=notebook,
            isolated_archive_free_review=isolated_review,final_verification=verification),
        review_runtime_inputs=dict(manifest='results/ml/checkpoint18_review_input_manifest.json',
            manifest_sha256=sha(R/'checkpoint18_review_input_manifest.json'),
            files=len(review_inputs.get('files',{})),
            bytes=sum(x['bytes'] for x in review_inputs.get('files',{}).values()),
            full_historical_audit_is_separate=True,raw_archives_required_for_notebook=False),
        software_versions=software,execution_scope=dict(ML_models_fitted=0,hyperparameter_searches=0,DFT_jobs_launched=0,
            real_material_KMC_targets_generated=0,commits=0,pushes=0,historical_files_preserved=True),
        output_artifacts={str(p.relative_to(ROOT)):dict(sha256=sha(p),bytes=p.stat().st_size) for p in sorted(artifacts) if p.exists()},
        manifest_self_hash_omitted=True,mutable_running_study_hashes='partial snapshots only until preparation_status is final')
    (R/'checkpoint18_run_manifest.json').write_text(json.dumps(manifest,indent=2,allow_nan=False)+'\n')
    verify();print('Prepared report and manifest:',manifest['preparation_status'],'; accepted targets:',valid,'; elapsed hours:',round(manifest['elapsed_wall_hours'],3))


if __name__=='__main__':main()
