# What information did the predictors use?

**Neither experiment identifies the contribution of a measured grain network.** The 3D calculation predicts a response to a controlled change in a synthetic solid. The experimental models receive electrical histories and, in some variants, a fixed transport response or memory basis. Neither data source supplies a registered grain map paired with its voltage trace. The fixed 37-mode terminal memory can be reproduced by a circuit with those same modes. That equivalence is specific to the reduced kernel.

## Three levels of prediction

| Level | Inputs and fit | What can be tested |
|---|---|---|
| Physical benchmark | Prescribed geometry, inventory, current, diffusion, sheet conductance and reaction law. No fitting to 2327 or MJ1 voltages | Conditional sign and magnitude of paired voltage and exchange contrasts, under the stated mesh checks |
| Empirical controls | 2327 pre-pulse and electrical states. MJ1 development average at matching rate, charge curve, resistance, temperature and RC variants | How much previous measurements, protocol and conventional polarization explain |
| Hybrid | Fixed simulated excess polarization with a fitted gain and electrical coefficients for each 2327 variant. On MJ1 a transport-derived memory kernel with a fitted scalar gain | Increment above the same electrical and spherical controls. Coefficients are conditional on their reference functions |

There is no uncalibrated full-cell 3D forecast here. The 4 V origin of the simulated intervention sets a reference. Comparing that offset with a measured terminal voltage would mix a working-electrode potential with a different cell. The area control in MJ1 is the common no-added-memory reference. The equal-specific-area particle in the direct experiment is a diffusion calculation. Keep these distinct.

## How much does the measured reference matter?

On the same 12 evaluation pulses the [prescribed calculations](kuhn/summary.csv.gz) give a useful negative control. The original coupled absolute law misses by 271.396 mV on the loaded metric. Replacing its starting potential by the observed pre-pulse median reduces that error to 6.317 mV. The area sphere moves from 271.023 to 6.690 mV. The ordering switches with the voltage reference. The anchored comparison still consumes an experimental input even though it fits no new coefficient. Removing a constant offset leaves the coupled rest endpoint and curve errors at 1.721 and 1.176 mV. These are separate from the calibrated comparisons below.

## One positive electrode, repeated pulses

[Methods and scoring](kuhn/METHODS.md) · [Parameters](kuhn/parameters.json) · [Analysis](kuhn/README.md) · [Figure](kuhn/diagnostic.pdf)

Pulses 1–18 supplied the earlier calibration with chronological validation, 19–24 are diagnostics, and 25–36 are a retrospective evaluation. Preserve the order and the short reverse current. The target is a conditional voltage response to an available imposed current history. Each pulse has equal weight in the final average. Within each pulse, score absolute loaded residuals by charge and rest residuals by elapsed time. Retain both the endpoint and the waveform.

For pulse $i$, let $A_i$ be the median voltage in the last five seconds before the pulse and $q_i$ the extracted charge already passed. On the native clock change all seven original estimates by the same quantity

$$
\widehat V_{\rm sec}(t)-\widehat V_{\rm fixed}(t)=
\left[\frac{A_i-A_{i-1}}{q_i-q_{i-1}}-48.02116104430518\right]\,[q(t)-q_i].
$$

Voltage is in mV, charge in mAh. The first pulse keeps the reference slope. Both anchors precede the new pulse. Slow relaxation and reference drift can affect the secant. The voltage increment is constant during zero-current rest and therefore cancels in the recovery difference. No same-trace OCP extraction enters training or scoring.

- Coupled loaded MAE fell from **3.214 to 2.546 mV**. The area sphere moved from 3.289 to 2.622 mV. The paired advantage changed by just **0.64 µV**.
- At the higher current, the coupled MAE rose from 5.676 to 7.765 mV. Pulse 25 improved by 6.87 mV while pulse 26 worsened by 11.05 mV. The next ten pulses benefited, from 2.722 to 1.503 mV. This split confounds protocol with prior lithium removal.
- The coupled advantage over area after correction was **75.50 µV** against 105.73 µV of summed sensitivities. The components were 4.92 µV observation, 47.09 µV numerical and 53.73 µV from a hypothetical ±5 K perturbation. The wider physical challenge reaches 1.757 mV. These are sensitivity calculations, without a coverage probability. Compared with the area sphere, the coupled model had 33.44 µV lower recovery waveform MAE and 33.98 µV higher endpoint MAE. The secant changes neither recovery metric. The full gate remains closed.

[Per-case residuals](kuhn/case.csv.gz) · [Paired gains](kuhn/paired.csv.gz) · [Causality checks](kuhn/causality.csv.gz) · [Sensitivity](kuhn/sensitivity.csv.gz) · [Decision gates](kuhn/decision.csv)

## Eight cells, one test start

See [the cell findings](mj1/FINDINGS.md) for the voltage sign change at 300, 580 and 900 s, device transition logs and power checks.

[Cell methods](mj1/README.md) · [Controller](mj1/models.py) · [Fit archive](mj1/frozen/fit.json.gz) · [Fixed spectra](mj1/data/basis.json) · [Figure](mj1/diagnostics/mj1.pdf)

Fit on cells 1–4 and keep 5–8 intact. There is no fresh cell validation cohort for choosing between these diagnostics. The restricted calibration excludes 3C from model fitting. A 240 s prefix of the test itself remains available. The free forecast integrates to 900 s. A same-rate development mean is eligible only if that rate was available. The controller switches from current control to a scalar voltage constraint. A voltage near 4.2 V during taper provides little discrimination. Score the 240–900 s counter increment in mAh and current MAE in A from the first measured sample at or above 4.1995 V through 900 s. Censored onsets supply no taper score.

With $x$ equal to step charge divided by 3 Ah, the voltage terms are the development C/20 curve, intercept, linear state adjustment, $I R(x)$, a coefficient on $\operatorname{asinh}(I/3.5\,\mathrm A)$, a temperature term, optional polarization memory and a shared prefix offset within each law. The original $R(x)=R_l(1-x)+R_hx$ becomes

$$
R(x)=R_l(1-x)^2+2R_m x(1-x)+R_hx^2.
$$

The extra resistance is bounded to 1–200 mΩ. The 37 time constants and normalized nonnegative spectral weights stay fixed. One fitted gain scales the memory. Its backward Euler update uses the interval current and the same candidate endpoint as the controller. A bank of RC branches implements this recurrence. An identical terminal response cannot identify a unique 3D structure.

| 3C evaluation, four held cells | Added charge MAE (mAh) | Taper MAE (A) |
|---|---:|---:|
| 37 modes, linear, all rates | 63.375 | 0.736 |
| 37 modes, quadratic, all rates | 5.153 | 0.148 |
| Same-rate mean | 7.725 | 0.084 |
| 37 modes, linear, lower rates only | 82.847 | 0.962 |
| 37 modes, quadratic, lower rates only | 7.982 | 0.162 |

The resistance law helps at 3C, including the excluded-rate test. Against the seven-mode control the corrected all-rate improvements were only 0.00834 mAh and 0.000082 A. The restricted charge comparison reverses sign. Both are within numerical sensitivity. At 2.5C the all-rate change worsened error from 3.35 to 14.51 mAh and 0.167 to 0.394 A. At 2C the added-charge error was about 0.037 mAh with all four measured taper events censored. A single aggregate would conceal these differences.

### Can flagged training blocks change the ranking?

A [post hoc crossed removal](mj1/explore/run.py) holds all four evaluation cells fixed and reruns the lower-rate quadratic model. Positive values favor the 37-mode feature. The [table](mj1/explore/tables/contrasts.csv.gz) includes individual comparisons. The two originally specified corners reproduce all 48 prediction hashes.

| Removed development blocks | Sphere gain (mAh) | Sphere gain (A) | Electrical gain (mAh) | Electrical gain (A) |
|---|---:|---:|---:|---:|
| None | +2.590 | +0.00910 | +5.974 | +0.03152 |
| C/20 of 1 and 4 | +2.546 | +0.00877 | +5.418 | +0.02679 |
| 2.5C of 2 and 3 | −1.370 | −0.01308 | −1.330 | −0.01530 |
| Both | −2.484 | −0.01754 | −2.653 | −0.02122 |

Removing the two dynamic blocks improved the 37-mode model itself from 7.982 to 5.467 mAh. Its controls improved further. A clean quantized fixture can trigger the midpoint screen. Removing blocks also changes cell composition and state coverage. **The ranking depends on the calibration mix. The data do not establish that a sensor artifact caused this dependence.** Treat this as a stress test. Do not use it to select a new deployment model.

**Do the flagged voltages explain the reversal?** The [matched training records](source/mj1/README.md) contain two 32 s linear ramps. The [post hoc test](source/influence/README.md) removes the 13 points from those ramps that enter the voltage regression. This raises BE37 charge error to 8.622 mAh while leaving both advantages positive. Removing all 360 voltage rows from the two steps reverses both comparisons even when the thermal fit remains fixed. Four of six possible paired omissions of entire 2.5C blocks produce a reversal on both metrics, including the unflagged pair 1 and 4. [Figure and scores](source/influence/influence.pdf)

Suffix deletion and permutation probe leakage. Recorded-state substitutions are diagnostics made after scoring. At 900 s the original 3C model's mean free voltage error was about −0.125 mV. Substituting recorded states exposes about −66 mV. Excess current and accumulated charge had hidden much of the law error. Preserve whole cells in omission tests and bootstraps. Four held cells from a shared start do not measure between-run or between-laboratory uncertainty.

[Predictions and per-cell errors](mj1/scores/primary.csv.gz) · [Controller receipts](mj1/frozen/controllers.csv.gz) · [Suffix tests](mj1/scores/leakage.csv.gz) · [Cell omissions](mj1/scores/leave_one_out.csv.gz) · [Perturbations](mj1/scores/sensitivity.csv.gz) · [State substitution](mj1/scores/state.csv.gz) · [Gates](mj1/scores/screen.csv.gz)
