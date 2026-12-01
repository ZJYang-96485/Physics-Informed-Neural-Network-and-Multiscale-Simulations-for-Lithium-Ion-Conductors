# Checkpoint 20A-XGB — error and data-limit diagnosis

**Scope confirmed by the user:** prepare the next controlled training checkpoint. No new estimator is fitted, no hyperparameters are selected from new outer predictions, and no improvement is claimed. Existing CP19 scores are reproduced from saved predictions; new experiment rows are explicitly `planned_not_trained` with missing scores.

## What the saved errors establish

Primary nested LOGO MAE is0.29489 eV against median0.29286 eV; equal-group MAE is0.26986 against0.26701 eV. Three-fold MAE0.28486 against0.28583 eV does not establish superiority when LOGO fails. No fresh external test has been created by reusing previously inspected outer groups.

| model_id | subset | n_paths | mae_eV | rmse_eV | bias_eV |
| --- | --- | --- | --- | --- | --- |
| M0 | all | 61 | 0.2929 | 0.4149 | 0.0946 |
| M0 | target>=1eV | 7 | 0.9884 | 1.0575 | 0.9884 |
| M0 | C01_only | 32 | 0.3332 | 0.5029 | 0.1637 |
| M0 | score_excluding_C01 | 29 | 0.2483 | 0.2881 | 0.0183 |
| M9 | all | 61 | 0.2946 | 0.3998 | 0.0080 |
| M9 | target>=1eV | 7 | 0.8144 | 0.9150 | 0.8144 |
| M9 | C01_only | 32 | 0.3149 | 0.4674 | 0.0828 |
| M9 | score_excluding_C01 | 29 | 0.2722 | 0.3086 | -0.0746 |
| XGB_nested_selection | all | 61 | 0.2949 | 0.4036 | 0.0331 |
| XGB_nested_selection | target>=1eV | 7 | 0.8678 | 0.9582 | 0.8678 |
| XGB_nested_selection | C01_only | 32 | 0.3217 | 0.4797 | 0.1074 |
| XGB_nested_selection | score_excluding_C01 | 29 | 0.2654 | 0.2979 | -0.0490 |

Seven paths have reported barriers >=1eV; nested LOGO MAE there is0.86782eV. This threshold is a post-target error diagnostic, never an input or filtering rule. The largest error remains source476: actual2.308eV versus prediction0.572eV. No high-barrier record is removed. “Score excluding C01” re-averages saved predictions; it is not a model retrained without C01.

## Group dominance and chemical confounding

C01 has32/61 paths (52.5%). Equal-group training weights are w_i=N/(G*n_g), normalized to mean1; each current group totals6.1. C01 paths get0.190625 each while the singleton gets6.1. Kish effective weight count is26.56, a weight-dispersion diagnostic rather than 26.56 independent materials. Equal-group weights align training with group-balanced evaluation but amplify small-group uncertainty. Li has28 paths in four groups; Na has33 in seven groups, with a shared dominant group. Ion/source/framework effects are confounded.

## Collisions and numerical integrity

The beta-NaVP2O7 pair110/488 has labels0.17/0.25eV and remains indistinguishable in every proposed block. Endpoint differences at1e-16 initially produced signed zero differences; derived magnitudes below1e-10 are now normalized to zero, with original values retained in the geometry audit. These numerical differences cannot become path identifiers. Original targets and source features are untouched. A single constant prediction for the pair has at least0.08eV summed absolute error (about0.00131eV over61 paths), far too small to explain the overall0.295eV MAE alone. Rounded collision diagnostics are not universal error-floor proofs.

## Geometry and protocol limitations

The35 candidate columns include the frozen12 and23 newly calculated endpoint/host descriptors. Stable-site scalars are complete on B. Endpoint deltas compare configurations in their own cells; cell strain can contribute, so they do not isolate a local migration mechanism. Direction and straight-line clearance are available on48/61 paths (78.7%); thirteen are missing because endpoint cells differ or shortest images tie. A certified singular-value image bound computes point-to-segment clearance exactly for the declared straight-line proxy; it is not the actual transition-state bottleneck. Missing directional values are retained and future imputation is inside training folds.

Full DFT protocol metadata is absent from the original619 source. Its XC labels are545 GGA,45 GGA+U,19 SCAN and10 LDA. Source settings, U values, magnetic ordering and barrier direction convention cannot be reconstructed from these labels alone. The new154-path reference also lacks detailed calculation metadata in its distributed JSON. [Devi2022](https://doi.org/10.1038/s41524-022-00837-0) supports protocol sensitivity; it does not authorize a universal numerical correction of these labels.

## Model-addressable versus data-addressable issues

Training objectives, equal-group weighting, modest depth, endpoint descriptors, constrained interactions and cross-fitted residuals can be investigated with current data. They cannot supply missing source settings, verify unresolved label attribution, add independent cathode families, determine vacancy concentration or recover a missing path saddle. Robust loss can downweight high residuals during fitting but cannot certify a record as bad. More paths from C01 do not replace new framework/paper units.
