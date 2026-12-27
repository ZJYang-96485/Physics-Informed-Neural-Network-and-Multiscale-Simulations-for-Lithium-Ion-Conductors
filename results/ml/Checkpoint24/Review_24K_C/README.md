# 24K-C | Can four minutes of voltage predict current taper?

**Advance the voltage-rise model to a blinded test.** On the historical D1Slow challenge, it reduced taper timing error by **27%** and charge error by **26%** without fitting to D1Slow outcomes. It still overestimated charge on all 46 records. Independent 9 A transfer remains untested.

[One-page decision](24K_C_Decision.pdf) · [Aggregate results and paired intervals](Key_results.csv) · [Frozen 24K-A.2 reference](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/e7e4a677fd107eeea0cc32af25a1d2694f8aa9d9/results/ml/Checkpoint24/Review_24K_A2)

## What improved

Both histories describe a 9 A target charge. D1Slow follows a slow-cycle block. D1Fast follows reference preparation. Each forecast uses voltage through 240 s to predict the start of current taper and the additional charge delivered from 240 to 900 s.

| D1Slow forecast | Taper MAE | Charge MAE | Signed charge bias |
|---|---:|---:|---:|
| Frozen A.2 | 13.06 s | 8.26 mAh | +8.26 mAh |
| Training-only timing offset | 12.58 s | 7.64 mAh | +7.64 mAh |
| Headroom alone | 22.90 s | 13.30 mAh | +13.30 mAh |
| **Headroom + voltage rise** | **9.52 s** | **6.14 mAh** | **+6.14 mAh** |
| A.2 calibrated with 2 other D1Slow labels | 6.48 s | 4.44 mAh | +1.81 mAh |
| A.2 calibrated with 16 other D1Slow labels | 5.10 s | 3.70 mAh | +1.55 mAh |

The primary model uses distance to 4.2 V and voltage rise from 120 to 240 s to predict the remaining time to the bend. It retains the A.2 current-decay estimate. Against frozen A.2, the paired mean gains were **3.55 s** (95% interval 2.10–5.16) and **2.12 mAh** (1.59–2.70). On D1Fast, timing error fell from 5.00 to 4.69 s and charge error from 2.29 to 2.16 mAh. Both remained within the study safeguards.

At 240 s, 39 of 46 D1Slow voltage levels were within their fold’s D1Fast range. All 46 two-minute rises exceeded the training range. Five predictions reverted to A.2 under the preset extrapolation rule. All five count toward the scores. The primary model predicted taper late on 39 traces and tied on seven, with zero missed events.

## Why history matters

Calibration shifts the frozen A.2 bend using residuals from other D1Slow labels. Two labels were the smallest tested size to pass the improvement screen. Applying that same correction to D1Fast increased its charge error to 3.95 mAh. Even at 16 matched labels, the D1Slow bias intervals extended beyond the provisional ±5 s and ±2 mAh limits.

![Paired improvements and the effect of applying a D1Slow correction to each history](figures/calibration.png)

## Where the bias comes from

Fitting measured current through 900 s attributed +9.59 mAh of the frozen D1Slow bias to late timing and −1.59 mAh to decay. The allocation changed substantially when the diagnostic fit included later samples. These estimates describe waveform errors. They cannot identify the controller switch or a unique lithium transport mechanism.

![Timing, decay and integration contributions for two diagnostic fitting windows](figures/charge_bias.png)

## Evidence and limitations

- The analysis used 46 D1Slow records on 31 channel labels and 43 D1Fast records on 32 labels. The target channel was excluded across programs. Direct fits used no D1Slow outcomes. Calibration used 20 nested draws per size. Each channel received equal weight, with 10,000 paired channel resamples. Channel labels can be reused across cells.
- Taper was the first 10 s sample with voltage ≥4.19 V and positive current below 8.91 A. Voltage and current MAEs cover 250–900 s. CSV gains are reductions in MAE relative to A.2 within each history. A positive bias means late taper or excess predicted charge. D1Fast calibration rows show a deliberate test of applying the D1Slow correction to the wrong history.
- Three previously studied [CMU baseline cells](https://doi.org/10.1184/R1/14226830.v3) tapered at 1,487–1,499 s under a [different 1C protocol](https://pmc.ncbi.nlm.nih.gov/articles/PMC10238407/). No independent matched 9 A cohort qualified. A clean offline replay reproduced all 99 checked files.
- Next, compare the frozen forecasts on identified cells with matched histories, synchronized controller flags and measured temperatures. Terminal forecasts alone cannot establish local flux or select a cathode geometry.

Historical data derived from [Yong Jin Jeong, version 1](https://doi.org/10.17632/npjy7vdgky.1). The separate 1C check derives from Bills et al., CMU version 3. Both sources are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
