# Checkpoint 22I — Training-only feature and latent support

The [domain policy](domain_policy_v1.json) was frozen before prospective predictions. Training-only min/max, nine quantiles, medians, IQRs, missingness and standardized deviations are reported for every required feature in [the feature comparison](feature_domain_comparison.csv). All four have zero missing required values and zero feature-range exceedances. Training Pearson/Spearman correlations with |r|≥0.9 are retained in [the correlation diagnostic](training_feature_correlations.csv); no features or weights are changed.

Nearest-neighbor distances use Euclidean RMS after fold-training median/IQR scaling, with SD fallback for zero IQR and a separate constant-feature check. Thirty deterministic group resamples use 80% of training groups as references and the disjoint remainder as queries. Distances receive equal query-group and repeat weight; q95/q99 thresholds never use the held-out parent or its targets. Scaling stays fixed from all outer-training inputs, so this is a support diagnostic rather than a cross-validation accuracy score. Exact per-repeat diagnostics are [retained](training_group_domain_resampling.csv).

| candidate_id   |   seed |   distance |   training_group_q95 |   ratio_to_q95 | domain_status            |
|:---------------|-------:|-----------:|---------------------:|---------------:|:-------------------------|
| CP22I_P08      |  22041 |     0.1844 |               0.7879 |         0.2340 | Within training envelope |
| CP22I_P16      |  22041 |     0.4102 |               0.7879 |         0.5207 | Within training envelope |
| CP22I_P18      |  22041 |     0.4036 |               0.7879 |         0.5122 | Within training envelope |
| CP22I_P25      |  22041 |     0.3810 |               0.7879 |         0.4836 | Within training envelope |
| CP22I_P08      |  22042 |     0.1844 |               0.7879 |         0.2340 | Within training envelope |
| CP22I_P16      |  22042 |     0.4102 |               0.7879 |         0.5207 | Within training envelope |
| CP22I_P18      |  22042 |     0.4036 |               0.7879 |         0.5122 | Within training envelope |
| CP22I_P25      |  22042 |     0.3810 |               0.7879 |         0.4836 | Within training envelope |
| CP22I_P08      |  22043 |     0.1844 |               0.7879 |         0.2340 | Within training envelope |
| CP22I_P16      |  22043 |     0.4102 |               0.7879 |         0.5207 | Within training envelope |
| CP22I_P18      |  22043 |     0.4036 |               0.7879 |         0.5122 | Within training envelope |
| CP22I_P25      |  22043 |     0.3810 |               0.7879 |         0.4836 | Within training envelope |

The [AIGINN comparison](AIGINN_latent_domain_comparison.csv) separately audits 256-dimensional global means/differences, moving-ion local means/differences, saved fold-specific graph-PC plus physical representations, and saved readout penultimate activations. [Coordinate distributions](AIGINN_embedding_coordinate_domain.csv) preserve training quantiles and each candidate's 1,024 embedding values; [block summaries](AIGINN_embedding_distribution_summary.csv) quantify global/local support. No new latent model is fitted. All multivariate comparisons lie within the registered numerical q95 envelope. Different seeds share the original frozen backbone/PCA and have different saved readout activations; their changes are recorded rather than called independent structural evidence. [Pairwise representation differences](candidate_representation_separability.csv) show why near-identical global endpoints do not alone identify the periodic path.

[Structural comparisons](structural_domain_comparison.csv) quantify atom count, cell volume, mobile-ion concentration, volume per atom and endpoint coordination from 2,650 actual training endpoint records. All eight candidate endpoints are unrelaxed parent-derived configurations; the training inputs are source DFT-workflow endpoints. Independent defect-basin/force/magnetic acceptance is not established for all training records and is not inferred. Zero matched endpoint-preparation protocols or accepted candidate basins are available. No hypothetical relaxation displacement or energy correction is manufactured. See [provenance comparison](endpoint_provenance_comparison.json).

Therefore every model/candidate is **conditional screening only**, even with complete features and numerical support. The envelopes do not exclude finer chemical/protocol shifts or guarantee error bounds. Required-input or structural failures would be no-go; none is hidden by imputation. No relaxation mismatch is cured by a successful software call.
