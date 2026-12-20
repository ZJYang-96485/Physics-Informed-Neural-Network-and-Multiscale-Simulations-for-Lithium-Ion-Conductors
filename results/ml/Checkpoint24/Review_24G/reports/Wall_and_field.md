# Separating the slot from its current history

The active slotted solid is held fixed. A comparison of B(Hᵦ) with O(Hₒ) changes both the extracting faces and the applied current history. B(Hₒ) and O(Hᵦ) provide the other two corners. [Wall_controls](../results/Wall_controls.csv) gives all four values by event, texture, step, placement and grid. [Decompositions](../results/Decompositions.csv) gives both paths for each observable. [Contrasts](../results/Contrasts.csv.gz) gives admitted prediction targets. Use [the recovered quartet](../results/Recovered_native.csv) separately for D21F at 900 s.

## What the four arms identify

At 900 s the mean signed open-minus-blocked RMS change across twelve matched texture blocks was −2.44375 µmol m⁻² s⁻¹ under Hᵦ and −2.44242 under Hₒ. Changing history on B gave −0.03100. Changing history on O gave −0.02967. Both decompositions give −2.47342 to the precision shown. Their positive interaction of about 0.00133 has zero resolved signs in twelve tests. Only 2/12 history signs on B and 7/12 on O clear the per-arm envelope. The larger wall response is resolved on all twelve under both histories. Exactly the same imposed rate and mean occupancy were recovered at the recorded precision within each matched column over the full trajectory. The observed maximum event discrepancy from integrating native face current was 1.21 × 10⁻²¹ A or less. Reintegrating storage from printed clocks gave at most 5.94 × 10⁻¹³ fractional discrepancy across all trajectories.

The 144 additional equal-loss event checks admitted 128 original 128³ states. Of 24 grid-shift events 12 passed. These post-forecast diagnostics are excluded from the 504-observation test. The table uses only complete quartets passing at 128³ under **both** alignments, averaged per complete texture block. The blocks share six parents. Each entry is a change in RMS in µmol m⁻² s⁻¹.

| Nominal clock | Blocks | B, same time | B, same loss | O, same time | O, same loss | Maximum time offset |
|---|---:|---:|---:|---:|---:|---:|
| 100 s | 9 | −0.08068 | −0.04596 | −0.06495 | −0.04089 | 1.584 s |
| 144 s | 11 | −0.04952 | −0.02485 | −0.03656 | −0.02063 | 1.710 s |
| 900 s | 11 | −0.03153 | −0.03147 | −0.03019 | −0.03014 | 0.173 s |

The early history effect shrinks on matching local inventory. The final effect changes little. Additional event times change the backward-Euler substeps slightly. A distinct test on all 24 common Rb and N1 pairs ends within 2.25 × 10⁻⁸ in filling fraction after native interpolation. The N1 instantaneous rate is higher at this endpoint. Its RMS flux exceeds Rb by 2.3552 on average, with 24/24 directions resolved. Equal extraction alone does not determine the response. A separate CPU diagnostic at 32³ on D26R, open, N1 held the net current at zero after interruption. Residual RMS fell from 9.639 at +5 s to 0.236 at +600 s. The uniform control at equal inventory stayed below the absolute floor. This coarse diagnostic supplies no qualified reference label.

## Spatial localization

The signed identity closes to 7.11 × 10⁻¹⁵ µmol m⁻² s⁻¹ on common native masks, including the regenerated D21F 160³ quartet at 900 s. The quantity below is RMS of the **vector difference**, which is generally unequal to the difference of RMS magnitudes. The band contains 4.550 µm³ or 9.345% of active volume at 128³. Values are native medians over admitted Hᵦ pairs at the middle depth. Directional moments, throughput and all four widths are in [Locations](../results/Locations.csv).

| Event | Pairs | Slot current fraction | RMS of vector difference | Fraction of squared change in 0.25 µm |
|---|---:|---:|---:|---:|
| 100 s | 9 | 15.79% | 3.6881 | 49.15% |
| 144 s | 11 | 15.95% | 4.1688 | 44.23% |
| 900 s | 11 | 16.21% | 5.5755 | 34.44% |

At 900 s the recovered D21F Hᵦ pair gives 4.6949 µmol m⁻² s⁻¹ RMS vector difference and 42.60% localization at 160³. It is not folded into the native 128³ medians. In admitted Hᵦ comparisons the largest 0.25 µm share changes were 0.328 percentage points for mesh, 0.184 for step and 0.247 for loss matching. Only two shifted Hᵦ comparisons qualified on both grids, with a maximum of 0.137 percentage points. Evidence for placement robustness is limited. The underlying test values, including failed cases, remain in [Band_sensitivity](../results/Band_sensitivity.csv).

The historical D17/D18 pooled 55.11% and 39.33% are all-depth medians with **different arm histories**. Their middle-only values were 55.28% and 38.99%. At matched depth and own histories the current 128³ raw screen gives 49.68% and 34.73%, including exclusions. Restricting fresh pairs to initial admissions gives 48.20% and 34.15%. Only this own-history diagnostic has comparable forcing conventions. Different networks, admission sets and the historical source of the forcing prevent inference of a general change in material behavior.
