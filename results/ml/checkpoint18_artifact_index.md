# Checkpoint 18 review and reproduction index

Start with [the preparation notebook](../../Checkpoint18_Complete_Network_Preparation.ipynb)
and [the consolidated report](Day16_Pre_XGBoost_Ionic_Mobility_Preparation.md).
The notebook contains an expandable change log, the detailed physics
implementation record and a complete categorized artifact inventory.
Its [documentation revision record](checkpoint18_notebook_documentation_revision.json)
preserves the original completed notebook and sprint evidence. To reproduce
documentation authoring, run `checkpoint18_notebook_documentation.py snapshot`
once before editing, rebuild the notebook, execute both clean review modes,
then run its `validate` action, format/final verification, and
`refresh-manifest`. This follow-up retains the original sprint duration.
The report and run manifest explicitly distinguish an active sprint from a final
verified preparation. Scientific training readiness remains
`NOT_READY_TARGET_GENERATION_INCOMPLETE`: no accepted material mobility labels.

Keep the units of evidence separate: **1,681 archived paths**, **867 distributed
parent material IDs**, **21 planned phase/SOC/temperature rows**, and **0 accepted
material mobility labels**. Extra paths or temperatures do not add independent
labeled material families. For the practical next step, read the
[first-pilot execution brief](checkpoint18_first_pilot_execution_brief.md).

## Review map

| Review question | Main artifact |
| --- | --- |
|What explains the 262 old barrier differences? |[Source reconciliation](checkpoint18_litraj_barrier_reconciliation.csv), [integrity report](checkpoint18_litraj_source_integrity_report.md) |
|Why 867 instead of 876? |[Count reconciliation](checkpoint18_litraj_count_reconciliation.json), [original release evidence](checkpoint18_sources/release_count_evidence.json) |
|Are phase and path identities exact? |[Path geometry](checkpoint18_path_geometry_integrity.csv), [phase matching](checkpoint18_experimental_phase_match.csv), [cell bases](checkpoint18_pilot_crystallographic_basis_audit.csv) |
|Which cathode/backup is proposed? |[Candidate ranking](checkpoint18_cathode_pilot_candidates.csv), [LiFePO4 alternative](checkpoint18_olivine_alternative_readiness.json) |
|What connects to the cached MP electrodes? |[Exact-ID crosswalk](checkpoint18_mp_electrode_identity_crosswalk.csv); annotations only, charged-host definition explicitly limited |
|Which paths should be calculated? |[Network registry](checkpoint18_complete_network_registry.csv), [missing orbits](checkpoint18_missing_path_manifest.csv), [topological acquisition questions](checkpoint18_missing_orbit_acquisition_priorities.csv) |
|What does the actual source supercell contain? |[Vacancy states](checkpoint18_source_cell_vacancy_states.csv), [periodic events](checkpoint18_source_cell_vacancy_events.csv), [exact archived event links](checkpoint18_source_cell_DFT_event_crosswalk.csv) |
|Can symmetry or a distance cutoff justify rate reuse? |[Tolerance audit](checkpoint18_source_cell_symmetry_tolerance.csv), [endpoint comparisons](checkpoint18_relaxed_endpoint_pair_correspondence.csv), [cutoff sensitivity](checkpoint18_network_cutoff_sensitivity.csv); no accepted rate/spectrum reuse |
|Does three-dimensional rank mean full periodic connectivity? |[Exact winding-lattice audit](checkpoint18_periodic_lift_connectivity.csv), [component invariants](checkpoint18_winding_lattice_components.csv) |
|What DFT/phonon work is still needed? |[Dependency manifest](checkpoint18_calculation_manifest.csv), [state ledger](checkpoint18_pilot_endpoint_state_ledger.csv), [optional local phonons](checkpoint18_optional_local_phonon_benchmark_plan.csv) |
|Which vacancy arrangements could be benchmarked? |[All proposed pair orbits](checkpoint18_vacancy_pair_configuration_manifest.csv), [eight input proposals](checkpoint18_proposed_vacancy_structure_manifest.csv) |
|Can the doubled cell improve image separation? |[Fourteen cell shapes](checkpoint18_supercell_shape_candidates.csv), [four unrelaxed controls](checkpoint18_supercell_shape_input_manifest.csv); no physical/cost convergence claim |
|Are the missing-hop initializers ready to inspect? |[Four linear paths](checkpoint18_missing_path_input_proposal_manifest.csv), [optional IDPP alternatives](checkpoint18_IDPP_initializer_manifest.csv), [vacancy-class inputs](checkpoint18_vacancy_class_input_proposal_manifest.csv); all unrelaxed |
|Which variables are available before a target calculation? |[Feature registry](checkpoint18_mobility_feature_registry.csv), [availability](checkpoint18_feature_availability.csv), [leakage exclusions](checkpoint18_feature_leakage_classification.csv) |
|Is there a usable training table? |[Planned phase/SOC/T table](checkpoint18_dft_mobility_feature_dataset.csv), [candidate readiness](checkpoint18_xgboost_training_readiness.csv), [static future design](checkpoint18_feature_set_manifest.json) |
|What prevents a target for each candidate? |[Seven individual readiness reports and hashes](checkpoint18_candidate_target_readiness_manifest.csv), including [the preferred cathode](checkpoint18_candidate_mp559240_target_readiness.md) |
|What must a physical target record contain? |[Handoff schema](checkpoint18_target_generation_schema.json), [blocked rows](checkpoint18_training_handoff_audit.csv); configuration/ensemble and physical-approximation identities remain planned/unselected |
|How are external values kept separate? |[Literature context](checkpoint18_external_literature_validation.csv), [equation/evidence registry](../../references/checkpoint18/citation_evidence_matrix_v18.csv) |
|What was executed and preserved? |[Run manifest](checkpoint18_run_manifest.json), [historical hashes](checkpoint18_input_manifest.json), [notebook execution](checkpoint18_notebook_execution.json) |

The proposed CIF files live under
`checkpoint18_sources/proposed_unrelaxed_vacancy_configurations/`. Each has an
explicit warning comment. They are parent-based **unrelaxed inputs**, not DFT
results, stable synthesized structures, or additional training observations.

The optional endpoint-conditioned network features are in a separate CSV.
They require independently relaxed migration endpoints and use a hybrid empty-
site reference; they do not fill the strict single-equilibrium-structure network
feature block. MP/BVSE, experimental, UMA and DFT fidelities are never merged.

The [optional electronic registry](checkpoint18_optional_electronic_registry.csv)
and its [availability table](checkpoint18_optional_electronic_availability.csv)
are separate proposals with 63 missing values. Their gap, per-atom DOS and
charge-reference definitions require method/protocol review and real outputs;
they are not implemented features or additions to the primary 27-variable block.

## Figures

`figures/checkpoint18/` contains four report figures, each as vector PDF, SVG,
300-dpi PNG and a separate caption. They cover source reconciliation, parent
candidate networks, synthetic KMC verification and feature/target readiness,
using UIUC navy/orange. All four PDFs were rendered and visually reviewed;
`checkpoint18_figure_QA.json` binds the review to exact current hashes. Figure 3
plots the original/confirmation cohorts; later synthetic cohorts have separate
tables and are not implied to be material predictions in that figure.

## Physics and code

New `src/transport/checkpoint18_*.py` modules cover certified periodic geometry,
structural descriptors, TST, global cycle balance, exclusion/configuration KMC,
independent finite-state and periodic-corrector solutions, synthetic field
response, carrier conventions and conversion gates. Original modules remain
unchanged. Tests are under `tests/transport/test_checkpoint18_*.py`.

The [physics/protocol charter](checkpoint18_physics_protocol_charter.md) states
the target normalization, calculation-cohort choices, local-phonon limitations
and practical cathode scope. In particular, per-vacancy mobility is not the same
normalization as per-Li charge mobility, and a bulk perfect-crystal network is
not an effective composite-electrode transport model.

The [first-pilot execution brief](checkpoint18_first_pilot_execution_brief.md)
orders the small protocol/state/saddle reference package before expanding the
calculation campaign. The force-grid assembler requires complete paired force
data, keeps raw antisymmetry and separates SCF force noise from relaxation
tolerance. The harmonic graph assembler checks common saddles and global state
free energies; neither helper creates material evidence from missing inputs.

The [conditional truncation readiness](checkpoint18_network_truncation_readiness.csv)
and its synthetic example are backed by a variational bound in the charter.
It needs independently bounded missing rates at unchanged states/equilibrium
weights. Both real pilots remain blocked; geometric edge lengths supply no
such rate bound. A separate classical spectral-error helper checks sign margins
and log-product sensitivity only when independently justified total matrix-error
bounds exist. All 21 real Hessian requests remain blocked; no error estimate is
inferred from an optimizer residual or EDIFF.

The [cell-dependency audit](checkpoint18_calculation_dependency_audit.csv) covers
all 103 requests. Every downstream request now follows the accepted common-cell
decision; original endpoint proposals require verified rebuilding after lattice
changes. The prior CP18 plan is retained under
`checkpoint18_sources/calculation_plan_v1_before_cell_dependencies/`.
The [resource table](checkpoint18_calculation_resource_accounting.csv) records
conditional unreduced force counts, without inventing GPU-hours or approval of
state/spectrum reuse.

The [primary-paper arithmetic audit](checkpoint18_gurmesa_transport_arithmetic.csv)
keeps published bulk/slab estimates separate from all training and experimental
validation tables. Its five rate/formula mismatches are review flags, not
automatically corrected source values or new mobility labels.

## Reproduce the review notebook

Open the executed notebook first for a compact review. Its runtime closure is
listed in [the review-input manifest](checkpoint18_review_input_manifest.json):
62 files, about 11.8 MB, with no raw ZIP archives. Verify those inputs with:

```bash
.venv/bin/python results/ml/checkpoint18_review_bundle.py
```

The [isolated execution record](checkpoint18_isolated_review_execution.json)
documents a second fresh-kernel run with only those copied inputs. It executed
all 14 code cells without errors and left the source notebook unchanged. This
checks portable review, not full historical preservation or raw-data replay.

From the repository root, with the existing project environment:

```bash
.venv/bin/python results/ml/checkpoint18_preflight.py
.venv/bin/python results/ml/checkpoint18_build_notebook.py
.venv/bin/python results/ml/checkpoint18_review_bundle.py --build
.venv/bin/python results/ml/checkpoint18_execute_notebook.py
.venv/bin/python results/ml/checkpoint18_execute_notebook.py --isolated-review
```

The notebook consumes versioned preparation tables and small synthetic checks;
it needs no Materials Project key, network call, ML fitting or DFT calculator.
A Jupyter kernel needs permission to bind local loopback ports. No remote
service or model is used by the notebook. Execution metadata identifies its
kernel and records zero model-fit/search calls.

The executor additionally verifies all 692 historical inputs in the original
workspace before and after either run. A standalone reviewer can use the
runtime-input verification and execute the notebook directly; full-history
verification additionally needs the preserved original files. Rebuild the
runtime manifest only after intentional input changes, then repeat both clean
execution checks. Building a manifest does not independently validate its data.

Run the transport checks with:

```bash
.venv/bin/python -m unittest discover -s tests/transport -p 'test_*.py' -v
```

## Reproduce raw-data audits

The frozen input manifest pins all historical files. Complete raw regeneration
also needs the original LiTraj `nebDFT2k.zip`, its local BVEL archive, and the
already existing Devi JSON. Their identities, hashes and source provenance are
recorded in the run manifest; temporary literature review copies are not
required to execute the notebook. The original DFT archive source is
`https://bs3u.obs.ru-moscow-1.hc.sbercloud.ru/litraj/nebDFT2k.zip`.
No regeneration script silently acquires a replacement scientific dataset.

In a separate working copy, run the reconciliation, parent/phase, path/network,
feature and training-design scripts in that dependency order. Their names and
input/output dependencies are recorded in the workflow manifest. The future
training-design script only prepares feature contracts, gates and group indices;
it never constructs or fits a regression model.

## Long synthetic studies and replay

The original homogeneous study has 344 independent seeds; the prespecified
confirmation has 576 fresh seeds; the fresh compensated-clock trapping cohort
has 192; the interacting-ion cohort has 384. A separately prespecified 128-seed
classical/quantum harmonic-assembly cohort has its own specification and status.
All five cohorts are complete; the separate partial v1 trapping failure remains
preserved and is not pooled with its fresh compensated-clock replacement.
Blockings of a trajectory are correlated views, not additional independent
replicas. These are synthetic verification workloads, not material predictions.

The initial specification did not record code hashes. Its original files are
preserved, and `checkpoint18_kmc_replay_audit.py` deterministically checks every
saved event count and tensor against a hashed current implementation snapshot.
Replays do **not** increase sample size. The other study specifications record
their code hashes at launch. Do not edit implementations while resuming a study
or relabel existing trajectories as fresh independent samples.

## References and finalization

`references/checkpoint18/` contains preserved raw strings, explicit small DOI
batch records, verified metadata, resource-version links and claim-specific
evidence. Many identifiers are dataset/workflow/software/file records; metadata
registration does not establish a scientific claim. No broad DOI resend is
performed by the offline rebuild scripts.

The existing `.gitignore` keeps the new Checkpoint 18 figures, tables, source
extracts, logs and input proposals visible for review; full raw ZIP bundles stay
local. Final verification checks every new review artifact against ignore rules
without modifying the frozen historical `.gitignore`.

After all planned numerical studies, clean-kernel execution, tests and figure
QA, run final verification and `checkpoint18_prepare_report.py --final`.
The final manifest records elapsed time, source/output hashes, software,
execution status, limitations and the still-blocked physical target gate.
No command in this preparation workflow commits, pushes or launches DFT.
