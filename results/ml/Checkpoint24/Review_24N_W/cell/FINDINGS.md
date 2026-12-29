# MJ1 whole-cell decision

**No incremental 3D contribution was identified.** At 3C the same-rate mean of four development cells predicted the next four cells more accurately than the replacement area-only controller. A spherical diffusion filter and the averaged simulated memory filter each received essentially zero fitted gain. That is a result for this calibration and this cell family. It does not measure the contribution of real grain boundaries.

[Methods and replay](README.md) · [Frozen input plan](PLAN.md) · [Per-cell scores](scores/per_case.csv) · [Paired differences](scores/paired.csv) · [Trace and clock checks](scores/native.csv) · [Physical support](scores/support.csv)

## What was measured

All eight initial [Kim et al. v1](https://data.mendeley.com/datasets/75dyz5mt6d/1) workbooks matched the archived SHA-256 inventory. The electrical and temperature records matched on DataPoint and date over 2,375,352 rows. Each initial 2C, 2.5C and 3C charge had 1 s spacing, with no duplicate times. Their programmed end conditions include a 3,600 s limit and a 0.175 A cutoff. All 24 steps reached 3,600 s with current still above the cutoff. No physical cutoff was observed through 900 s. The two-stage aging cycle was excluded.

| Initial program | First 4.1995 V proxy, native 1 s | Earlier 2 s export | Mean native Q at 900 s | Mean shortfall versus ideal CC |
|---|---:|---:|---:|---:|
| 3C | 583–602 s | 584–602 s | 2.377171 Ah | 247.83 mAh |
| 2.5C | 785–804 s | 786–804 s | 2.158287 Ah | 29.21 mAh |
| 2C | Censored | Censored | 1.750021 Ah | −0.02 mAh |

These are four previously assessed test cells at each rate. The first 1% current decline after startup occurred at 584–603 s at 3C. The native label combines CC and CV. Sampling the terminal voltage therefore supplies a proxy for taper, without a separate measured transition flag. The three 24E copies of each measurement agreed exactly. Current, voltage, temperature and the reconstructed 1 s trapezoidal charge at every exported 2 s clock also agreed within 10⁻⁷ in their respective units. The primary charge score uses the native capacity counter. Over 0–900 s, its largest absolute difference from integrated current was 0.00365 mAh. Native terminal work agreed with integrated electrical power within 0.00015 Wh.

## What the frozen forecasts predict

The [five controls](forecast/fit.json) used cells 1–4 for calibration. Cells 5–8 supplied measured information through 240 s inclusive. The remaining inputs were withheld until [the predictions](forecast/predictions.sha256) were fixed. These are retrospective comparisons on reused cells. Native and earlier aggregate results cannot establish new-specimen independence. The replacement models have different calibration and parameterizations from the earlier Mac study.

| 3C comparator | Absolute Q error (mAh) | Taper current MAE (A) | Timing MAE (s) | Suffix voltage MAE (mV) | Suffix T1 MAE (K) |
|---|---:|---:|---:|---:|---:|
| Area only | 63.38 | 0.736 | 19.00 | 7.54 | 1.85 |
| Sphere | 63.38 | 0.736 | 19.00 | 7.54 | 1.85 |
| Two electrical modes | 63.66 | 0.739 | 19.00 | 7.59 | 1.85 |
| Simulated memory filter | 63.38 | 0.736 | 19.00 | 7.54 | 1.85 |
| Same-rate mean | 7.72 | 0.084 | 9.75 | 2.78 | 1.88 |

The charge metric is the absolute error in the 240–900 s increment. Taper MAE starts at the **observed** proxy even when the model is still at constant current. The same-rate mean reduced both primary errors in all four 3C cells. The paired changes versus area-only were −55.65 mAh [−63.09, −43.13] and −0.652 A [−0.717, −0.531], using 10,000 resamples of whole cells with seed 240301. Its signed mean charge error was −5.26 mAh. It missed one case by −18.20 mAh. This empirical control had already observed four training trajectories at exactly the commanded rate. It cannot extrapolate to a new current program or explain particle structure.

**The strongest contrary check is 2.5C.** The same-rate mean achieved 3.24 mAh and 0.096 A versus 3.35 mAh and 0.167 A for area-only. Both paired differences include zero, −0.11 [−3.52, +4.99] mAh and −0.072 [−0.139, +0.042] A. At 2C none of the measured cells tapered and no model switched falsely. The taper MAE denominator is zero. The area-only controller's 0.037 mAh charge error coexisted with 28.26 mV suffix voltage MAE because the imposed current practically fixed charge. Separate pulse checks are essential.

## Why the new models disagree with the earlier aggregate scores

At 3C, the replacement area controller predicted taper 19 s late on average and overestimated current at 900 s by 1.12 A. Splitting its +63.38 mAh mean bias at the earlier and later proxies gives +0.010 mAh before either switch, +1.683 during unequal phases, +61.684 during common taper and −0.002 in quadrature residual. Most of the bias accumulated after **both** curves were already tapering. Temperature at 900 s was overpredicted by 3.34 K on average. Unlike the narrower historical temperature calibration, our development fit includes 3C trajectories through 900 s and covers sensor readings between 25.12 and 65.13 °C. Every test suffix lay within that observed range. This broader calibration does not guarantee a correct thermal law.

With a half-second simulation step the maximum change in signed charge error was 0.00043 mAh and the sampled proxy time did not change. Allowing separate prefix offsets changed charge error by up to 0.453 mAh and taper current MAE by at most 0.0052 A. Root residuals stayed below 1.3 × 10⁻¹² V. [These checks](scores/sensitivity.csv) leave the 3C discrepancy largely unchanged. The old 5.09 mAh area result and 5.78 mAh sphere result concern different models. Their per-cell forecasts and executable were unavailable. The voltage law, thermal approximation, low-rate reference, training programs and shared prefix correction here are explicit replacements. The experiment does not localize the discrepancy between the two implementations to any single difference.

## Does a memory term carry distinct information?

The calibration minimizes training terminal voltage error with nonnegative filter gain and carries the state

$$
z_{n+1}=z_n e^{-\Delta t/\tau}+I_{\rm mid}(1-e^{-\Delta t/\tau}),\qquad
\Delta V_{\rm memory}=g\sum_j w_j z_j,\quad g\ge0.
$$

The sphere and simulated filters reached their lower gain bounds, 4.40 × 10⁻²¹ and 1.59 × 10⁻¹⁵ Ω. Tiny error differences and per-cell wins at roundoff scale carry no meaning. The 20 s electrical mode received 0.632 mΩ and its 200 s companion effectively zero. Small fitting gains did not improve 3C current forecasting.

A [post-hoc diagnostic](diagnostics/conditioning.csv) uses only **development** rows and leaves the forecasts unchanged. Let X contain the six base voltage terms and w the memory column. Compute $w_\perp=w-X X^+ w$. The ratio $1-\lVert w_\perp\rVert^2/\lVert w-\bar w\rVert^2$ measures how much of the memory column the nuisance variables already reproduce. These ratios were 96.96% for the sphere and 97.36% for the simulated kernel over 5,040 development times. Their unconstrained partial slopes were negative. The positive gain remained on the zero boundary after omitting each development cell in turn. At a fixed 5 mΩ, a simulated filter alone adds a 27.48 mV RMS term. Allowing the other coefficients to adjust leaves just 2.34 mV RMS orthogonal to the base predictors and increases the fitted error by 0.93 mV. See the [gain sweep](diagnostics/profile.csv).

Restricting calibration to times after 240 s produces **positive** fitted gains of 17.82 mΩ for sphere and 9.66 mΩ for the simulated filter. However, the other columns then explain over 99.8% of each memory series. Training RMSE decreases by only 0.29 and 0.05 mV respectively. The gain is highly sensitive to the calibration window. These diagnostic regressions were never applied to the four held suffixes. This does not show that solid diffusion is absent. An electrical filter with the same time constants and weights would give the same terminal contribution.

## Where a 3D interpretation ends

At the generous 4.1990 cm³ ceiling, the absolute D48 limits are 5.1132 A and 0.634891 Ah. All 12 held commands exceed the current ceiling at onset for every arm. Inventory first fails at 218 s on all four 3C curves, 262 s at 2.5C and 327 s at 2C on the native clock. At 240 s the 3C inventory margin is already about −0.0651 Ah. Unknown active loading, exact composition, initial lithium, depth allocation, thermal state and lack of a cathode reference prevent a physical assignment. The transfer-filter experiment concerns an empirical temporal basis only. No full-cell model receives a rescaled measured current as a simulated particle boundary condition.

The independent verifier parsed Cell 5 step 36 separately. The sampled transition was at 587 s. The area error was 62.98772 mAh and 0.724114 A, matching the original scorer. All five Cell 5 predictions agreed on independent rescoring. All 144 signed charge decompositions closed, including grid and prefix sensitivities. The 36 suffix manipulation tests were byte-identical.
