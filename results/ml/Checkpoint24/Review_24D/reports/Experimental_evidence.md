# What the high-rate curves can establish

**The strongest timing baseline was the simplest one.** When the calibration data stopped at 1.5C, the rate extrapolation missed the voltage limit by 11.2 s on average. The particle spectrum missed it by 75.5 s. That order reversed for the mean absolute error of the taper current, 0.336 A versus 0.167 A. Predicting the switching time alone does not identify the dynamics that follow it.

[Forecast curves](../figures/01_Measured_transfer.pdf) · [Whole-cell errors](../figures/02_Forecast_errors.pdf) · [Individual scores](../results/MJ1_scores.csv) · [Leave-one-out results](../results/MJ1_jackknife.csv)

## A prospective test within a single release

[Kim et al., version 1](https://doi.org/10.17632/75dyz5mt6d.1) provide LG MJ1 cells nominally rated at 3.5 Ah. The cycler was a Neware BTS-4008Q in a room kept near 25 °C. A type K thermocouple at the axial midpoint measured the cell surface. The release is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The tables here contain derived integrals, scores and selected downsampled series. The authors did not participate in the analysis.

Each of the eight initial workbooks had a distinct provider SHA-256. We checked the file index and the test plan. Initial discharge at 0.5C was followed by C/20 charging and discharging and a rate series with 0.5C discharges between charges. High-rate charges were scheduled at 7, 8.75 and 10.5 A, with a 4.2 V ceiling, a 0.175 A cutoff and a one-hour cap. Cells 1–4 developed the models and 5–8 tested them. We read positive current as charge, matched each record to a unique auxiliary temperature by DataPoint and timestamp, and kept each step on its original clock. The file index contains aggregate extrema and the release describes aging subgroups and timed stops. No such metadata entered the fitted functions. Aging, final OCV, SEM labels and combined capacity-check cycles were excluded.

[Protocol](../Protocol.md) · [Unseen-rate lock](../locks/unseen_rate.json) · [Same-program lock](../locks/known_rate.json) · [Integrity and censoring](../results/MJ1_integrity.csv)

First, we forecast all three higher rates using only initial steps up to 1.5C of the development cells. We excluded the first 0.5C charge immediately after C/20 discharge from the polarization fit because its origin differs from the later post-0.5C-discharge sequence. Only after saving those forecasts did we use the higher-rate development records to refit a second set of models. Both forecast sets were hashed before opening the test-cell traces. Neither stage takes the test cell's initial voltage, measured temperature or capacity as an input. The repeated-program median is available only in the second stage.

## Endpoints by independent cell

Each metric averages the three rates within a cell, then weights cells equally. Errors are absolute unless indicated. The common interval ends at the earliest measured or predicted switch for CC voltage. Taper current uses the overlap after the latest switch and before the earliest end within each comparison. Different forecast sets can therefore have different support. The [per-rate table](../results/MJ1_by_rate.csv) also gives the fractions of the observed CC and CV intervals represented.

| Training regime and model | Time to limit (s) | Accepted charge at 900 s (mAh) | CC voltage (mV) | CV current (A) | Surface temperature (K) |
| --- | ---: | ---: | ---: | ---: | ---: |
| New rate, extrapolation | 11.17 | 10.03 | 11.16 | 0.336 | 4.91 |
| New rate, one RC | 74.83 | 41.92 | 38.84 | 0.177 | 2.86 |
| New rate, particle spectrum | 75.50 | 37.27 | 41.87 | 0.167 | 2.83 |
| Repeated program, median | 10.17 | 3.69 | 4.37 | 0.024 | 0.95 |
| Repeated program, one RC | 16.33 | 4.35 | 15.79 | 0.062 | 0.90 |
| Repeated program, particle spectrum | 14.67 | 3.76 | 17.55 | 0.087 | 0.91 |

Omitting one test cell at a time gives 7.33–12.78 s for new-rate extrapolation and 72.56–79.78 s for the particle spectrum. The four individual development fits span none of the 12 held time-to-limit observations for the new-rate particle model. That range is an empirical diagnostic with no calibrated confidence level. The cell count precludes broad population claims. One high-rate miss cannot be repaired by shifting a curve along the time axis.

At 2C the voltage limit came after 900 s in every test. Correctly integrating the commanded current nearly fixes accepted charge at that point. At 3C the limit came after 583–602 s. The measured integral at 900 s was 2.367–2.390 Ah. The forecast particle switch at 676 s missed every cell in the same direction. Peak surface temperatures over these 3C traces ranged from 57.54 to 62.80 °C. These are recorded observations under the source protocol.

All 12 high-rate steps reached the 3,600 s cap with current above cutoff. Treat their true cutoff times as right censored. Trapezoidal current integration and cycler capacity differed by at most 0.197 mAh over these records. Missing rests are unknown. The preceding discharge to 2.5 V does not define an independently measured initial SOC. Even exactly 3C for 900 s would supply only 75% of nominal capacity before taper at ideal efficiency. No experimental SOC or 10% starting state was imputed.

## Why the mechanistic comparisons are limited

The [MJ1 continuum parameters of Kuhn et al.](https://doi.org/10.5281/zenodo.15496570) became available to this analysis after scoring. Version 1.0.0, file lg_mj1.py, supplies a third-reference-electrode parameterization with a 260 µm separator and 0.93 separator porosity. The two initial solid concentrations are placeholders at half of each maximum. They do not define the initial lithium inventory of these intact cells. A complete match of heat transfer, separator, geometry, registration and origin is missing. This file is a provenance check only. A conventional or coupled MJ1 DFN did not enter the blind comparison. Transplanting the M50 constants would confound chemistry, assembly and geometry. A [measured-current diagnostic](../results/Current_replay.csv) for the fitted responses is separate from the forecasts.

The temporal spectrum transfers the shape of a synthetic unit-current response into a fitted polarization model. It makes no claim that any MJ1 cell contained this simulated geometry. The ancillary [data acquisition table](../results/Evidence_sources.csv) separates publication identifiers from datasets. The 24C Sunwoda, M50 and Kirkaldy results count as development evidence here.
