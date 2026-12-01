# Checkpoint 18 overnight sprint log

Start: 2026-11-30 04:59:36 UTC (22:59:36 America/Chicago on November 29).
Requested work window: approximately eight productive hours; target end 12:59:36 UTC.
Input commit: `12dabe2` (`main`). The initial worktree was clean.

## Initial source and implementation audit

- Read the complete user sprint request and reviewed Checkpoint 17's report, nine transport modules and nine test files.
- Recorded immutable hashes for 692 historical tracked/local scientific inputs in `checkpoint18_input_manifest.json`.
- Verified official LiTraj source utilities and VASP script using read-only repository access. Utility blob `8e9c4009d844cf40e397c22bb80a7c167ab3ac21` defines the indexed barrier as the range of all image energies.
- Exhaustive recalculation reproduces all 1,681 index labels with that definition. All 262 prior discrepancies have an interior image below both endpoints. Original labels remain unchanged.
- Reconstructed CI-NEB residuals with the source's spring/tangent/climb choices. Thirty-seven paths exceed the nominal 0.1 eV/angstrom norm; reconstructed residuals are diagnostics, not archived convergence logs.
- Reconciled every distributed identity view: index, relaxed filenames, initial filenames and centroids each contain 867 parent MP IDs. Parent+lattice and parent+atom-count definitions also yield 867. Publication's 876 is an unresolved reporting/distribution difference, not evidence of nine recoverable missing IDs.
- Recovered exact MP-ID parent structures for all 867 DFT materials from the frozen local BVEL13k distribution, retaining its distinct parent-geometry provenance.
- Identified Pmn2_1 Li2MnSiO4 (`mp-559240`, two DFT paths), monoclinic Li2MnSiO4 (`mp-850798`, one path), a distorted P-1 candidate (`mp-759726`) and Li3PO4 methodology alternatives. Experimental coordinate matching is in progress.

No ML fitting, hyperparameter search, DFT execution, historical edit, commit or push has occurred.

## First-hour results (through 2026-11-30 06:06 UTC)

- Verified every path ID against original parent-index/periodic-offset arrays and atomic coordinates: 1,681/1,681, maximum reconstruction error 2.43e-8 angstrom. The `freezed` auxiliary array identifies the mover but is not converted into an ASE DFT constraint by the source script.
- Parent structure equivalence produces 826 conservative same-composition components from 867 IDs, with 16 components spanning official dataset splits. This does not certify 826 independent transport families or resolve the publication's additional nine structures.
- Actual archived-image motion flags 59 paths for substantial additional-ion/host motion; eight have a different largest-displacing atom. These are retained for mechanism review.
- Pmn21 Li2MnSiO4 is confirmed against Sato2012 experimental coordinates. Its 4-angstrom candidate graph contains three hop orbits; two are archived, one is missing. Available orbits span a 2D periodic graph. Higher-radius candidate closure remains incomplete.
- Full geometric screening of 867 existing parents finds nine with archived coverage of their minimal percolating graph. This is not kinetic completeness.
- A new, explicitly non-cathode fallback, Pa-3 Li2CaSi2N4, matches Zeuner's published numerical coordinates. Both 4-angstrom hop orbits are archived; longer-radius truncation and all phonon rates remain unverified. The source does not report measured mobility.
- Extracted target-independent DFT-configuration features for all 867 configurations, including certified periodic point Voronoi volumes. All 867 satisfy the omitted-image bound and cell-volume partition check. No point-cell volume is called ionic free volume.
- Prepared 21 planned phase/SOC/temperature rows for seven candidates/alternatives. There are zero material mobility targets and zero eligible training families; repeated temperatures do not increase independent sample count.
- Created 70 dependency-aware calculation/review requests for the cathode and methodology alternatives. Force-evaluation counts use actual atom/DOF counts; hardware time is not guessed.
- Audited 32 explicit DOI requests in batches of one to six: 31 metadata-verified, one legacy identifier unresolved. Preserved the original 1,030 identifier strings, recovered two literal full Wiley DOIs and separated identity records from publications.
- New physics tools check explicit frequency conventions, mass weighting, translations, classical/quantum detailed balance, periodic winding rank, fixed-physical-time KMC and an independent exact configuration-state diffusion calculation. The last full test run passed 69 tests; later quantum additions have also passed their four focused tests.
- Extended independent-seed KMC convergence remains running. The completed one-vacancy ring sizes reproduce correlated Haven behavior; these outputs are synthetic numerical validation only.

The approximately eight-hour sprint remains active. Figures, clean-kernel notebook execution, consolidated report and final reproducibility checks are still pending.

## Additional integrity and physics work (through 06:33 UTC)

- Verified 38 of 39 explicitly selected DOI requests in small batches; the combined bibliography has 86 distinct metadata-verified DOIs. One legacy DOI remains unresolved and is not silently corrected.
- The existing Devi619-row JSON is byte-identical to the current repository blob (git SHA1 b6b48342c50227d74ca9bd82e9e2a9ba4c288af8; repository commit9e85526). The publication reports621. This second publication/distribution count gap remains unresolved; no new dataset was acquired.
- Reviewed Morgan's original olivine paper and the Devi reconstruction workflow. All eight existing olivine barriers match the original TableI. However, the original8-formula-unit states differ from the reconstructed16-unit concentrations. These are not proven identical NEB configurations. The frozen71-path dataset remains unchanged.
- Reconstructed and visually checked Nishimura2008 experimental LiFePO4 coordinates. The Li-rich reconstructed endpoint, restored ONLY for a prototype comparison, matches the LiFePO4 geometry; the dilute-Li FePO4 host matches its experimental counterpart. Neither operation produces a new relaxed structure or a mobility label. LiFePO4 is a practical future cathode alternative outside the strict LiTraj cohort.
- Certified analytic segment-to-periodic-host distances for388 pilot orbits. The201-point sampled clearance overestimates the exact value by at most0.00520angstrom. These remain point-atom straight-segment proxies, never relaxed bottleneck radii.
- Extracted local descriptors for all3362 DFT endpoints:867 material/composition/lattice strata; all periodic point Voronoi partitions certified.327 materials have multiple source paths. Variability is reported separately rather than misrepresented as independent samples or equilibrium ensemble averages.
- Added a synthetic pair-interaction KRA rate provider. Exhaustive configuration detailed balance, exact equilibrium weights, time-weighted residence and collective diffusion tests pass. No hypothetical interaction parameter becomes a material rate.
- Added an independent single-vacancy relative-coordinate Poisson solver. It reproduces full configuration enumeration in1D/2D/3D and approaches the published simple-cubic dilute-vacancy correlation factor (computed finite48^3-cell Haven ratio0.653117). No material prediction is involved.

The extended KMC study is still running; the sprint is approximately1.5hours into the requested8-hour window. No ML fitting, DFT execution, historical edit, commit or push has occurred. Pending work includes figures, notebook, final manifest/report, consolidated tests and deeper literature/physics checks during the remaining window.

## Executable notebook and recovered MP links (through06:57 UTC)

- Generated and rendered three UIUC-navy/orange vectorPDF/SVG and300-dpiPNG figures. Refined spacing after inspecting actual PDF renders. The fourth KMC figure awaits the complete extended simulation set. The PDF creation marker has now run successfully once (expected4outputs); do not repeat it.
- Built `Checkpoint18_Complete_Network_Preparation.ipynb` with14 code cells and13 preparation sections. Clean-kernel execution succeeded with zero errors and no model-fit/search calls. It will be refreshed after final KMC results and the new MP linkage annotations are ready.
- Full transport suite passed83 tests. Subsequent certified-batch MIC and identifier tests passed separately; a final expanded suite is still pending.
- Independently validated903,966 atomic displacement vectors across every archived image interval using a singular-value-certified image search, agreeing with ASE. Both raw59 motion-review flags and61 after robust host-translation removal are retained; neither count proves a concerted mechanism.
- Found a reversible identifier-representation issue in cached MP electrode data. Official Emmet0.87.1 AlphaID canonicalization recovers180 exact MP endpoint links (42charged,138discharged) from zero literal-string matches. Raw identifiers and datasets remain unchanged. These are computed-electrode annotations, not phase/SOC/DFT-protocol or synthesis proofs.
- The preferred cathode links to MP electrodeLi:1071: average4.1753V and83.2845mAh/g over the archivedLi1.5–Li2 interval; computed charged/discharged stability annotations0.08917/0eVatom. These values do not determine the Li1.9375 vacancy state's stability or mobility and are excluded from the primary feature matrix.
- Investigating additional covered-graph candidates: sourceLi3NbS4 isP-43m and does not automatically inherit the experimental disorderedFm-3m or orderedI-43m cathode identity. Existing localBVEL structures include bothmp-755309 and the differentmp-769032 prototype. A numerical experimental-coordinate check is in progress using an original thesis, with no new scientific dataset acquisition.

The sprint remains active. Earlier numerical counts in this log are timestamped
progress observations; use the final report/run manifest for consolidated totals.

## Extended scientific and integrity work (through09:23 UTC)

- Source-history audit inspected nine public commits and the publisher update record. No documented876-ID release was found; the nine-ID publication gap remains unresolved. A dictionary-key duplicate removal does not explain it.
- All9261 archived images contain energy and smearing-free-energy fields.303 forward barriers differ by more than10meV between conventions; the largest difference is0.236686eV. Both fields/labels are retained. Neither is substituted for ionic Gibbs free energy.
- Exact experimental/source cell transformations establish the32-atom source cathode parent versus16-atom experimental cell and the127-atom one-vacancy source configuration. Four hashed, seven-image missing-hop initializers and eight vacancy-configuration CIFs are explicitly unrelaxed proposals. The calculation/review manifest has87 requests (36preferred cathode,20nitride methodology,31phosphate methodology), with zero jobs launched.
- Four source-cell magnetic initialization classes are proposed for protocol benchmarking. High-spin Mn does not justify treating nonspin ISPIN1 as a finite-temperature paramagnet; no magnetic ground state or U value is assigned.
- The initial344-seed homogeneous verification retained unfavorable intervals. Its independent576-seed3D confirmation completed: largest primary collective-D difference4.20%,25/27 nominal intervals cover theory. Exact tracer finite-time analysis bounds the primary block bias below0.15%.
- The heterogeneous v1 study stopped honestly after53 completed seeds when a positive wait fell below the binary64 accumulated clock ULP. The source/results remain intact. Compensated-clock v2 reproduced the failing seed, preserving its sub-ULP wait. A fresh192-seed trapping study is running, separately from the partial v1 data.
- A prespecified384-seed interacting-ion study is running with a global site/pair Hamiltonian, exact exhaustive rate lookup, finite-concentration exclusion, independent configuration-Poisson and stationary finite-time references. All parameters/results are synthetic; none enters a material target table.
- Deterministic replay of every original homogeneous seed is running under a hashed implementation; replay adds no independent samples.
- An angular-shape counterexample exposed order dependence at a fourth-neighbor distance tie. Original CP18 snapshots are retained. A versioned combinatorial tie-average corrects28 of867 representative geometries. All867 parents passed four equivalent-representation audits (104280 comparisons); all3362 endpoints passed the new shape permutation audit.
- The registry now contains85 variables, including the legacy shape as audit-only and its invariant replacement. There are21 planned phase/SOC/temperature rows, zero accepted targets and zero labeled cathode families. The strict equilibrium-network block remains absent. No missing target is imputed.
- Exact-ID MP linkage provides180 future acquisition leads across70 provisional grouping families. Only three have full source-orbit coverage in their selected minimal geometric graphs; none has a complete accepted rate network. Both transcribed1981LiFeSnO4 polymorphs fail the checked correspondence to the ordered source Imma parent, so that promising-coverage formula is not promoted to a verified cathode phase.
- Reference audit now has114 distinct metadata-verified DOIs from67 selected requests during CP18 (66verified), preserving all1030 original identifiers. Eight reviewed external context rows include sodium QENS/phase evidence; zero is a matched charge-mobility holdout. Random-walk correlation f is explicitly distinguished from the Haven ratio.
- Added a physical target handoff contract and a disabled-by-default future median/Ridge/XGBoost grouped evaluation body. Only static/disabled checks and numerical metric tests are executed. Full transport suite passes148tests, zero failures/errors/skips, at09:22 UTC.
- The new notebook previously ran all14code cells cleanly and is being refreshed with the final corrected descriptor and literature context. Four UIUC figure sets exist; final current-hash render QA and finalization are still pending.

Continue the approximately8-hour sprint through12:59:36UTC. Finish running
studies, quantify their results without favorable selection, refresh/re-execute
the notebook, and complete artifact verification/reporting. Do not start
Checkpoint19, fit ML, launch DFT, commit or push.

## Completed numerical work and portable review (through 11:36 UTC)

- All planned synthetic cohorts are complete: 344 original homogeneous seeds,
  576 fresh confirmation seeds, 192 fresh compensated-clock trapping seeds,
  384 interacting-ion seeds and 128 harmonic-rate-assembly seeds. The original
  344-seed deterministic replay matches every saved event count and tensor;
  replay contributes no new independent samples. Unfavorable intervals and the
  separate 53-seed v1 trapping failure remain preserved.
- The harmonic cohort has 12/12 primary nominal intervals covering its exact
  finite-time reference, with maximum relative difference 2.0274%. Its common
  axis saddles make the current a martingale: this is not a test of arbitrary
  spatial saddle disorder. Complementary trapping/interacting/nonuniform-bond
  checks remain separate and none creates a material prediction.
- The full current transport suite passed 184 tests, with zero failures,
  errors or skips. Final verification checks the source/test hashes rather
  than applying this pass to subsequently changed implementations.
- Reconstructed the physical source-cell vacancy graphs (32 cathode and
  24 nitride sites), distinguishing candidate edges from eight exact archived
  directional references. All 736 cutoff-specific candidate event records
  retain missing accepted rates. The cathode current normalization uses all
  31 modeled Li ions, rather than seven ions in the smaller parent quotient.
- Exact integer winding-lattice arithmetic audits 75 graphs and 251 quotient
  components. Cutoff and symmetry-tolerance audits document uncertainty in
  geometric closure and proposed state equivalence; neither authorizes
  physical rate reuse or closes the kinetic network.
- New full paired-force and harmonic graph assemblers preserve raw Hessian
  antisymmetry, electronic-branch identity, common saddles and global balance.
  Independent ASE cached-force comparisons and a synthetic force-to-transport
  integration check pass without invoking a DFT calculator.
- Four commensurate cell-shape control inputs and four optional IDPP-only
  initializers are unrelaxed, energy-free proposals. One-vacancy enlarged cells
  change SOC; exact two-vacancy replication does not supply an independent
  disorder/convergence result. One IDPP initializer worsens the global minimum
  atom-pair distance, retained without a claimed physical improvement.
- The calculation/review manifest now has 103 dependency-aware requests;
  all remain unlaunched. References contain 118 distinct metadata-verified
  DOIs, from 71 explicitly selected CP18 requests (70 verified), with the
  unresolved legacy identifier retained. Eight external context rows produce
  zero conversion-ready or blind-holdout mobility labels.
- The new preparation notebook executed all 14 code cells with zero errors.
  A second clean run in an isolated temporary tree needed only 58 hash-pinned
  files (11.8 MB), no raw archives, and left the source notebook unchanged.
  The original workspace passed the separate 692-file preservation audit
  before and after both runs. The original runtime/history coupling issue is
  corrected without weakening the full preservation check.
- All four UIUC figure sets have current-hash render QA. Preliminary artifact
  verification passes 124 of 125 checks; only completion of the requested
  approximately eight-hour window remains pending. Final claim review and
  manifest/report finalization continue through the planned end.

Scientific status remains `NOT_READY_TARGET_GENERATION_INCOMPLETE`: 21 planned
phase/SOC/temperature rows, zero accepted material mobility labels and zero
labeled cathode families. The future modeling branch stays disabled and its
fitted-estimator path has not been executed. No historical files, source
datasets, model fits, DFT jobs, commits or pushes are part of this sprint.

## Final scientific review additions (through 12:15 UTC)

- The current full transport suite passes **200 tests**, with zero failures,
  errors or skips. No validated simulation implementation was edited after
  that run. The additional tests cover conditional network-truncation and
  classical spectral-error bounds, not ML fitting or material labels.
- A variational truncation helper now brackets omitted reversible conductances
  at fixed states/equilibrium weights. Both real pilots still lack the required
  accepted rates and independent upper bounds, so no material bound is assigned.
- A separate projected-matrix perturbation helper propagates independently
  justified total numerical errors into classical log-Vineyard limits. All
  21 conditional real Hessian requests lack accepted spectra/error bounds.
  Force residuals, EDIFF and consecutive convergence differences do not by
  themselves establish those bounds; quantum/systematic uncertainty is separate.
- Conditional full-Hessian accounting is 10,668 displaced-force evaluations
  for the cathode, 3,852 for the nitride and 16,764 for the phosphate, at the
  two proposed displacement sizes. These counts assume unapproved state/saddle
  equivalences and exclude relaxations, NEB iterations and other convergence.
- Render-reviewed Gurmesa2021 Table3 uses an assumed 1e13/s prefactor. Five
  bulk rate entries fail its printed formula beyond conventional display
  rounding, and one table/prose diffusion exponent conflicts. Published values
  remain unchanged in a separate arithmetic review; no training, experimental
  or external-holdout rows were added. No new DOI metadata resend was needed.
- The final plan dependency audit identified missing common-cell ancestry.
  Version `CP18_cell_cohort_dependencies_v2` now makes the accepted common cell
  an ancestor of all 94 downstream requests. The original 103-request CP18 plan
  is preserved before revision. Initializers require rebuilding with verified
  atom/site/supercell mappings after a lattice change; candidate orbits must be
  re-enumerated. Counts and original source data are unchanged.
- Five completed synthetic cohorts contain 1,624 disjoint seed IDs and
  1,978,339,343 actual events, after removing repeated blocking views from the
  count. Replays and the failed partial v1 cohort are excluded. Seed bookkeeping
  is not a proof of RNG independence or permission to pool different processes.
- The notebook still runs 14 code cells without errors. Its current review
  closure contains 62 inputs (about 11.8 MB), with no raw archives. Source-cell
  plan changes are being reflected in the final clean/isolated checks.
- Strict JSON, complete CSV row widths, Python syntax, local Markdown links and
  notebook schema pass the lightweight format review. Long preserved reference
  fields reach 1,066,048 characters and remain untruncated. The current scientific
  target status remains zero labels/zero labeled families, not modeling-ready.

The sprint remains active through its planned approximately eight-hour window.
Final report/manifest reconciliation and current-artifact checks remain; no
Checkpoint 19 calculations, ML fitting, commit or push has begun.

## Final handoff review (through 12:40 UTC)

- Four additional tests validate paired equal-family error differences on fixed
  numerical arrays, including exact alignment and refusal to drop observations.
  The full current transport suite now passes **204 tests**. The fitted-estimator
  branch is still statically reviewed only and has not been executed.
- One new explicitly validated DOI request supports the CV uncertainty caveat.
  Totals are now 119 distinct metadata-verified DOIs, 72 explicit CP18 requests
  and 71 verified requests; the original legacy404 remains unresolved. Existing
  Roberts2017 metadata were reused without another request. Neither methodology
  source proves coverage for this project's conditional bootstrap.
- The optional electronic block now has three separate proposed definitions
  and 63 unavailable entries. It leaves the primary 85-variable registry and
  27-feature proposal unchanged. No eigenvalues, DOS or charge-density outputs
  are available, no population method is selected, and no MP values are copied
  into that block. No new DFT calculation or software dependency was introduced.
- The latest main and isolated notebook runs both executed all 14 cells without
  errors, with current hashes and the 62-file archive-free closure. Supplemental
  review files are visible to git; no tracked file changed and HEAD remains
  12dabe2. Only new CP18 artifacts are present in the worktree.
- Current inventory review finds no unexpected new files. All original dataset
  labels and all 692 frozen historical inputs remain unchanged. Final report
  and output-inventory finalization will close the requested work window.

## Completion review

The final integrity audit passed **147 of 147 checks** after approximately
eight hours of preparation. The current transport suite passes **204 tests**;
the preparation notebook and its isolated, archive-free review both ran all
**14 code cells with zero errors**. The 62-input runtime closure remains
hash-pinned and separate from the full 692-file historical preservation audit.

Seven separate candidate readiness notes now state their phase evidence,
planned composition/conditions, feature gaps, calculation dependencies and
missing targets. They distinguish parent-phase verification from stability of
the proposed vacancy state. The review index links all seven reports and keeps
paths, parent IDs, planned conditions and independent labeled families separate.

The scientific decision remains **`NOT_READY_TARGET_GENERATION_INCOMPLETE`**:
zero accepted real material mobility labels and zero labeled cathode families.
The 867/876 publication/distribution gap remains unresolved. Missing physical
calculations, protocol acceptance, kinetic convergence and a compatible
independent-family population remain requirements for future ML fitting.

Only new Checkpoint 18 artifacts were created. Checkpoints 1–17, original source
labels, the tracked worktree and HEAD remain unchanged. No estimator fitting,
hyperparameter search, DFT/MD job, commit or push occurred. Checkpoint 18 stops
here for review; Checkpoint 19 is a recommendation, not an initiated task.

## Notebook documentation follow-up (2026-11-30)

At the user's request, the Checkpoint 18 notebook now embeds the complete
change log, the detailed physics implementation record and a categorized
inventory linking every CP18 artifact. Expandable details preserve the short
numbered analysis. The authoring script reproduces the documentation; the
original completed notebook, manifests and reports are retained before edits.
The original 14 code-cell sources, all scientific tables, transport modules
and Checkpoints 1–17 are unchanged. Clean and isolated notebook executions and
the current output inventory are refreshed for this documentation revision.
The original sprint's duration and completion timestamp remain separate from
this follow-up. The scientific target gate remains blocked with zero labels.
