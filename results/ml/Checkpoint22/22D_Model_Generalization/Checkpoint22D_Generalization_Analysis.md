# Checkpoint 22D — Generalization and uncertainty

## Validation and evidence level

Five outer folds preserve all 826 original coordinate-equivalence groups. A target-blind hash assignment and all three-fold inner memberships were frozen before fitting. Three stochastic seeds share exactly the same records/folds. Recipe/readout/ensemble selection and all transforms use training partitions only. This is a new source-domain resampling experiment on previously studied data, **not an untouched external test**.

“Unseen structure” means held out from migration-head training under the coordinate blocking contract. Overlap between LiTraj structures and the published bulk encoder's original pretraining corpus is not independently quantified here. No migration-target backbone updates occur, but the experiment cannot claim complete absence of prior structural exposure in bulk pretraining.

| investigation | status | definition |
|---|---|---|
| composition-family holdout | executed | three largest explicit host-element sets,frozen without targets;whole touching coordinate groups purged |
| host-framework-family holdout | unavailable beyond exact826blocking groups | no verified framework-topology family labels;spacegroup/element similarity is not structural identity |
| structural environment | executed bounded strata | two spacegroup-derived crystal systems and one predefined endpoint coordination stratum;not claimed to exhaust environments |
| high-barrier extrapolation | executed deliberate stress | target>=2eV held out,all touching coordinate groups purged;not representative CV |
| external source/protocol | unavailable | LiTraj is one PBE source;published train/test is not independent protocol or paper |
| Li versus Na | TaskA descriptive only | LiTrajB/C containLi only;TaskA61records,4components cannot validateNa transfer |
| experimental cathode performance | unavailable | no accepted atomic-particle-electrode tuple,kinetic closure or experimental conductivity target |

| split_id | train_paths | test_paths | train_groups | test_groups | purged_paths |
|---|---|---|---|---|---|
| host_elements_Co-Mn-O | 1669 | 12 | 814 | 12 | 0 |
| host_elements_Cr-O-Ti | 1670 | 11 | 817 | 9 | 0 |
| host_elements_Ag-F | 1672 | 9 | 818 | 8 | 0 |
| crystal_system_monoclinic | 999 | 650 | 486 | 340 | 32 |
| crystal_system_triclinic | 950 | 711 | 494 | 332 | 20 |
| environment_mean_CN_4to6 | 487 | 1084 | 236 | 590 | 110 |
| high_barrier_ge2eV | 1389 | 139 | 725 | 101 | 153 |

All target-defined high-barrier stress labels≥2 eV are held out and all touching coordinate groups are purged; training labels are<2 eV. It is deliberately difficult extrapolation, not a representative CV score. Actual target distributions and high-barrier subgroup errors remain visible. Host-element sets, crystal systems and coordination bins are literal analysis strata, not invented framework-topology identities.

## Hard structures and bias

| task | model_id | evaluation_group | formulas | MAE_eV | n_paths | target_max_eV |
|---|---|---|---|---|---|---|
| B | AIGINN_selected | parent_equivalence_4d51520d1b5f | LiSi2N3 | 2.4561 | 2 | 6.6726 |
| B | XGB_selected | parent_equivalence_4d51520d1b5f | LiSi2N3 | 2.3245 | 2 | 6.6726 |
| B | AIGINN_selected | parent_equivalence_c1cd22507626 | Li3V2(CO5)2 | 2.1009 | 1 | 2.9574 |
| B | AIGINN_selected | parent_equivalence_d90c87e379e0 | LiGaO2 | 2.0937 | 2 | 6.2357 |
| B | XGB_selected | parent_equivalence_d90c87e379e0 | LiGaO2 | 2.0226 | 2 | 6.2357 |
| C | XGB_selected | parent_equivalence_4d51520d1b5f | LiSi2N3 | 2.0140 | 2 | 6.6726 |
| C | XGB_selected | parent_equivalence_d90c87e379e0 | LiGaO2 | 1.9987 | 2 | 6.2357 |
| B | XGB_selected | parent_equivalence_ab8616f94dcf | LiCu3(SiO3)2 | 1.9033 | 1 | 3.2860 |
| C | AIGINN_selected | parent_equivalence_0427ee9dc882 | Li4AlCr3O8 | 1.8074 | 1 | 2.1591 |
| B | AIGINN_selected | parent_equivalence_9b10a2dc1cab | Li6Br3N | 1.7705 | 1 | 1.6924 |
| B | AIGINN_selected | parent_equivalence_76ebc3455579 | LiFe(CO3)2 | 1.7667 | 1 | 3.2507 |
| C | XGB_selected | parent_equivalence_f720ef681f7f | LiNbFeO4 | 1.7325 | 1 | 0.6232 |

`family_error_analysis.csv` retains every family and seed;`generalization_stress_metrics.csv` retains every fixed-model split. Large maximum-group errors, high-barrier bias and rare environments are more relevant to candidate screening risk than a small pooled-MAE change. These groups identify verification priorities, not automatically unfavorable or unsynthesizable materials.

| task | model_id | n_paths | n_groups | group_balanced_mae_eV | mean_bias_eV |
|---|---|---|---|---|---|
| B | GP | 139 | 101 | 1.2438 | -1.2589 |
| B | Gated_Physics | 139 | 101 | 1.5183 | -1.5340 |
| B | Path_MLP | 139 | 101 | 1.4392 | -1.4636 |
| B | XGB_sym_pseudo | 139 | 101 | 1.2672 | -1.2870 |
| C | GP | 139 | 101 | 1.3665 | -1.3718 |
| C | Gated_Physics | 139 | 101 | 1.1279 | -1.1588 |
| C | Path_MLP | 139 | 101 | 0.9631 | -0.9207 |
| C | XGB_sym_depth3 | 139 | 101 | 1.2084 | -1.2316 |

In the prescribed single-seed Task C high-barrier stress, PathMLP has roughly 0.96 eV equal-group MAE versus 1.37 eV for GP. This conditional advantage is useful evidence for difficult environments, but the target-defined shift and one seed do not establish reliable overall superiority or experimental extrapolation.

## Calibration

| task | model_id | seeds | mean_prediction_seed_SD_eV | maximum_prediction_seed_SD_eV |
|---|---|---|---|---|
| B | AIGINN_selected | 3 | 0.0399 | 0.4474 |
| B | GP | 3 | 0.0000 | 0.0000 |
| B | Inner_selected_ensemble | 3 | 0.0306 | 0.8389 |
| B | RF | 3 | 0.0206 | 0.1690 |
| B | XGB_selected | 3 | 0.0286 | 0.8389 |
| C | AIGINN_selected | 3 | 0.0407 | 0.4684 |
| C | GP | 3 | 0.0000 | 0.0000 |
| C | Inner_selected_ensemble | 3 | 0.0268 | 0.5273 |
| C | RF | 3 | 0.0190 | 0.1611 |
| C | XGB_selected | 3 | 0.0265 | 0.7221 |

The table above quantifies algorithmic seed sensitivity on identical held-out records. It is not a confidence interval and does not change the selected models.

| task | method | nominal_coverage | row_coverage | whole_group_coverage | mean_width_eV |
|---|---|---|---|---|---|
| B | full-training GP mean +/-1.96conditionalSD | 0.9500 | 0.9167 | 0.8692 | 1.1989 |
| B | proper-train GP + group-max split-conformal | 0.9000 | 0.9423 | 0.9007 | 1.4811 |
| C | full-training GP mean +/-1.96conditionalSD | 0.9500 | 0.9256 | 0.8862 | 1.1989 |
| C | proper-train GP + group-max split-conformal | 0.9000 | 0.9506 | 0.9116 | 1.4611 |

The fixed GP mean±1.96 conditionalSD control has a row-level nominal 95% reference. A separate GP is fitted on proper-training groups only; calibration groups set the 90% finite-sample order statistic of group-maximum absolute residuals. No calibration label enters fitting or recipe selection for that model. Identical seed-isolated fixed-GP interval copies are counted once in the combined table; all original job copies remain preserved.

The[split-conformal principle](https://doi.org/10.1080/01621459.2017.1307116)requires exchangeability. Using one score per entire structure group respects within-group dependence, but exchangeability under new chemistry/source/protocol is not established. Neither these intervals nor paired group bootstraps imply independent experimental-specimen uncertainty. Seed spread and model disagreement remain explicitly uncalibrated.

The calibrated intervals average roughly 1.46–1.48 eV in width. This limits confident discrimination of small candidate differences even when the best point predictor has a much smaller mean absolute error. Interval coverage alone does not make material rankings design qualified.
