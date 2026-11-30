# Checkpoint 16 - Physics-Informed XGBoost Feature Ablation and Generalization Assessment

## 1. Executive summary

Checkpoint 16 completed the prespecified feature-ablation experiment without hyperparameter tuning. All frozen inputs remained unchanged, all 71 canonical paths matched exact endpoint descriptors one-to-one, and the original connected groups and three-fold assignments were preserved.

- Population A, LOGO: **M5** MAE 0.269 eV and group-balanced MAE 0.250 eV; 0.004 eV better than the training-fold median.
- Population A, threefold: **M5** MAE 0.267 eV and group-balanced MAE 0.262 eV; 0.008 eV better than the training-fold median.
- Population B, LOGO: **M4** MAE 0.296 eV and group-balanced MAE 0.289 eV; 0.003 eV worse than the training-fold median.
- Population B, threefold: **M5** MAE 0.285 eV and group-balanced MAE 0.275 eV; 0.001 eV better than the training-fold median.
- Population B_sensitivity, LOGO: **M2** MAE 0.291 eV and group-balanced MAE 0.274 eV; 0.003 eV better than the training-fold median.
- Population B_sensitivity, threefold: **M5** MAE 0.283 eV and group-balanced MAE 0.247 eV; 0.002 eV worse than the training-fold median.

The results distinguish pooled path accuracy from group-balanced and leave-one-group-out performance. A lower three-fold MAE alone is not treated as evidence of transfer to an unfamiliar framework family.

## 2. Scientific objective

The experiment asks whether compact endpoint radial, angular, and straight-line path-geometry descriptors add predictive information beyond CP11 composition, mobile-ion, density, volume, and hop-length features when entire connected material groups are held out.

## 3. Input data and integrity verification

The canonical and endpoint tables each contain 71 unique `canonical_path_id` values with a complete one-to-one match. Targets, connected groups, original three-fold identifiers, and LOGO groups were verified against the frozen canonical/group manifests and the original Checkpoint 4 predictions. Every selected predictor is finite; no imputation or scaling was applied.

The modeling populations are A = 71 paths/11 groups, B = 61 confirmed-cathode paths/10 groups, and B-sensitivity = 59 paths/9 groups after removing both unresolved beta-NaVP2O7 records together.

## 4. Corrected descriptor taxonomy

| Family                                   |   Count |
|:-----------------------------------------|--------:|
| new_radial_descriptor                    |      40 |
| new_angular_descriptor                   |      40 |
| existing_canonical_descriptor            |      26 |
| composition_only_descriptor              |      14 |
| new_path_geometry_descriptor             |      14 |
| path_vector_diagnostic                   |       9 |
| existing_recoverable_endpoint_descriptor |       3 |

The v3 taxonomy assigns mutually exclusive radial, angular, path, and diagnostic families; corrects 11 count/change units; and records replacements for the three superseded endpoint descriptors. No Checkpoint 15 values were changed.

## 5. Feature-block physical rationale

- **M4 radial:** stable-site anion distances, coordination counts, and cation-distance changes.
- **M5 angular:** rotation-invariant organization of the six nearest anion bonds.
- **M6 path:** hop-direction alignment and straight-line anion clearance. Clearance is a geometric proxy, not a true migration bottleneck.
- **M7 combined:** all 14 compact descriptors added to CP11 to test complementary information without fitting all 94 prospective endpoint fields.

## 6. Model configuration

All XGBoost models use the frozen Checkpoint 4 configuration: `{"colsample_bytree": 0.8, "gamma": 0.0, "importance_type": "gain", "learning_rate": 0.03, "max_depth": 2, "min_child_weight": 3, "n_estimators": 120, "n_jobs": 1, "objective": "reg:squarederror", "random_state": 404, "reg_alpha": 0.1, "reg_lambda": 5.0, "subsample": 0.8, "tree_method": "hist", "verbosity": 0}`. Python `3.12.7`, XGBoost `3.4.1`, scikit-learn `1.9.0`. No search, early stopping, target-based feature selection, or full-dataset correlation filtering was used.

## 7. Validation design

Three-fold evaluation uses the exact stored Checkpoint 4 fold identifiers after population filtering. LOGO holds out each original connected group in turn. The median reference is recalculated from each training fold only. Group-balanced MAE averages connected-group MAEs without weighting by path count.

## 8. Population definitions

Population A is exploratory and includes candidate/ambiguous records. Population B supports the narrower confirmed-cathode analysis. Population B-sensitivity removes both beta-NaVP2O7 records as an attribution sensitivity, without swapping or averaging their labels.

## 9. Original three-fold results

### Population A

| Model   | Feature set          |   MAE (eV) |   RMSE (eV) |     R2 |   Group-balanced MAE (eV) |   MAE improvement (eV) |   MAE improvement (%) |   Groups worse than median |
|:--------|:---------------------|-----------:|------------:|-------:|--------------------------:|-----------------------:|----------------------:|---------------------------:|
| M0      | Training-fold median |      0.275 |       0.399 | -0.105 |                     0.256 |                  0.000 |                 0.000 |                          0 |
| M1      | CP4 17               |      0.273 |       0.392 | -0.062 |                     0.257 |                  0.002 |                 0.792 |                          6 |
| M2      | CP11 18              |      0.270 |       0.386 | -0.034 |                     0.261 |                  0.004 |                 1.606 |                          6 |
| M3      | CP12 27              |      0.274 |       0.391 | -0.057 |                     0.264 |                  0.001 |                 0.209 |                          5 |
| M4      | CP11 + radial        |      0.268 |       0.378 |  0.011 |                     0.261 |                  0.007 |                 2.568 |                          5 |
| M5      | CP11 + angular       |      0.267 |       0.386 | -0.030 |                     0.262 |                  0.008 |                 2.799 |                          4 |
| M6      | CP11 + path          |      0.283 |       0.391 | -0.059 |                     0.246 |                 -0.009 |                -3.094 |                          4 |
| M7      | CP11 + combined      |      0.281 |       0.393 | -0.067 |                     0.270 |                 -0.006 |                -2.216 |                          5 |

### Population B

| Model   | Feature set          |   MAE (eV) |   RMSE (eV) |     R2 |   Group-balanced MAE (eV) |   MAE improvement (eV) |   MAE improvement (%) |   Groups worse than median |
|:--------|:---------------------|-----------:|------------:|-------:|--------------------------:|-----------------------:|----------------------:|---------------------------:|
| M0      | Training-fold median |      0.286 |       0.415 | -0.097 |                     0.261 |                  0.000 |                 0.000 |                          0 |
| M1      | CP4 17               |      0.287 |       0.415 | -0.096 |                     0.260 |                 -0.001 |                -0.449 |                          5 |
| M2      | CP11 18              |      0.294 |       0.418 | -0.117 |                     0.276 |                 -0.008 |                -2.687 |                          5 |
| M3      | CP12 27              |      0.325 |       0.443 | -0.250 |                     0.317 |                 -0.039 |               -13.744 |                          5 |
| M4      | CP11 + radial        |      0.300 |       0.411 | -0.080 |                     0.294 |                 -0.014 |                -4.958 |                          5 |
| M5      | CP11 + angular       |      0.285 |       0.406 | -0.052 |                     0.275 |                  0.001 |                 0.226 |                          4 |
| M6      | CP11 + path          |      0.317 |       0.429 | -0.176 |                     0.274 |                 -0.031 |               -10.732 |                          4 |
| M7      | CP11 + combined      |      0.310 |       0.431 | -0.183 |                     0.295 |                 -0.024 |                -8.560 |                          5 |

### Population B-sensitivity

| Model   | Feature set          |   MAE (eV) |   RMSE (eV) |     R2 |   Group-balanced MAE (eV) |   MAE improvement (eV) |   MAE improvement (%) |   Groups worse than median |
|:--------|:---------------------|-----------:|------------:|-------:|--------------------------:|-----------------------:|----------------------:|---------------------------:|
| M0      | Training-fold median |      0.281 |       0.412 | -0.078 |                     0.246 |                  0.000 |                 0.000 |                          0 |
| M1      | CP4 17               |      0.287 |       0.391 |  0.028 |                     0.254 |                 -0.006 |                -2.255 |                          4 |
| M2      | CP11 18              |      0.294 |       0.399 | -0.012 |                     0.272 |                 -0.013 |                -4.565 |                          4 |
| M3      | CP12 27              |      0.323 |       0.424 | -0.143 |                     0.313 |                 -0.043 |               -15.222 |                          6 |
| M4      | CP11 + radial        |      0.299 |       0.406 | -0.048 |                     0.274 |                 -0.019 |                -6.662 |                          5 |
| M5      | CP11 + angular       |      0.283 |       0.398 | -0.007 |                     0.247 |                 -0.002 |                -0.744 |                          5 |
| M6      | CP11 + path          |      0.312 |       0.424 | -0.145 |                     0.267 |                 -0.032 |               -11.264 |                          2 |
| M7      | CP11 + combined      |      0.301 |       0.415 | -0.097 |                     0.267 |                 -0.020 |                -7.109 |                          4 |

Three-fold results measure transfer across the fixed connected-group partition. They do not measure composition-only screening because endpoint/path descriptors require an enumerated path and exact endpoints.

## 10. Leave-one-group-out results

### Population A

| Model   | Feature set          |   MAE (eV) |   RMSE (eV) |     R2 |   Group-balanced MAE (eV) |   MAE improvement (eV) |   MAE improvement (%) |   Groups worse than median |
|:--------|:---------------------|-----------:|------------:|-------:|--------------------------:|-----------------------:|----------------------:|---------------------------:|
| M0      | Training-fold median |      0.273 |       0.398 | -0.095 |                     0.253 |                  0.000 |                 0.000 |                          0 |
| M1      | CP4 17               |      0.278 |       0.399 | -0.103 |                     0.275 |                 -0.005 |                -1.751 |                          6 |
| M2      | CP11 18              |      0.271 |       0.394 | -0.077 |                     0.275 |                  0.001 |                 0.514 |                          6 |
| M3      | CP12 27              |      0.279 |       0.399 | -0.103 |                     0.286 |                 -0.006 |                -2.170 |                          7 |
| M4      | CP11 + radial        |      0.270 |       0.381 | -0.006 |                     0.266 |                  0.002 |                 0.886 |                          5 |
| M5      | CP11 + angular       |      0.269 |       0.386 | -0.034 |                     0.250 |                  0.004 |                 1.506 |                          6 |
| M6      | CP11 + path          |      0.290 |       0.396 | -0.086 |                     0.268 |                 -0.017 |                -6.184 |                          8 |
| M7      | CP11 + combined      |      0.289 |       0.394 | -0.076 |                     0.267 |                 -0.016 |                -5.946 |                          6 |

### Population B

| Model   | Feature set          |   MAE (eV) |   RMSE (eV) |     R2 |   Group-balanced MAE (eV) |   MAE improvement (eV) |   MAE improvement (%) |   Groups worse than median |
|:--------|:---------------------|-----------:|------------:|-------:|--------------------------:|-----------------------:|----------------------:|---------------------------:|
| M0      | Training-fold median |      0.293 |       0.415 | -0.098 |                     0.267 |                  0.000 |                 0.000 |                          0 |
| M1      | CP4 17               |      0.299 |       0.426 | -0.156 |                     0.295 |                 -0.007 |                -2.234 |                          6 |
| M2      | CP11 18              |      0.298 |       0.423 | -0.142 |                     0.297 |                 -0.005 |                -1.870 |                          6 |
| M3      | CP12 27              |      0.314 |       0.434 | -0.199 |                     0.316 |                 -0.021 |                -7.175 |                          5 |
| M4      | CP11 + radial        |      0.296 |       0.406 | -0.051 |                     0.289 |                 -0.003 |                -1.083 |                          5 |
| M5      | CP11 + angular       |      0.297 |       0.408 | -0.063 |                     0.275 |                 -0.004 |                -1.257 |                          4 |
| M6      | CP11 + path          |      0.313 |       0.421 | -0.133 |                     0.283 |                 -0.020 |                -6.942 |                          6 |
| M7      | CP11 + combined      |      0.314 |       0.429 | -0.174 |                     0.284 |                 -0.022 |                -7.371 |                          5 |

### Population B-sensitivity

| Model   | Feature set          |   MAE (eV) |   RMSE (eV) |     R2 |   Group-balanced MAE (eV) |   MAE improvement (eV) |   MAE improvement (%) |   Groups worse than median |
|:--------|:---------------------|-----------:|------------:|-------:|--------------------------:|-----------------------:|----------------------:|---------------------------:|
| M0      | Training-fold median |      0.293 |       0.415 | -0.098 |                     0.263 |                  0.000 |                 0.000 |                          0 |
| M1      | CP4 17               |      0.295 |       0.397 | -0.005 |                     0.278 |                 -0.002 |                -0.618 |                          5 |
| M2      | CP11 18              |      0.291 |       0.396 |  0.002 |                     0.274 |                  0.003 |                 0.873 |                          4 |
| M3      | CP12 27              |      0.315 |       0.418 | -0.115 |                     0.311 |                 -0.021 |                -7.321 |                          5 |
| M4      | CP11 + radial        |      0.307 |       0.409 | -0.066 |                     0.287 |                 -0.013 |                -4.448 |                          4 |
| M5      | CP11 + angular       |      0.299 |       0.405 | -0.042 |                     0.264 |                 -0.005 |                -1.745 |                          5 |
| M6      | CP11 + path          |      0.308 |       0.413 | -0.088 |                     0.271 |                 -0.014 |                -4.853 |                          4 |
| M7      | CP11 + combined      |      0.314 |       0.427 | -0.158 |                     0.283 |                 -0.021 |                -7.145 |                          4 |

LOGO is the stricter assessment of unfamiliar connected groups. Improvements that appear only in three-fold pooled MAE are not interpreted as reliable framework-level generalization.

## 11. Group-level diagnostics

Confirmed-cathode LOGO comparison:

| Model   |   MAE (eV) |   Group-balanced MAE (eV) |   RMSE (eV) |   Improvement vs median (eV) |
|:--------|-----------:|--------------------------:|------------:|-----------------------------:|
| M0      |      0.293 |                     0.267 |       0.415 |                        0.000 |
| M2      |      0.298 |                     0.297 |       0.423 |                       -0.005 |
| M7      |      0.314 |                     0.284 |       0.429 |                       -0.022 |

A-C01 and remaining-path diagnostics:

| Model   | Scope            |   Paths |   MAE (eV) |   Median MAE (eV) |   Improvement (eV) |
|:--------|:-----------------|--------:|-----------:|------------------:|-------------------:|
| M0      | A-C01            |      32 |      0.333 |             0.333 |              0.000 |
| M0      | NON_A-C01_POOLED |      29 |      0.248 |             0.248 |              0.000 |
| M2      | A-C01            |      32 |      0.322 |             0.333 |              0.012 |
| M2      | NON_A-C01_POOLED |      29 |      0.273 |             0.248 |             -0.024 |
| M7      | A-C01            |      32 |      0.323 |             0.333 |              0.010 |
| M7      | NON_A-C01_POOLED |      29 |      0.305 |             0.248 |             -0.056 |

The `NON_A-C01_POOLED` rows exclude A-C01 only from evaluation. A-C01 may still be present in training under the original cross-validation procedure; these rows are not models trained without A-C01.

Largest Population B LOGO M7 errors:

| Record       | Group   | Ion   |   Actual (eV) |   Predicted (eV) |   Absolute error (eV) |
|:-------------|:--------|:------|--------------:|-----------------:|----------------------:|
| Devi2025:476 | A-C01   | Na    |         2.308 |            0.509 |                 1.799 |
| Devi2025:153 | A-C01   | Na    |         1.547 |            0.452 |                 1.095 |
| Devi2025:18  | A-C01   | Na    |         1.431 |            0.555 |                 0.876 |
| Devi2025:485 | A-C01   | Na    |         1.409 |            0.758 |                 0.651 |
| Devi2025:618 | A-C03   | Li    |         0.437 |            1.077 |                 0.640 |
| Devi2025:208 | A-C07   | Na    |         0.207 |            0.842 |                 0.635 |
| Devi2025:121 | A-C03   | Li    |         0.491 |            1.096 |                 0.605 |
| Devi2025:205 | A-C01   | Na    |         1.039 |            0.437 |                 0.602 |
| Devi2025:484 | A-C01   | Li    |         1.199 |            0.602 |                 0.597 |
| Devi2025:252 | A-C07   | Na    |         1.363 |            0.773 |                 0.590 |

Per-group CSV results identify every group where XGBoost is worse than the corresponding training-fold median. Single-record group R2 values remain undefined.

## 12. Robust hop-length sensitivity

| Population    | Protocol   | Model   |   Affected paths |   Canonical-hop MAE |   Robust-hop MAE |   MAE change |   Group-balanced MAE change |
|:--------------|:-----------|:--------|-----------------:|--------------------:|-----------------:|-------------:|----------------------------:|
| A             | threefold  | M2      |                2 |              0.2704 |           0.2701 |      -0.0003 |                     -0.0008 |
| A             | threefold  | M7      |                2 |              0.2809 |           0.2809 |       0.0000 |                      0.0000 |
| A             | LOGO       | M2      |                2 |              0.2714 |           0.2716 |       0.0002 |                      0.0006 |
| A             | LOGO       | M7      |                2 |              0.2891 |           0.2890 |      -0.0000 |                     -0.0002 |
| B             | threefold  | M2      |                2 |              0.2935 |           0.2932 |      -0.0003 |                     -0.0008 |
| B             | threefold  | M7      |                2 |              0.3103 |           0.3103 |       0.0000 |                      0.0000 |
| B             | LOGO       | M2      |                2 |              0.2983 |           0.2982 |      -0.0001 |                     -0.0000 |
| B             | LOGO       | M7      |                2 |              0.3144 |           0.3144 |       0.0000 |                      0.0000 |
| B_sensitivity | threefold  | M2      |                2 |              0.2935 |           0.2934 |      -0.0001 |                     -0.0003 |
| B_sensitivity | threefold  | M7      |                2 |              0.3007 |           0.3007 |       0.0000 |                      0.0000 |
| B_sensitivity | LOGO       | M2      |                2 |              0.2909 |           0.2902 |      -0.0007 |                     -0.0012 |
| B_sensitivity | LOGO       | M7      |                2 |              0.3144 |           0.3144 |       0.0000 |                      0.0000 |

The robust sensitivity replaces `feat_hop_length_A`; original and robust hop lengths never enter the same model. The canonical column remains unchanged. All three populations contain both affected paths, JIDs 151 and 338; these are distinct from the beta-NaVP2O7 attribution pair. The numerical effect is below 0.001 eV MAE in every comparison.

## 13. beta-NaVP2O7 and population sensitivity

Population B is compared with the 59-path sensitivity population after removing both unresolved records together. The population-sensitivity table reports changes in pooled MAE, RMSE, group-balanced MAE, model-versus-median improvement, and the distribution of per-group errors. This is not a target correction.

| Comparison         | Protocol   | Model   |   Left MAE |   Right MAE |   MAE change |   Left group-balanced MAE |   Right group-balanced MAE |   Group-balanced change |   Change in improvement vs median |
|:-------------------|:-----------|:--------|-----------:|------------:|-------------:|--------------------------:|---------------------------:|------------------------:|----------------------------------:|
| A_vs_B             | threefold  | M2      |      0.270 |       0.294 |        0.023 |                     0.261 |                      0.276 |                   0.015 |                            -0.012 |
| A_vs_B             | threefold  | M7      |      0.281 |       0.310 |        0.029 |                     0.270 |                      0.295 |                   0.025 |                            -0.018 |
| A_vs_B             | LOGO       | M2      |      0.271 |       0.298 |        0.027 |                     0.275 |                      0.297 |                   0.022 |                            -0.007 |
| A_vs_B             | LOGO       | M7      |      0.289 |       0.314 |        0.025 |                     0.267 |                      0.284 |                   0.018 |                            -0.005 |
| B_vs_B_sensitivity | threefold  | M2      |      0.294 |       0.294 |        0.000 |                     0.276 |                      0.272 |                  -0.004 |                            -0.005 |
| B_vs_B_sensitivity | threefold  | M7      |      0.310 |       0.301 |       -0.010 |                     0.295 |                      0.267 |                  -0.028 |                             0.005 |
| B_vs_B_sensitivity | LOGO       | M2      |      0.298 |       0.291 |       -0.007 |                     0.297 |                      0.274 |                  -0.023 |                             0.008 |
| B_vs_B_sensitivity | LOGO       | M7      |      0.314 |       0.314 |       -0.000 |                     0.284 |                      0.283 |                  -0.002 |                             0.001 |

## 14. Scientific interpretation

| population    | validation_protocol   | model_id   |   mae_eV |   group_balanced_mae_eV |   mae_improvement_vs_median_eV |
|:--------------|:----------------------|:-----------|---------:|------------------------:|-------------------------------:|
| A             | LOGO                  | M2         |    0.271 |                   0.275 |                          0.001 |
| A             | LOGO                  | M4         |    0.270 |                   0.266 |                          0.002 |
| A             | LOGO                  | M5         |    0.269 |                   0.250 |                          0.004 |
| A             | LOGO                  | M6         |    0.290 |                   0.268 |                         -0.017 |
| A             | LOGO                  | M7         |    0.289 |                   0.267 |                         -0.016 |
| A             | threefold             | M2         |    0.270 |                   0.261 |                          0.004 |
| A             | threefold             | M4         |    0.268 |                   0.261 |                          0.007 |
| A             | threefold             | M5         |    0.267 |                   0.262 |                          0.008 |
| A             | threefold             | M6         |    0.283 |                   0.246 |                         -0.009 |
| A             | threefold             | M7         |    0.281 |                   0.270 |                         -0.006 |
| B             | LOGO                  | M2         |    0.298 |                   0.297 |                         -0.005 |
| B             | LOGO                  | M4         |    0.296 |                   0.289 |                         -0.003 |
| B             | LOGO                  | M5         |    0.297 |                   0.275 |                         -0.004 |
| B             | LOGO                  | M6         |    0.313 |                   0.283 |                         -0.020 |
| B             | LOGO                  | M7         |    0.314 |                   0.284 |                         -0.022 |
| B             | threefold             | M2         |    0.294 |                   0.276 |                         -0.008 |
| B             | threefold             | M4         |    0.300 |                   0.294 |                         -0.014 |
| B             | threefold             | M5         |    0.285 |                   0.275 |                          0.001 |
| B             | threefold             | M6         |    0.317 |                   0.274 |                         -0.031 |
| B             | threefold             | M7         |    0.310 |                   0.295 |                         -0.024 |
| B_sensitivity | LOGO                  | M2         |    0.291 |                   0.274 |                          0.003 |
| B_sensitivity | LOGO                  | M4         |    0.307 |                   0.287 |                         -0.013 |
| B_sensitivity | LOGO                  | M5         |    0.299 |                   0.264 |                         -0.005 |
| B_sensitivity | LOGO                  | M6         |    0.308 |                   0.271 |                         -0.014 |
| B_sensitivity | LOGO                  | M7         |    0.314 |                   0.283 |                         -0.021 |
| B_sensitivity | threefold             | M2         |    0.294 |                   0.272 |                         -0.013 |
| B_sensitivity | threefold             | M4         |    0.299 |                   0.274 |                         -0.019 |
| B_sensitivity | threefold             | M5         |    0.283 |                   0.247 |                         -0.002 |
| B_sensitivity | threefold             | M6         |    0.312 |                   0.267 |                         -0.032 |
| B_sensitivity | threefold             | M7         |    0.301 |                   0.267 |                         -0.020 |

M4, M5, M6, and M7 isolate radial, angular, straight-line path, and combined contributions relative to M2. Feature-block performance is predictive evidence only; it does not establish causality. Endpoint structures do not reveal the transition-state configuration, and straight-line clearance is not a NEB saddle-point descriptor.

The endpoint blocks do not provide consistent cathode-specific generalization. M5 gives small gains in the exploratory population and narrowly improves Population B three-fold pooled MAE, but Population B LOGO remains worse than the median for every XGBoost configuration. M7 worsens pooled LOGO MAE in all three populations. These results suggest that endpoint geometry alone is insufficient and that independent framework coverage and actual path/transition-state information are higher priorities than adding more endpoint variables.

Interpolation within represented framework families, grouped transfer to unseen connected groups, confirmed-cathode generalization, and composition-only prediction are separate claims. This checkpoint directly evaluates grouped transfer for exploratory and confirmed-cathode populations. It does not directly quantify within-family interpolation and cannot support arbitrary composition-only prediction.

## 15. Limitations

Only 9-11 connected groups are available, A-C01 remains dominant in Population A, DFT protocols are heterogeneous/incompletely documented, and two source labels remain unresolved. Endpoint descriptors may miss collective relaxation, true bottleneck topology, charge state, magnetic state, and saddle-point coordination. R2 is unstable for small or narrow held-out groups and is secondary to MAE.

## 16. Recommended next checkpoint

Prioritize additional independent cathode frameworks and validated path/transition-state descriptors before increasing model complexity. The combined endpoint block did not consistently improve pooled and group-balanced LOGO error across all populations.

Any next model comparison should keep these frozen groups, report path-weighted and group-balanced metrics, and avoid a neural-network escalation until genuinely independent framework coverage improves.

## Reproducibility

```bash
.venv/bin/python results/ml/checkpoint16_physics_informed_xgboost_ablation.py --smoke-test
.venv/bin/python results/ml/checkpoint16_physics_informed_xgboost_ablation.py
```

Script version `1.0.0`; random seed `404`; Git commit `e6b273fa9ff41f569740dacd1213a9741271cb1c`.

### Frozen input SHA-256 hashes

- `results/ml/Day12_XGBoost_Data_Readiness_Audit.md`: `4407ca95620067b9ff9ac126a12b2a214859f7e341ad8e5abef646f908086e80`
- `results/ml/Day13_Endpoint_Structure_Descriptor_Engineering.md`: `a078ae5e95085cbc7b2052519d9963fac29081bfcba218f17510f6e656f29c6e`
- `results/ml/checkpoint14_xgboost_readiness_audit.py`: `1876dbc2bcbdd30b1da48ee6cf241e93c58a2a571b116ce8481c02ed4c3c3bb5`
- `results/ml/checkpoint15_endpoint_descriptor_dataset_v1.csv`: `00d0328826a5697b665e62effe556fdb58f8bf7970bae9d13391d9e307d0537d`
- `results/ml/checkpoint15_endpoint_descriptor_engineering.py`: `2514683984b7493288e78128d4e3617b0f9268174c50b02a3db40f231e2cbec1`
- `results/ml/checkpoint15_endpoint_descriptor_registry_v2.csv`: `53993a7bc3141a6b9c5506b99bcc3fb7ea9779d33b279783e2badb6709be88dd`
- `results/ml/checkpoint15_feature_availability_matrix.csv`: `553fea2cdbf460f39a15ab949459e6872bacc84eed59958fb06108f937b62429`
- `results/ml/checkpoint15_population_manifest.csv`: `9dc2c466df955ecef26a8e6691a1f23ba8841099ec90fa58125356e0314c012c`
- `results/ml/checkpoint15_record_role_review_v2.csv`: `87ebc427f3ad1251e0123cffb25ec00e6b93677cb818fafe0824542438b5ece4`
- `results/ml/checkpoint4_cross_validated_predictions.csv`: `53674f5f38360b65c37420b4f450fb817b68a53380ac90e2221e4ece26b774c0`
- `results/ml/checkpoint4_xgboost_baseline.py`: `cd874d7362f01c67a5792a428f314faa0bacfd87e779deccad03b705d3812b49`
- `results/ml/dft_cathode_feature_registry_v1.csv`: `3300f37c6cde352f337ceeb2072eb48436ff95807dab7a53cfb1b4e9116715a0`
- `results/ml/dft_cathode_group_manifest_v1.csv`: `f844b01c7172f38a073a62918c2e43218890613f778b6b387440eee077d4753e`
- `results/ml/dft_cathode_modeling_dataset_v1.csv`: `b8d18afc5f93fef63e3a8c4d74e1f42146390421c6c46c4d1e58d1a74ff936cc`
