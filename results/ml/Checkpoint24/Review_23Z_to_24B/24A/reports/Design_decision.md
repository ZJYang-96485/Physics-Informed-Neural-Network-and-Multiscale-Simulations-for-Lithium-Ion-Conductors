# A narrow wet slot is the speed candidate. Intact remains the transport reference.

## Two answers for senior design

**Prediction on independent measurements remains open.** Single-particle facet fractions improved fitted resistance predictions in a retrospective component test. A separate electrode relaxation model failed after changing discharge rate. The simulation surrogate is useful for prioritizing fine solves. No calibrated bulk rate for the proposed NMC811 particle was recovered.

**When the walls are active, the narrow cut transfers a fixed amount first.** This holds under the full-rate, fixed-bath model in all nine paired original settings and all 18 new settings. Three and six parent partitions support these results, respectively. A design with the highest apparent axial conductance, the shortest inventory time and the smallest spatial variation simultaneously was not found. The other two positions in the original five-design goal stay open.

## What each engineering priority costs

The following are means across S1–S3 and three resistance levels at 4 µm. Every time saving compares a design with its own intact parent before averaging. Concentration SD is across the solid at the event. G* uses the independent insulated-sidewall test.

| Design | G* | G* retained | Solid | Time to own 80%, t* | Time to intact 80%, t* | Time saved | SD at intact 80% | Peak SD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Intact | 0.7847 | 100% | 100% | 0.3182 | 0.3182 | 0% | 0.0511 | 0.1211 |
| 0.25 µm open | 0.7535 | 96.03% | 96.75% | 0.2534 | 0.2769 | 12.96% | 0.0453 | 0.1080 |
| 0.50 µm open | 0.7207 | 91.84% | 93.51% | 0.2410 | 0.2916 | 8.31% | 0.0397 | 0.1087 |
| 0.25 µm sealed | 0.7535 | 96.03% | 96.75% | 0.3084 | 0.3371 | −5.94% | 0.0446 | 0.1191 |
| 0.50 µm sealed | 0.7207 | 91.84% | 93.51% | 0.2991 | 0.3619 | −13.73% | 0.0379 | 0.1181 |

Use [paired values and movements](../results/Transport_targets.csv), [candidate decisions](../results/contrasts.csv), [all access contrasts](../results/all_pairs.csv) and the [Pareto table](../results/front.csv). The frontier maximizes conductance and capacity and minimizes time, peak spread and late spread separately. It uses point estimates, without weights. All three proposed designs are nondominated in every original setting. Sealed twins sometimes remain nondominated because of their low late spread. They serve as controls. The [conductance loss](../results/cap_penalty.csv) clears combined movement in all 27 original pairwise tests.

- **Maximize axial transfer and capacity.** Keep intact. In S1 the minimum solid area crossing x falls from 81.25% to 77.73% and 74.22% of the full footprint. The [section current](../results/sections.csv) is conserved when tangential sheet contributions are included. Local constriction raises area-normalized transfer slightly even as net G* falls. At nominal resistance the x/y apparent ratio ranges from 2.06 to 4.51 and x/z from 4.97 to 7.23. Two y comparisons needed refinement. See [directional controls](../results/anisotropy.csv).
- **Minimize uptake time.** Use the narrow cut if strong wet exchange is established. On average the narrow and wide walls supply 15.0% and 16.7% of the lithium at the matched target. At t* = 0.10 the two hold almost identical amounts, 0.4673 of intact capacity versus 0.4153 intact. Later, reaching Q = 0.80 requires about 82.68% and 85.55% filling of the remaining solid. The wide cut is 4.87% faster at own 80% but 5.34% slower than narrow at matched 80%. Width differences at matched 50% and 70% fail the numerical movement rule in all nine settings.
- **Reduce late heterogeneity at fixed delivered amount.** Among the three proposed designs, wide has the lowest SD. Compared with narrow its reduction averages 11.7% at Q = 0.80. Peak spread does not reliably separate the widths. At own 80% the mean SDs are 0.0511, 0.0511 and 0.0525 in intact, narrow and wide. The [sensitivity](../results/spread_check.csv) shows mixed signs. Part of the apparent late uniformity benefit is associated with the changed filling fraction. No direct stress, fracture or cycle-life benefit follows.

## How much access would change the recommendation?

All 45 controls, 54 matched product cases, 36 position cases and 126 remaining grid cases passed the primary event checks. Their 261 unique [conditions](../results/all261.csv) share nine settings. The original 23Z comparison of opening a sealed twin used own filling. The 135 re-integrated controls and refinements reproduce those event times exactly and agree to 2.3 × 10⁻¹⁶ in their stored fields. The [23Z wall sensitivity](../results/quarter_check.csv) used 4 µm particles at β = 0.06, three seeds × three architecture families per width. Opening versus sealing saved 17.95% at 0.25 µm and 19.43% at 0.50 µm on own filling. Scaling the local coefficient on the entire slot to 0.25 while retaining the exterior law reduced those numbers to 6.50% and 7.03%. The 19% to 7% comparison refers to the wide slot and its sealed twin. It cannot predict the advantage over intact at equal inventory. The six new axial checks reproduce the corresponding historical own-filling times at matched β. Removal and opening exert opposing effects. [Prior checks](../results/historical_check.csv) preserve the baseline.

1. **Wetting and rate.** With all faces wet but exchange reduced to one quarter, narrow has a 1.12% point saving with all nine unresolved. Wide is 5.55% slower and loses in all nine. At β = 0.06 the [sampled strength bracket](../results/switch.csv) goes from all three later at 0.0625 to all three earlier at 0.375 for narrow. Wide gives corresponding samples at 0.25 and 0.75. Intermediate cases include disagreement and a sign reversal. These sampled bounds are scenario-specific.
2. **Position.** At the same integrated wall coefficient within each slot, concentrating activity on a quarter near the mouth was slower in 10 of 18 comparisons, with eight unresolved. Half-area at half-strength versus distributed quarter-strength was unresolved throughout. The strip extending deeper beat the half-area mouth band in 4 of 18. The [equal-integral pairs](../results/position.csv) use nine separate narrow area corrections. On the centered mask, distributing the same exchange over the entire wall resolved a 2.28% narrow and 2.61% wide gain over a quarter mouth band. Half-area placement alone remained unresolved. A corrected rim layout has its own ID.
3. **Supply.** Zero area and zero local rate independently reproduce the two S1 sealed times. The imposed depth-dependent loss leaves narrow 4.51% earlier than intact. Wide has a 1.89% point penalty with unresolved sign. [Supply controls](../results/supply.csv) describe a static resistance scenario. A dynamic electrolyte reservoir could change these findings.
4. **Geometry.** Rerasterizing at a centered 125 nm master and solving down to 62.5 nm retains the narrow-first ordering at nominal resistance in three blocks. A distinct 62.5 nm master at the same solver grid changes G* by 0.71–1.06% and equal-inventory time by 0.84–2.37%. The [single-grid sensitivity](../results/geometry_check.csv) leaves geometric convergence open. Do not promote a small marginal gain on a replicated opening into a manufacturing tolerance.

The signed difference maps use only shared solid cells. The 45 historical startup rejections stay excluded. At t* = 0.0025 the three S1 relative flux errors under mesh refinement are 13.0–14.9%, while time differences are near 6%. At 0.005 the spatial errors fall to 7.8–9.1%. This points to early spatial resolution at a developing surface gradient. The [movie checks](../results/frame_tests.csv) qualify 127 sampled times through 0.320 for the shared section. The viewer also contains 3D fields at the actual event times. It never assigns current to removed volume.

## What transferred?

The [extension table](../results/transport_extensions.csv) separates changes in parent, texture and size. Reassigning the slow-axis classes among the same S1 grains retains the narrow-first ordering for all three permutations. Mean narrow saving is 12.63%. This tests arrangement at a fixed population of grain-axis labels. It cannot establish universal texture optimality. Across the historical axial, equiaxed and radial 4 µm cases at nominal resistance the corresponding narrow savings average 12.94%, 12.99% and 13.09% in the [retrospective check](../results/historical_architecture.csv). The families share seed blocks.

| Length | Width compared | Intact D₀t, µm² | Open D₀t, µm² | Time saved | G* retained | Required D₀ for open, 10⁻¹⁵ m²/s |
|---|---|---:|---:|---:|---:|---:|
| 8 µm | 0.50 µm | 12.21 | 10.36 | 15.19% | 96.18% | 11.51 |
| 16 µm | 0.50 µm | 33.04 | 26.49 | 19.81% | 98.17% | 29.43 |

The 16 µm sealed penalty remained unresolved in all three settings. The relative benefit grew as absolute scaled time increased. The 0.25 µm candidate was outside this fixed-width size comparison.

## What did the GP learn?

On the 54 distinct G* responses of six held parent networks, MAEs were 0.004555 for coarse physics, 0.000358 for ridge and 0.000703 for GP. The [paired parent bootstrap](../results/sim_uncertainty.csv) gives 0.00399–0.00442 for the coarse-to-ridge reduction. All six groups improve. The median coarse-to-fine movement is 0.00394. Predicting the reference discretization accurately cannot establish the continuum or experimental truth. Removing network descriptors raised ridge MAE to 0.000904. Removing orientation features gave 0.000329. Their incremental value is unproven within the restricted axial sample. All three methods selected intact for G* in 18 of 18 cases.

| Held endpoint | Cases | Coarse MAE | Ridge MAE | GP MAE | GP 90% coverage | Mean interval width |
|---|---:|---:|---:|---:|---:|---:|
| G* | 54 | 0.004555 | 0.000358 | 0.000703 | 100% | 0.005486 |
| Matched time | 162 | 0.003939 | 0.000553 | 0.000425 | 58.6% | 0.000913 |
| Peak SD | 162 | 0.002408 | 0.000435 | 0.000476 | 36.4% | 0.000721 |
| Late SD | 162 | 0.000249 | 0.000209 | 0.000179 | 54.3% | 0.000355 |

[Scores, ablations and bias](../results/prospective_scores.csv) use the initial lock. The historical held-block ridge G* error is 0.000276. Omitting all 16 µm training increased historical peak-spread ridge error to 0.001813 versus coarse 0.000533, a 3.40-fold penalty under this split. Omitting an architecture also raised ridge G* MAE relative to the all-training comparator. Include deployment sizes and textures in training. Use a fine solve near disputed choices.

**No acquisition advantage.** At the 105 worker-second budget, GP, coarse and random bought six, six and five complete pairs. Paid times were 104.81, 101.73 and 88.37 s. All three had zero nominal regret with the shared initial predictor. Thirteen of 63 cases were numerically unresolved. The initial GP already picked the nominal winners. The [policy comparison](../results/policy.csv) charges overlapping queries separately. Shared pool preprocessing cost 47.69 worker seconds for coarse solves plus 0.082 s for fit and policy construction. Executing the union of fine queries and temporal controls took 312.93 elapsed seconds. Fresh verification fine runs took 468.22 s. These times use different parallelism and must not be added as serial costs.

The 12 selected cases moved held time MAE from 0.000425 to 0.000426. The paired range for improvement is −4.67 × 10⁻⁶ to +3.74 × 10⁻⁶. Three held parents improved. No cap data were added, so G* prediction is unchanged to numerical precision. All three models agreed on the nominal fastest design in the 54 held time comparisons. Only 34 cleared both competitor gaps at initial resolution. No held peak-spread winner was resolved. [Rank records](../results/prospective_ranking.csv) preserve that distinction.

## The 900 s engineering gate

Under joint scaling the required reference D₀ ranges were 5.476–5.989 intact, 4.797–5.132 narrow and 5.045–5.341 wide, in 10⁻¹⁵ m²/s. Each is a coupled requirement on D₀, exchange, boundary resistance and sheet conductance. Using each requirement as a measured rate would force success by construction. The five S1 extraction solutions independently reversed the bath. At common events the largest concentration complement, vector reversal and time discrepancies were below 6.1 × 10⁻¹⁵, 2.6 × 10⁻¹⁴ and 5.7 × 10⁻¹⁵, respectively. The check establishes linear numerical symmetry only.

The full-cell verdict is **unverified**. A defensible time requires starting SOC, capacity reference, calibrated state-dependent kinetics, both electrodes, loading and capacity balance, pore electrolyte transport, electronic conduction, reaction polarization, temperature, current profile and voltage constraints. There is no measured particle time in seconds, margin to 900 s, absolute flux or cell SOC at 900 s in this analysis.

**Next experiment.** Co-register a liquid tracer and 3D orientation/geometry map with a calibrated lithium-sensitive movie on the same particle. Resolve the 0.25 µm mouth and tip. Compare the local wall-to-exterior rate at the same state and temperature. Synchronize current and voltage on a shared clock, integrate charge against intact usable capacity, and report measurement resolution. Compare intact, narrow and wide siblings in the same batch with sealed controls. Start near the observed exchange brackets. Lock state, registration and calibration before scoring an entire second batch. Test the selected design in an independent balanced full cell under defined charging limits.

## What the finer checks changed

The [follow-up](Verification.md) tests the six untouched parents again at β = 0.06 for nominal three-quarter coverage at half strength. The original grid could not distinguish narrow from intact. The refined grids resolved all six in favor of narrow, with a mean saving of 2.38%. Wide was 4.26% slower than intact. This small effect applies to the frozen mask. A separate rasterization test showed that geometry alone can shift an event by a similar scale. Verify the opening and wet path before relying on that margin.

Both additional wide-slot sign reversals remained unresolved on finer grids. The point savings of 0.40% and 0.19% were smaller than the combined movements. Keep the original decisions and these [post-score checks](../results/reversal_check.csv) separate.
