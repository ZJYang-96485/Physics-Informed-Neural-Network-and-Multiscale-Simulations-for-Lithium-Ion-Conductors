# Checkpoint 19 figure captions

**Figure 1.** Reported DFT barriers in exploratory A and primary B. All original labels, including the 2.308 eV record, are retained. Paths are not independent materials.

Sources: checkpoint19_modeling_dataset.csv

**Figure 2.** Primary B ion distributions. Jitter is for display only (seed 404). Ion identity is confounded with framework and publication; this comparison is descriptive.

Sources: checkpoint19_modeling_dataset.csv

**Figure 3.** All 10 framework/paper connected units in B. Black ticks mark within-group medians. C01 contributes 32/61 paths (52.5%); a connected unit is not necessarily one crystal framework.

Sources: checkpoint19_modeling_dataset.csv

**Figure 4.** Descriptive full-B rank correlations among final feature definitions. This matrix was not used to select features; M9 filtering is recalculated inside each training split.

Sources: checkpoint19_modeling_dataset.csv, checkpoint19_final_feature_manifest.csv

**Figure 5.** Three new initial-site descriptors against the target. Anion-shell Q₄ and radial distortion use the complete shell tied with the sixth neighbor; point Voronoi volume is geometric, not ionic free volume. Associations do not establish causation.

Sources: checkpoint19_modeling_dataset.csv

**Figure 6.** Highest rank-correlated pairs in the audited candidate pool and actual feature counts selected using outer training data only. Full-B correlations are descriptive. Selected sets may differ by fold.

Sources: checkpoint19_feature_redundancy_audit.csv, checkpoint19_outer_selection_manifest.csv

**Figure 7.** Nested selection procedure predictions for all 61 primary paths. Each point is held out from fitting and selection. The final full-B estimator is a separate fit; these are not its training predictions.

Sources: checkpoint19_oof_predictions.csv

**Figure 8.** Primary B threefold results. M0–M7 are preserved CP16 reference predictions, M8/M9 use fixed P0, Ridge uses M2, and nested selection chooses from 12 configurations using training groups only. Dashed lines are training-fold median performance.

Sources: checkpoint19_model_comparison.csv

**Figure 9.** Primary B LOGO results. M0–M7 are preserved CP16 reference predictions, M8/M9 use fixed P0, Ridge uses M2, and nested selection chooses from 12 configurations using training groups only. Dashed lines are training-fold median performance.

Sources: checkpoint19_model_comparison.csv

**Figure 10.** Each LOGO connected group receives equal weight in group-balanced MAE. Aggregate nested MAE is 0.270 eV versus 0.267 eV for the median. C01 dominates pooled path counts but is one of ten group terms.

Sources: checkpoint19_group_error_summary.csv

**Figure 11.** Positive residuals indicate underprediction. High barriers remain in the analysis; errors are not removed as statistical outliers. Li/Na differences are confounded by source/framework coverage.

Sources: checkpoint19_oof_predictions.csv

**Figure 12.** Gain describes the final full-B fit. Permutation averages diagnostics over folds where the feature was selected; 40 shuffles per fold may break chemical correlations and are not physical interventions. These diagnostics were not used for model selection.

Sources: checkpoint19_final_gain_importance.csv, checkpoint19_permutation_importance.csv

**Figure 13.** Exact native XGBoost contributions for 61 training records explain the final estimator, not generalization. Native additivity and an independent 80-stump algebraic check passed. Correlated features and cover-weight assumptions limit physical interpretation.

Sources: checkpoint19_final_model_shap_values.csv, checkpoint19_diagnostics_summary.json

**Figure 14.** Fixed-P0 feature-set comparisons relative to M2; negative values mean lower MAE. M9 changes several descriptors and the hop definition jointly. Differences are not isolated causal effects of one descriptor.

Sources: checkpoint19_model_comparison.csv

**Figure 15.** Prespecified population sensitivity. A adds ten provisional-role Li paths; B-sensitivity removes the unresolved β-NaVP₂O₇ attribution pair together. Each population has its own training-fold median and training-only nested selection.

Sources: checkpoint19_model_comparison.csv

**Figure 16.** Three-fold outer-held-out diagnostics use training-only scales, ranges and a 95th-percentile cross-group nearest-distance heuristic. All test connected families are unseen in training by construction. These checks are warnings, not calibrated uncertainty or proof of material compatibility.

Sources: checkpoint19_heldout_domain_diagnostics.csv
