# Checkpoint 22D — IonPath-ALIGNN/AIGINN representation refinement

## Frozen foundation

Reuse the published bulk ALIGNN encoder, original weight checksum,CP21 atom/crystal/line-graph construction and exact saved endpoint embeddings. The encoder has 4.37 million parameters and remains frozen. Its bulk property heads are never treated as barrier predictions. [ALIGNN's distance/angle representation](https://doi.org/10.1038/s41524-021-00650-1)is an adapted foundation, not a newly trained graph architecture here.

N1 is[(g_i+g_f)/2, |g_f−g_i|, (h_i+h_f)/2, |h_f−h_i|]. N2 retains the mobile-ion-conditioned nonchemical query over real host-node embeddings around the specified geometric midpoint, with explicit edge length and the original distance RBFs. Fixed midpoint-pooled embeddings and earlier midpoint controls remain preserved in CP21. A midpoint query is not a target transition state.

All graph/node scaling and PCA are fitted only on current training records. Exact-partition graph transforms are shared read-only across heads to avoid repeated SVD memory allocations; their numerical equivalence to the original transform is tested. The architecture remains the original Ridge, regularized MLP, virtual attention and gated physics head. Epoch selection uses a further training-group holdout inside each fitted partition, then a fresh refit.

The gated head uses three symmetric endpoint means in its inherited 12-feature physics block; this is an intentional input refinement. Its original CP21 results remain a historical control, not an exact same-input matched rerun on the new folds. N1 and virtual-attention inputs otherwise retain their original definitions. The retained attention RBF is exp[−(d−c)²/2] with eight centers from 0 to 8 Å and σ=1 Å; the separately preserved fixed midpoint-pooling weights use σ=3 Å.

| task | model_id | Group MAE (eV) | Pooled MAE (eV) | RMSE (eV) | R² |
|---|---|---|---|---|---|
| B | AIGINN_selected | 0.3047 | 0.3162 | 0.5121 | 0.5796 |
| B | Frozen_Ridge | 0.4959 | 0.5104 | 0.7467 | 0.1062 |
| B | Gated_Physics | 0.2996 | 0.3133 | 0.5094 | 0.5839 |
| B | Path_MLP | 0.3038 | 0.3099 | 0.5047 | 0.5916 |
| B | Regularized_MLP | 0.4677 | 0.4833 | 0.7343 | 0.1355 |
| B | Virtual_Attention | 0.3084 | 0.3196 | 0.5056 | 0.5901 |
| C | AIGINN_selected | 0.2493 | 0.2530 | 0.3910 | 0.7549 |
| C | Frozen_Ridge | 0.3006 | 0.3043 | 0.4450 | 0.6825 |
| C | Gated_Physics | 0.2476 | 0.2516 | 0.3874 | 0.7594 |
| C | Path_MLP | 0.2547 | 0.2566 | 0.3991 | 0.7447 |
| C | Regularized_MLP | 0.2886 | 0.2893 | 0.4340 | 0.6981 |
| C | Virtual_Attention | 0.2542 | 0.2535 | 0.3895 | 0.7568 |

## Evidence for bounded path conditioning

There are 96 wrapped endpoint pairs with multiple source-verified periodic offsets, covering 201 paths. At L₂≤10⁻⁴,7 pairs have indistinguishable N1 inputs; 3 also span more than 0.1 Å in specified-edge length. N1 can therefore alias distinct migration environments.

PathMLP retains the regularized MLP architecture and adds only existing specified-edge length,MIC length and certified segment covalent-clearance inputs. It does not invent a new neural network. Its registration followed the coordinate-only offset audit, before outer-score inspection.

Because three scalar inputs are added together, the improvement does not isolate periodic-winding resolution as its sole cause. It demonstrates useful bounded path/geometry conditioning against the matched regularized N1 readout. The best observed fixed neural readout and the independently inner-selected inference readout may differ; outer rankings never replace training-only selection.

| task | delta_group_MAE_eV | lower95_eV | upper95_eV | A_better_each_seed | improvement_gate |
|---|---|---|---|---|---|
| B | -0.1639 | -0.1889 | -0.1416 | True | True |
| C | -0.0340 | -0.0447 | -0.0233 | True | True |

## Endpoint reversal and physics scope

The profile-range target is direction independent. N1 uses means/absolute differences, attention is invariant to exchanging the endpoint node banks, and the five physical aliases use endpoint means/absolute coordination changes. Saved fold/seed prediction checks and actual independent-endpoint reversal with reversed periodic translation verify this behavior. Task A's reported target convention remains separate.

The readouts are physics informed through structural inputs and symmetry, not hard kinetic/PDE PINNs. No full-backbone training,122k pretraining or new transfer pilot was launched:the earlier negative transfer/fine-tuning results supply no concrete corrected methodological hypothesis justifying one. Raw outputs, including negatives, remain preserved.
