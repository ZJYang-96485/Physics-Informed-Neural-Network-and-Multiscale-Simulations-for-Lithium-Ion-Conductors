# Checkpoint 18 — Ionic mobility preparation before XGBoost

Documentation follow-up (2026-11-30): the preparation notebook now embeds the
consolidated change log, detailed physics implementation record and a complete
expandable artifact inventory. Its original 14 code-cell sources and all
scientific results are unchanged. Original completion evidence and sprint
timing are preserved; updated execution hashes are recorded separately in
`checkpoint18_notebook_documentation_revision.json` and the run manifest.

**Decision: `NOT_READY_TARGET_GENERATION_INCOMPLETE`.** There are **0 accepted material-level charge-mobility labels and 0 independent cathode families with valid labels**. The sprint has produced verified source/path mappings, phase checks, periodic graph proposals, a calculation manifest, versioned physics tools and leakage-audited feature preparation. It has not trained a model or launched DFT.

Status: FINAL PREPARATION REPORT. Generated 2026-11-30T12:56:57+00:00. Sprint began 2026-11-30T04:59:36Z; planned end 2026-11-30T12:59:36Z.

## Main discoveries

- All **1,681** original LiTraj labels reproduce `max(image energies)−min(image energies)` within 1e-8 eV. The **262** previous discrepancies arise from internal images below both endpoints. Their original labels are preserved; physical basin/saddle verification remains necessary.
- Every archive view gives **867 parent MP IDs**, while the paper states **876 structures**. The nine-structure publication/distribution gap is still unresolved. Structural equivalence reduces independent identities and cannot explain nine additional IDs.
- **Pmn2₁ Li₂MnSiO₄ (`mp-559240`)** is the preferred cathode preparation pilot by full experimental-coordinate matching. **Pa–3 Li₂CaSi₂N₄ (`mp-1199122`)** is a verified **non-cathode methodology backup**, without an established measured ionic-mobility label. No candidate yet meets all physical target gates.
- Reversible MP identifier normalization recovers **180 exact endpoint-ID links** from zero raw-string links. The cached `host_structure` is stripped from the **fully charged state** in the official Emmet source; it is not a discharged cathode structure or an exact source-vacancy geometry.
- Source Li₃NbS₄ (`mp-755309`, P–43m) fails the checked ordered I–43m experimental structure match. Another existing parent, `mp-769032`, matches that phase but has no DFT paths in this archive. Formula-based label transfer is therefore rejected.
- All **9,261 images** carry both electronic energy conventions. Reconstructed forward barriers differ by >10 meV in **303 paths**, with maximum difference **0.236686 eV**. Smearing free energy is not ionic Gibbs free energy; labels are preserved and a convergence review is required.
- An angular-shape integrity test exposed arbitrary atom-order dependence at equal-distance neighbors. A versioned tie-average corrects **28 representative structures**. The old values/snapshots remain audit-only. All 867 structures pass four equivalent-representation checks for primary features.

## Source integrity and independence

Index, original trajectory filenames, centroid records and reconstructed parents agree on the distributed count. All 1,681 path IDs reproduce their original full-parent atom indices, integer periodic offsets, one-Li-vacancy construction and initial mover geometry; the maximum coordinate discrepancy is about 2.43e-8 Å. **903,966** image-interval atomic displacements agree between ASE and an independent singular-value-certified image search.

The archive has **651 compositions**, **826 species-aware structure-equivalence components**, and **305 conservative proposed structural families**. The latter grouping joins identical host chemistries and role-matched prototypes; it is not phase proof or a count of labeled mobility materials. **16 equivalence components** and **77 proposed families** cross official ID-based splits. Grouped validation must therefore go beyond MP identifiers. Conservative transitive closure can over-group and needs review before modeling.

The inspected source uses non-spin PBE, fixed MP-derived cell vectors, 520 eV and Gamma sampling. Exact PAW release and archived convergence logs remain absent. Reconstructed CI-NEB force norms exceed the nominal 0.1 eV/Å threshold for 37 paths; this is a reconstruction diagnostic, not an archived convergence decision. The 59 raw motion-review flags and 61 after host-translation removal are not proofs of a concerted mechanism.

The pinned utility, original source driver, all image energy fields, GitHub code-history comparison and publisher update status are separately retained. The repository's duplicate-key removal does not remove nine scientific structures. Neither history inspection nor structural deduplication identifies the missing nine publication records. The present data remain 867 distributed IDs, not an inferred 876-row dataset.

The existing Devi JSON has 619 records and matches its current repository blob, while the publication says 621. Original olivine barriers were checked against Morgan's table, but reconstructed 16-formula-unit endpoints differ from the original 8-unit concentrations. No Devi, UMA, experimental, MP or BVSE barrier/target is merged into the primary LiTraj cohort.

Details: [barrier reconciliation](checkpoint18_litraj_barrier_reconciliation.csv), [source integrity](checkpoint18_litraj_source_integrity_report.md), [count definitions](checkpoint18_litraj_count_reconciliation.json), [path geometry](checkpoint18_path_geometry_integrity.csv), [family proposals](checkpoint18_structural_family_proposal.csv).

## Pilot composition, cell basis and candidate networks

The preferred source parent contains 32 atoms and 8 Li, twice the 16-atom/4 Li experimental cell. Its archived 2×2×1 source supercell corresponds to an oriented 2×2×2 experimental cell. Removing one of 32 Li gives **Li₃₁Mn₁₆Si₁₆O₆₄ = Li₁.₉₃₇₅MnSiO₄**, with vacancy fraction 1/32. The exact basis transformation is recorded; input a/b/c labels are not assumed to be experimental axis labels.

| Material | Cutoff (Å) | Hop orbits | Archived orbits | Missing | Candidate rank | Covered rank |
| --- | --- | --- | --- | --- | --- | --- |
| mp-559240 | 4 | 3 | 2 | 1 | 2 | 2 |
| mp-559240 | 4.5 | 6 | 2 | 4 | 3 | 2 |
| mp-1199122 | 4 | 2 | 2 | 0 | 3 | 3 |
| mp-1199122 | 4.5 | 4 | 2 | 2 | 3 | 3 |


These are **cutoff-defined geometric graphs and source-orbit coverage**, not complete configuration-resolved kinetic networks. Each edge preserves its periodic image and reverse. Candidate winding rank is computed separately for connected components. Parent symmetry does not authorize copying a source directional barrier to every defect configuration in an orbit.

The actual source-cell lift makes that distinction concrete. There are **32 cathode vacancy locations and 24 nitride vacancy locations**, with eight exact directional references to the four archived paths across the two materials. All state free energies and accepted rates remain missing. At 4 Å the cathode source-cell graph has two disconnected periodic rank-2 components; at 4.5 Å it connects into a rank-3 candidate graph. The exact archived event subset by itself has rank zero.

| Material | Cutoff (Å) | Li sites | Directed events | Components | Rank | Exact archive links |
| --- | --- | --- | --- | --- | --- | --- |
| mp-559240 | 4 | 32 | 128 | 2 | 2 | 4 |
| mp-559240 | 4.5 | 32 | 320 | 1 | 3 | 4 |
| mp-1199122 | 4 | 24 | 96 | 1 | 3 | 4 |
| mp-1199122 | 4.5 | 24 | 192 | 1 | 3 | 4 |


At the declared 0.01 Å tolerance, ideal source-cell symmetry preserves the parent hop orbits. However, the cathode coordinates have **one ideal vacancy class and six 4.5 Å undirected event orbits at 0.01 Å, versus eight classes and 40 geometric orbits at 0.001 Å**. The largest full-species symmetry residual at the looser tolerance is about 0.002113 Å. This is numerical geometry sensitivity, not a new phase transition or proof that 40 physical saddles must be calculated. Re-relaxation and electronic/basin checks must establish actual equivalence; the single-class Hessian plan is a conditional lower bound.

A separate cutoff scan finds 12 cathode and nine nitride geometric hop orbits by 6 Å, compared with six and four at 4.5 Å. No partial symmetry orbit is silently selected. Dimensionality saturation does not bound omitted kinetics or make longer mechanisms irrelevant. These candidates do not automatically expand the original calculation requests.

A new conditional variational-bound helper can bracket omitted-hop effects when the same states/equilibrium weights, fixed retained rates and independent upper bounds on every missing pair's equilibrium conductance are established. Its nine synthetic tests check directional tensor ordering, asymmetric populations, winding events and geometric invariance. Neither real pilot has the required accepted rates or upper bounds, so **no numerical material truncation bound is produced**. Distance is not converted into a rate bound. This is a post-rate convergence tool, excluded from the prediction features. See [the derivation and assumptions](checkpoint18_physics_protocol_charter.md) and [pilot readiness](checkpoint18_network_truncation_readiness.csv).

An exact integer winding-lattice audit covers **75 graphs and 251 quotient components**. It distinguishes finite quotient connectivity, directional rank and connectivity of the infinite periodic lift. Both full source-cell 4.5 Å candidate lifts are connected, without a hidden interleaved sublattice. Synthetic counterexamples and explicit finite periodic graphs verify the distinction: a three-dimensional winding rank alone would not establish it. This remains geometric evidence, not kinetic completeness.

Missing preferred-cathode orbit representatives within 4.5 Å (Li-sublattice indices):

| From Li | To Li | periodic image | Hop length (Å) |
| --- | --- | --- | --- |
| 0 | 2 | 0,0,0 | 3.17665 |
| 0 | 4 | 0,0,0 | 4.46305 |
| 0 | 4 | 1,0,0 | 4.46304 |
| 0 | 6 | 0,-1,0 | 4.39926 |


The 4.399 Å `(0→6;0,−1,0)` orbit raises the current source-covered winding rank from 2 to 3 in a geometry-only addition test. The 3.177 Å short hop closes a missing in-plane route without adding a direction. Neither result predicts its barrier. Longer paths, alternative stable sites and mechanisms must be checked before claiming kinetic truncation convergence.

The nitride backup has both 4 Å orbits archived and a 3D source-covered graph, but has no accepted prefactors or physical mobility target. Its vacancy fraction is 1/24. LiFePO₄ is a separate practical future cathode alternative: its experimental geometric graph is 1D at 4 Å, 2D at 4.75 Å and 3D at 5.75 Å, illustrating why geometric dimensionality alone is not kinetic dimensionality. It is outside the primary DFT cohort.

Details: [candidate ranking](checkpoint18_cathode_pilot_candidates.csv), [periodic registry](checkpoint18_complete_network_registry.csv), [missing paths](checkpoint18_missing_path_manifest.csv), [acquisition priorities](checkpoint18_missing_orbit_acquisition_priorities.csv), [cell-basis audit](checkpoint18_pilot_crystallographic_basis_audit.csv), [LiFePO4 alternative](checkpoint18_olivine_alternative_readiness.json).

## Exact missing calculations and cost evidence

The manifest contains **103 dependency-linked calculation/review requests** across the cathode, nitride backup and phosphate methodology alternative. For the preferred cathode, it includes independent protocol/cell review, endpoint refinements, two existing NEB refinements, four missing symmetry-unique proposed paths at 4.5 Å, stable-state and saddle Hessians, and vacancy/supercell/phonon convergence checks. The six planned saddle Hessians are conditional on confirming those six mechanisms and corresponding stable states.

A final dependency audit corrected the plan so that all **94 downstream requests** follow the accepted common-cell decision. Archived/proposed endpoint coordinates must be rebuilt with verified atom/site/supercell maps if the lattice changes; the independent full-site geometry also requires renewed symmetry and candidate-hop enumeration. The original CP18 plan is preserved under `checkpoint18_sources/calculation_plan_v1_before_cell_dependencies/`. Request counts, source labels and source files are unchanged; this corrects planning order rather than reporting new calculations. See [dependency audit](checkpoint18_calculation_dependency_audit.csv).

No complete IS/TS Hessian or justified Vineyard prefactor is available. A full 127-atom Hessian requires 762 unreduced central-difference force evaluations per displacement size; a 107-atom nitride Hessian requires 642. Two sizes double those counts. No GPU-day or wall-clock estimate is invented without measured SCF timings.

Each selected five-image trajectory spans only four independent displacement directions, versus 381 cathode or 321 nitride Cartesian coordinates. Its stored forces therefore do not determine a full transverse Hessian or Vineyard determinant. The [identifiability table](checkpoint18_prefactor_identifiability.csv) records these missing directions; fitting a one-dimensional force curve would not supply the missing many-body prefactor.

The full manifest currently assumes seven cathode, three nitride and eleven phosphate Hessians. At two displacement sizes these imply **10,668**, **3,852** and **16,764** unreduced displaced-force evaluations, respectively. These are conditional counts: state/spectrum reuse is unapproved, and extra basins or mechanisms can increase the work. They exclude relaxations, NEB iterations, reference forces, convergence calculations and restarts. No hardware duration is inferred. See [resource accounting](checkpoint18_calculation_resource_accounting.csv).

The optional local-phonon plan lists 16 actual endpoint-selected atom subsets for four source paths. It does not replace the full-Hessian requests. Freezing host motion can eliminate an unstable mode, and spectator modes do not automatically cancel. Frozen clusters do not have automatic free-cell translation exclusions. Path-specific constraints also require global state/free-energy consistency.

The larger-cell proposal enumerates 39 cathode and 87 nitride symmetry-distinct two-vacancy arrangements. Three separation-based configurations per phase plus one diluted one-vacancy configuration per phase are exported as **eight clearly labeled unrelaxed input proposals**, with hashes. Two vacancies in the doubled cell preserve the source vacancy fraction; one vacancy changes SOC. No proposed input has been relaxed or used as a training structure.

An additional geometry check exhausts the seven commensurate index-2 cell shapes for each source cell, independently verified against ASE Minkowski reduction. At the **same 255-atom cathode one-vacancy proposal size**, a tilted alternative raises same-defect image separation from 10.882910 to **14.845684 Å**; the nitride's 215-atom alternative gives 15.044788 versus 10.638271 Å. Four new unrelaxed controls are separate from the original eight proposals. One vacancy changes SOC; two exact source-pattern replicas preserve SOC but retain the original nearest vacancy separation. Cell shape does not eliminate distinct vacancy-pair interactions or prove physical/convergence/cost improvement. The manifest links the dilute alternatives without replacing the original inputs or adding job requests.

Four additional atom-order-preserving ExtXYZ files initialize the declared vacancy-site classes in the source cells. Four seven-image ExtXYZ files initialize the missing preferred-cathode hops. All are **unrelaxed geometric inputs**, with exact atom/site mappings and hashes, no energies or forces. Missing methodology-path initializers remain explicitly `NOT_CONSTRUCTED`; phonon requests point to required upstream accepted minima/saddles rather than substituting an archived trajectory. The dependency graph requires state and saddle phonons plus their convergence checks before rate validation.

The **103 preparation requests** include 36 for the preferred cathode, 20 for the nitride methodology case and 47 for the phosphate alternative. They are not 103 independent DFT jobs or 103 completed calculations. Source-cell magnetic benchmarking has **4 symmetry-reduced collinear seed classes**, based on high-spin Mn literature. Seed moments are initialization choices, not measured moments or ground-state assignments. A nonspin calculation is not a finite-temperature paramagnet, and a changed spin/U/cell cohort requires compatible recomputation of geometries, barriers and modes.

The preferred pilot's four endpoint energies span **0.011732 eV** within the approximate ideal class. Species/site-constrained endpoint comparisons, after the declared symmetry operation and a uniform translation, give cathode pair RMS differences of 0.000325–0.013616 Å and maximum atom residual about 0.039243 Å. These geometry/energy spreads are not measured uncertainty or proof of a common stable electronic basin. Independent refinement and basin/symmetry checks remain required before spectrum reuse.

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

The first heterogeneous trapping study stopped after 53 completed seeds when a positive wait fell below the binary64 accumulated clock ULP. Those results/code are preserved, without pooling. A versioned compensated high/low clock reproduced the failing seed and preserved the problematic event. A fresh 192-seed study checks all eight trapping cases against independent stationary/finite-time references. Status: **complete**. A separate 384-seed global-Hamiltonian interacting-ion study checks finite-concentration rates and collective current; status: **complete**. Counts, intervals and all unfavorable observations are retained in their own summaries. These are synthetic verification trajectories, never extra material observations or labels.

The completed fresh trapping cohort has 16/16 primary nominal intervals containing the finite-time reference and maximum 4.81% relative difference. It preserves one positive sub-ULP wait in the fresh cohort; all eight residence checks include their exact probability. The interacting cohort has 13/14 primary intervals containing the reference and maximum 5.01% difference. Exact complementary two-ion/25-ion current tensors agree to relative error below 5e−16 after their different carrier normalizations. Unfavorable intervals are retained; nominal coverage across correlated diagnostics is not a simultaneous accuracy guarantee.

A prespecified 128-seed synthetic classical/quantum harmonic-network study additionally checks the new assembly with unequal state prefactors at 300/500 K. Status: **complete**. All 12 primary nominal intervals cover the finite-time reference; the maximum relative difference is **2.03%**. Hypothetical supplied spectra are not physical Hessians or material prefactors. Its deterministic Poisson, finite-time and stationary-field references are independently cross-checked.

The harmonic cohort has common absolute saddles within each axis, making its vacancy current a martingale. Its direct stationary jump-variance tensor agrees with the Poisson reference within 4.2e−15 relative error. It tests coherent rate construction, unequal prefactors, residence weighting and normalization, **not arbitrary spatial saddle disorder**. The heterogeneous/interacting cohorts and nonuniform-bond unit tests supply complementary evidence; none proves all real-material mechanisms valid.

The v3 event guard checks positive cumulative-rate bins and finite uniform-draw resolution, rejecting unsupported contrasts instead of clipping rates. All 27 declared original synthetic case ranges satisfy its numerical policy; the new harmonic cases have their own certificates. This does not pre-certify unknown physical rates. Conversion evidence likewise requires actual boolean approvals; strings, integers, NaN and complex transport tensors cannot silently pass.

The initial specification predates code-hash fields. Its original files are preserved; a full deterministic replay under a hashed current implementation checks all saved event counts and tensors. Replay results are **not additional independent samples**. Current replay status: **complete**.

Synthetic one-vacancy finite-ring Haven ratios approach 1/N. An independent finite 48³ simple-cubic solver gives 0.653117, consistent with the reviewed ideal-lattice reference 0.6531. These values do not describe the real cathode. All real-material target columns remain missing.

Current full transport suite: **204 tests**, 0 failures and 0 errors. Final verification additionally checks current code hashes, completed numerical studies, source preservation and notebook/figure outputs; a historical pass is not silently applied to changed code.

## Features, dataset and validation design

One representative relaxed vacancy endpoint for each of 867 source parents supplies the candidate structural table; selection is lexicographic by path ID, not energy. Every periodic point-Voronoi partition is certified. All 3,362 endpoint configurations were also audited for representation variation. Such configurations are not independent materials or automatically an equilibrium ensemble.

The corrected angular proxy averages every equally valid nearest-four subset at a distance tie using exact pair-inclusion probabilities and well-conditioned atan2 angles. Across **104,280 comparisons**, proposed primary features have **0 tolerance failures** under atom reversal, unimodular shear, identical periodic replication and rigid rotation/translation. All 3,362 endpoint corrected shapes are permutation invariant; their representative values agree with the primary table to 4.55e-13 degree². The original order-dependent shape is excluded. Neither shape descriptor proves tetrahedral coordination or causal control of diffusion.

The feature registry contains **85 variables**. Composition/occupancy, volume/density, mobile-ion geometry, local coordination/distortion and point-Voronoi features are traceable to their input, method and units. Raw supercell axes and numeric space-group codes are excluded from the primary proposal. Temperature, 1/T and log10(T / 1 K) are deterministic operating-condition representations for prespecified ablation, not enforced physical behavior.

The optional electronic block now has a [separate proposed-definition registry](checkpoint18_optional_electronic_registry.csv) and [63 explicitly unavailable entries](checkpoint18_optional_electronic_availability.csv). It specifies same-cohort Kohn–Sham gap, spin-summed DOS per atom at a declared Fermi convention, and a charge-redistribution proposal whose population method/reference remain unselected. None is implemented or filled from MP annotations, and none changes the primary registry or 27-feature proposal. Electronic DOS/gap and partial charges are not direct ionic-conductivity measurements.

Primary-registry availability percentages refer to the 21 planned condition rows, not independent materials. Its 72 missing entries have a stated cause: 63 strict full-site network entries and nine undefined transition-metal means in hosts without those elements. The separate optional electronic matrix has another 63 unavailable entries and is excluded from those primary counts. The preferred cathode's combined proposed numeric block is complete, while its feature geometry/protocol acceptance remains pending. Undefined elemental means are not silently imputed as zero.

The phase/SOC/T preparation dataset contains **21 planned rows for 7 phases at 300, 400 and 500 K**. These are planned target-generation conditions, not 21 measurements or 21 independent materials. All targets are explicitly missing. Strict DFT-aligned equilibrium-network features are still missing; parent MP graph proposals and the optional endpoint-conditioned hybrid site geometry remain separate.

Barriers, KRA, saddle energy/geometry, target-construction phonons/prefactors, KMC rates/results, rate sensitivities, target-derived statistics and identifiers are excluded from prediction inputs. Optional electronic features are not silently added. Future preprocessing is fitted within training folds only.

The future primary target is `log10(mu_charge_cm2_Vs)`, with `mu=e*Dcharge/(kB*T)` and full 3D scalarization `trace(mu_tensor)/3`. The carrier basis is **all modeled Li+ ions**, not vacancy mobility. The same conductivity can have very different per-vacancy and per-ion mobility values; independently known concentrations and a proven shared current are required for conversion.

The design prespecifies median, Ridge and conservative XGBoost comparisons, controlled feature ablations, structural-family GroupKFold/leave-one-family-out, equal-family and pooled errors, and family bootstrap. **No actual folds are assigned with zero eligible labels, and no model/search is executed.** Project gates are <10 valid independent families: blocked; 10–19: exploratory fixed baseline; 20–29: exploratory grouped selection; ≥30: preferred initial gate. These are planning thresholds, not guarantees.

A new physical-target handoff checks exact phase/composition/SOC/T and protocol identity, all-modeled-ion normalization, charge-tensor units, scalar/log consistency, statistical intervals and hashed evidence roles. The future grouped median/Ridge/XGBoost evaluation body is prepared behind `execute_training=False`; the disabled branch and metric calculations are tested. **The fitted-estimator branch is statically reviewed but unexecuted and empirically unvalidated**, as required for this sprint. The incompatible frozen Checkpoint 17 input names/allowlist are not silently reused.

The target's physical generation model and harmonic approximation have separate explicit identity fields, in addition to the electronic DFT protocol. All planned rows currently mark both as unselected. Classical and quantum-harmonic targets cannot silently enter the same prepared modeling population, and choosing an approximation from predictive scores or relabeling alternatives as new observations is not part of this preparation.

The prepared XGBoost design uses physical features and targets; it does not impose differential transport equations on a fitted regressor. Reciprocal/log temperature transforms do not make tree ensembles extrapolate an Arrhenius law beyond the observed conditions. Family-grouped evaluation will assess unseen chemistry at supported conditions, while temperature interpolation within known families is a separate question. The planned family bootstrap is conditional on saved held-out predictions and does not include estimator-refit or physical-systematic uncertainty. Comparisons must use paired errors on the same held-out families.

Pure metric helpers now enforce identical observation/family/actual-value alignment before a paired candidate-minus-median comparison. Families are resampled jointly, preserving the error pairing and equal-family weighting; missing or duplicate records are rejected. Four tests use fixed hypothetical arrays without constructing an estimator. These tests verify metric arithmetic, not future predictive performance or the unexecuted fitting branch.

The blocking design applies the dependence-aware validation principle discussed by [Roberts et al.](https://doi.org/10.1111/ecog.02881). The uncertainty limitation follows the caution about correlated cross-validation errors in [Bates et al.](https://doi.org/10.1080/01621459.2023.2197686). These methodological sources do not establish coverage or accuracy for this project, and their recommended fitted evaluation procedures have not been run here.

Broader acquisition triage finds **180 exact MP endpoint-ID leads in 70 proposed grouping families**. Only 3 have all orbits covered in their selected minimal geometric graphs, and none has an accepted rate network. LiFeSnO4's Imma source parent fails both transcribed 1981 experimental polymorph correspondences within the documented tolerances, including oxygen/anonymous-cation checks. A promising formula or coverage count is not exact cathode-phase evidence.

Details: [feature registry](checkpoint18_mobility_feature_registry.csv), [planned dataset](checkpoint18_dft_mobility_feature_dataset.csv), [availability](checkpoint18_feature_availability.csv), [leakage exclusions](checkpoint18_feature_leakage_classification.csv), [feature/validation manifest](checkpoint18_feature_set_manifest.json), [candidate readiness](checkpoint18_xgboost_training_readiness.csv).

Each of the seven candidates also has a separate target-readiness note. The [report manifest](checkpoint18_candidate_target_readiness_manifest.csv) lists their paths and hashes; the [preferred cathode note](checkpoint18_candidate_mp559240_target_readiness.md) distinguishes numerical feature coverage from missing physical target acceptance.

## Literature and external validation

All 1,030 original identifier strings are preserved and classified; they are not 1,030 publications. All 172 URL roles are audited, including 26 administrative locators that were not opened/invoked. Registered dataset versions, figure files, workflows, software and publication records remain distinct. The DOI totals below count verified registration metadata, not independent publications or material observations.

Current audit: **119 distinct metadata-verified DOIs**, from **72 explicitly selected requests** during this sprint, **71 verified**. One legacy DOI remains unresolved. A related 1965 Haven–Verkerk citation is documented from a reviewed 1975 primary article's reference list, without inventing a replacement DOI or claiming the 1965 text was reviewed. Metadata verification is not equation validation or full-paper review. The bibliography, raw strings, DOI batch records, resource-version relationships and claim-specific evidence matrix are separately versioned in `references/checkpoint18/`.

The **8 external rows** are context or exclusion evidence. They include apparent EIS diffusion, a different Li-rich phase's conductivity, electronic-dominant LMS transport, a pending-primary-value phosphate lead, a wrong-phase ionic upper bound, and Na cobaltate QENS/phase-ordering evidence. The Na 300 K QENS random-walk quantity is an upper limit; its reported random-walk correlation factor is **not the Haven ratio**. No phase/SOC/T/carrier-matched charge-mobility point is accepted. GITT/PITT conventions are not directly substituted for collective KMC diffusion. Reviewed context is not a blind prospective holdout; activation energies and protocol-comparison barriers remain separate context files.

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

The notebook ran all **14 code cells** from a fresh kernel with **0 errors**. A second clean execution passed in an isolated temporary tree containing only **62 hash-pinned runtime inputs**, approximately **11.8 MB**, and no raw archives. The runtime manifest verifies those review inputs; the full **692-file historical-preservation audit** runs separately in the original workspace before and after execution. This makes review portable while keeping the distinction between notebook review and full raw-data regeneration explicit. Isolated review status: **success**.
