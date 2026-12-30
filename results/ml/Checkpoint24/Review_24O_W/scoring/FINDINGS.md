# 2327 results on the measured charging current

**The coupled prediction had the smallest average loaded error among the matched models. Its advantage remained unresolved.** Against the development-selected area sphere, the gain was 0.07485 mV with combined sensitivity 0.10630 mV. On rest, the coupled prediction reduced curve error by 0.03344 mV but increased endpoint error by 0.03398 mV. None of the three additions passed the [loaded or rest decision](final/decision.csv).

## Evidence and scope

This is a retrospective comparison on one Kuhn 2327 charge record, measuring working-electrode voltage versus lithium. All 36 pulses have one sustained positive-extraction segment with full coverage and a supported 2–120 s recovery. The initial reversal entered the history. Measured current was supplied causally and the last five seconds of pre-pulse rest provided the primary voltage anchor. The 12 evaluation pulses span 8.935–11.057 mAh of prior extraction, beyond 0–5.026 mAh in fitting. Diagnostics 19–24 had no role in model selection. The four unassigned synthetic arms were averaged equally for each prediction. Neither arms nor repeated times increase the electrode count.

The full-branch scores were calculated during the separate post-deadline closeout. The [reduced branch](INTERIM.md) had already exposed the labels. All 36 overlapping reduced payloads matched in the [cross-check](../electrode/crosscheck.json). The scoring plan and programs stayed fixed.

## Matched additions on pulses 25–36

All entries are mV. Q is charge-weighted loaded mean absolute error. T is time-weighted loaded mean absolute error. D is mean absolute error of U(2)−U(120), and Y is mean absolute recovery-curve error over 118 s. Bias is prediction minus observation. The last two columns give mean absolute error for the interruption jump and the raw rest level over 2–120 s.

| Matched forecast | Q | Q bias | T | D | Y | Jump | Raw rest |
|---|---:|---:|---:|---:|---:|---:|---:|
| B | 3.34502 | −0.64512 | 3.34502 | 0.49430 | 0.46211 | 1.03939 | 6.05520 |
| B + extra RC | 3.34502 | −0.64512 | 3.34502 | 0.49430 | 0.46211 | 1.03939 | 6.05520 |
| B + area sphere | 3.28880 | −0.66808 | 3.28880 | 0.25692 | 0.30103 | 1.55253 | 5.78547 |
| B + volume sphere | 3.26116 | −0.68381 | 3.26116 | 0.26936 | 0.27570 | 1.45067 | 5.67233 |
| B + frozen 37 modes | 3.27228 | −0.69787 | 3.27228 | 0.28855 | 0.35926 | 0.93542 | 5.74376 |
| B + direct Robin with one-way observation | 3.27386 | −0.69691 | 3.27386 | 0.29349 | 0.36218 | 0.97423 | 5.74985 |
| B + coupled 3D | 3.21395 | −0.73268 | 3.21395 | 0.29090 | 0.26759 | 1.26157 | 5.59610 |

Blocked validation selected a 3 s pole in B. The selected extra 1 s term fitted zero gain, so its scores repeat B. The area sphere had lower development validation loss than the volume sphere. The volume sphere remains informative as a second comparator. Each physical addition used excess over its same-law uniform control and a fitted gain. The electrical baseline explained 97.70% of the coupled training feature's weighted squared norm. The unconstrained extra coefficients for that feature were positive on all three development folds but varied from 3.56 to 9.37. The final fitted gain of 4.450 is empirical. See the [training diagnostics](../electrode/development.json).

## Paired gains and sensitivity

Gain equals control error minus candidate error. Each cell below gives mean gain / combined sensitivity, in mV. The locked decision requires a gain greater than the sensitivity against B, the extra RC and the selected sphere. D and Y must both pass for rest. Positive gain alone is insufficient.

| Candidate compared with | Q | D | Y |
|---|---:|---:|---:|
| 37 modes vs B or extra RC | +0.07274 / 0.30911 | +0.20575 / 0.36352 | +0.10284 / 0.14513 |
| 37 modes vs area sphere | +0.01652 / 0.45627 | −0.03164 / 0.83432 | −0.05823 / 0.46891 |
| Robin vs B or extra RC | +0.07116 / 0.32570 | +0.20082 / 0.38862 | +0.09992 / 0.16074 |
| Robin vs area sphere | +0.01494 / 0.47407 | −0.03657 / 0.90400 | −0.06115 / 0.51293 |
| Coupled vs B or extra RC | +0.13107 / 0.78165 | +0.20341 / 0.98085 | +0.19451 / 0.53300 |
| Coupled vs area sphere | +0.07485 / 0.10630 | −0.03398 / 0.60402 | +0.03344 / 0.27790 |
| Coupled vs volume sphere | +0.04721 / 0.10173 | −0.02153 / 0.35729 | +0.00811 / 0.20449 |

Against the area sphere, the coupled loaded score improved on 10 of 12 pulses, with median gain +0.08344 mV and worst gain −0.03161 mV. It lost on pulses 26 and 36. The Q sensitivity interval extends from −0.03145 to +0.18116 mV. The largest terms were ±5 K temperature scenarios (0.05474 mV), mesh (0.03374), placement (0.01199), time refinement (0.00265) and voltage-step stress (0.00251). Smaller jitter and clock terms contributed about 0.00068 mV together. This sums worst observed paired movements by source. It has no confidence level. The temperature scenario assumes 40 kJ/mol activation energy and a changing thermal voltage. It does not use measured future temperature.

For D the coupled forecast improved on 6 of 12 pulses against the area sphere. For Y it improved on 10 of 12. The measured mean drop was 2.20886 mV. Coupled predicted 2.26429 mV and the area sphere 2.13226 mV. With every shape rescaled to B's predicted endpoint, Y error was 0.30510 mV for coupled and 0.26956 mV for the area sphere. Thus the nominal curve advantage did not survive the shared-endpoint comparison. The historical one-pole rest-only circuit scored 0.26276 mV on D and 0.27721 mV on Y. The historical two-pole circuit scored 0.33588 and 0.26303 mV. Those historical controls lack loaded predictions.

## Where the difference occurs

Entries are Q / D / Y, in mV. The same two models appear in each block. The diagnostic and subgroup comparisons are descriptive.

| Pulse block | Area sphere | Coupled 3D |
|---|---:|---:|
| Fit 1–18 | 4.06467 / 0.92339 / 0.72463 | 4.07425 / 0.93053 / 0.70102 |
| Diagnostic 19–24 | 5.55294 / 0.30739 / 0.56860 | 5.38894 / 0.46324 / 0.49763 |
| Evaluation 25–26 | 5.76104 / 0.31814 / 0.62806 | 5.67562 / 0.53972 / 0.56453 |
| Evaluation 27–36 | 2.79436 / 0.24467 / 0.23563 | 2.72162 / 0.24113 / 0.20820 |

The mean Q gains at higher and lower current were +0.08542 and +0.07274 mV, below their respective sensitivities of 0.14565 and 0.09843 mV. D gains reversed from −0.22159 to +0.00354 mV, with neither direction resolved. Current and duration vary together. The 1 mA pulses lasted about 2010 s and the 0.5 mA pulses about 804 s. Even at the repeated 0.5 mA program, observed D averaged 3.18455 mV on 1–10 and 1.98319 mV on 27–36.

The gain was concentrated in the first third of extracted charge. Coupled errors were 1.65610, 3.02969 and 4.95606 mV across thirds, versus 1.88299, 3.03162 and 4.95181 mV for the area sphere. Terminal errors were nearly identical at 5.93280 and 5.93542 mV. The worst coupled Q error was 9.58422 mV on pulse 25 and its median was 2.45794 mV. Pulse 36 shows a residual late-state problem. The coupled load bias was −7.01800 mV, and its predicted D rose only from 1.93828 to 1.94547 mV between pulses 27 and 36 while measured D rose from 1.71626 to 2.66973 mV.

## Physical scale and alternative explanations

These prescribed calculations use the nominal affine equilibrium and exchange law, without an electrical fit. The first two columns separate absolute voltage from pre-pulse-anchored change. Anchoring cancels in D and Y. Values are in mV.

| Physical scenario | Absolute Q error | Anchored Q error | Predicted mean D | D error | Y error |
|---|---:|---:|---:|---:|---:|
| Uniform, area-matched | 270.64809 | 7.06460 | 0 | 2.20886 | 1.52571 |
| Area sphere | 271.02258 | 6.69011 | 0.27631 | 1.93255 | 1.30777 |
| Volume sphere | 271.42408 | 6.28861 | 0.43986 | 1.76900 | 1.19751 |
| Frozen 37 modes | 271.58871 | 6.12415 | 0.61185 | 1.59701 | 1.09796 |
| Direct Robin | 271.60607 | 6.10662 | 0.58433 | 1.62452 | 1.12277 |
| Coupled 3D | 271.39557 | 6.31712 | 0.48786 | 1.72100 | 1.17598 |

The prescribed coupled mean drop was only 22% of the observed drop. The maximum loaded spread across its four anchored arms reached 1.188 mV, and the mean D spread was 0.308 mV. The uniform layer ignores spatial electrolyte polarization. No arm was assigned experimentally. Alternative state, inventory, reference and electrolyte explanations remain open.

Removing repeated voltage anchors from the fitted models raised Q error to 120.732 mV for coupled and 120.644 mV for B. The coupled addition with fixed unit gain and refitted baseline gave 3.31411 mV. A state-dependent equilibrium slope gave 3.81099 mV, and an additional state-dependent gain gave 4.63395 mV. Adding one-at-a-time changes to assumed exchange, diffusion, loading, slope and state laws expanded the coupled-versus-area Q sensitivity to 1.76407 mV. The Robin series lacks separate exchange, slope and state-dependent exchange histories. No separate strict algebraic perturbation appears in these measured-history scores. The [scenario coverage](../electrode/metadata.json) distinguishes these limits from missing nominal forecasts.

## Verification

The [coverage table](final/coverage.csv) records 36 of 36 predictions for each of 62 models and variants. Historical rest-only entries leave loaded and absolute metrics blank. Jobs `sFinal`, `sAuditFinal` and `sBytesFinal` scored the sealed forecasts, independently integrated the native series and reproduced all 16 files byte for byte. The independent reader checked 2,232 pulse-model rows and 128,016 paired values. The largest Q, T, D or Y discrepancy, including biases, was below 5×10⁻¹¹ mV. No new transport solves or model selection entered this closeout.

[Per-pulse errors](final/errors.csv) · [Split summaries](final/summary.csv.gz) · [Paired gains](final/paired.csv.gz) · [Sensitivity components](final/guards.csv) · [Decision checks](final/screen.csv) · [Event clocks](final/events.csv) · [Score receipt](final/receipt.json) · [Methods](METHODS.md)
