# 24N • Surface recovery, electrode voltage and charging

[Decision](DECISION.md) · [Equations](METHODS.md) · [Frozen plan](PLAN.md) · [Sources](sources.csv) · [Exposure](exposure.csv) · [Domain limits](support.csv) · [Exclusions](exclusions.csv)

The numerical reduction predicts recovery well on the scheduled D48 drives. That success does not carry through to measured voltage. A fitted template overshoots late recovery, while the prescribed physical calculation undershoots it. The first estimate learns an amplitude from earlier pulses. The second assigns material properties and active volume without fitting recovery. These opposite errors illustrate why a voltage residual cannot be assigned uniquely to a transport coefficient.

## What survives numerical refinement

The four variants share one 4 µm synthetic solid. F and R change the grain axes. O and B wet or block its internal wall. The prior has linear anisotropic diffusion with fast diffusivity 4 × 10⁻¹⁵ m²/s, an 8:1 ratio, finite interface resistance, a common bath and exact bulk inventory. The numerical drives use 298.15 K. We fitted one nonnegative 37-mode basis per arm to a separate on/off experiment using both 64³ placements and the original backward Euler clock. [Frozen coefficients](numerics/model.json) preceded the new direct tests. No classifier, neural model or geometry search entered.

The 96 primary trajectories covered 47,040 steps. Both placements had to meet the numerical criteria in the [paired analysis](pairs/README.md). A small absolute recovery error counts only when the reference difference is itself resolved.

| Frozen surface predictor | Whole histories inside / 16 | Long recoveries inside / 12 |
|---|---:|---:|
| New basis | 16 | 12 |
| v1 | 12 | 4 |
| FAST1 | 12 | 2 |
| Exported sphere | 3 | 1 |
| Same-calibration sphere | 0 | 0 |
| Zero lag | 0 | 0 |

The [worst guarded waveform error](numerics/summary.csv) was 8.26% and the largest guarded point error was 49.80 mol/m³. Paired MAE decreased relative to v1 in all 52 reported event groups. No sign reversed over 40,123 resolved contrast times. Those times belong to one solid. There were 33 misses and 46 unresolved cases in 528 prefix checks. At placement zero, a [96³ sensitivity](numerics/high.csv) retained all primary successes with a maximum 7.87% guarded waveform error. Grid movement did not decrease uniformly.

**History matters at fixed inventory.** Matching the last 60 s, stop current and total extraction still yielded [19.18–34.10 mol/m³ less recovery](numerics/recovery_contrasts.csv) than the flat drive. Both placements resolved this sign in FB, RB and RO. FO overlapped zero. The area and final inventory alone cannot encode earlier load history.

**Limits of the reduction.** Both old long regressions passed. At the first Pulse25 interruption the new prediction passed 2–120 s recovery in all four arms at both placements. Using an exponential update of the same weights gave zero arms passing both placements. At 0.125 s in FB, the [wet-face lag](numerics/calibration_events.csv) fell from 92.57 to 68.78 to 57.72 mol/m³ over 32³, 48³ and 64³ at shift zero. The adjacent 64³ cell gave 13.92. An instantaneous jump is poorly supported. The [oblique-flux diagnostic](tensor/README.md) increased the old gap from 14.79 to 17.34 mol/m³. The old [doublet](numerics/regression.csv) passed 7/8. FO at half placement fell from 10.48% to 7.66% on the [finer check](numerics/doublet_diagnostic.csv), where the worst arm reached 9.92%. The primary failure stands.

## Two routes to positive-electrode voltage

The [Kuhn 2327 record](https://zenodo.org/records/15537295) includes 1,375,794 native samples over 322,991 s. Sign reversal gives positive extraction and a net 40.20652 C. The first loaded-to-zero jump is 4.0046 mV. Zero to +120 s gives 7.4371 mV. Starting at +2 s gives **4.3860 mV**. The [historical 0.032 mV sphere estimate](electrode/lineage.md) lacks an identifiable implementation. No interpolation crossed a current discontinuity.

**Retrospective forecast.** One record supplied 18 training, 6 selection and 12 later pulses. The estimators used the recorded history up to interruption. [Full results](electrode/FINDINGS.md) give per-pulse errors, raw bias, timing and uncertainty. Endpoint and centered-curve MAEs in mV were 0.263 / 0.277 for one pole, 0.336 / 0.263 for two poles and 0.983 / 0.762 for the flat 3D template. Differences between the two circuits were smaller than timing and noise sensitivity. Across all ten late 0.50 mA pulses the measured mean fell to 1.983 mV from 3.185 mV early. The fitted template predicted 3.143 mV late. Every final pulse exceeded the training range in prior charge. Only zero recovery lost to the 3D template on both metrics beyond the prescribed sensitivities.

**Conditional simulation.** The disk scenario represents 13.34 mm³ of active material. The historical v1 allowance of [2.017 mAh](physical/v1_support.csv) cannot carry 11.168 mAh. A separate N24-COND1 calculation integrated the signed measured current through all 36 pulses, including the brief reversal and intervening rests. It assumed uniform initial lithiation of 0.79496, no history before the record, one depth, all current Faradaic and all four arms equally weighted. A slope of −1 V per unit lithiation sets the nominal positive-electrode potential. Exchange uses symmetric Butler–Volmer kinetics. We varied initial state, active volume, OCP slope, exchange, temperature, electrolyte polarization and drift as [specified](PLAN.md).

All [44 refinements and sensitivities](physical/results/audit.csv) completed 547,008 steps. Fractional concentration stayed within 0.29457–0.79497, with maximum normalized inventory error 3.18 × 10⁻¹³ or less. For the same final 12 pulses, the [unfitted results](physical/results/summary.csv) were as follows.

| Response | Mean drop (mV) | Drop MAE (mV) | Curve MAE (mV) |
|---|---:|---:|---:|
| Measurement | 2.209 | — | — |
| Direct, equal arms | 0.611 | 1.598 | 1.099 |
| Volume sphere | 0.439 | 1.770 | 1.198 |
| Area sphere | 0.275 | 1.934 | 1.308 |
| Zero lag | 0 | 2.209 | 1.526 |

The mean numerical allowance of 0.013 mV cannot account for the missing 1.598 mV. The four individual direct MAEs span 1.384–1.747 mV. Even 2/0.8 times the nominal direct drop gives only 1.528 mV on average under the linear sensitivity. Reference drift of ±1 mV per 120 s and the selected electrical relaxation scenarios can materially change the ranking. Derived OCV shares the tested record and covers only 11/12 final recoveries. Its apparent error is ineligible for validation.

**Surface agreement does not validate local current.** At +2 s the nominal 32³ [facet sensitivity](physical/results/boundary_check.csv) gives mean local RMS current densities of 0.00567 and 0.03399 A/m² for the transport and common-potential kinetic closures. The RMS mismatch is 0.02832 A/m² despite matching net current. This one-way comparison leaves local lithium flow unverified.

## Whole cells and design

[Kim v1](https://doi.org/10.17632/75dyz5mt6d.1) provided eight cells. Cells 1–4 trained the low-rate voltage reference, electrical and thermal fits and same-rate mean. The five [forecasts](cell/README.md) used cells 5–8 through 240 s inclusive and evolved without measured suffixes. The terminal model aggregates both electrodes and contact effects. Sphere and simulated filters add nonnegative voltage memory to the same area model. Base regressors already explained 96.96% and 97.36% of the development filter variance. The near-zero gains depend on calibration window.

The same-rate mean cut 3C errors by 55.65 mAh [43.13, 63.09] and 0.652 A [0.531, 0.717] against the new area model. These paired 95% intervals resampled only four whole cells 10,000 times. Of the area model's +63.38 mAh error, +61.68 mAh came from taper decay. Both 2.5C intervals include zero. All 2C events were censored. See [signed decomposition](cell/FINDINGS.md). The earlier Mac forecasts survive only in aggregate. Their different error levels cannot be compared as paired predictions.

Even a generous D48 assignment fails the 5.1132 A current ceiling at onset in all 12 cases. At 3C the 0.634891 Ah capacity limit fails at 218 s. These MJ1 cells delivered a mean 2.37717 Ah by 900 s at 3C. The separate design needs $0.70(5.1532)=3.60724$ Ah. At 10 A, $It/3600=2.5$ Ah is an ideal upper bound before taper or losses. No microstructure optimization can remove that deficit.

## Next experiment

Use a pilot matched pair with independently confirmed blocked internal access and two indexed orientation distributions. Hold chemistry, dimensions, active mass and volume, temperature, initial lithium, preparation and preceding history fixed. Measure wet area independently. Vary duration and current independently at matched prior charge. Record the last loaded sample, first zero and +2, 10, 30, 60 and 120 s with synchronized current, calibrated positive potential versus lithium and temperature. Include long rests, drift blanks and repeated reference checks. Retain the electrical controls. Set the actual operating conditions through an approved experimental protocol.

The [720 reconstructed contrasts](physical/results/design_limits.csv) support a conditional precision calculation. In the late 0.50 mA scenario at 120 s, FB−RB is about −0.175 mV. Deduct the mesh and temperature allowances and take the smaller separation from zero and the area sphere. Its minimum is 0.1461 mV. Applying the low slope and high loading factor $0.5/1.2$ leaves **60.9 µV**. Split this equally across four voltage readings, their combined timing effect and unmatched nuisance terms, allocating one third to each category. Thus each voltage error must stay below 5.07 µV and differential nuisance below 20.29 µV. With a pilot-verified upper slope $L$ in mV/s near the samples, the four independent clock errors must each be below $20.29/(4L)$ ms. At an illustrative $L=1$, use ≤5 ms. Recalculate if the measured bound is steeper.

The [corresponding per-reading budgets](physical/results/precision.csv) for 10, 30 and 60 s are 0.32, 1.87 and 3.26 µV. Prefer 120 s as the primary endpoint. The [native knots](electrode/results/scores/knots.csv) show steps around 191 µV and sample brackets around 20 ms, so this record cannot demonstrate such precision. An unmatched reference or polarization drift can swamp the contrast. Use the pilot to estimate between-electrode variance, then prespecify replication and reserve independent specimens before testing. Spatial claims also require registered, calibrated lithium imaging.

## Reproducibility

[Review checks](README.md#verification) cover the two prior reviews, 3,600 historical modal intervals and new forecast tests. The [pre-seal check](checks/preseal.json) rebuilt a 450-step FB/FO pair independently at 48³ to within 4.3 × 10⁻¹¹ mol/m³. Native Cell 5 scores and all 252 electrode scores were rechecked. A pre-fit clock correction and a preliminary interaction-order assertion are retained in the [exception log](exclusions.csv). The [verification record](verification.json) summarizes the final clean replay. The full source packet, complete job history and raw datasets remain local.
