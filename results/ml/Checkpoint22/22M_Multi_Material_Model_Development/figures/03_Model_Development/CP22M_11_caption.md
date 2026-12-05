**Paired-fidelity strategies.** The same XGBoost family and outer records compare four fidelity strategies. The two-stage model predicts BVSE from structure and fits a correction using training-only cross-fitted low-fidelity outputs.

Observed BVSE requires an original independent low-fidelity query; the two-stage model does not. Paired bootstrap comparisons determine whether improvements are resolved.

Sources: model_metrics.csv, multi_fidelity_paired_comparisons.csv. Model version: CP22M_v1.
