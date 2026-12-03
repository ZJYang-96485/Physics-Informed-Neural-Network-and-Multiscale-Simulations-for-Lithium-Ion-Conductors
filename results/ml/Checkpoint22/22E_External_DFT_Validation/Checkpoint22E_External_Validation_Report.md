# Checkpoint 22E — External validation decision

**No qualified external evaluation was executed.** There are 0 strictly admitted Li records, 0 predictions and 0 new fits. [External metrics](external_model_metrics.csv) deliberately leave MAE, RMSE, R2, bias, maximum group error and high-barrier errors unavailable. Empty [prediction output](external_inference_predictions.csv) has a defined schema; missing scores are not zeros.

There are 104 complete source-only Li scalar rows; 93 remain after direct-orientation and possible-overlap screening. Their record-level source/target provenance remains conditional under [the frozen admission policy](admission_protocol_v1.json). This is a promising recovery cohort, not a validated benchmark. All 45 Na paths are kept separately; no Li-to-Na result is inferred.

Task B frozen scalar requirements are covered for 104 paths: 26 exported XGBoost scalars; 27 original GP/RF scalar inputs including the constant Li-domain identity; 3 physical scalars plus genuine frozen endpoint embeddings for Path_MLP. The embeddings were not generated before admission. [Feature coverage](model_feature_coverage.csv) and the per-path/per-feature [leakage audit](feature_availability_leakage_audit.csv) preserve missingness and input provenance. Initial-only composition/density descriptors are distinguished from endpoint/edge-dependent geometry.

The GP/RF recipe descriptions and internal predictions exist, but no fitted GP/RF inference-state artifact exists. Rebuilding them solely for export is outside the exact-overlap refit exception. XGBoost and AIGINN all-data fitted states and their checksums are present and unchanged. No surrogate family or alternative readout is substituted.

Existing CP22D internal Task B results are context only:

| Model | Group MAE (eV) | MAE (eV) | RMSE (eV) | R² |
| --- | --- | --- | --- | --- |
| AIGINN_selected | 0.3047 | 0.3162 | 0.5121 | 0.5796 |
| GP | 0.2434 | 0.2354 | 0.3767 | 0.7725 |
| RF | 0.2558 | 0.2524 | 0.3968 | 0.7476 |
| XGB_selected | 0.2653 | 0.2705 | 0.4343 | 0.6976 |

Those source-domain structure-group scores are not FP external measurements or paired comparisons with this checkpoint. No source/protocol sensitivity or per-structure external error distribution can be estimated with 0 admitted predictions. The source itself contains0 profiles at or above2 eV, so the existing high-barrier tail is not covered. All 154 reference calculations belong to one benchmark publication; original per-phase publication dependencies remain unknown. FP-DeErr would additionally be a cross-protocol computational stress test against spin-polarized/U-corrected references, not experimental validation. Exact physical mobility and model generalization to the new source remain unestablished.
