# 24K-A.2 | Is a four-minute forecast worth the wait?

**Advance the four-minute CC–CV model to blinded testing.** On 46 historical D1Slow charge traces, two extra minutes of observations reduced the mean absolute charge error by **5.49 mAh (40%)**. The model still overestimated charge on all 46 traces. Every prefix fell outside the training range on at least one feature.

[Key results by history and issue time](Key_results.csv) · [Experimental source](https://doi.org/10.17632/npjy7vdgky.1)

## What improved

Each forecast estimates the charge delivered from 240 to 900 seconds. Earlier forecasts supply their own current at 240 s. Voltage and current errors use the same 66 clocks from 250 through 900 s for all methods. Each of the 31 channel labels receives equal weight after averaging its records.

| D1Slow model | Voltage MAE (mV) | Current MAE (A) | Taper MAE (s) | Charge MAE (mAh) |
|---|---:|---:|---:|---:|
| CC–CV at 60 s | 20.69 | 0.0841 | 27.10 | 15.42 |
| CC–CV at 120 s | 15.85 | 0.0748 | 22.74 | 13.75 |
| **CC–CV at 240 s** | **5.18** | **0.0444** | **13.06** | **8.26** |
| Nearest waveform at 240 s | 10.33 | 0.0698 | 22.42 | 12.68 |
| Median parameters at 240 s | 10.03 | 0.0880 | 25.32 | 16.19 |

The four-minute model beat two minutes on 31/31 channels and the strongest simple charge comparator, nearest, on 24/31. Paired 95% intervals for the mean gains were **4.49–6.51 mAh** and **2.96–5.84 mAh**. The 5.49 mAh gain is about 0.34% of the mean observed charge increment.

Exchanging the two models’ timing and decay parameters in both orders attributed +5.51 mAh of the gain to earlier predicted taper and −0.02 mAh to the decay estimate. All 46 tapers were detected by 900 s. The four-minute model was late on 43 and matched the sampled time on three. Taper is the first 10 s sample with voltage ≥4.19 V and positive charging current below 8.91 A.

## Where the result breaks down

D1Slow follows a slow-cycle block. On D1Fast, following reference preparation, the gain over two minutes was only **0.34 mAh** (95% interval −0.06 to 0.76). At four minutes, 38/43 D1Fast prefixes and 0/46 D1Slow prefixes passed the four-feature range check. Falling back to median parameters on all out-of-range D1Slow prefixes raised charge error to 16.19 mAh. The exploratory decision rule passed only for the primary estimate evaluated across all records.

![Training-range failures and paired charge gains by history](figures/history.png)

## Why the voltage forecast improved

Raw ridge voltage MAE fell from 14.56 to 9.42 to 2.63 mV at 60, 120 and 240 s. Updating the offset alone reversed the signed bias. Refitting the offset-adjusted training target and adding the 240 s reading both helped. Dropping the 30 s feature had little effect. All 46 four-minute ridge curves exceeded 4.2 V, compared with 15 measured curves. Peak excess was 22.64 versus 1.70 mV. These excursions are forecast diagnostics. Ridge alone supplies no current or charge estimate.

![Voltage error after each change to the ridge model](figures/attribution.png)

## Evidence and next test

Training excluded all D1Slow rows and every row sharing the target channel across programs. The model uses prefix voltage, a 9 A command, a monotone rise to 4.2 V and positive exponential decay. Two ridge fits estimate remaining time to transition and decay time. We resampled whole channel labels in pairs 10,000 times with seed 240202. The intervals describe previously examined data. Labels can be reused across cells. An offline replay matched all 68 inputs and outputs byte for byte.

Retain simple controls in a blinded, history-matched test with verified cell identities and controller markers. Terminal charge cannot establish local lithium flux or select a cathode geometry. Separately, the [B0 simulation archive](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/blob/cbb0d1fa86fca1b20b8d477bf9695ca50ca13cc6/results/ml/Checkpoint24/Review_24K_B0/results/history_memory.csv) retained 45.4% of the 800 s interaction amplitude at 900 s across 12 simulated parents. Signed fields and face currents are needed to test the local response.

Source credit goes to [Yong Jin Jeong, version 1](https://doi.org/10.17632/npjy7vdgky.1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). These are derived statistics and figures from the cropped [24I](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/blob/07a6775f20055b1aa34cfb2572955f5f1e22c946/results/ml/Checkpoint24/Review_24I/reports/Measurements.md) and [24J](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/blob/c475d18b57a6ecd913c6d7d23f7788cf44832a40/results/ml/Checkpoint24/Review_24J/reports/Measurements.md) extracts.
