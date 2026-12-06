# Checkpoint 22N review package

Start with [executed review notebook](Checkpoint22N_Review.ipynb), [executive report](Executive_Report.md) and [technical progress report](Senior_Design_Technical_Progress_Report.md). [Presentation PDF](Checkpoint22N_Presentation_Figures.pdf) selects seven of the 15 original figures; all captions and source hashes are in [figure manifest](figure_manifest.csv).

This is a Li-only, single-source sampled-profile-range benchmark, not a conductivity or directional-NEB model. History is preserved. No commit/push, installation or physical simulation was performed.

## Reproduction

Use the existing root `.venv/bin/python` with `PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1`. Run `prepare.py` (verifies an existing lock without rewriting), `train.py --part main`, `train.py --part ablation`, `train.py --part alternative`, `train.py --part deployment`, `transfer_readouts.py`, `transfer_learning_curve.py`, `data_efficiency.py --part learning`, `data_efficiency.py --part acquisition`, `uncertainty_and_candidates.py`, `external_audit.py`, `audit_release_delta.py`, `analyze.py`, `make_figures.py`, `write_reports.py`, `verify.py`, and `build_review.py`. The backbone pilot uses the existing `results/ml/Checkpoint20B/IonPath_ALIGNN/.venv/bin/python transfer_backbone_pilot.py`. Scripts use resumable stages; input/output hashes detect changes. Source payloads are already archived; `fetch_sources.py` is optional network retrieval, never necessary for ordinary review.

Model files are newly versioned under jobs/, learning/, acquisition/, calibration/, transfer/ and transfer_learning/. Every fitted GP posterior, including inner trials, is retained with a scaler, targets/IDs, kernel metadata and dataset hash. Pickle/joblib loading is for these locally generated trusted artifacts only. The separate backbone pilot records actual changed weights and its unconverged scope. It does not replace the frozen main encoder. Large local model files remain available as supplemental evidence; no files are pushed automatically. Runtime caches alone are ignored.

## Review and reproducibility scope

The notebook reads executed results and does not repeat fitting. Configuration locks, fold manifests, acquired-group histories, all per-seed OOF predictions, GP posterior states and model metadata permit detailed review. Bootstrap intervals are conditional on fixed fitted folds. Budget fractions at 100% reuse the same sample and are not independent runs. Stage wall times can overlap and must not be added as productive effort. See execution_summary.json for actual elapsed wall time and training-operation counts. The final manifest excludes itself and volatile verification/runtime files to avoid circular hashes.
