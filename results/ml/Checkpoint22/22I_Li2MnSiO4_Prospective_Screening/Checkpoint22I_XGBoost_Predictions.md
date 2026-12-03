# Checkpoint 22I — XGBoost Task B prospective screening

The selected original depth-3 tree models use 26 saved symmetric/compositional/geometric inputs, including nominal Li density, volume per atom, host statistics/fractions, local coordination, Voronoi, segment clearance and persistent-topology proxies. The exact adapter and saved feature names are retained; no new feature, imputation or tuning is introduced.

| candidate_id   | family   |   mean_prediction_eV |   seed_SD_eV |   minimum_eV |   maximum_eV |
|:---------------|:---------|---------------------:|-------------:|-------------:|-------------:|
| CP22I_P08      | XGBoost  |               0.5195 |       0.0141 |       0.5064 |       0.5344 |
| CP22I_P16      | XGBoost  |               1.2148 |       0.0631 |       1.1588 |       1.2831 |
| CP22I_P18      | XGBoost  |               1.2092 |       0.0561 |       1.1678 |       1.2731 |
| CP22I_P25      | XGBoost  |               1.1639 |       0.0798 |       1.0832 |       1.2428 |

These are direct original-DFT sampled-profile energy-range predictions in eV, from seeds 22041/22042/22043 of outer fold 2. Exact weights and source IDs are in [lineage verification](fold_model_lineage_verification.csv); all [per-seed predictions](prospective_predictions_per_seed.csv) are retained. Sample SD uses ddof=1. Negative values would remain unmodified and be flagged as model failures; none occurred. There is no post-hoc correction from the two known targets.

All four remain **conditional** because unrelaxed proposed defect endpoints differ from source DFT-workflow input provenance. The low-range ordering is exploratory; differences between 0→16 and 0→18 are much smaller than their seed spreads and known candidate-specific errors. No Task C or estimated/mismatched BVSE preconditioner is used. These outputs are not directional barriers, synthetic DFT labels, rates, diffusivities or mobility estimates. The model remains a research aid for acquisition, not a synthesis or stability certificate.
