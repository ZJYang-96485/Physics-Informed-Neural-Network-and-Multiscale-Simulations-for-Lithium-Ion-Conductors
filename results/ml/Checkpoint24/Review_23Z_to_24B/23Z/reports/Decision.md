# Does a wetted slot improve cathode particle transport?

**Prediction.** On the two held simulation blocks, adding a ridge correction to coarse physics reduced mean absolute error in directional conductance from 0.00613 to 0.000269. Keep every deployment size in development and re-solve close calls. Independent experimental validation is still open.

**Design.** Test the axial architecture with a 0.50 µm wetted opening beside its intact and 0.25 µm counterparts. The wider opening fills faster at 4 µm, but material removal and weaker through-flow carry a cost. Measure wetting before investing in tighter width tolerances.

[One-page guide](../START_HERE.pdf) · [Discussion pages](../figures/23Z_Figure_Atlas.pdf) · [Offline 3D viewer](../figures/23Z_Flux_Explorer.html) · [Synchronized film](../figures/23Z_Uptake.mp4) · [Executed notebook](../notebooks/Review_23Z.ipynb)

## 1. Separate access from material removal

The 117 new uptake loads span 27 distinct parent partitions across three paired seed blocks. Each family and seed has 5, 3 and 5 loads at 4, 8 and 16 µm. The 8 µm widths coincide. The same uncut parent supplies every aperture, and each open/sealed pair uses the identical solid geometry and rotations. The 72 cap geometries share the same x drive. There are three blocks for assessing variability, not 117 independent experimental specimens. All 144 input files, including supplemental controls, have recorded parameters and hashes in the run.

Opening the slot shortened time to 80% in all 45 primary comparisons. Each difference cleared both members’ mesh and time movements. The table gives means of paired percentage savings with the full range across nine cases. No Gaussian population assumption is used.

| Box | Width | Mean saving | Range | Mean open D₀t₈₀ (µm²) |
|---|---|---:|---:|---:|
| 4 µm | 0.25 µm | 17.95% | 17.04–19.05% | 4.030 |
| 4 µm | 0.50 µm | 19.43% | 18.48–20.77% | 3.839 |
| 8 µm | 0.50 µm | 20.27% | 19.71–21.09% | 9.271 |
| 16 µm | 0.50 µm | 23.00% | 21.63–23.92% | 24.657 |
| 16 µm | 1.00 µm | 23.88% | 22.17–25.03% | 23.935 |

At fixed width, the percentage benefit rises while average open scaled time increases 6.42-fold. This comparison still varies actual grain networks, surface-to-volume ratio and normalized material groups. The pristine particle shape is rasterized. Removing material alone changes fractional uptake. For instance, a sealed 0.50 µm cut at 4 µm lowers mean scaled time by about 5.8% relative to intact while retaining only 93.51% of the original solid. The evidence for exchange comes from the matched open/sealed comparison.

A quarter-strength slot boundary reduced the mean advantage to 6.50% at 0.25 µm and 7.03% at 0.50 µm in 4 µm particles. All 18 comparisons remained resolved. This is a change in the wall coefficient. The fraction wetted in a real cathode is unknown. At 4 µm, the wider accessible slot is faster in eight of nine comparisons, with one abstention. At 16 µm the scaled opening has a lower point estimate, but **all 18 width contrasts**, including both access states, remain unresolved. The common width is the more interpretable cross-size comparison. [Primary pairs](../data/all_pairs.csv) · [Control pairs](../data/physical_pairs.csv)

## 2. Local redistribution explains the trade-off

At half filling the S1 axial example exchanges lithium along the accessible walls. Of 4,212 matched boundary faces, one tenth of the area changes normal flux magnitude by at least 0.122 normalized units. The wall jump and sheet currents are recovered from the discrete equations rather than measured at an interface. Across all networks, access lowers peak spread in 43 pairs, with two abstentions. At 80% filling it lowers spread in 27, increases it in 12 and leaves five abstentions and one sign reversal across numerical settings. All 18 large-box cases favor access for late uniformity. At 4 µm, 12 of 18 give higher late spread. Local gradients depend on the stage of uptake and the contacts encountered.

**Unexpected placement dependence.** With the narrow slot shifted 0.25 µm between two allowed offsets, three of nine late-spread comparisons change sign. Time savings persist at both offsets. We then evaluated a centered placement, keeping the same underlying uncut network and precisely 15.375 µm² of wall area. The three positions agree on a resolved time benefit in 9/9 networks and on a resolved direction of late spread in 5/9. The centered transport grid is finer. The two endpoints alone isolate a position change at identical pitch. Do not treat the additional check as an independent validation. [Matched contact descriptors](../data/slot_contacts.csv) · [Placement results](../data/placement_effect.csv)

## 3. A shortlist for a conditional experiment

The table shows transfer candidates at 4 µm and nominal resistance, averaged across three blocks. Each row stayed on the numerical five-objective Pareto frontier across all nine combinations of block and resistance. This consistency filter is retrospective. We maximized conductance and retained solid and minimized scaled time, peak spread and late spread. Small numerical differences on a frontier can remain unresolved. No weighting of the five objectives or manufacturer cost model was assumed.

| Axial variant | G* | D₀t₈₀ (µm²) | Peak SD | Late SD | Solid retained |
|---|---:|---:|---:|---:|---:|
| Intact | 0.7902 | 5.081 | 0.1204 | 0.0508 | 100.00% |
| 0.25 µm open | 0.7589 | 4.047 | 0.1073 | 0.0507 | 96.75% |
| 0.50 µm open | 0.7259 | 3.850 | 0.1080 | 0.0521 | 93.51% |

* **Preserve loading and through-flow.** The intact axial control avoids the extra wall and keeps the highest conductance. Its slower filling makes a useful test for the benefit of access.
* **Limit volume loss.** The 0.25 µm slot retains 96.75% of the solid. The narrower aperture is harder to align and verify. Its local gradients depend on placement.
* **Prioritize fractional uptake.** The 0.50 µm opening saves additional time in the axial tests. Its conductance is about 8% below intact. Its larger exposed area also warrants a stability test. The model omits side reactions, crack evolution and surface reconstruction.

The other two positions are open. The open 0.25 µm equiaxed comparator appears on eight of nine frontiers and has low average late spread. Keep it for a uniformity-focused countertest. The radial 0.50 µm case has a slightly faster mean than the corresponding axial candidate, without a robust speed win. A Pareto-count filter is not evidence that these alternatives are inferior. These choices concern geometries of one material scenario, not a chemistry ranking.

At matched aperture and length, the axial family clears both alternatives for cap conductance in all 72 block–length–width–resistance settings. The comparison uses the discrete template orientation classes. It does not cancel the five reversals under measured texture perturbations in 23Y. At 4 µm the 0.50 µm axial mean falls from 0.7432 to 0.6930 as β increases from 0.02 to 0.18. At 8 and 16 µm, the additional low and high resistance uptake checks on the same fixed-width axial pairs resolve 12/12 time reductions, with savings of 19.74% to 23.08%. Off-nominal larger uptake is limited to this family and aperture. [Full frontier](../data/frontier.csv) · [Shortlist](../data/shortlist.csv) · [Sensitivity pairs](../data/exchange_pairs.csv)

## 4. How well did the learned corrections generalize?

Predictions for 282 scalar responses under five training conditions were frozen before the two reference blocks. All methods share the same coarse solve and geometry descriptors where applicable. The following test errors pool equal-sized blocks. G* has 48 test responses. Each uptake endpoint has 78. These are responses on 18 reserved parent networks. Bias is signed prediction minus truth. GP bands have nominal 90% latent probability. [Block scores](../data/held_groups.csv) · [Prediction locks](../data/timeline.csv)

| Target | Coarse MAE | Ridge MAE | GP MAE | GP bias | Width | Coverage |
|---|---:|---:|---:|---:|---:|---:|
| Conductance | 0.006129 | 0.000269 | 0.000343 | +0.000137 | 0.001255 | 89.6% |
| Scaled time (µm²) | 0.21836 | 0.01234 | 0.01783 | +0.01070 | 0.12304 | 93.6% |
| Peak SD | 0.001353 | 0.000214 | 0.000267 | −0.000194 | 0.001042 | 92.3% |
| Late SD | 0.000455 | 0.000113 | 0.000119 | −0.000089 | 0.000360 | 80.8% |

**Extrapolation is the main failure.** On 16 µm peak spread, ridge MAE rises from 0.000138 with matched training count to 0.001191 when that size is absent. The latter is 2.22 times coarse physics. GP reaches 0.002184 in that omission. With all sizes represented, the corresponding ridge error is 0.000172. Excluding an entire family increases conductance ridge MAE from 0.000306 to 0.001035, a factor of 3.38. These are paired design tests, not replicated laboratory comparisons. Preserve size and family coverage in training.

A separate orientation-only test reassigns frames to three development geometries. Ridge reduces conductance MAE from 0.005456 to 0.000390. GP time coverage is only 51.1% there. It would be misleading to pool this with new parent tests. After scoring B2, the updated ridge improves B3 time and spread but slightly worsens conductance, 0.000369 to 0.000393. GP improves on all four endpoints in that one update. No repeated-batch evidence supports a superiority claim.

At a common first reference-cost cap, coarse screening picks the nominal fastest family in 5/6 groups, seeded random selection in 4/6 and uncertainty-first selection in 0/6. Mean excess times are 0.038%, 1.14% and 2.62%. Only one uncertainty-first miss exceeds the combined numerical movement. These six comparisons share blocks. One order of random selection cannot establish policy performance. Use cheap physics to screen, learn only where the input range is represented and verify contenders numerically. [Replay](../data/decision_cost.csv)

## 5. What remains unvalidated?

The primary onset field at t* = 0.0025 fails the vector mesh threshold in all 45 small-box loads. All 117 peak, 20%, 50% and 80% events pass local gates. The largest cap movement is 1.49%. A separate 31.25 nm startup check gives 2.73% and 2.91% vector mesh differences for the axial example. This does not repair other early fields. The original 23Y coarse startup control remains excluded. We did not extend to 32 µm because width effects at 16 µm already fall within numerical movement. Improving registration, placement and exchange evidence is more relevant.

The screened NMC811 records supply **zero new co-registered validation batches**. The original optical sign rule failed. The revised ordering holds for four of six repeated observations on one object. Voltage-based apparent diffusion is a separate observable. No validated voxel-level lithium predictions, absolute grain-boundary resistance, calibrated diffusivity, 900 s charging claim or experimental manufacturing decision follows. The next discriminating measurement is wetted wall area and calibrated spatial response on the same indexed particles, with current, state and clock recorded independently. [Study ledger and exact measurement protocol](Measurement.md) · [Equations](Physics_and_method.md) · [Failures](Failures.md)
