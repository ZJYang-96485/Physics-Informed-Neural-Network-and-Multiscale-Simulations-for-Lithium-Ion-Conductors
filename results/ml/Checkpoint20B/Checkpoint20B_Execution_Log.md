# Actual execution log

Started UTC: **2026-12-01T05:46:34.075745+00:00**. Final checks UTC: **2026-12-01T06:59:52.595128+00:00**. Actual elapsed wall time: **73.3minutes (1.22hours)**, within the authorized maximum12 productive hours. No claim of a12-hour run is made. No artificial idle work was added. Times below are actual event timestamps; phase budgets were maximum allocations, not measured phase durations.

## Completed work and commands

| UTC | Event | Command / recorded action |
|---|---|---|
| 2026-12-01T05:46:34.926512+00:00 | preflight_complete | See execution_events.jsonl for details |
| 2026-12-01T05:51:27.883429+00:00 | bulk_weights_and_dependency_metadata_acquired | results/ml/Checkpoint20B/acquire_neural.py |
| 2026-12-01T06:04:01.088347+00:00 | typed_validation_complete | results/ml/Checkpoint20B/build_validation.py |
| 2026-12-01T06:08:48.002239+00:00 | broad_feature_and_source_review_complete | results/ml/Checkpoint20B/verify_data_features.py |
| 2026-12-01T06:11:00.484204+00:00 | CP20B_protocol_frozen | results/ml/Checkpoint20B/make_training_protocol.py |
| 2026-12-01T06:15:36.692399+00:00 | XGBoost_controlled_evaluation_complete | results/ml/Checkpoint20B/train_xgboost.py |
| 2026-12-01T06:22:32.000029+00:00 | target_blind_embedding_requests_prepared | results/ml/Checkpoint20B/prepare_embeddings.py |
| 2026-12-01T06:24:45.825181+00:00 | embedding_extraction_v1_stopped_before_modeling | See execution_events.jsonl for details |
| 2026-12-01T06:27:57.932390+00:00 | periodic_graph_adapter_corrected_and_verified | IonPath_ALIGNN/.venv/bin/python IonPath_ALIGNN/test_encoder.py |
| 2026-12-01T06:29:03.988500+00:00 | broad_transfer_and_feature_audit_complete | results/ml/Checkpoint20B/audit_transfer_features.py |
| 2026-12-01T06:29:30.980391+00:00 | environment_and_source_snapshot_locked | pip freeze (isolated and main env); hash third-party source files |
| 2026-12-01T06:32:30.347982+00:00 | frozen_embeddings_assembled | results/ml/Checkpoint20B/assemble_embeddings.py |
| 2026-12-01T06:35:12.531582+00:00 | hybrid_serialization_gate_failure_and_numeric_fix | See execution_events.jsonl for details |
| 2026-12-01T06:35:32.126788+00:00 | hybrid_evaluation_complete | results/ml/Checkpoint20B/train_hybrid.py |
| 2026-12-01T06:36:05.817023+00:00 | scientific_tests_completed | results/ml/Checkpoint20B/run_tests.py |
| 2026-12-01T06:36:15.711348+00:00 | XGBoost_zero_warning_CSV_format_corrected | See execution_events.jsonl for details |
| 2026-12-01T06:36:35.160045+00:00 | test_harness_context_parser_corrected | See execution_events.jsonl for details |
| 2026-12-01T06:36:59.307681+00:00 | scientific_tests_completed | results/ml/Checkpoint20B/run_tests.py |
| 2026-12-01T06:41:42.189449+00:00 | scientific_reports_written | results/ml/Checkpoint20B/write_reports.py |
| 2026-12-01T06:44:21.525865+00:00 | review_figures_and_notebook_created | results/ml/Checkpoint20B/make_figures_notebook.py |
| 2026-12-01T06:44:31.983692+00:00 | independent_neural_inference_verified | See execution_events.jsonl for details |
| 2026-12-01T06:45:53.585785+00:00 | final_model_promotion_assessment_recorded | See execution_events.jsonl for details |
| 2026-12-01T06:46:11.266140+00:00 | review_notebook_executed | results/ml/Checkpoint20B/execute_review_notebook.py |
| 2026-12-01T06:47:03.124673+00:00 | numeric_precision_outcome_audit | See execution_events.jsonl for details |
| 2026-12-01T06:47:32.481120+00:00 | scientific_reports_written | results/ml/Checkpoint20B/write_reports.py |
| 2026-12-01T06:57:23.218612+00:00 | unresolved_paper_registry_clarified | See execution_events.jsonl for details |
| 2026-12-01T06:57:24.002521+00:00 | scientific_reports_written | results/ml/Checkpoint20B/write_reports.py |
| 2026-12-01T06:58:10.126556+00:00 | review_notebook_provenance_addendum | See execution_events.jsonl for details |
| 2026-12-01T06:58:13.191005+00:00 | review_notebook_executed | results/ml/Checkpoint20B/execute_review_notebook.py |
| 2026-12-01T06:59:53.055389+00:00 | final_delivery_checks_passed | See execution_events.jsonl for details |

Major entry points are reproducible Python scripts in this folder, invoked from the repository root. Dependency installation used the isolated Python3.11 interpreter and pinned CPU packages; exact installed packages are in both requirements-lock files. Public GitHub app reads inspected complete author source forwards/dataset handling and one small test-data schema without importing its labels. `acquire_neural.py` downloaded only the public bulk-property checkpoint and dependency metadata. Local619/154 source datasets were inspected, not reacquired. Root/current Git status, HEAD and recent commits were frozen at preflight.

Additional actual integrity commands included isolated `IonPath_ALIGNN/extract_bulk_state.py`, `test_encoder.py`, `encoder.py --input .../structure_requests.json --output .../frozen_structure_embeddings_v1.npz`, `profile_encoder.py`, main-environment `pip freeze`, source/blob hashing, direct standalone neural routing with its tabular loader prohibited, fresh-kernel `execute_review_notebook.py`, and final `finalize.py`. Read-only `rg`, CSV inspections, image views and primary-literature/source lookups supported these steps. Environment setup, architecture inspection, source matching, feature extraction, implementation and documentation occupy elapsed time; recorded scientific XGB fitting took105s, completed hybrid fitting17s and253 corrected graph encodings426s. These are wall durations of the specific runs, not a measure of total thinking/installation time.

## Problems, corrections and decisions

1. The documented CP19 historical hash difference is only cleared outputs/execution counts of `XGBoost_Appendix.ipynb`; current bytes were preserved. All20A hashes matched. The final audit verifies all1,379 frozen input files and unchanged HEAD.
2. Plain weights-only loading rejected optimizer/scheduler pickle objects. A checksum-pinned restricted loader exported tensor-only weights, verified tensor equality and strict architecture compatibility. No unrestricted arbitrary pickle resolution or barrier-fine-tuned checkpoint was used.
3. The first embedding-request attempt used the generic strict-mover index and encountered nulls for cross-cell cathode records. It was corrected to use the existing path-specific verified mover audit. No fabricated mover or pathway was substituted.
4. The published graph neighbor search failed independent-periodic-image invariance for unwrapped atoms (embedding difference about0.75). The running first extraction was stopped before output/modeling. Initial name-matching stop attempts did not match the capitalized Python process; narrow process identification followed by termination of the verified PID succeeded (exit143). Wrapping fractional coordinates corrected the gauge error. Failed and passed smoke-test versions remain. The corrected253-structure extraction alone feeds the completed experiment.
5. Initial hybrid final export detected mixed float32/float64 preprocessing replay differences. Partial outcomes/models were preserved in `Hybrid/serialization_failure_v1/`; explicit float64 preprocessing fixed numerical export, with unchanged models/splits/selection protocol. The final controlled run passes round-trip checks. A numeric outcome comparison records small tree-threshold sensitivity; it did not select a model.
6. The first integrity-suite failure was a validator prefix-parser error for an outer PCA context equal to the split prefix. Its failed log is preserved; correcting the validator produced25 passing checks without changing models. A separate direct neural-route test also passed with tabular loading prohibited.
7. A zero-warning CSV originally contained a blank line. A header-only format correction and both manifest versions are retained; scientific metrics/weights were unchanged. Training code now writes that valid header and completed-generation scripts refuse accidental overwrite.
8. Jupyter's fresh local kernel required localhost ports that the sandbox initially blocked. The narrowly scoped local execution was approved and passed, then was repeated after the provenance-only notebook addendum. No approval review rejected an action; no cloud/GPU service or external message was used.
9. Final source review found76 literal SELF references without recoverable BibTeX. Their source-paper group IDs are now unresolved rather than a shared inferred paper. The previous registry is preserved. None of the61 cathode memberships, splits, targets, predictors or fitted results changed.
10. Strict geometry features completed467/468 rows; the Mg phosphide/ruthenide record lacks a recognized anion proxy. All151 unresolved originals and154 new references remain documented. New154 pooling and broad-transfer training were not attempted because role/endpoint/protocol/target gates remain open.

## Scientific outcome and remaining work

Bulk encoder inference is **GO**. Further tabular, neural and cooperative development is **CONDITIONAL**; promotion to an improved unseen-material predictor is **NO-GO** on current evidence. The final inner ensemble selects neural weight0. Complete scores, per-group errors, feature ablations, inner selections and limitations are retained. No outer-label-driven tuning, new supervised backbone training, DFT/MD/kMC/phase-field simulation, commit or push occurred.

Before the next training checkpoint, review source/cathode roles and exact path/endpoints, harmonize directional/protocol conventions, obtain genuinely independent cathode frameworks, and prepare a separately immutable broad-transfer or limited local-neural protocol. No missing feature or simulation result was fabricated. Review the executive report and notebook before further development.
