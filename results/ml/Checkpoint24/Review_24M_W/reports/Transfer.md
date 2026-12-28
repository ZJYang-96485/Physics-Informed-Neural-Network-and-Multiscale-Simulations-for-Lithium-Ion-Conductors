# When coarse transport improves a prediction

**Use a particle-specific calibration for surface lag when the geometry is known.** A 24³ fit transferred across the two withheld profiles and both placements on all six new simulated networks. A ridge model using a smaller 16³ calibration was a useful approximation. Orientation descriptors alone missed a pair of tests on one network and reversed the predicted texture effect on another. These are open-loop particle results at fixed temperature. The test supplies neither an experimentally assigned particle nor a cell-level charging result.

[Figure of paired effects](../figures/Texture.pdf) · [Prediction comparison](../figures/Transfer.pdf) · [Waveforms](../figures/Response.pdf) · [Coefficient sensitivity](../figures/Controls.pdf)

## Sampling design and numerical target

D48 and D111–D118 supply nine exposed training geometries. Six new synthetic geometries, D119–D124, were held together with both textures. Each new geometry has two wall states and two desired profiles. We required the RMS and endpoint tests on both mesh placements for each of 48 combinations. The 96 placements use 288 direct trajectories including step controls. Repeated placements, histories and textures do not increase the independent count beyond six.

The 24³ and 16³ fits use **the new particle's own** three coarse calibration pulses. The geometry-only predictors never see those responses. All modalities forecast the held ramp and interrupted drive before their fine histories were calculated. Compare 48³ references with 32³ and a second 32³ run at half steps. Raw error is time-weighted lag RMSE divided by reference lag RMS. Add the mesh, integration and floor allowances to the numerator and subtract them from the denominator for the engineering test. Require every nominated endpoint to be within 631.04 mol/m³ with allowance. No model decision changed under a stricter check of every recorded interval, including 0.125 s. [Methods](Methods.md) gives the equations and assumptions.

## How much does each input buy?

| Model | Mean raw error | Mean with allowance | Complete comparisons out of 48 | Entire networks passing out of 6 |
|---|---:|---:|---:|---:|
| Equal-area sphere | 58.09% | 60.68% | 0 | 0 |
| Shared response | 18.66% | 20.60% | 14 | 0 |
| Area only | 11.38% | 13.20% | 22 | 0 |
| Earlier response | 7.88% | 9.64% | 24 | 0 |
| Opposite texture | 21.55% | 23.53% | 7 | 0 |
| Geometry ridge | 11.65% | 13.47% | 19 | 0 |
| Geometry and orientation ridge | 3.61% | 5.30% | 46 | 5 |
| Direct 16³ fit | 5.13% | 6.85% | 48 | 6 |
| 16³ pulses and ridge | 2.93% | 4.61% | 48 | 6 |
| Direct 24³ fit | 2.44% | 4.12% | 48 | 6 |

Complete [scores](../results/fresh_scores.csv), [paired decisions](../results/paired_decisions.csv), [network summaries](../results/parent_summary.csv) and [bootstrap results](../results/paired_bootstrap.csv) retain every miss. The paired decrease in raw error from area only to the 24³ fit was **8.94 percentage points** with a 95% network bootstrap interval of 5.32–13.09. For the 16³-assisted ridge the corresponding decrease was 8.45 points, interval 4.79–12.49. Relative to the 24³ fit its mean error was **higher by 0.49 points**, interval 0.15–0.81. These percentile intervals use 20,000 equal-network draws with seed 240013. They describe sensitivity to six sampled networks. They do not include uncertainty in material constitutive laws, multiple comparisons or experimental transfer.

The largest 24³ error with allowance was 6.132% on D122, open F during interrupted extraction on the unshifted mesh. The largest guarded switch error was 273.26 mol/m³ across this model's 96 placements. The orientation-only ridge missed both D121 open R waveforms, reaching 11.08% on interruption. Excluding D124, whose natural nine-axis sequence recurs in the regenerated D88 family, changes the mean raw 24³ error from 2.44% to 2.52%. The full geometry is distinct. Both the original analysis and this sensitivity keep all failed cases.

## Does the sign transfer?

For identical inventory and fixed wall access, define the texture contrast as F minus R in bulk-to-surface lag. For a single texture define access as blocked minus open. A negative texture contrast means a smaller surface deficit in F. At each placement, add the two pointwise numerical allowances. Take the outer interval over both placements and require it to exclude zero. Time averages use interval durations. A good pooled RMS alone does not guarantee a correct sign.

| Contrast | Mean over 900 s, mol/m³ | At 900 s, mol/m³ |
|---|---:|---:|
| F minus R at matched access | −156.66 [−218.90, −94.96] | −48.78 [−80.63, −24.31] |
| Blocked minus open at fixed texture | +246.54 [232.72, 261.94] | +80.22 [67.00, 93.94] |

Brackets give the paired network bootstrap intervals after averaging equally over the other two factors. These additional intervals are descriptive. [Numerical envelopes](../results/fresh_signs.csv) for individual comparisons serve a separate purpose.

- At 900 s, 22 of 24 texture contrasts were resolved. All 22 had smaller lag in F. D123 under the ramp remained unresolved at both wall conditions. For the time mean, both open cases on D120 were unresolved. The 24³ predictor recovered every resolved sign in both summaries and all 24 access signs in each. Swapping texture reversed every resolved texture sign. The earlier open-wall D115 counterexample precludes a universal sign claim.
- The orientation ridge predicted positive open-wall F minus R effects on D120 at 900 s, even though both direct numerical intervals were negative. During interrupted extraction the direct contrast was −28.26 [−36.12, −20.48] mol/m³ and the ridge predicted +1.54. On the ramp the direct contrast was −9.57 [−12.96, −6.20] and the ridge predicted +1.78.
- The history-dependent regional flux interaction is a different quantity. This cohort was held for aggregate transfer only. Spatial qualification is assessed separately on D48.

## Computational cost

The [cost replay](../results/fresh_cost.csv) uses the same registered accuracy target and two test histories, with the original calibration run times and timed reconstruction of the fits. CPU preparation and inference, median per new arm, took 3.48 s for the direct 24³ response, 1.04 s for the 16³ fit and 1.05 s for the 16³-assisted ridge. Both modal histories together used about 0.85 ms after calibration. The maximum guarded errors were 6.13%, 9.97% and 6.93%, respectively. The simplest fast model barely cleared the 10% limit.

Accounting for all exposed development simulations and feature extraction, the assisted ridge costs approximately 193 s to establish plus 25 s for 24 new arms. The direct 24³ fit needs about 85 s for those 24 arms. Reuse of existing training data changes the marginal cost. The orientation-only model is fast but missed the common acceptance test. Timing is specific to this CPU under concurrent load. The sums of worker elapsed times are workload estimates and should not be read as campaign elapsed time.

A [second benchmark](../results/runtime_matched.csv) on exposed D48 uses four interrupted B/O cases whose predictions and direct 32³ traces both passed against the same 48³ controls. Computing the compact response for 210 intervals took 0.71–0.74 ms per trajectory with inputs in memory. The direct run took 2.44–2.60 s and additionally computed spatial states. Counting 8.37–9.10 s to generate and fit each response, repeated use recovered this overhead after about four histories. There is no corresponding speed claim for obtaining a full local vector field.

## Separate surfaces and model limits

During interrupted extraction the Q control exposes the entire slot at quarter exchange. Treating the bath as though all wet faces had unit exchange misestimates the solid-side trace by up to 1277.06 mol/m³ on D48RQ. A separate nonnegative fit to exterior and slot means increases RMS error on the combined trace from 13.92 to 47.28 mol/m³ for that case. It can estimate the return current, with 0.076 pA RMS error in the slot, but is retained only as a [sensitivity](../results/separate_surfaces.csv). The single wetted mean remains the v1 output. Dry exchange stays zero. The lookup of a nonlinear local exchange factor at the mean concentration is quantified separately. It omits the actual local overpotential law and cannot establish a voltage gain.

The 1600 s fitted coefficient is not robustly identifiable. For example, D48FB changes from about 8.19 × 10⁻⁵ to zero when the long calibration is dropped. Even the longest rest observes only two slow time constants. Do not interpret the pole weights as intrinsic kinetic constants or use this one-temperature experiment to infer an activation energy.
