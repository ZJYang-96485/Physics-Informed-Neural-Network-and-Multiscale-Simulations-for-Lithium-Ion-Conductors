# Can measured cells validate the forecasts?

## Screening before scoring

The [metadata search](../results/Source_screen.csv) returned 306 hits and 229 unique DOI strings across four DataCite queries. Records include irrelevant term matches, related versions and reused observations. They are not a count of eligible studies. The [selected evidence ledger](../results/Evidence.csv) records what each plausible source can test. Repository and article queries complemented the catalog. Screening was bounded and cannot establish that no external data exist.

**The strongest new lead lacked a complete charge window.** [Kim and Choi, dataset v2](https://doi.org/10.17632/h2y7mj4kt7.2) report 80 MJ1 cells at 25 °C, with 72 in a sequence experiment and eight in a more dynamic experiment. The [associated study](https://doi.org/10.1039/D4EE04787G) uses a partial 35% SOC window for fast charging. Its 3.5 Ah nominal rating alone does not fix initial inventory. After checking the archive SHA-256 and freezing the eligibility criteria, the reader examined step, type, time and current, without selecting on voltage responses. Each of the 80 files had 150 charge steps reaching at least 6.9 A. Across all 12,000 such steps the longest was 638.2 s. The archive cannot test a continuous 900 s prediction through the specified transition. [Step audit](../results/MJ80_clocks.csv).

The [TUM variation study](https://doi.org/10.14459/2026mp1863774) describes 45 cells charged at two-thirds C. The [module release](https://doi.org/10.14459/2026mp1862780) has cell checks but no verified matching program in its metadata. Its file listing was inaccessible during screening. [PULSE-72](https://doi.org/10.5281/zenodo.21506905) tests individual pulses rather than the required sustained taper. The [EIL derivative](https://doi.org/10.17632/279783p5df.1) reuses an existing study. No independent high-rate score was issued.

## What changes on common time support?

We replayed the frozen [Kim initial-charge forecasts](https://doi.org/10.17632/75dyz5mt6d.1) for the same four disclosed IDs, 5–8, at 3C. For each cell, the common CV window starts at the latest measured or modeled crossing of 4.1995 V and ends when the first of the measured or six forecast programs ends. Voltage crossing and controller departure remain distinct. We linearly interpolated each trace onto the union of its timestamps with the measurement and both endpoints. The time-weighted current MAE integrates absolute deviations by the historical trapezoidal convention. The comparison is retrospective.

| Evaluation window | Duration, s | Empirical, A | Particle, A |
|---|---:|---:|---:|
| Original pair-specific CV | 2,368.75 and 2,670.00 | 0.3510 | 0.1911 |
| Same CV support for all six | 2,275 | 0.3600 | 0.1961 |
| Same CV support up to 900 s | 216 | 0.4182 | 0.9424 |

Full common support covers 75.59% of the measured CV duration on average. The deadline window covers 7.18%. The particle advantage persists over the full common interval and reverses in the first 216 shared seconds. These windows exclude the unequal-controller interval. Over the complete first 900 s the empirical forecast has 16.25 s switch MAE and 25.83 mAh charge-state MAE against 85.75 s and 85.53 mAh for the particle response. See [cell-level windows](../results/Current_windows.csv) and [six-model results](../results/Current_summary.csv).

## Particle evidence and cell limits

No new record verified indexed orientation, spatial lithium response and a shared current history on the same particle. [Operando SEM](https://doi.org/10.5281/zenodo.17737671) documents thickness and cracking. [Microbeam diffraction](https://doi.org/10.15151/ESRF-ES-2493170658) investigates phase changes. These observables do not establish signed 3D lithium flow. Rechecking the archived [Xu line](https://doi.org/10.17863/CAM.89944) at 35 min gives −0.03546 for measured edge minus center against +0.00534 from the state-dependent calculation. This is one disclosed optical diagnostic. Projection, blur, mask, sign and registration choices remain those of the 24F optical lock. Extrusion of a 2D orientation map adds no measured z response.

For the separate modeled 5.153198326 Ah window, 10 A supplies 2.500000 Ah in 900 s from 10% SOC. Reaching 80% requires 3.607239 Ah. The deficit is 1.107239 Ah and the ideal lower bound is 1,298.61 s. The 57 archived supported controls report no first exit over their returned histories under the 0.35–3 M and 0–50 °C limits. The earlier 16 A comparison first left support at 1 s. Later unsupported values have no role in the score. No new full-cell protocol was run. See [required measurements](Measurement_request.md).
