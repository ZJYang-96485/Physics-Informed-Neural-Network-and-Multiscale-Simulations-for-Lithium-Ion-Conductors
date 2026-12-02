# Controlled model comparison

Task A: 61 cathode paths (largest historical group 32/61=52.5%), historical 10 connected groups as the primary historical control; source-paper 12, verified coordinate-framework 23 and four conservative dependency components remain separate sensitivities. Task B/C: 1681 Li-only PBE paths,826 coordinate-evidenced blocking groups and 867 literal material IDs. The official 220-path test is a separately labelled reproduction with 16 coordinate components crossing the original split. These populations and target definitions are not pooled.

| task | model_id | n_paths | n_groups | mae_eV | group_balanced_mae_eV | rmse_eV | r 2 |
|---|---|---|---|---|---|---|---|
| A | Direct_XGB_matched | 61 | 10 | 0.2892 | 0.2485 | 0.4009 | -0.0253 |
| A | GP | 61 | 10 | 0.2920 | 0.2666 | 0.3945 | 0.0074 |
| A | Median | 61 | 10 | 0.2929 | 0.2670 | 0.4149 | -0.0981 |
| A | Nested_selected | 61 | 10 | 0.3823 | 0.3034 | 0.4456 | -0.2665 |
| A | RF | 61 | 10 | 0.2928 | 0.2610 | 0.3993 | -0.0170 |
| A | XGB | 61 | 10 | 0.2802 | 0.2502 | 0.3870 | 0.0447 |
| A | XGBRF | 61 | 10 | 0.2909 | 0.2597 | 0.4047 | -0.0449 |
| B | Direct_XGB_matched | 1681 | 826 | 0.2785 | 0.2735 | 0.4209 | 0.7160 |
| B | GP | 1681 | 826 | 0.2406 | 0.2463 | 0.3785 | 0.7703 |
| B | Median | 1681 | 826 | 0.4978 | 0.4863 | 0.8343 | -0.1158 |
| B | Nested_selected | 1681 | 826 | 0.2406 | 0.2463 | 0.3785 | 0.7703 |
| B | RF | 1681 | 826 | 0.2606 | 0.2638 | 0.3992 | 0.7445 |
| B | XGB | 1681 | 826 | 0.2854 | 0.2746 | 0.4686 | 0.6480 |
| B | XGBRF | 1681 | 826 | 0.2860 | 0.2811 | 0.4551 | 0.6679 |
| C | Direct_RF_matched | 1681 | 826 | 0.2492 | 0.2526 | 0.3839 | 0.7638 |
| C | Direct_XGB_matched | 1681 | 826 | 0.2785 | 0.2735 | 0.4209 | 0.7160 |
| C | Median | 1681 | 826 | 0.4978 | 0.4863 | 0.8343 | -0.1158 |
| C | Nested_selected | 1681 | 826 | 0.2529 | 0.2516 | 0.3928 | 0.7526 |
| C | RF | 1681 | 826 | 0.2381 | 0.2407 | 0.3729 | 0.7770 |
| C | Raw_BVSE | 1681 | 826 | 0.6038 | 0.6348 | 1.1339 | -1.0614 |
| C | XGB | 1681 | 826 | 0.2615 | 0.2529 | 0.4384 | 0.6918 |
| C | XGBRF | 1681 | 826 | 0.2675 | 0.2622 | 0.4223 | 0.7141 |

C median and group-balanced median controls reuse saved B predictions only after exact paired source-target and split equality; the reuse registry is explicit and no fit is invented.

Family rows select bounded configurations inside each outer training population. `Nested_selected` also selects the family inside training; it is not the best-looking family chosen retrospectively. GP is fixed-kernel, not extensively optimized. All negative raw predictions and high barriers are retained. All inference artifacts are all-data refits and must never be scored as OOF predictions.

## Structural feature comparisons

| task | model_id | mae_eV | group_balanced_mae_eV |
|---|---|---|---|
| A | Block_CP19_12 | 0.2805 | 0.2515 |
| A | Block_CP20A_35 | 0.2663 | 0.2368 |
| A | Block_Combined_Physics | 0.2892 | 0.2485 |
| A | Block_Coordination_2p5_sensitivity | 0.2925 | 0.2707 |
| A | Block_Coordination_3p5_sensitivity | 0.2711 | 0.2285 |
| A | Block_Edge_Geometry | 0.2890 | 0.2588 |
| A | Block_Free_Space | 0.2921 | 0.2579 |
| A | Block_Literature_Voronoi | 0.2805 | 0.2486 |
| A | Block_Local_Coordination | 0.2690 | 0.2439 |
| A | Block_Neighbor_Chemistry | 0.2868 | 0.2576 |
| A | Block_Persistent_Topology | 0.2902 | 0.2598 |
| B | Block_CP19_12 | 0.3306 | 0.3196 |
| B | Block_CP20A_35 | 0.3203 | 0.3130 |
| B | Block_Combined_Physics | 0.2785 | 0.2735 |
| B | Block_Coordination_2p5_sensitivity | 0.3101 | 0.2999 |
| B | Block_Coordination_3p5_sensitivity | 0.3254 | 0.3142 |
| B | Block_Edge_Geometry | 0.3190 | 0.3150 |
| B | Block_Free_Space | 0.3171 | 0.3139 |
| B | Block_Literature_Voronoi | 0.2984 | 0.2933 |
| B | Block_Local_Coordination | 0.3238 | 0.3156 |
| B | Block_Neighbor_Chemistry | 0.3034 | 0.2943 |
| B | Block_Persistent_Topology | 0.3270 | 0.3175 |
| C | Block_CP19_12 | 0.2659 | 0.2606 |
| C | Block_CP20A_35 | 0.2638 | 0.2606 |
| C | Block_Combined_Physics | 0.2560 | 0.2535 |
| C | Block_Coordination_2p5_sensitivity | 0.2630 | 0.2573 |
| C | Block_Coordination_3p5_sensitivity | 0.2672 | 0.2613 |
| C | Block_Edge_Geometry | 0.2651 | 0.2618 |
| C | Block_Free_Space | 0.2597 | 0.2568 |
| C | Block_Literature_Voronoi | 0.2661 | 0.2633 |
| C | Block_Local_Coordination | 0.2639 | 0.2584 |
| C | Block_Neighbor_Chemistry | 0.2551 | 0.2518 |
| C | Block_Persistent_Topology | 0.2658 | 0.2619 |

Each block row adds that family to the preserved 12 core inputs using the same fixed shallow XGB. This is a controlled representation ablation, not independent performance after selecting the lowest outer row. On B, core 12→Voronoi→combined changes MAE from 0.3306→0.2984→0.2785 eV. Topology alone does not establish a useful transport channel; local Rips descriptors encode finite-shell connectivity only.

## Neural readouts

| task | model_id | n_paths | n_groups | mae_eV | group_balanced_mae_eV | rmse_eV | r 2 |
|---|---|---|---|---|---|---|---|
| A | Frozen_Linear | 61 | 10 | 0.3146 | 0.2842 | 0.4195 | -0.1224 |
| A | Frozen_Ridge | 61 | 10 | 0.3097 | 0.2805 | 0.4141 | -0.0938 |
| A | Gated_Physics | 61 | 10 | 0.2894 | 0.2628 | 0.4420 | -0.2460 |
| A | Global_Ridge | 61 | 10 | 0.3299 | 0.2733 | 0.5058 | -0.6321 |
| A | Local_Ridge | 61 | 10 | 0.3113 | 0.2894 | 0.4080 | -0.0620 |
| A | MLP | 61 | 10 | 0.3415 | 0.3186 | 0.4881 | -0.5197 |
| A | Positive_MLP | 61 | 10 | 0.3064 | 0.2683 | 0.4089 | -0.0666 |
| A | Regularized_MLP | 61 | 10 | 0.3245 | 0.3013 | 0.4633 | -0.3692 |
| B | Frozen_Linear | 1681 | 826 | 0.5145 | 0.5015 | 0.7552 | 0.0857 |
| B | Frozen_Ridge | 1681 | 826 | 0.5142 | 0.5013 | 0.7548 | 0.0866 |
| B | Gated_Physics | 1681 | 826 | 0.3191 | 0.3049 | 0.5193 | 0.5676 |
| B | Global_Ridge | 1681 | 826 | 0.5132 | 0.4958 | 0.7538 | 0.0891 |
| B | Local_Ridge | 1681 | 826 | 0.5291 | 0.5167 | 0.7620 | 0.0691 |
| B | MLP | 1681 | 826 | 0.4976 | 0.4809 | 0.7500 | 0.0982 |
| B | Midpoint_Ridge | 1681 | 826 | 0.5105 | 0.4954 | 0.7528 | 0.0914 |
| B | Positive_MLP | 1681 | 826 | 0.4974 | 0.4766 | 0.7501 | 0.0980 |
| B | Random_Frozen_Ridge | 1681 | 826 | 0.5018 | 0.4829 | 0.7398 | 0.1226 |
| B | Regularized_MLP | 1681 | 826 | 0.4877 | 0.4742 | 0.7432 | 0.1144 |
| B | Virtual_Attention | 1681 | 826 | 0.3205 | 0.3095 | 0.5085 | 0.5854 |
| C | Frozen_Linear | 1681 | 826 | 0.3042 | 0.2996 | 0.4490 | 0.6768 |
| C | Frozen_Ridge | 1681 | 826 | 0.3047 | 0.3002 | 0.4491 | 0.6767 |
| C | Gated_Physics | 1681 | 826 | 0.2561 | 0.2480 | 0.4003 | 0.7431 |
| C | Global_Ridge | 1681 | 826 | 0.3061 | 0.2996 | 0.4511 | 0.6737 |
| C | Local_Ridge | 1681 | 826 | 0.3080 | 0.3018 | 0.4531 | 0.6708 |
| C | MLP | 1681 | 826 | 0.3084 | 0.3052 | 0.4595 | 0.6614 |
| C | Midpoint_Ridge | 1681 | 826 | 0.3039 | 0.2991 | 0.4500 | 0.6753 |
| C | Positive_MLP | 1681 | 826 | 0.2898 | 0.2889 | 0.4436 | 0.6846 |
| C | Random_Frozen_Ridge | 1681 | 826 | 0.3101 | 0.3020 | 0.4540 | 0.6695 |
| C | Regularized_MLP | 1681 | 826 | 0.2835 | 0.2824 | 0.4318 | 0.7010 |
| C | Virtual_Attention | 1681 | 826 | 0.2558 | 0.2574 | 0.3882 | 0.7584 |

Every scaler/PCA is fitted only in the current training partition. MLP epochs use an inner training-group holdout and a fresh all-outer-training refit. Random_Frozen_Ridge uses a random **frozen** graph encoder; it is not a fully trained network from scratch. N1 uses endpoint embeddings; N2 also conditions on explicit edge length and a learned nonchemical midpoint query over real host-node embeddings. No elemental embedding is invented for X.

## Corrected geometry sensitivity

| task | model_id | mae_eV | group_balanced_mae_eV |
|---|---|---|---|
| B | RF_radius_v2_fixed | 0.2493 | 0.2527 |
| B | XGB_radius_v2_fixed | 0.2785 | 0.2735 |
| C | RF_radius_v2_fixed | 0.2315 | 0.2340 |
| C | XGB_radius_v2_fixed | 0.2560 | 0.2535 |

v 1 covalent clearance was restricted to the raw-distance candidate sphere. A separate globally certified radius-adjusted search changes four DFT paths (maximum 0.054432Å), none of the 48 cathode paths with an admitted segment. The original independent proxy remains documented, all original outputs remain intact, and radius-v 2 fixed-control sensitivities do not reselect models using outer outcomes.

The separate Task D peak-geometry comparison is retrospective; see `XGBoost/TaskD/model_comparison.csv`. It requires the completed target DFT calculation and cannot improve a deployable pre-NEB feature matrix.
