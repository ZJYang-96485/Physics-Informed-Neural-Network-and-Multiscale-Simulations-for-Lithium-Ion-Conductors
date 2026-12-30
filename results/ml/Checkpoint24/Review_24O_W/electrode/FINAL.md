# What direct particle transport added to the 2327 forecast

**The coupled model lowered loaded error on 10 of 12 later pulses, but the gain remained unresolved.** Against the area sphere selected on development data, the mean improvement was 0.0749 mV. The combined sensitivity was 0.1063 mV. The coupled prediction also reduced mean rest-curve error by 0.0334 mV while increasing endpoint error by 0.0340 mV. Neither electrode result clears the [prespecified screen](../scoring/final/screen.csv).

## From the recorded current to a predictor

The two direct calculations use the same clipped D48 solid, the signed measured forcing and the initial uniform inventory. Each followed all 36 pulses and intervening pauses continuously on each of FB, FO, RB and RO. Each nominal 32³ trajectory used 11,740 accepted steps with zero rejected steps. Voltage is the working-electrode potential versus lithium under a uniform-layer assumption. Spatial electrolyte polarization and unknown reference drift remain possible sources of error.

- **Robin** first advances the solid with the linear boundary condition. A one-way observer converts the wet-area mean surface stoichiometry and mean exchange factor to voltage.
- **Coupled** solves the common potential and signed local Butler–Volmer currents together with the solid update, retaining solid half-cell resistance. At zero total current, opposing local currents can remain. The tangent case serves as a physics control outside this matched regression.
- **Matched addition** uses each arm's potential minus its uniform control at the same inventory, geometry and reaction law. Average these excesses equally across the four arms and subtract the pre-pulse value. Between direct solution times, hold the last causal excess and update the uniform contribution from the arriving current and cumulative charge. At first zero, solve the fixed-state constraint and forecast the rest without observing the subsequent voltage.

The [feature reader](../physics/features.py) checks the trajectory hash, arm, law and pulse count against stored solutions. The nominal, half-step, 48³, shifted-grid and ±5 K direct histories support all 36 pulses. The [coverage table](metadata.json) lists the available single-factor perturbations. Robin lacks separate slope, exchange and state-dependent exchange histories. No missing profile was substituted. The closeout used already completed transport histories.

## What the training data constrain

All models share the same prefix, globally defined equilibrium change and joint waveform loss. Pulses 1–18 supply training labels. The comparison controls were chosen by blocked validation within those pulses. The extra 1 s electrical resistance fitted to zero, leaving the electrical prediction equal to B within rounding. The original model lock and previously exposed reduced results are recorded in [METHODS.md](METHODS.md).

| Addition to B | Series Ω | 3 s Ω | Gain | Training RMS mV | Blocked MSE mV² | Feature energy explained by electrical columns |
|---|---:|---:|---:|---:|---:|---:|
| None | 5.806 | 5.843 | — | 3.4183 | 34.6072 | — |
| Robin | 5.441 | 3.978 | 1.300 | 3.4107 | 37.9757 | 97.00% |
| Coupled | 5.461 | 0.318 | 4.450 | 3.3761 | 35.8705 | 97.70% |

Both direct designs have rank three. Only 0.747 and 0.511 mV of weighted feature norm remained after projection for Robin and coupled respectively. The coupled gain changed from 8.72 to 7.61 to 3.56 to 4.45 as the training window grew from 6 to 10 to 14 to 18 pulses. At unit gain, refitting the electrical terms gave 3.4015 mV training RMS. Much of the fitted transport effect can trade off against the electrical polarization. The [gain profiles and fold fits](development.json) show why the fitted amplitude cannot identify diffusivity, exchange current, grain orientation or wet access.

## Evaluation and ablations

The independent scorer treated pulses 19–24 as diagnostics and 25–36 as evaluation. Each entry below is an equal-pulse mean absolute error in mV on the latter 12 interventions. Q integrates voltage error over sustained extracted charge. D measures the +2 to +120 s drop error. Y averages the recovery-curve error across those 118 seconds.

| Model | Q | D | Y |
|---|---:|---:|---:|
| B and selected extra RC | 3.3450 | 0.4943 | 0.4621 |
| Selected area sphere | 3.2888 | 0.2569 | 0.3010 |
| Volume sphere | 3.2612 | 0.2694 | 0.2757 |
| Frozen 37-mode addition | 3.2723 | 0.2886 | 0.3593 |
| Robin addition | 3.2739 | 0.2935 | 0.3622 |
| Coupled addition | 3.2140 | 0.2909 | 0.2676 |

Against the selected sphere the coupled loaded gains were 0.0854 mV on pulses 25–26 and 0.0727 mV on pulses 27–36. Both fell inside their respective sensitivity allowances of 0.1457 and 0.0984 mV. For all twelve, temperature and mesh contributed 0.0547 and 0.0337 mV to the [paired allowance](../scoring/final/guards.csv). These sensitivities describe specified scenarios and carry no statistical coverage.

| Loaded voltage ablation | Robin Q, mV | Coupled Q, mV |
|---|---:|---:|
| Prescribed absolute voltage | 271.606 | 271.396 |
| Prescribed change from observed prefix | 6.107 | 6.317 |
| Unit excess gain with refitted B | 3.290 | 3.314 |
| Calibrated excess with refitted B | 3.274 | 3.214 |
| Calibrated, only first prefix observed | 120.696 | 120.732 |
| Affine equilibrium slope | 3.857 | 3.811 |
| Affine slope and state-dependent gain | 4.699 | 4.634 |

The prefix carries substantial level information. When all rest shapes share B's predicted endpoint, the area sphere's curve error is 0.2696 mV versus 0.3051 mV for coupled and 0.3535 mV for Robin. The nominal coupled curve advantage therefore does not survive this shape comparison. [Per-pulse errors](../scoring/final/errors.csv) cover all 62 models. Training prior extraction spans 0–5.026 mAh and evaluation spans 8.935–11.057 mAh. Current and duration change together. These are repeated interventions on one previously examined working electrode, with no independent assignment of its microstructure.

## Verification

The [full receipt](receipt.json) seals the final forecasts. Direct-model scoring took place during the separate post-deadline closeout, after the earlier reduced assessment. All 36 original pulse payloads match the reduced lock, including the common models and perturbations. The [independent checks](crosscheck.json) cover 27 fitted specifications, with maximum forward difference 1.14 × 10⁻¹¹ mV and maximum trained-loss difference 6.58 × 10⁻¹⁴ mV². All three suffix interventions passed on each pulse. The final refit reproduced forecast hashes, model parameters, diagnostics, support, arm spreads and leakage reports. This verifies computational reproducibility on the existing record.

For local replay use the same pinned environment, native charge Parquet with adjacent JSON, 24N root and completed solution arrays. From the run root, supply the paths as PowerShell variables. The first command regenerates sealed forecasts. The second checks the original forecasts, training objective and historical RC ordinates. The third repeats the development fit and leakage checks. Run under the applicable coordinator and stop on any nonzero result.

~~~powershell
$env:N24_ROOT = $previous24N
$bundle = "O_W/electrode"
& $py -B "$bundle/erun.py" replay $parquet $bundle
if ($LASTEXITCODE -ne 0) { throw "Forecast replay failed" }
& $py -B "$bundle/echeck.py" $bundle $parquet "$previous24N/electrode"
if ($LASTEXITCODE -ne 0) { throw "Independent check failed" }
& $py -B "$bundle/everify.py" $bundle $parquet
if ($LASTEXITCODE -ne 0) { throw "Refit check failed" }
~~~

During the closeout, the metered command `& $py -B resume.py eRefitFinal 240 evaluate.py O_W/electrode/everify.py O_W/electrode $parquet` passed in 18.18 seconds of wall time and 16.58 CPU seconds, using 256.79 MiB peak resident memory. That launcher is bound to the original local closeout window. Use everify.py for this step because the legacy verification mode compares spread rows in a different order.
