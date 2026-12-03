# Checkpoint 22I — Agreement, seed stability and known-path limitations

| candidate_id   |   AIGINN |   XGBoost |   XGB_minus_AIGINN_eV |   absolute_disagreement_eV |
|:---------------|---------:|----------:|----------------------:|---------------------------:|
| CP22I_P08      |   0.5345 |    0.5195 |               -0.0149 |                     0.0149 |
| CP22I_P16      |   0.9794 |    1.2148 |                0.2353 |                     0.2353 |
| CP22I_P18      |   0.9729 |    1.2092 |                0.2362 |                     0.2362 |
| CP22I_P25      |   0.9328 |    1.1639 |                0.2311 |                     0.2311 |

The short path shows about 0.015 eV disagreement, while the longer paths show about 0.23–0.24 eV. This identifies a useful DFT-discrimination question between the existing representations, not a calibrated error estimate. All raw seed-paired differences remain in [the per-seed table](model_disagreement_per_seed.csv).

Seed ranges are compared with each model family's training-only selected-model inner-OOF median absolute error: about 0.185 eV for XGBoost and 0.199 eV for AIGINN. None crosses this prespecified heuristic flag. This does not demonstrate precision: only three stochastic fits share data, transforms and a frozen backbone. [Seed stability](prediction_seed_stability.csv) is not a confidence interval. The final [eligibility table](prediction_eligibility_registry.csv) retains provenance limits for every candidate.

The known 4→6 target is underestimated by approximately 0.242 eV in the XGBoost mean and 0.138 eV in the AIGINN mean, despite small seed spreads. Agreement on 0→8 therefore does not certify accuracy. [Distances to the two known input environments](candidate_to_known_environment_similarity.csv) use only cached physical/graph inputs, never their labels for threshold selection or correction. Broad transferability and relaxed-endpoint sensitivity remain unresolved.
