# Checkpoint 22I — AIGINN Task B prospective screening

AIGINN here is the existing IonPath-ALIGNN frozen bulk encoder with its fold-selected Path_MLP readout: 32 saved graph PCs plus edge length, minimum-image length and segment covalent clearance. The saved head has not been retrained, and the original ALIGNN backbone is frozen. CP22D encode_request, physical_frame and predict_features are reused. The byte-identical encoder helper is relocated only so its runtime caches stay inside CP22I; no previous code or model is edited.

| candidate_id   | family   |   mean_prediction_eV |   seed_SD_eV |   minimum_eV |   maximum_eV |
|:---------------|:---------|---------------------:|-------------:|-------------:|-------------:|
| CP22I_P08      | AIGINN   |               0.5345 |       0.0164 |       0.5233 |       0.5533 |
| CP22I_P16      | AIGINN   |               0.9794 |       0.0364 |       0.9469 |       1.0188 |
| CP22I_P18      | AIGINN   |               0.9729 |       0.0367 |       0.9409 |       1.0130 |
| CP22I_P25      | AIGINN   |               0.9328 |       0.0347 |       0.9094 |       0.9727 |

These are direct original-DFT sampled-profile energy-range predictions in eV, from seeds 22041/22042/22043 of outer fold 2. Exact weights and source IDs are in [lineage verification](fold_model_lineage_verification.csv); all [per-seed predictions](prospective_predictions_per_seed.csv) are retained. Sample SD uses ddof=1. Negative values would remain unmodified and be flagged as model failures; none occurred. There is no post-hoc correction from the two known targets.

All four remain **conditional** because unrelaxed proposed defect endpoints differ from source DFT-workflow input provenance. The low-range ordering is exploratory; differences between 0→16 and 0→18 are much smaller than their seed spreads and known candidate-specific errors. No Task C or estimated/mismatched BVSE preconditioner is used. These outputs are not directional barriers, synthetic DFT labels, rates, diffusivities or mobility estimates. The model remains a research aid for acquisition, not a synthesis or stability certificate.
