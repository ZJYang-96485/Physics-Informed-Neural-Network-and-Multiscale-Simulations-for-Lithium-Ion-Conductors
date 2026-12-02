# Model comparison

Every row below uses the same primary61 paths and the stated outer validation. Groups are evaluation units, not an inferred count of physical mechanisms. No seed or model was chosen from these outer scores. `Model_Comparison_v1.csv` includes threefold results and full precision. All target-high records remain.

| protocol | model_id | n_paths | n_groups | mae_eV | group_balanced_mae_eV | rmse_eV | r2 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A_historical | BalancedMedian | 61 | 10 | 0.3137 | 0.3148 | 0.4242 | -0.1478 |
| A_historical | GP | 61 | 10 | 0.2949 | 0.2617 | 0.3713 | 0.1206 |
| A_historical | Median | 61 | 10 | 0.2929 | 0.2670 | 0.4149 | -0.0981 |
| A_historical | Nested_selected | 61 | 10 | 0.2934 | 0.2735 | 0.4039 | -0.0404 |
| A_historical | Ridge | 61 | 10 | 0.2851 | 0.2496 | 0.3784 | 0.0867 |
| A_historical | X0_CP19_fixed | 61 | 10 | 0.2862 | 0.2480 | 0.3977 | -0.0089 |
| B_source_paper | BalancedMedian | 61 | 12 | 0.2968 | 0.2621 | 0.4294 | -0.1760 |
| B_source_paper | GP | 61 | 12 | 0.3035 | 0.2747 | 0.3773 | 0.0920 |
| B_source_paper | Median | 61 | 12 | 0.2929 | 0.2500 | 0.4151 | -0.0990 |
| B_source_paper | Nested_selected | 61 | 12 | 0.3055 | 0.2798 | 0.4174 | -0.1114 |
| B_source_paper | Ridge | 61 | 12 | 0.2896 | 0.2729 | 0.3840 | 0.0595 |
| B_source_paper | X0_CP19_fixed | 61 | 12 | 0.2874 | 0.2447 | 0.3983 | -0.0117 |
| C_framework | BalancedMedian | 61 | 23 | 0.2838 | 0.2594 | 0.4252 | -0.1533 |
| C_framework | GP | 61 | 23 | 0.2883 | 0.2753 | 0.3781 | 0.0882 |
| C_framework | Median | 61 | 23 | 0.2935 | 0.2759 | 0.4146 | -0.0963 |
| C_framework | Nested_selected | 61 | 23 | 0.2960 | 0.2945 | 0.4121 | -0.0832 |
| C_framework | Ridge | 61 | 23 | 0.2628 | 0.2784 | 0.3644 | 0.1528 |
| C_framework | X0_CP19_fixed | 61 | 23 | 0.2765 | 0.2737 | 0.3792 | 0.0830 |
| D_conservative | BalancedMedian | 61 | 4 | 0.3040 | 0.3325 | 0.4190 | -0.1197 |
| D_conservative | GP | 61 | 4 | 0.2823 | 0.2746 | 0.3910 | 0.0248 |
| D_conservative | Median | 61 | 4 | 0.2901 | 0.2933 | 0.4125 | -0.0852 |
| D_conservative | Nested_selected | 61 | 4 | 0.2979 | 0.3118 | 0.4044 | -0.0432 |
| D_conservative | Ridge | 61 | 4 | 0.3035 | 0.2600 | 0.3930 | 0.0151 |
| D_conservative | X0_CP19_fixed | 61 | 4 | 0.2905 | 0.2963 | 0.4049 | -0.0456 |
| A_historical | Embedding_XGB | 61 | 10 | 0.2945 | 0.2706 | 0.4187 | -0.1183 |
| A_historical | Ensemble_inner_alpha | 61 | 10 | 0.2951 | 0.2860 | 0.3963 | -0.0017 |
| A_historical | Hybrid_XGB | 61 | 10 | 0.2916 | 0.2551 | 0.3942 | 0.0087 |
| A_historical | MPT_frozen_probe | 61 | 10 | 0.3145 | 0.2841 | 0.4193 | -0.1214 |
| A_historical | Physical_X2 | 61 | 10 | 0.2897 | 0.2542 | 0.3934 | 0.0128 |
| B_source_paper | Embedding_XGB | 61 | 12 | 0.3012 | 0.2760 | 0.4247 | -0.1503 |
| B_source_paper | Ensemble_inner_alpha | 61 | 12 | 0.2950 | 0.2661 | 0.3949 | 0.0054 |
| B_source_paper | Hybrid_XGB | 61 | 12 | 0.2921 | 0.2554 | 0.3970 | -0.0054 |
| B_source_paper | MPT_frozen_probe | 61 | 12 | 0.3166 | 0.2778 | 0.4182 | -0.1157 |
| B_source_paper | Physical_X2 | 61 | 12 | 0.2894 | 0.2412 | 0.3920 | 0.0197 |
| C_framework | Embedding_XGB | 61 | 23 | 0.3123 | 0.3142 | 0.4234 | -0.1433 |
| C_framework | Ensemble_inner_alpha | 61 | 23 | 0.3080 | 0.2907 | 0.4297 | -0.1778 |
| C_framework | Hybrid_XGB | 61 | 23 | 0.2778 | 0.2746 | 0.3917 | 0.0215 |
| C_framework | MPT_frozen_probe | 61 | 23 | 0.3674 | 0.3182 | 0.5577 | -0.9841 |
| C_framework | Physical_X2 | 61 | 23 | 0.2800 | 0.2717 | 0.3924 | 0.0181 |
| D_conservative | Embedding_XGB | 61 | 4 | 0.2988 | 0.3157 | 0.4015 | -0.0280 |
| D_conservative | Ensemble_inner_alpha | 61 | 4 | 0.2994 | 0.2770 | 0.3938 | 0.0109 |
| D_conservative | Hybrid_XGB | 61 | 4 | 0.2937 | 0.3108 | 0.4023 | -0.0322 |
| D_conservative | MPT_frozen_probe | 61 | 4 | 0.3120 | 0.2695 | 0.3995 | -0.0181 |
| D_conservative | Physical_X2 | 61 | 4 | 0.3021 | 0.3335 | 0.4128 | -0.0868 |


## What can be concluded

Nested XGBoost does not improve the historical median:0.2934 vs0.2929eV pooled MAE,0.2735 vs0.2670eV equal-group MAE. Paper LOGO is also worse than median; coordinate-framework LOGO has0.2960 vs0.2935eV and worse equal-group error. Threefold-only gains are insufficient. Fixed X1 helps historical pooled/group MAE but does not consistently beat references across protocols, and it was not selected as a winner using outer results.

The standalone neural entry is the published bulk encoder plus a fixed-PCA/Ridge barrier readout. It is not a supervised reproduction of MODEL-3/4. Embedding-only XGB and simple ensemble do not consistently outperform physical X2. Hybrid fusion slightly improves coordinate-framework pooled MAE0.2778 vs0.2800eV but worsens its equal-group error0.2746 vs0.2717eV; historical and paper pooled errors are worse. This is insufficient to promote fusion.

All-training inner selection produces standalone recipe **X1_group_weighted**. That estimator is an exploratory61-record refit, not an OOF model and not an automatic replacement for CP19. The final ensemble's all-training inner alpha is0, so its numerical prediction equals its fixed-X2 component. Keep the independent neural probe for diagnostics, not as a validated added predictor.

## Historical benchmark and uncertainty

Saved CP19 LOGO MAEs0.2929 median,0.2949 nested and0.3224 Ridge are replayed separately in `Tests/CP19_historical_replay.json`. A new fixed configuration, newly nested selection, and a final all-data fit are different estimators/procedures. The present Ridge control uses the present12-input preprocessing; its historical LOGO0.2851 is not an exact replay of old Ridge_M2. Original CP19 threefold native predictions replay exactly; no historical estimator is overwritten.

GP conditional SD is0.138–0.411eV in historical LOGO, conditional on its fixed kernel/noise choices. Selected-XGB group-deletion spread is0.016–0.075eV, far smaller than typical residual errors; it measures conditional model instability and omits label/physics uncertainty. Seeds404/405/406 for the fixed CP19 recipe yield historical MAEs0.2862/0.2846/0.2842; X2 yields0.2897/0.2888/0.2893. No seed is selected. The neural backbone is frozen and deterministic; no supervised neural multi-seed uncertainty experiment was performed. No displayed spread, SD or disagreement is a calibrated prediction interval.

The44-path ordered experiment is reported separately in `Hybrid/hybrid_model_comparison.csv`, with matched44-path endpoint controls. Ordered features improve some historical/paper comparisons but degrade the framework-held-out Ridge probe. Population filtering prevents comparison of those scores with the61-path headline. No architecture is promoted based on this sensitivity.
