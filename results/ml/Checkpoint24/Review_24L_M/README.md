# 24L-M | When does charging calibration help?

**Use the slow-cycle correction only when the preparation is documented.** With two matched calibration labels, the four-minute voltage-rise model reduced historical taper error from **9.52 to 5.78 s** and charge error from **6.14 to 3.97 mAh**. Applying the correction to reference-prepared records increased both errors. **Independent 9 A transfer remains untested.** No new cell with verified identity and matching history qualified.

[Charging scores and paired intervals](Charging.csv) · [Synthetic instrument results](Instrument.csv) · [Earlier 24K-C comparison](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/6c04edd48743729d8111360723185b03b25bfe5b/results/ml/Checkpoint24/Review_24K_C)

## Charging after different histories

Both groups have a 9 A target charge. D1Slow follows a block of slow cycles. D1Fast follows reference preparation. The rise model uses the distance to 4.2 V at 240 s and the voltage increase from 120 to 240 s. It retains the A.2 current decay. Each model gets its own timing correction from other D1Slow channel labels.

| History | Predictor | Calibration labels | Taper MAE | Charge MAE | Signed charge bias |
|---|---|---:|---:|---:|---:|
| D1Slow | A.2 | 0 | 13.06 s | 8.26 mAh | +8.26 mAh |
| D1Slow | Rise | 0 | 9.52 s | 6.14 mAh | +6.14 mAh |
| D1Slow | A.2 | 2 | 6.48 s | 4.44 mAh | +1.81 mAh |
| D1Slow | Rise | 2 | 5.78 s | 3.97 mAh | +1.44 mAh |
| D1Slow | Rise | 16 | 4.85 s | 3.01 mAh | +1.66 mAh |
| D1Fast | Rise | 0 | 4.69 s | 2.16 mAh | +1.72 mAh |
| D1Fast | Rise, wrong history | 2 | 6.14 s | 2.88 mAh | −1.83 mAh |

![The two-label correction lowers both errors for D1Slow and raises both for D1Fast.](figures/calibration.png)

**The advantage over calibrated A.2 depends on the draw.** At two matched labels, the rise model gained 0.70 s (95% paired interval 0.19 to 1.22) and 0.47 mAh (0.20 to 0.75). With a second set of draws on the same records, gains were 0.35 s (−0.27 to 0.98) and 0.23 mAh (−0.08 to 0.54). Keep both candidates for a prospective comparison.

**Bias remains unresolved.** The two-label rise model's D1Slow signed charge interval was +0.16 to +2.95 mAh, beyond the ±2 mAh goal. At 16 labels the upper limits still exceeded both 5 s and 2 mAh. With no calibration, fitting current through 1,020 s attributed +9.07 mAh to late taper and −2.97 mAh to decay. Ending the diagnostic fit at 900 s changed these terms to +7.54 and −1.65 mAh. The split depends on the fitting window.

### How to read the scores

- The historical sample contains 46 D1Slow records across 31 channel labels and 43 D1Fast records across 32. D1Slow03 was excluded for a prior-cycle mismatch. Channel labels cannot establish unique physical cells. Each training fold excluded the target channel across programs. All five D1Slow rise fallbacks counted.
- Each draw takes the median of the selected labels’ mean bend residuals. The calibration residuals exclude both the target and calibration channels from model fitting. Scores average over 20 nested draws per size, then weight channels equally. Intervals use 10,000 whole-channel resamples. A positive paired gain favors rise over A.2 at the same calibration size.
- Taper is the first 10 s sample with voltage ≥4.19 V and current strictly between 0 and 8.91 A. Controller flags were unavailable. The charge target is the counter increment from 240 to 900 s. Forecasts integrate current. Positive bias means late timing or excess charge. Voltage and current MAEs cover 250–900 s.

## Can motion imitate a particle signal?

**Yes.** With zero true interaction, opposing 25 nm shifts produced a mean apparent contrast of **+57.64 mol/m³**. Alignment using separate fiducials brought that mean to **+0.03 mol/m³**. Under random independent shifts, alignment reduced false alarms from 297/600 to 3/600. Adding 0.05% independent thickness error raised the count to 200/600 when the threshold accounted for camera noise alone.

![False alarms from motion and thickness errors across five synthetic scenarios with 600 trials each.](figures/false_alarms.png)

The contrast compares the near-minus-far concentration change between two extraction histories, first with an accessible slot wall and then with a blocked wall. Both histories reach equal inventory at 800 s. These particle histories are separate from the charging groups.

- **Historical simulation.** From the [24J projected means](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/blob/c475d18b57a6ecd913c6d7d23f7788cf44832a40/results/ml/Checkpoint24/Review_24J/results/natural/Projections.csv), all 12 texture assignments across six simulated parents retained positive signed margins at 900 s across the 49 tested shift pairs. D45R gave the smallest margin, 36.31946 mol/m³ at −25 nm open and +25 nm blocked, after numerical allowances. One third gives a provisional **combined standard-error goal of 12.10649 mol/m³**.
- **Synthetic instrument.** The four-frame phantom used separate blurred amount and thickness images. At 100 nm blur and 25 nm camera pitch, aligned baseline trials recovered +59.27 and −59.56 mol/m³ from imposed ±60 mol/m³ contrasts. The aligned null SD was 6.72 mol/m³. Independent 0.05% thickness errors raised it to 20.16 mol/m³. These scenarios do not establish microscope performance.
- **Instrument table.** Selected conditions from 23 scenarios, each with 600 seeded trials. Rates are false alarms for zero contrast and correct-direction detections for signed signals. The thresholds use three camera-only SDs or three leave-one-out null SDs. Intervals are 95% Wilson intervals. Opposing shifts can create systematic bias even with a small SD.

## Next decision

Reserve disjoint, identified calibration and test cells. Record preparation, temperatures and controller flags before opening outcomes. Keep the unshifted forecast when history is uncertain. For imaging, verify access, orientation, registration and thickness against a blank before interpreting the contrast. Cell voltage alone cannot determine particle flux or establish a faster full cell.

Derived from [Yong Jin Jeong, v1](https://doi.org/10.17632/npjy7vdgky.1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The 20 published 24K-C rows reproduced to displayed precision. The offline replay matched all 129 checked 24L-M outputs. It began 18 minutes after the scheduled 15-hour cutoff.
