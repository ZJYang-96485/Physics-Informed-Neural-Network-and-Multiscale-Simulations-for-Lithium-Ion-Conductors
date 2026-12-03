# Checkpoint 22D — XGBoost refinement

## Existing implementation, controlled changes

All trees use the original CP21`learning.Fitted` implementation and native XGBoost estimator. B retains the PseudoHuber control and C retains depth 3. The candidate set is bounded:existing depth 2 PseudoHuber and depth 3 squared-error recipes, on symmetric existing structural inputs, plus the matching Task C residual variants. No outer score changes the candidate list, feature definitions or hyperparameters.

| task | model_id | Group MAE (eV) | Pooled MAE (eV) | RMSE (eV) | R² |
|---|---|---|---|---|---|
| B | GP | 0.2434 | 0.2354 | 0.3767 | 0.7725 |
| B | RF | 0.2558 | 0.2524 | 0.3968 | 0.7476 |
| B | XGB_original_recipe | 0.2681 | 0.2760 | 0.4486 | 0.6774 |
| B | XGB_selected | 0.2653 | 0.2705 | 0.4343 | 0.6976 |
| B | XGB_sym_depth3 | 0.2609 | 0.2617 | 0.4005 | 0.7429 |
| B | XGB_sym_pseudo | 0.2678 | 0.2758 | 0.4482 | 0.6779 |
| C | GP | 0.2264 | 0.2211 | 0.3532 | 0.7999 |
| C | RF | 0.2326 | 0.2310 | 0.3724 | 0.7776 |
| C | Residual_RF | 0.2377 | 0.2329 | 0.3848 | 0.7626 |
| C | Residual_XGB_depth3 | 0.2622 | 0.2563 | 0.4179 | 0.7200 |
| C | Residual_XGB_pseudo | 0.2905 | 0.2947 | 0.5860 | 0.4495 |
| C | XGB_original_recipe | 0.2412 | 0.2402 | 0.3756 | 0.7738 |
| C | XGB_selected | 0.2458 | 0.2485 | 0.4066 | 0.7349 |
| C | XGB_sym_depth3 | 0.2416 | 0.2406 | 0.3751 | 0.7745 |
| C | XGB_sym_pseudo | 0.2483 | 0.2536 | 0.4219 | 0.7146 |

Inner three-fold group OOF equal-group MAE selects each outer-training recipe; within 0.005 eV, simpler/direct/shallow options are preferred. Training-only median imputation, constant/all-missing exclusions and scaling remain inside every fit. Raw negative predictions and large errors remain in the tables.

## Representation and ablations

The existing 27-feature compact physics block contains coordination, site/midpoint Voronoi geometry, segment clearance, neighbor chemistry, edge length and local persistence. Five arithmetic aliases enforce endpoint-order symmetry using independently available endpoint counterparts. No target NEB geometry,IDs, source labels or NLR values are predictive inputs.

| task | model_id | Group MAE (eV) | Pooled MAE (eV) | RMSE (eV) | R² |
|---|---|---|---|---|---|
| B | XGB_Core_ablation | 0.3181 | 0.3278 | 0.5179 | 0.5700 |
| B | XGB_NoTopology_ablation | 0.2768 | 0.2817 | 0.4254 | 0.7099 |
| B | XGB_NoVoronoi_ablation | 0.2899 | 0.2951 | 0.4592 | 0.6619 |
| B | XGB_sym_depth3 | 0.2609 | 0.2617 | 0.4005 | 0.7429 |
| B | XGB_sym_pseudo | 0.2678 | 0.2758 | 0.4482 | 0.6779 |
| C | XGB_Core_ablation | 0.2641 | 0.2681 | 0.4124 | 0.7273 |
| C | XGB_NoTopology_ablation | 0.2547 | 0.2572 | 0.3947 | 0.7502 |
| C | XGB_NoVoronoi_ablation | 0.2537 | 0.2562 | 0.3939 | 0.7513 |
| C | XGB_sym_depth3 | 0.2416 | 0.2406 | 0.3751 | 0.7745 |
| C | XGB_sym_pseudo | 0.2483 | 0.2536 | 0.4219 | 0.7146 |

These fixed ablations are diagnostic; their outer rankings do not trigger feature reselection. `training_feature_redundancy.csv` reports |r|≥0.9 only within outer-training features. `missing_feature_sensitivity.csv` evaluates median substitution of deliberately missing held-out feature blocks as a diagnostic; the prospective interface instead rejects missing required inputs. Coverage is retained by group.

## Feature stability

| task | explanation_target | feature_name | mean_SHAP_eV | SD_SHAP_eV | top5_frequency | available_fits |
|---|---|---|---|---|---|---|
| B | direct DFT range | voro_mid_to_endpoint_mean | 0.1872 | 0.0188 | 1.0000 | 15 |
| B | direct DFT range | voro_min3_A3 | 0.0971 | 0.0137 | 1.0000 | 15 |
| B | direct DFT range | edge_length_A | 0.0673 | 0.0242 | 0.8667 | 15 |
| B | direct DFT range | e21_midpoint_covalent_radius_A_solid_angle_std | 0.0656 | 0.0051 | 1.0000 | 15 |
| C | direct DFT range | BVSE_input_eV | 0.2557 | 0.0286 | 1.0000 | 15 |
| C | direct DFT range | voro_mid_to_endpoint_mean | 0.0629 | 0.0148 | 0.8667 | 15 |
| C | direct DFT range | robust_hop_length_A | 0.0516 | 0.0117 | 0.8000 | 15 |
| C | direct DFT range | e21_midpoint_covalent_radius_A_solid_angle_std | 0.0499 | 0.0056 | 0.9333 | 15 |

Importance uses training TreeSHAP in each selected fold/seed. For residual models, it explains the correction head; the independent BVSE baseline must be added separately. Correlated features can exchange importance, so these ranks are not physical causation. Primary and ablation results remain separate from all-data inference refits.

Direct-range and residual-correction explanations are summarized separately; their SHAP magnitudes are not pooled across different response definitions. Top-five frequencies describe the actually available selected fits, not an attribution of unique causal influence.
