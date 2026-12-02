# Checkpoint20B — integrated migration-barrier modeling

**Result:** the software and pretrained encoder work; neither the nested XGBoost search nor the cooperative model has earned promotion for unseen-material design. All results are exploratory known-path DFT barriers, in eV.

Start with [the executive report](Checkpoint20B_Executive_Report.md) or [the executed review notebook](Checkpoint20B_Integrated_Analysis.ipynb). The notebook documents the complete change set without rerunning model searches. [Decisions](Checkpoint20B_Go_NoGo_Decision.md), [model comparison](Checkpoint20B_Model_Comparison_Report.md), [data audit](Checkpoint20B_Data_Readiness_Report.md), [grouping](Checkpoint20B_Grouping_and_Validation_Report.md), and [limitations](Checkpoint20B_Scientific_Limitations.md) give the evidence.

## What changed

| Area | New work | Preserved |
|---|---|---|
| Dependence | Typed record/path/endpoint/structure/paper/composition relationships; four validation protocols | Historical CP19 folds and old conservative blocks |
| Data |619-record audit,467 complete strict-core rows,247 Li/Na auxiliary rows;154 new DFT references quarantined | Source values, original619/154 files, CP19/20A outputs |
| Model A |16 bounded recipes; median/Ridge/GP controls; nine blocks; training-only nested selection; standalone native XGB export | Old fitted models and scores |
| Model B | Isolated CPU environment; actual bulk-MPT weight loading; frozen global/mover embeddings; standalone linear-readout probe | Author source/attribution and original bulk weights |
| Cooperation | Fold-local PCA; matched physical/embedding/fusion controls; inner-OOF ensemble; ordered44-path sensitivity | Independent model interfaces |
| Integrity | Periodic invariance correction, export replay, geometry and leakage tests, checksums, scoped gitignore | No commit or push |

## Reproduction and independent inference

From the repository root use the main `.venv/bin/python` for CP20B scripts. The isolated neural interpreter is `results/ml/Checkpoint20B/IonPath_ALIGNN/.venv/bin/python`; install the recorded `IonPath_ALIGNN/requirements-lock.txt` there if rebuilding. Author source blobs and both weights are hash-pinned. No cloud/GPU service is required.

Order: `preflight.py` → `build_validation.py` → `verify_data_features.py` → `audit_transfer_features.py` → `make_training_protocol.py` → `train_xgboost.py` → `prepare_embeddings.py` → isolated `IonPath_ALIGNN/encoder.py` → `assemble_embeddings.py` → `train_hybrid.py` → `run_tests.py` → `write_reports.py` → `make_figures_notebook.py` → `finalize.py`. Review script CLIs before running. Completed evaluations and frozen requests refuse overwrite; reproduce in a fresh checkout/output copy rather than editing an immutable manifest. The source-retrieval helper and restricted tensor-state converter are retained for rebuilding the encoder; do not run author training scripts.

`predict.py --request request.json --mode xgboost|neural|hybrid|ensemble|all` provides independent routes. Request schema: `initial` and `final` source-format periodic structures, integer `mover_index`, `mobile_ion` Li/Na, `lattice_units: "angstrom"`, and `final_endpoint_independently_available: true`. Geometry availability is the caller's responsibility; the flag does not prove it. No target quantities are accepted. Missing required candidate features are rejected. The neural route requires no tabular-model weights; the XGB route requires no encoder process. Ensemble uses fixed X2 plus the probe, whereas standalone Model A is all-training-selected X1.

All new work is contained here. `.gitignore` excludes environments/runtime caches while retaining CSVs, weights, source attribution, figures, failed-version evidence and review outputs. [Artifact manifest](Checkpoint20B_Artifact_Manifest.json) and [execution log](Checkpoint20B_Execution_Log.md) identify exact versions and actual elapsed time.
