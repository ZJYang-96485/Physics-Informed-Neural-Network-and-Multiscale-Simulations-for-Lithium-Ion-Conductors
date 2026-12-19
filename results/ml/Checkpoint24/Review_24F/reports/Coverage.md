# Coverage of the forward calculations

The historical D17/D18 dataset has 180 primary event records and 180 paired refinement checks. The fresh D19/D20 middle-depth study has all 36 planned observations at 100 s, 0.4 Ah and 900 s. Thirty-two qualify initially. Four more pass targeted 128³ to 160³ refinement and the independent 128³ step check. Secondary_RMS preserves the replacement references separately. The three-event study and the five-event depth extension overlap. Never add their counts.

## Five-event extension

36 of 36 trajectory blocks were stored with both mesh and step comparisons. The table counts joint passes for each event. Each block has a 96³ trajectory at 5 s, an independent 96³ trajectory at 2.5 s and a 128³ trajectory at 5 s. All three simulations use current histories from the corresponding D17 control. Each row of Depth_completion.csv includes the native clock and charge. See the per-block files in metrics for discarded support, masks, biases, angle, sign, location and decile checks.

| Network | 100 s | 0.4 Ah | 900 s | Before switch | Own switch |
|---|---:|---:|---:|---:|---:|
| D19 | 13/18 | 16/18 | 18/18 | 18/18 | 18/18 |
| D20 | 16/18 | 18/18 | 18/18 | 18/18 | 18/18 |

The first joint check passes 171/180. After targeted follow-up, 180/180 qualify using the first test or its finer follow-up. The earlier failures remain visible in Wave_status. The follow-up uses 128³ to 160³ with an independent 128³ step check. Use Wave_health, Repeat_health and Wave_zones for the balance and localization audit.

See [Figure 16](../figures/16_Depth.pdf) and the [component analysis](Depth_interpretation.md) for the origin of the early exclusions and the effect of normalization. The [reference sensitivity study](Reference_sensitivity.md) separately tests whether adding the requalified cases changes the result.

## Conditional strength of evidence

The largest common-volume losses in the completed extension are 0.683% of the lower mesh and 0.638% of the higher mesh. The maximum 95th percentile vector angle over these comparisons is 7.31°. Sign flips are restricted to components resolved on both meshes. The slot, outer surface, junction, interface and bulk categories partition the solid. Larger combined masks overlap.

## Post-score projection diagnostic

The multiplication through the origin uses D01–D08 only. Its coefficient is 1.018375. This check follows inspection of the original time-drift result. It cannot establish prospective superiority.

Parent-mean RMS error across all three depths, in µmol m⁻² s⁻¹. Primary references only. Switch rows represent the forcing-specific clock for each form. The test of the fixed through-origin slope is exploratory.

| Event | Admitted of 36 | Coarse | Original residual | Through origin |
|---|---:|---:|---:|---:|
| early | 29 | 0.1460 | 0.0875 | 0.0470 |
| equal | 34 | 0.1411 | 0.3517 | 0.0512 |
| deadline | 36 | 0.1548 | 5.1587 | 0.0554 |
| before | 36 | 0.1540 | 6.6990 | 0.0557 |
| switch | 36 | 0.1542 | 6.8429 | 0.0561 |
