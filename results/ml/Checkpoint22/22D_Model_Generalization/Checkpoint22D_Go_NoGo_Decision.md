# Checkpoint 22D — Decision and next checkpoint handoff

**GO for a reusable, more diagnostic atomic prediction framework;NO-GO for unqualified cathode design, ionic mobility or conductivity claims.** No candidate satisfies all pre-registered superiority criteria against the strongest applicable classical comparators.

| task | model | comparator_set | promote_as_reproducibly_better | scope |
|---|---|---|---|---|
| B | XGB_selected | GP;RF | False | single-source unseen-coordinate-group research model only;never cathode design or conductivity qualification |
| B | AIGINN_selected | GP;RF | False | single-source unseen-coordinate-group research model only;never cathode design or conductivity qualification |
| B | Inner_selected_ensemble | GP;RF;XGB_selected;AIGINN_selected | False | single-source unseen-coordinate-group research model only;never cathode design or conductivity qualification |
| C | XGB_selected | GP;RF;Residual_RF | False | single-source unseen-coordinate-group research model only;never cathode design or conductivity qualification |
| C | AIGINN_selected | GP;RF;Residual_RF | False | single-source unseen-coordinate-group research model only;never cathode design or conductivity qualification |
| C | Inner_selected_ensemble | GP;RF;Residual_RF;XGB_selected;AIGINN_selected | False | single-source unseen-coordinate-group research model only;never cathode design or conductivity qualification |

## Required final findings

| task | family | observed_fixed_model | group_MAE_eV | pooled_MAE_eV | input_status |
|---|---|---|---|---|---|
| B | XGBoost fixed controls/refinements | XGB_sym_depth3 | 0.2609 | 0.2617 | symmetry-safe pre-target |
| B | AIGINN fixed readouts | Gated_Physics | 0.2996 | 0.3133 | symmetry-safe pre-target |
| B | Classical comparators | GP | 0.2434 | 0.2354 | symmetry-safe pre-target |
| C | XGBoost fixed controls/refinements | XGB_original_recipe | 0.2412 | 0.2402 | legacy orientation-dependent control |
| C | AIGINN fixed readouts | Gated_Physics | 0.2476 | 0.2516 | symmetry-safe pre-target |
| C | Classical comparators | GP | 0.2264 | 0.2211 | symmetry-safe pre-target |

The table identifies the strongest **observed fixed** XGBoost,AIGINN and classical configurations on the frozen tests; it does not select an exported model by outer performance. The exported research interfaces use separate all-data training-only group selection. Residual learning conclusions are pair-specific in[the fidelity report](Checkpoint22D_BVSE_Residual_Learning.md). The bounded neural representation comparison is in[the AIGINN report](Checkpoint22D_AIGINN_Representation_Refinement.md); ensemble justification is in[the cooperation report](Checkpoint22D_Cooperative_Model_Analysis.md).

The Task C legacy depth 3 control is slightly better than its symmetry-safe counterpart in this descriptive comparison, but its orientation-dependent inputs are not promoted as a new invariant predictor. All-data inner selection exports B symmetric PseudoHuber, C symmetric depth 3 and PathMLP readouts for both tasks. These choices remain independent of the outer-best fixed rows; the inference artifacts are exploratory refits, not performance-qualified winners.

Primary metrics include pooled/equal-group MAE,RMSE, R², bias, maximum-group MAE, high-barrier errors and three-seed stability. Difficult groups and meaningful/unavailable family holdouts are documented rather than hidden. Calibration is conditional on represented groups; no external cross-paper or experimental cathode generalization is established.

## Next practical step

Review the hardest source-verified structure groups and improve independent chemistry/path coverage before increasing architectural complexity. Preserve the strongest GP/RF comparator and the independent XGBoost/neural interfaces. If a neural representation gain is useful but still trails classical controls, keep it as a measured research improvement rather than force an ensemble or unfreeze the whole backbone.

Prioritize independent phase-verified Li/Na cathode data at specified SOC/defect state, then directional kinetic/prefactor/network evidence. Matched synthesis/stability and specimen-linked microstructure/transport evidence are separate requirements before material-design claims or multiscale fusion. No new data collection or physical simulation was performed here.

## Execution and preservation

2659 estimator/optimizer fits, including interrupted work; 1266.9/7,200 charged worker seconds. Sampled worker CPU totals 1272.6 s. Peak RSS across all attempts is 1.59 GiB; one guarded attempt is retained separately. Completed jobs:43/43. Incomplete jobs:[]. One memory-guarded partial C attempt and its predictions/charges remain in`failed_attempts`; it is not silently treated as completed OOF evidence. The controller timestamp issue was corrected without repeating the completed B job. Resource-only process/PCA changes preserve the frozen statistical design.

Automated tests, reproducible scripts, all candidate predictions, executed integrated notebook, six UIUC figures, inference interfaces and manifests accompany the reports. No CP17–22C file was modified; no DFT/NEB,MD,KMC,PFM, full-backbone training or 122 k pretraining occurred. No commit or push. **Stop for review before the next checkpoint.**
