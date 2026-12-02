# Error and importance diagnosis

Cathode XGB historical LOGO MAE 0.2802 eV improves over median 0.2929 eV, but source-paper LOGO 0.3035 eV is worse than median 0.2929 eV; coordinate-framework LOGO 0.2957 eV is near/worse than median 0.2935 eV. Cross-family inner selection is unstable on 61 paths (historical 0.3823 eV). These findings prevent a cathode design-model promotion.

On 1681 LiTraj paths, endpoint GP 0.2406 eV is competitive with BVSE-assisted RF 0.2381 eV. Do not describe a 0.0025 eV difference between these different families as decisive superiority. The prespecified, parameter-matched RF improves 0.2492→0.2315 eV with verified BVSE; parameter-matched XGB improves 0.2785→0.2560 eV. Separately, inner-selected XGB family strategies give 0.2854 eV without and 0.2615 eV with BVSE; their selected configurations differ. Raw BVSE 0.6038 eV and negative R² demonstrate a substantial scale/protocol mismatch; a correction model must be judged against a strong endpoint baseline as well.

## Prespecified weighting sensitivity

| task | model_id | mae_eV | group_balanced_mae_eV | max_group_mae_eV |
|---|---|---|---|---|
| A | Weight_RF_equal_group | 0.2870 | 0.2542 | 0.4165 |
| A | Weight_RF_tempered | 0.2867 | 0.2639 | 0.4434 |
| A | Weight_RF_unweighted | 0.2891 | 0.2723 | 0.4457 |
| A | Weight_XGB_equal_group | 0.2892 | 0.2485 | 0.4254 |
| A | Weight_XGB_tempered | 0.2898 | 0.2530 | 0.4388 |
| A | Weight_XGB_unweighted | 0.2956 | 0.2525 | 0.4245 |
| B | Weight_RF_equal_group | 0.2492 | 0.2526 | 2.1790 |
| B | Weight_RF_tempered | 0.2445 | 0.2498 | 2.1395 |
| B | Weight_RF_unweighted | 0.2453 | 0.2509 | 2.1469 |
| B | Weight_XGB_equal_group | 0.2785 | 0.2735 | 2.3702 |
| B | Weight_XGB_tempered | 0.2769 | 0.2732 | 2.3407 |
| B | Weight_XGB_unweighted | 0.2755 | 0.2731 | 2.3042 |
| C | Weight_RF_equal_group | 0.2315 | 0.2340 | 2.0560 |
| C | Weight_RF_tempered | 0.2259 | 0.2289 | 1.9232 |
| C | Weight_RF_unweighted | 0.2248 | 0.2280 | 1.9572 |
| C | Weight_XGB_equal_group | 0.2560 | 0.2535 | 2.0681 |
| C | Weight_XGB_tempered | 0.2534 | 0.2508 | 2.1134 |
| C | Weight_XGB_unweighted | 0.2544 | 0.2528 | 1.9668 |

## High-barrier strata (no deletion)

| task | model_id | target_at_least_eV | n_paths | mae_eV | bias_eV |
|---|---|---|---|---|---|
| A | GP | 1.0000 | 7 | 0.8230 | 0.8230 |
| A | GP | 2.0000 | 1 | 1.6240 | 1.6240 |
| A | RF | 1.0000 | 7 | 0.8803 | 0.8803 |
| A | RF | 2.0000 | 1 | 1.6763 | 1.6763 |
| A | XGB | 1.0000 | 7 | 0.8620 | 0.8620 |
| A | XGB | 2.0000 | 1 | 1.6275 | 1.6275 |
| B | GP | 1.0000 | 434 | 0.4478 | 0.1803 |
| B | GP | 2.0000 | 139 | 0.5643 | 0.3440 |
| B | RF | 1.0000 | 434 | 0.4978 | 0.2709 |
| B | RF | 2.0000 | 139 | 0.6621 | 0.5106 |
| B | XGB | 1.0000 | 434 | 0.6101 | 0.4759 |
| B | XGB | 2.0000 | 139 | 0.9171 | 0.8916 |
| C | Direct_RF_matched | 1.0000 | 434 | 0.4737 | 0.2466 |
| C | Direct_RF_matched | 2.0000 | 139 | 0.6274 | 0.4782 |
| C | RF | 1.0000 | 434 | 0.4665 | 0.2483 |
| C | RF | 2.0000 | 139 | 0.5918 | 0.3860 |
| C | Raw_BVSE | 1.0000 | 434 | 1.3587 | -0.9680 |
| C | Raw_BVSE | 2.0000 | 139 | 2.3975 | -2.1649 |
| C | XGB | 1.0000 | 434 | 0.5714 | 0.4199 |
| C | XGB | 2.0000 | 139 | 0.8241 | 0.7949 |

Conditional-GP diagnostics on B give 92.15% path coverage and 91.42% group-balanced coverage for mean±1.96 SD, with mean full width 1.212 eV. This is an observed source-domain check, not calibrated 95% coverage on new chemistry; see `GP_Uncertainty_Diagnostics.csv`.

Sparse independent high-energy environments, heterogeneity in cathode source protocols, and missing vacancy relaxation/collective pathways limit extrapolation. Tree predictions also tend to interpolate rather than extrapolate smoothly beyond the training range. These are plausible limitations, not proven physical causes of each error.

Importance files preserve training-only and held-out TreeSHAP, three seeds, rank Spearman correlations, top 5 frequencies, block permutations, actual leave-block-out fits and training-selected top-feature removal. Block permutations can create chemically unreal combinations; importance is not causal evidence. The C top-removal diagnostic originally re-added optional BVSE: `top_feature_removal_corrected_v2.csv` and the consolidated predictions correct that diagnostic only.

Partition registry v 1 deduplicated identical row IDs despite different grouping policies. v 2 reconstructs the context-specific grouping and verifies every recorded weight minimum/maximum. Actual fits and headline predictions did not change. Use `fit_lineage_v2.csv` with `training_partitions_v2.json` for classical provenance.
