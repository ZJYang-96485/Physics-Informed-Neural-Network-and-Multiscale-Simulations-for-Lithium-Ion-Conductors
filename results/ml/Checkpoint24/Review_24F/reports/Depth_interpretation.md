# Interpreting the three-depth extension

**171/180 passed initially.** Rechecking the 9 failures at 128³ and 160³, with a separate half-step at 128³, recovered 9. The combined count is 180/180. [Figure 16](../figures/16_Depth.pdf) and [the coverage table](Coverage.md) keep the initial exclusions visible. These observations come from two synthetic networks, two textures, three geometries, three depths and five events. They include the middle-depth study. Both networks use prescribed D17 histories. These calculations cannot establish a feedback effect on the cell controller.

## What failed and where

All 9 original failures occurred on the open wall. The y component exceeded the 10% limit at 100 s in 7 cases and at 0.4 Ah in 2. The maximum y movement for the original failed cases is 10.76%, falling to 9.48% on follow-up. Across all 180 first tests the largest component movement on time-step halving is 0.54%. See [the initial failures and repeats](../results/Failed_first_tests.csv).

## Why relative movement can fall as absolute movement rises

On the common solid, let $e_y=\|J_{96,y}-\mathcal R J_{128,y}\|_{\rm RMS}$ and $s_y=\|\mathcal R J_{128,y}\|_{\rm RMS}$, with exact overlap restriction $\mathcal R$. The gate uses $e_y/s_y$. A falling ratio can reflect a growing denominator. The following compares matched open-wall trajectories at 100 s and 900 s on the original mesh pair, including the failures. Dimensional values are µmol m⁻² s⁻¹.

| Network | Pairs | Median movement | Median reference | Median relative movement | Absolute rises and relative falls |
|---|---:|---:|---:|---:|---:|
| D19 | 6 | 0.498 → 0.569 | 4.888 → 6.428 | 10.15% → 8.86% | 4/6 |
| D20 | 6 | 0.467 → 0.528 | 5.007 → 6.254 | 9.57% → 8.46% | 4/6 |

Across all twelve paths the median absolute movement is 0.493 → 0.552, while the reference rises 4.943 → 6.320. The slot-adjacent layer occupies 1.29% of the common solid and accounts for a median 22.90% of the squared y discrepancy at 100 s and 18.11% at 900 s. Masks follow the lower mesh and give slot adjacency precedence. This is a localization of discretization error. It differs from the physical 0.25 µm band used to compare open and blocked flux in Figure 10. [Matched trajectories](../results/Paired_component.csv) · [All regions](../results/Component_locations.csv)

## What the model extrapolates

After reconstructing 72 frozen coarse and ridge RMS forecasts, the largest mismatch was 4.98e-09 µmol m⁻² s⁻¹. The training range of coarse RMS divided by flux scale and cumulative occupancy loss was 3.945–4.934. The table uses only initially qualified fields. Model corrections and needed changes are signed medians over events at the stated clock. The last column gives equal-network MAE for an exploratory fit through the origin, then the two network values as a range. All flux columns are in µmol m⁻² s⁻¹.

| Clock | Inside training range | Normalized input range | Ridge adds | Fine minus coarse | Through-origin MAE and range |
|---|---:|---:|---:|---:|---:|
| 100 s | 20/29 | 3.645–5.063 | +0.192 | +0.134 | 0.0470 (0.0426–0.0513) |
| 0.4 Ah | 0/34 | 2.549–3.792 | +0.419 | +0.128 | 0.0512 (0.0453–0.0572) |
| 900 s | 0/36 | 0.507–0.718 | +5.311 | +0.156 | 0.0554 (0.0541–0.0566) |
| Before switch | 0/36 | 0.391–0.575 | +6.901 | +0.155 | 0.0557 (0.0541–0.0574) |
| Own switch | 0/36 | 0.384–0.572 | +6.980 | +0.155 | 0.0561 (0.0545–0.0577) |

The ridge correction includes an offset proportional to cumulative occupancy loss. Its growth eventually exceeds the observed fine–coarse discrepancy. Fitting a slope through the origin removes this offset. The slope was estimated on D01–D08 after reviewing early results, so this is a diagnostic. A new held-out family would be required to claim improvement. The parent range describes two specific networks. It is too small a sample for population uncertainty.

For matched differences, subtract first and score second. The exploratory sign check requires the fine contrast to exceed the sum of absolute mesh and time-step changes in the contrast. Its sensitivity band is deterministic. Texture pairs exclude the geometry-dependent pre-switch and switch clocks. Wall pairs also exclude own-switch clocks. See [parent and depth results](../results/Exploratory_by_depth.csv) and [the individual predictions](../results/Exploratory_clocks.csv).
