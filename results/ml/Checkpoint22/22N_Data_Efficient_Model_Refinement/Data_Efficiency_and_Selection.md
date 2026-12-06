# Group-budget experiments



|   fraction |   AIGINN |     GP |   XGBoost |
|-----------:|---------:|-------:|----------:|
|     0.2000 |   0.2862 | 0.2650 |    0.2812 |
|     0.4000 |   0.2664 | 0.2468 |    0.2832 |
|     0.6000 |   0.2499 | 0.2421 |    0.2568 |
|     0.8000 |   0.2476 | 0.2342 |    0.2630 |
|     1.0000 |   0.2441 | 0.2304 |    0.2554 |

These are mean coordinate-group MAEs for BVSE-assisted models, using three group-selection seeds and the same three held-out folds. Neural error decreases from about 0.286 at 20% to 0.244 at 100%, while GP decreases from 0.265 to 0.230. This supports acquiring additional groups within this source; it is not proof of learning-curve behavior under a new publication or Na chemistry. Fraction-100 repeats share the same data and are not independent replications. Plot bands are variability, not independent-repeat confidence intervals.

At 40% of outer-training **host components**, retrospective selection gives:

| strategy              |   AIGINN |     GP |   XGBoost |
|:----------------------|---------:|-------:|----------:|
| cluster               |   0.2942 | 0.2757 |    0.3087 |
| disagreement          |   0.2848 | 0.2744 |    0.2890 |
| farthest              |   0.2797 | 0.2720 |    0.2978 |
| random                |   0.2912 | 0.2755 |    0.2946 |
| uncertainty           |   0.2779 | 0.2727 |    0.2912 |
| uncertainty_diversity |   0.2800 | 0.2730 |    0.2932 |

Each acquisition experiment uses a common random 20% start and equal group budgets, with labels exposed only after batch selection. Initial-acquired scalers define group-mean distances; clustering uses unlabeled pool covariates only. GP uncertainty, uncertainty×distance, farthest-point coverage, cluster balancing, random sampling and cross-model disagreement are compared. Farthest and uncertainty strategies often improve neural performance at intermediate budgets; differences are small and model/budget dependent, not a universal selection winner. Different groups contain different numbers of paths, so equal-group budgets are not equal DFT cost. GP kernels are refitted under a fixed recipe each round; there is no outer-driven tuning. No prospective new labels were acquired.

Three-seed neural spread is severely underdispersed as a nominal interval, so it does not justify treating seed spread as calibrated acquisition utility. Expected improvement is omitted: optimizing a minimum energy is a different objective from reducing generalization error across pathways. No synthetic energy labels are introduced. Endpoint reversal already leaves the range representation unchanged; duplicating it is not new training information. Augmentation remains in the same original group and no label-level sample expansion is claimed.

![Retrospective acquisition](figures/CP22N_07_retrospective_acquisition.png)
