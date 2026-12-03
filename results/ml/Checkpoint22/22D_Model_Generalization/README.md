# Checkpoint 22D — Model generalization

Start with the executed [integrated review notebook](Checkpoint22D_Model_Generalization.ipynb), [executive report](Checkpoint22D_Executive_Report.md) and [decision](Checkpoint22D_Go_NoGo_Decision.md).

The bounded study retains the existing XGBoost implementation and published frozen ALIGNN backbone. Tasks B/C use 1,681 original PBE profile-range targets, 826 unchanged coordinate-equivalence groups, five outer folds, three inner folds and three seeds. Task A reuses existing predictions under four conservative dependency components. No material populations or target quantities are pooled.

The strongest comparator is GP: mean equal-group MAE 0.243 eV on B and 0.226 eV on C. Path conditioning improves the regularized neural readout, but neither the selected neural/XGBoost procedures nor their cooperation satisfies superiority gates against all strong comparators. Matched residual XGBoost correction worsens grouped error. Preserve these negative results; do not promote a model from one outer minimum.

## What is retained

- Nine reports; six UIUC PNG/SVG figures with captions; an executed notebook.
- Original task semantics, source hashes and frozen outer/inner/calibration/stress assignments.
- Every completed candidate's outer and inner OOF predictions, fold/seed/group/family/high-barrier errors, selection lineage, weights and feature schemas.
- Paired group-bootstrap comparisons, seed sensitivity, proper-training GP group-calibration sensitivity and feature diagnostics.
- Separate all-data inner-selected inference artifacts for genuine XGBoost and frozen-ALIGNN readouts.
- Tests, actual candidate inference/endpoint reversal, multiscale linkage specification and final provenance/preservation records.

Exactly five endpoint-mean/absolute-difference aliases are derived from existing descriptors. The bounded PathMLP adds three existing edge/clearance scalars to the existing regularized head. No new graph architecture, backbone training, transfer pilot, 122k pretraining, DFT/NEB, MD, KMC or PFM work occurs. NLR pore factors remain separate and are never LiTraj inputs/labels. Predictions are DFT **profile-energy ranges**, not conductivity or automatically directional activation barriers.

## Computational accounting and recovery

The declared budget is 7,200 worker-wall seconds, 3,500 estimator/optimizer fits, single-threaded sequential workers, a 1.7-billion-byte RSS limit and a live 50%-of-available-RAM guard. The completed study records 2,659 fits and 1,266.9 worker seconds, including the guarded attempt. Whole-project elapsed time and measured worker CPU/RAM are reported separately in `execution_summary.json`.

One partial C job hit the memory guard. Its predictions, diagnostics and charged compute remain in `failed_attempts/C_outer0_attempt1/`; it is not counted as completed OOF evidence. Missing complete fit lineage required rerunning that partial work. Remaining seeds use isolated processes, held-out-only reversal arrays and graph PCA shared only for identical training indices. Tests verify equivalence to the original transform. A controller timestamp collision was corrected after its completed job/state were safely saved, without repeating that job. No candidate, target or statistical assignment changed during recovery.

`jobs/` preserves detailed review evidence. Lossless `.csv.gz` files are readable with `pandas.read_csv`. Only regenerable runtime/cache arrays, bytecode and notebook checkpoints are ignored by this folder's `.gitignore`; model and supplemental audit evidence remain visible. No commit or push is performed.

## Reproduce offline

From the repository root, use the existing `.venv`. Set `PYTHONDONTWRITEBYTECODE=1`, `OPENBLAS_NUM_THREADS=1` and `OMP_NUM_THREADS=1`. No packages or datasets need to be installed or downloaded.

```sh
.venv/bin/python results/ml/Checkpoint22/22D_Model_Generalization/preflight.py
.venv/bin/python results/ml/Checkpoint22/22D_Model_Generalization/prepare_study.py
.venv/bin/python results/ml/Checkpoint22/22D_Model_Generalization/audit_baselines.py
.venv/bin/python results/ml/Checkpoint22/22D_Model_Generalization/run_models.py
.venv/bin/python results/ml/Checkpoint22/22D_Model_Generalization/analyze_results.py
.venv/bin/python results/ml/Checkpoint22/22D_Model_Generalization/diagnose_representation.py
.venv/bin/python results/ml/Checkpoint22/22D_Model_Generalization/residual_diagnostics.py
.venv/bin/python results/ml/Checkpoint22/22D_Model_Generalization/test_generalization.py
.venv/bin/python results/ml/Checkpoint22/22D_Model_Generalization/smoke_inference.py
.venv/bin/python results/ml/Checkpoint22/22D_Model_Generalization/write_reports.py
.venv/bin/python results/ml/Checkpoint22/22D_Model_Generalization/make_figures.py
.venv/bin/python results/ml/Checkpoint22/22D_Model_Generalization/build_notebook.py
.venv/bin/python results/ml/Checkpoint22/22D_Model_Generalization/execute_notebook.py
.venv/bin/python results/ml/Checkpoint22/22D_Model_Generalization/finalize.py
```

The completed controller skips completed jobs and retains cumulative time/fit charges. It must not repeat fits to obtain favorable values. Frozen split files are never overwritten. Source/model outputs are separated from later descriptive analysis and inference refits. Changing scientific artifacts requires refreshing this checkpoint's final manifests; original source/protocol hashes must remain unchanged. Preservation pins the actual initial HEAD, so a later committed repository should use a new preservation checkpoint rather than edit this baseline's HEAD assertion.

The notebook reviews saved evidence and never launches training. A local Jupyter kernel may require localhost-socket permission. Raw candidate neural encoding uses the already installed, preserved CP20B isolated Python/DGL environment and unchanged published graph/encoder code; transient files stay under this checkpoint's `runtime/`.

## Independent candidate interfaces

Use the original validated request schema: independent initial/final structures in Å, matching ordered atoms, explicit Li mover, and the specified periodic migration-edge vector. Task C additionally requires an independently computed same-structure/same-edge paired BVSE range and explicit provenance declarations. Post-target DFT/NEB/energy/force payloads, unsupported Na transfer and unmatched BVSE are rejected. Missing required features are rejected rather than silently imputed at deployment.

```sh
.venv/bin/python results/ml/Checkpoint22/22D_Model_Generalization/inference.py --request results/ml/Checkpoint21/Tests/inference_request_B.json --task B --family XGBoost
.venv/bin/python results/ml/Checkpoint22/22D_Model_Generalization/inference.py --request results/ml/Checkpoint21/Tests/inference_request_C.json --task C --family AIGINN
```

These load separate all-data **research refits**, selected with all-data inner grouped validation. They are not the best-looking outer model and their training predictions are not OOF scores. The low-level `predict_features` API accepts a complete independently computed CP21-compatible feature frame and, for the neural branch, verified frozen N1/N2 arrays. The raw-request API computes those features/encodings from target-free inputs. The branches do not consume one another's predictions or weights. Negative values remain flagged and unmodified; candidate-specific uncertainty and material-design qualification are not asserted.

The original CP21 task-contract bytes remain at their original path. `task_contracts_original_v1.json` is a formatting-normalized semantic copy, with parsed equality checked and both source/output hashes retained.

## Evidence and next data

Method/source references are registered in `reference_registry.csv`: [LiTraj](https://doi.org/10.1038/s41524-025-01571-z), [Δ-learning](https://doi.org/10.1021/acs.jctc.5b00099), [ALIGNN](https://doi.org/10.1038/s41524-021-00650-1) and [split conformal](https://doi.org/10.1080/01621459.2017.1307116). The project's verified 1,681/867/826 counts and original profile-range definition take precedence over rounded paper counts. No published score is imported as a new result.

Prioritize independent phase/SOC/defect/path-verified Li/Na cathode structures and the hard groups in `difficult_structure_groups.csv`. Genuine conductivity/performance prediction additionally needs accepted rates, free energies, prefactors and networks, stability/synthesis evidence and exact specimen-linked particle/electrode transport data. Preserve the NLR registry/RVE results as a separate workstream. Stop for review before the next checkpoint.
