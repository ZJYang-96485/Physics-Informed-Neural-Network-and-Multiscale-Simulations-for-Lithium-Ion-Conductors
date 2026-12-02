# Error analysis

The nested procedure generalizes weakly. Historical group errors vary substantially:

| evaluation_group | n_paths | mae_eV | bias_eV |
| --- | --- | --- | --- |
| A-C01 | 32 | 0.3229 | 0.1051 |
| A-C03 | 6 | 0.2962 | -0.2962 |
| A-C04 | 5 | 0.1846 | 0.0144 |
| A-C05 | 5 | 0.1515 | 0.1515 |
| A-C06 | 3 | 0.2773 | 0.0897 |
| A-C07 | 3 | 0.4350 | 0.1040 |
| A-C08 | 2 | 0.2436 | 0.2436 |
| A-C09 | 2 | 0.3020 | -0.3020 |
| A-C10 | 2 | 0.3576 | -0.3576 |
| A-C11 | 1 | 0.1646 | 0.1646 |


Bias is actual minus predicted: positive values indicate underprediction. Li MAE is0.2558eV with bias−0.0929; Na MAE0.3253eV with bias+0.1494. Ion effects are confounded with framework/source coverage; this is not an isolated causal ion-size effect.

A-C01 contains32/61 paths and six of seven barriers≥1eV. Its nested MAE0.3229 is slightly better than the median0.3332, while scoring the other29 retained OOF records gives0.2609 versus median0.2483. This latter diagnosis excludes C01 only from scoring, not training. It is not a new refit. The high-barrier subset's nested MAE remains0.9245eV versus median0.9884; all seven errors are underpredictions. Conservative trees cannot extrapolate reliably beyond represented leaf values, and the large group's absence removes much of the high-barrier support.

## Descriptive ablations, same fixed X2 recipe

| model_id | mae_eV | group_balanced_mae_eV |
| --- | --- | --- |
| Ablation_Angular | 0.2841 | 0.2514 |
| Ablation_CP19_12 | 0.2827 | 0.2461 |
| Ablation_Cation | 0.2776 | 0.2461 |
| Ablation_Coordination | 0.2819 | 0.2492 |
| Ablation_Endpoint_compact | 0.2897 | 0.2542 |
| Ablation_Host_chemistry | 0.2771 | 0.2383 |
| Ablation_Path_proxy | 0.2858 | 0.2519 |
| Ablation_Radial | 0.2886 | 0.2490 |
| Ablation_Voronoi | 0.2839 | 0.2503 |


Adding every endpoint descriptor is not uniformly beneficial. Cation/host blocks help some historical scores, while compact endpoint expansion does not reliably improve the strongest group-based controls. These results were not fed back into outer model selection. Correlated feature blocks and a few groups prevent a causal interpretation or a stable universal descriptor ranking.

Equal-group weighting improves core X1 over the unweighted fixed core in historical LOGO, but a group-balanced median is worse, and weighting gains do not persist in all protocols. Tempered sensitivities and interactions are reported separately. The matched20-input within-block/cross-motif/unconstrained MAEs are0.2847/0.2826/0.2886eV historically; these small descriptive differences do not establish robust physics constraints. Actual tree paths on an analytic fixture verify the interaction-constraint semantics.

Potential causes are limited independent labels, source/protocol variation, missing exact path topology and vacancy/network state, endpoint reconstruction mismatch, and numeric/representation limitations. These are evidence-supported risks, not experimentally isolated causes. No outliers or difficult frameworks were deleted.
