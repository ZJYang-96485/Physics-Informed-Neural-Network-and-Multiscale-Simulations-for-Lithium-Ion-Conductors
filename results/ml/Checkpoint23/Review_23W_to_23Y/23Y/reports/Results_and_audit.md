# Checkpoint 23Y | NMC811 transport and microstructure

**Experimental transfer remains open.** The available measurements do not establish a predictive gain from adding measured microstructure to ML. **Particle design merits a narrower follow-up.** Test whether electrolyte access to an internal surface shortens uptake. Compare texture candidates at a specified filling and interfacial resistance. A single universal winner would obscure both dependencies.

[One-page decision](START_HERE.pdf) · [Illustrated review](Decision_and_figures.pdf) · [Equations and literature](Methods_and_evidence.md) · [Reproduction](../README.md)

## Experimental test | one seen test cell and two independent sources

### Apparent electrochemical transport

The independent reimplementation matches the 23X values of the 132 saved prediction rows and 32 score rows to within $2.1\times 10^{-15}$ in the checked numerical columns. These rows include both raw and digitized training, with repeated measurements on **one** previously seen test cell. The 3.80–4.30 V inclusion rule retains 35 of 63 valid charge and 31 of 58 valid discharge pulses. Only Cell 1 charge was used to train. Reported errors are in dex, positive bias means overprediction, and the last column gives the count within a factor of two.

| Cell 2 branch | Raw training model | MAE | Bias | Within 2× |
|---|---|---:|---:|---:|
| Charge | Median | 0.14633 | +0.08661 | 30/35 |
| Charge | Interpolation | 0.12113 | +0.10456 | 33/35 |
| Charge | Ridge | 0.15448 | +0.11319 | 29/35 |
| Charge | GP | 0.12114 | +0.10436 | 33/35 |
| Discharge | Median | 0.12255 | +0.01077 | 31/31 |
| Discharge | Interpolation | 0.15911 | +0.05418 | 29/31 |
| Discharge | Ridge | 0.12169 | +0.03929 | 29/31 |
| Discharge | GP | 0.15178 | +0.05262 | 29/31 |

The two charge errors differ by about 0.00001 dex. Restricting evaluation to the Cell 1 training span changes their order, with GP 0.12350 versus interpolation 0.12355 on 34 points. On 30 in-span discharge points the GP is still worse, 0.13321 versus ridge 0.11588. The digitized Cell 1 GP gives 0.13114 and 0.15407 on the full window and 0.13279 and 0.13506 in span. The numbers in the 23X headline were the **raw-trained full-window** values.

For the raw GP the nominal 90% interval covers 25/35 charge and 19/31 discharge values, with average full widths 0.309 and 0.311 dex. Coverage is 24/34 and 19/30 in span. One test cell cannot establish interval reliability. These positive residuals and undercoverage argue against deployment. [All training arms and exclusions](../data/experimental_scores.csv) · [Frozen point predictions](../data/observed_predictions.csv)

### Can an independent class comparison separate the models?

The retrospective 25% porosity SC-minus-PC log contrast is +0.754 and +1.343 at charge bins 0.05 and 0.15, and +0.500 and +0.176 at discharge bins 0.35 and 0.65. Three differences exceed the approximately ±0.294 dex symbol-reading allowance. These are four pairs of marks from two curves. They cannot identify the number of independent cells. The uncertainty calculation omits possible SOC mismatch and electrode-to-electrode scatter.

For equal bulk diffusivities the simple contact model predicts the observed direction. Even the largest equal-bulk contrast tested, $\log_{10}(1+4\times0.18)=0.236$ dex, is smaller than the three resolved central differences. With a slower SC bulk projection the sign can reverse. A contact-only explanation is therefore incomplete under these scenarios. A voltage-only model must predict identical values at a common branch and potential. The digitized points are paired in composition, so the separation is evidence to seek a matched-potential test, not a measured improvement over the voltage control. No SC/PC training-and-test split with matched features exists. [Pair table](../data/Raju_contrasts.csv) · [Forward hypotheses](../data/SC_PC_mechanism.csv)

### Optical spatial test and falsification

The precomputed uniform model predicts zero delay. The locked 8 µm slab predicts edge first with central delays of 8.24–10.49 min across rates and branches. With the original charge sign only one of the six branch comparisons yields complete edge and core crossings. The C/2 discharge pair gives 41.4 min under that rule. The intensity direction is inconsistent with the assumed cycle and these crossings cannot validate the physical event. **The primary spatial comparison failed.**

A separate diagnostic follows the printed sign and axes. Delays below are in native frames. A positive delay means the outer signal crosses zero before the core. Ranges come from shifting the sampling regions one plane or reducing rim thickness. Six branch observations share one object.

| Rate | Charge | Discharge | Order stable by at least one frame |
|---|---:|---:|---|
| 2C | 2.20 | 2.09 | Both |
| 1C | 1.68 | 6.66 | Discharge |
| C/2 | 7.80 | 9.97 | Discharge |

The 1C charge lag changes sign under a region shift, with a minimum near −0.98 frames. The C/2 charge lag falls to about 0.20 frames. In all four more stable observations, the isotropic slab gets the order right and the uniform model has no lag. The adjusted slab's central delays of 2.68–4.26 min do not explain the full timing variation. This is qualitative mechanism support after exposure. Neither measured concentration nor a normal current follows from the normalized trace. There is no matched orientation input for an oriented solver or compatible ML correction. [Frozen delays](../data/observed_delay.csv) · [Diagnostic delays](../data/optical_summary.csv) · [Source conflicts and observation model](Methods_and_evidence.md)

The 100-slice raw EBSD record adds a possible future indexing project. It supplies neither registered grain frames for this optical particle nor a second paired observation. Raw file presence, a usable 3D measurement and an independent transport target are three separate criteria. [Inventory](../data/slice_final.csv) · [Acquisition request](Data_request.md)

## Numerical test | separate early flux from integrated uptake

The [23X reconciliation](../data/carry_forward.json) confirms 36 accepted reserve trajectories over 13,903 steps and 80/80 steady controls. The first independently compared transient fields were at $t^*=0.1$ and, separately, 80% fill. The reserve peaks occurred at 0.05625–0.07250. Extrapolating from those later fields would leave earlier maxima unchecked. F03, seed 230813, was the fourth unresolved fresh comparison. Its peak gap of 0.0000452 was smaller than the observed movement of 0.0007314. R06 U12 had the largest activation fraction, 12.15%.

### Why the first map was excluded

On the analytical oblique control at $t^*=0.00125$, reducing the step from 0.00125 to 0.0003125 at 32³ reduces the corrected relative vector error from 20.61% to 6.53%. The refined concentration error is 6.56% and the early integral differs by 8.14% from the analytic value. The corresponding unmodified vector error is smaller, 4.78%, but that field violates bounds. Repair preserves admissibility at the expense of changing the local flux approximation. Conservation error and reference error are different quantities.

For R06 U12 at the same observation time and a common 0.0003125 step, the 32³-to-64³ concentration and vector changes are 10.58% and 22.84%. The later vector change at $t^*=0.0025$ is 4.21%. Direct comparison with the 128³ reference shows an even clearer discrepancy between uptake and local fields. The corrected 32³ integrated uptake differs by only 0.24%, while vector error is 23.26%. The unmodified 32³ case has 8.66% vector error but a negative minimum near −0.020. It is ineligible. The fine 128³ reference still uses the local correction on a small fraction of cells. It is a refined numerical comparison, with the analytic control providing an independent check on a different loading.

| First field at $t^*=0.00125$ | Concentration L² | Vector L² | Hot / cold overlap | Hot-region change | Integrated uptake difference |
|---|---:|---:|---:|---:|---:|
| 64³ to 96³ | 3.77% | 3.93% | 0.984 / 0.886 | 2.43% | +0.045% |
| 64³ to 128³ | 1.57% | 2.45% | 0.988 / 0.887 | 0.74% | +0.016% |
| 128³ step halving | 3.37% | 4.21% | 0.982 / 0.975 | 2.49% | −0.421% |

These tests support the fine map at the two sampled startup times. They do not certify individual extreme voxels or an entire time series. Across the six complete 32³ controls on F03 and R06, the absolute change in peak spread due to correction stayed below $10^{-5}$. Every corresponding unmodified trajectory violated bounds. [Matched control results](../data/correction_effect.csv) · [Direct 128³ comparison](../data/startup_against_128.csv) · [Regional tests](../data/large_startup.csv)

### Corrected nominal candidates

At 128³, V9430 gives $G^*=0.60957$ versus 0.59500 for V9548. The 2.45% lead over V9548 clears the paired movement rule. The peak spread is 0.11316 for V9548 at $t^*=0.064375$ and 0.11137 for U12 at 0.061875, near 31% and 30% mean filling. The **1.58% reduction relative to V9548** also clears the finer screen. The movement on the preceding 32³-to-64³ peak comparison exceeded the gap. The 128³ calculation resolves the nominal contrast without changing that earlier decision. These comparisons are close to the 23V 2.46% and 1.62% values at their respective settings.

| Nominal comparison | Gap | Paired movement | Follow-up under this condition |
|---|---:|---:|---|
| Conductance | +0.014572 | 0.004255 | V9430 |
| Peak spread | +0.001786 | 0.001011 | U12 |
| Spread at 20% | +0.000817 | 0.001393 | Abstain |
| Spread at 50% | +0.003268 | 0.000454 | U12 |
| Spread at 80% | +0.002043 | 0.000049 | U12 |

The conductance sign is V9430 minus V9548. All spread signs are V9548 minus U12. The common-grid comparisons of independently assembled aligned cases differ by at most $4.4\times10^{-11}$ in relative vector norm. They check assembly and implementation, without establishing that a voxelized boundary represents the real surface. [Resolution table](../data/resolution_pairs.csv) · [Same-grid tests](../data/same_grid.csv)


### F03 remained unresolved at peak

For seed 230813 both 64³ fields qualify at the actual peak events, $t^*=0.063125$ for V9548 and 0.06250 for U12. The signed spread gap of +0.000056 is about one thirteenth of the 0.000742 combined movement. At 20% filling the small negative gap also falls inside the movement. At 50% and 80% filling the positive gaps of 0.000909 and 0.000576 exceed 0.000458 and 0.000169 respectively. U12 is supported at those later states only. A stable peak sign alone would overstate the result.

## Orientation sensitivity | use a state-specific shortlist

All 144 pilot and 432 reserved load screens passed their numerical checks. A qualified response does not guarantee that a difference of two responses is resolved. The table gives **positive / negative / unresolved** for each scenario. Unresolved includes a sign change between discretizations. No case was missing. Positive favors V9430 for conductance and U12 for the other metrics. Negative always favors V9548.

| Matched perturbation blocks | β | Conductance | Peak spread | 20% | 50% | 80% |
|---|---:|---:|---:|---:|---:|---:|
| Pilot, 8 | 0.02 | 0 / 4 / 4 | 2 / 2 / 4 | 1 / 2 / 5 | 6 / 1 / 1 | 8 / 0 / 0 |
| Pilot, 8 | 0.06 | 1 / 2 / 5 | 2 / 2 / 4 | 0 / 2 / 6 | 6 / 1 / 1 | 8 / 0 / 0 |
| Pilot, 8 | 0.18 | 3 / 0 / 5 | 1 / 5 / 2 | 0 / 3 / 5 | 4 / 3 / 1 | 6 / 2 / 0 |
| Reserved, 24 | 0.02 | 3 / 16 / 5 | 15 / 1 / 8 | 10 / 1 / 13 | 21 / 1 / 2 | 23 / 0 / 1 |
| Reserved, 24 | 0.06 | 4 / 10 / 10 | 13 / 1 / 10 | 9 / 1 / 14 | 19 / 2 / 3 | 23 / 1 / 0 |
| Reserved, 24 | 0.18 | 7 / 2 / 15 | 10 / 8 / 6 | 4 / 2 / 18 | 15 / 6 / 3 | 20 / 3 / 1 |

The primary screen supports U12 at 80% filling at all three β values on **20 of 24** reserved blocks. The same criterion holds for 10 of 24 at peak, four at 20% and 15 at 50%. At 80%, two blocks change supported winner across β. At peak the U12 advantage decreases by 0.003560 on average between low and high resistance, with a paired block bootstrap interval of −0.003869 to −0.003246 for the high-minus-low change. Increasing resistance can erase the small nominal peak advantage. These perturbations use one Site 5 frame bank and a fixed 40% rotation rule. They cannot establish manufacturing yield.

The mean primary conductance gap at reference resistance is −0.01345, opposite to the nominal contrast. Within the 24 reserved blocks, the projected axial-bulk-coefficient difference correlates with the conductance gap (Spearman 0.916 at β = 0.06). The paired high-minus-low resistance shift is +0.02998 with a block bootstrap interval of 0.02823–0.03164. V9430 has 10.75 µm² less x-normal internal contact area on these fixed masks. This is consistent with a smaller penalty as resistance rises. Geometry differs between templates, so the association does not isolate a single causal descriptor.

The primary screen flags one conductance and one peak sign change across numerical grids among the 72 repeated settings for each metric. Spread at 50% and 80% has two and one such changes respectively. The remaining unresolved comparisons do not clear the paired movement. See the [complete counts](../data/orientation_counts.csv), [all-β comparisons](../data/robust_across_beta.csv), [bootstrap results](../data/paired_distribution.csv) and [texture comparison](../data/texture_summary.csv). Intervals quantify variation under this perturbation law. The numerical movement rule addresses a different question.

### What changed on the 64³ follow-up?

The 32³-to-64³ check covered all 32 draws, two candidates and three β settings. It retained all 42 originally supported reserved rankings and resolved **19 of the 30 previous abstentions or flips**. Eleven settings still lack a supported winner. Across resistance, four reserved blocks support V9430 throughout and seven support V9548 throughout. In O15, O23, O29, O30 and O32 the stronger candidate changes from V9548 at 0.02 to V9430 at 0.18. This is a physical-parameter sensitivity within the model. It differs from a sign change on numerical refinement.

| 64³ conductance check | β = 0.02 | β = 0.06 | β = 0.18 |
|---|---:|---:|---:|
| Pilot, V9430 / V9548 / unresolved | 1 / 7 / 0 | 1 / 4 / 3 | 5 / 1 / 2 |
| Reserved, V9430 / V9548 / unresolved | 4 / 19 / 1 | 5 / 16 / 3 | 10 / 7 / 7 |

With the preceding 32³ response as predictor the additional 144 reserved cases have MAE 0.003756. The fitted ridge and GP residuals reduce that to 0.000162 and 0.000190. Using the same priority formula, all three policies gain four newly resolved decisions at a quarter budget and eleven at half budget. The full paired reference cost is 1.481 CPU-hours. This supplementary evaluation reinforces the distinction between estimating a scalar and choosing a useful refinement. [Figure 9](../figures/09_Paired_reversals.pdf) · [Numerical transitions](../data/second_margins.csv) · [Cost replay](../data/resolution_value.csv) · [Scores](../data/second_scores.csv)

## Larger networks | the strongest design signal is access

All 54 core and 27 optional size loads passed. The paired access comparison uses 27 distinct generated solid networks. There are only three realizations per family and size. The two bath runs in each pair share exactly the same geometry, grains and orientations. All 27 pairs add the intended connected area. **No degenerate pair** was treated as an effect. At the 125 nm screening pitch the mean and SD below pool the nine networks at each length to describe within-size dispersion. The family-specific estimates use three networks and are provided separately.

| Box edge | Sealed $t^*_{80}$ | Accessible $t^*_{80}$ | Sealed $D_0t_{80}$ (µm²) | Accessible $D_0t_{80}$ (µm²) | Paired time reduction |
|---|---:|---:|---:|---:|---:|
| 4 µm | 0.3056 ± 0.0065 | 0.2526 ± 0.0040 | 4.89 ± 0.10 | 4.04 ± 0.06 | 17.32 ± 0.79% |
| 8 µm | 0.1824 ± 0.0048 | 0.1455 ± 0.0042 | 11.68 ± 0.31 | 9.31 ± 0.27 | 20.24 ± 0.74% |
| 16 µm | 0.1233 ± 0.0023 | 0.0943 ± 0.0024 | 31.56 ± 0.58 | 24.13 ± 0.61 | 23.54 ± 0.72% |

All 27 time savings exceed the combined mesh and time movement and retain sign. The finer 62.5 nm axial S01 comparisons retain reductions of 17.07% at 4 µm and 19.64% at 8 µm. The normalized clock shrinks with size as the dimensionless exchange coefficient rises and the normal-resistance and sheet coefficients decline. Multiplication by $L^2$ reverses that trend. The 16 µm open case still requires about six times the scaled time of the 4 µm open case. No assumption about absolute diffusivity is needed for this comparison.

Opening the slot reduces peak spread in 22 of the 27 networks, leaving five abstentions. At 80% fill the split is 12 reductions, 12 increases and three unresolved. The direction is size dependent. Eight of nine 4 µm networks have **higher** late spread with access, whereas eight of nine 16 µm networks have **lower** late spread. Additional exchange creates new gradients as well as shortening the distance to an active surface. Faster mean uptake therefore does not guarantee a more uniform interior at every state. [Time and spread tests](../data/all_access_checks.csv) · [Per-family savings](../data/access_by_family.csv) · [Scale changes](../data/scale_deltas.csv)

The 95th-percentile nearest-void distance decreases from 1.35 to 1.00 µm, 2.50 to 1.71 µm and 5.00 to 3.28 µm when the slot becomes accessible. Additional exposed areas are 15.375, 58.875 and 239.5 µm². Pitch and dimensional material properties are controlled, but target solid fraction is realized as 0.786, 0.756 and 0.760. The 4 µm raster is visibly coarser relative to slot width. Axial counts rise from 9 to 581–584 and equiaxed counts from 20–23 to 1,225–1,229. Radial mean equivalent diameters shift from 1.89 to 2.09 µm. Effects across sizes can include voxel shape, grain size and slot scaling. Compare [geometry statistics](../data/family_statistics.csv) and the [underlying measurements](../data/input_parameters.csv) before attributing a trend to size alone.

On regenerated families, axial conductance beats radial conductance on all nine size-block comparisons, with average advantages relative to radial of 5.56%, 6.17% and 6.73%. These networks use discrete texture proportions. They are a different experiment from the matched Site 5 perturbations. The exact-mask U12 late-spread result does **not** generalize uniformly to new equiaxed networks. At 16 µm, the radial family has lower late spread on two of three sealed comparisons, and the third is unresolved. [New-family ranks](../data/size_rank_counts.csv) · [Matched volumes](Field_dictionary.md)

## Simulation ML | error and decision value diverge

On 24 withheld blocks each scalar task has 216 responses. All models use identical eligible references. For the GP the interval is for a latent correction. Its coverage is a diagnostic, without test-set recalibration. The confidence ranges below are paired 95% bootstrap intervals on **coarse MAE minus model MAE**, not on the model MAE itself.

| Target | Coarse MAE | Ridge MAE | GP MAE | Ridge gain interval | GP gain interval |
|---|---:|---:|---:|---:|---:|
| $G^*$ | 0.008747 | 0.000341 | 0.000430 | 0.008322–0.008488 | 0.008205–0.008422 |
| Peak $\sigma_{c^*}$ | 0.000440 | 0.000052 | 0.000068 | 0.000378–0.000397 | 0.000358–0.000385 |

Ridge gives the smaller block error on 19 of 24 conductance blocks and 17 of 24 peak blocks. The exploratory 95% intervals for GP minus ridge block MAE are 0.000042–0.000137 and 0.000006–0.000027. These are conditional comparisons on one discrete refinement task, without multiple-testing adjustment. They establish neither a superior physical model nor stronger prediction on real electrodes.

The nominal 90% GP intervals cover 19.0% of conductance responses and 31.5% of peaks. Of the 216 forecasts per task, 69 and 74 have a feature outside the pilot range. Even in-range coverage is only 12.9% and 30.3%. Poor calibration cannot be ascribed solely to extrapolation. At 16 µm both residual models **increase** peak MAE versus coarse physics (0.003041 ridge, 0.001846 GP, 0.000524 coarse), even though both improve conductance error. All 16 µm inputs are outside training support. [Scores by regime](../data/prediction_scores.csv) · [Calibration diagnostic](../data/GP_diagnostics.csv) · [Paired ridge–GP comparison](../data/ridge_GP_paired.csv)

At a quarter of the block budget, coarse, ridge and GP identify 10, 9 and 10 changed conductance decisions and 11, 12 and 12 changed peak decisions. In each task, each method finds a single grid sign reversal. The other changes are abstentions. The corresponding changes per reference CPU-hour are 497, 433 and 497 for conductance and 13.7, 14.9 and 15.1 for peak. At half the budget, all three find 23 peak changes. Under a strict 25% CPU cap, ridge fits five conductance blocks, finding eight changes, and the other two fit six, finding ten. Small differences on these correlated selections do not justify a new acquisition policy. Keep physics as the default screen. Ridge is an optional simulator correction within the tested regime. Require a qualified reference before deciding a near tie. [Block budgets](../data/active_cost.csv) · [CPU caps](../data/equal_time_budget.csv)

## Which measurement is worth acquiring?

At 32³ and step 0.00125 the remaining whitened log-resistance sensitivity after projecting out nuisance parameters rises from 0.00082 for five inventory values to 0.862 with depth, 4.62 with a jump and 5.67 with a normal current. Bulk and exchange priors add little under the assumed precision. Even the optimistic linearized half-width is about 0.346 in log resistance, outside the tested ±0.18 perturbation range. No local interval closes across either noise assumption or the other mesh and step choices. No NMC811 measurement supplied a co-located jump and independent normal current. **Do not assign a calibrated normal resistance.** [Information study](../data/profile_summary.csv)

The next decision should come from matched NMC811 particles with independently characterized electrolyte access, current, state and registered orientations. Preserve an untouched batch for the ML comparison. Prioritize the axial family for steady screening and U12 as a late-uniformity comparator on the original mask. Retain V9548 as the low-resistance and reversal control. Hold the multi-particle electrode model, transformer search, full-cell timing claims and cross-chemistry parameter substitution. [Proposed measurement specification](Data_request.md)

