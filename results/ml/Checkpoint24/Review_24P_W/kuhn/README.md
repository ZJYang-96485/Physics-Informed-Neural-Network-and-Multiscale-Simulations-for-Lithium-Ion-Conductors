# 2327 • A common slope correction changes the prediction more than the particle model

[Figure, PDF](diagnostic.pdf) · [Vector graphic](diagnostic.svg) · [Methods](METHODS.md) · [Source and data dictionary](SOURCE.md) · [Locked plan](PLAN.md) · [Per-case errors](case.csv.gz) · [Sensitivity](sensitivity.csv.gz)

**Replacing the fixed slope reduced loaded error across all seven primary models on the last 12 pulses. Almost none of that reduction was specific to 3D.** The coupled model's mean advantage over the area sphere changed by just 0.64 µV. Both estimates fall inside their sensitivity allowances. This record supplies one NMC positive electrode measured against lithium. It cannot establish repeatability or transfer to another specimen.

![Per-pulse errors, paired gains, measured rise and model comparison](diagnostic.svg)

## What changed on the native samples

The original regressions used pulses 1–18. We retained their coefficients. Pulses 19–24 remain diagnostics. Pulses 25–36 are a retrospective test outside the training range of prior extracted charge. The secant uses only the two most recent pre-pulse voltage medians and their prior removed charge. It can carry slow relaxation, past protocol effects and reference drift along with equilibrium change.

Entries below are charge-weighted voltage MAE in mV, averaged equally by pulse. Each pair gives the original fit followed by the same fit with the secant.

| Model | All 12 | Pulses 25–26 at about 1 mA | Pulses 27–36 at about 0.5 mA |
|---|---:|---:|---:|
| Electrical B | 3.345 → 2.669 | 5.811 → 7.725 | 2.852 → 1.658 |
| B + extra RC | 3.345 → 2.669 | 5.811 → 7.725 | 2.852 → 1.658 |
| Area sphere | 3.289 → 2.622 | 5.761 → 7.756 | 2.794 → 1.595 |
| Volume sphere | 3.261 → 2.596 | 5.731 → 7.773 | 2.767 → 1.561 |
| Frozen 37-mode addition | 3.272 → 2.605 | 5.733 → 7.776 | 2.780 → 1.571 |
| Robin addition | 3.274 → 2.607 | 5.734 → 7.775 | 2.782 → 1.573 |
| Coupled addition | 3.214 → 2.546 | 5.676 → 7.765 | 2.722 → 1.503 |

**The higher-current failure is real within this calculation.** Pulse 25 improves from 9.584 to 2.714 mV. Pulse 26 deteriorates from 1.767 to 12.815 mV. The incoming secants are similar, 89.81 and 87.59 mV/mAh, yet the observed voltage remaining above the pre-pulse median at +120 s changes from 51.58 to 27.27 mV. The method applies the last interval's slope to a different state. The signed coupled error on 25–26 changes from +0.79, −4.45, −7.12 mV over successive charge thirds to +4.58, +6.91, +11.81 mV. Omit these two pulses and the mean appears much more favorable. Omit the final ten and the sign of the average benefit reverses.

On 27–36, observed end rise increases from 7.437 to 26.125 mV. Of the 18.688 mV increase, 16.590 mV is still present at +120 s and 2.098 mV is lost by +120 s. The observed remaining component includes any polarization still present. No later observation enters the forecast. Signed charge-third errors on this block change from +0.89, −0.09, −1.28 mV to +1.00, +0.24, −0.72 mV.

The exploratory thin-grid check gave 3.215 → 2.548 mV for coupled and 3.290 → 2.624 mV for the area sphere. It showed 5.677 → 7.771 mV on 25–26 for coupled. The full native comparison reproduces the direction and the failure. Using the plotting axis origin instead of net charge since the prefix changes individual corrected MAEs by at most 0.000008 mV.

## What survives the controls

| Control for coupled gain | Fixed gain / allowance, µV | Secant gain / allowance, µV |
|---|---:|---:|
| Electrical B | +131.07 / 781.65 | +122.80 / 772.94 |
| Area sphere | +74.85 / 106.30 | +75.50 / 105.73 |
| Volume sphere | +47.21 / 101.73 | +49.96 / 103.34 |

Gain means control MAE minus coupled MAE. The extra RC coefficient was zero. The 75.50 µV mean gain against the area sphere combines −8.43 µV on 25–26 with +92.28 µV on 27–36. The corresponding subgroup allowances are 152.26 and 96.42 µV. The lower-current subgroup misses by 4.14 µV even before the expanded physical challenges. The combined 105.73 µV is the sum of observation stresses (4.92), numerical changes (47.09) and the assumed ±5 K scenario (53.73), with rounding. An additional half-step stress on the prefix medians changes this gain by up to 7.87 µV under the same averaging convention. Challenging the other physical parameters enlarges the original allowance to 1.757 mV. These are specified perturbations without a probability interpretation.

**Rest shape is invariant to this particular correction.** At zero current after interruption the removed charge no longer changes. The added voltage therefore cancels in the +2 to +120 s difference. Endpoint and curve MAEs are 0.291 and 0.268 mV for coupled versus 0.257 and 0.301 mV for the area sphere. The 33.44 µV curve advantage is accompanied by a 33.98 µV endpoint loss. If all models share the rest drop predicted by B, coupled instead gives 0.305 mV curve error versus 0.270 mV for the area sphere. No 3D candidate cleared the [full screen](decision.csv) for either branch.

**Calibration matters.** Prescribed coupled absolute voltage gives 271.396 mV error. Comparing its prescribed change after observing the pre-pulse level gives 6.317 mV. With a refitted electrical baseline and unit gain on the physical excess, the error is 3.314 mV. The calibrated excess gives 3.214 mV, or 120.732 mV if anchored only at the record start. The electrical columns already explain 97.70% of weighted training energy in that excess. An empirically useful response to current cannot identify a diffusivity, a wetting state or an experimental orientation.

## Data quality and source removal

The [structured record](https://doi.org/10.5281/zenodo.15537295) passed identity, sign, chronology, finite-value and support checks on 1,375,794 rows in 76 command groups. No block met the specified quarantine criteria. Including versus excluding disputed blocks therefore gives the same set. The first audit attempt applied a pre-pulse check too broadly. Restricting it to the 36 pauses that actually supply anchors preserved every native row.

- The voltage channel's modal nonzero increment rounds to 191 µV on every Charge and Pause. Consecutive readings repeat 80.95% of the time within Charge and 94.33% within Pause. The longest constant runs are 46 and 4,427 readings respectively. Repeated extrema and long plateaus are compatible with quantization during slow relaxation. The available columns do not identify instrument range switching or hardware clipping.
- No time reversal, duplicated timestamp, nonfinite measurement or unexplained jump above the prespecified threshold was detected. No two of the 630 loaded pairs or 630 pause pairs matched under the specified full-trace and affine checks. These checks cannot establish authenticity. The long rests after pulses 20 and 36, about 9,051 s, agree with their program entries.
- The working potential spans 3.564–4.253 V. Sustained median extraction differed from its command by at most 0.122%. Temperatures span 25.089–25.919 °C. Two early pauses (groups 7 and 9) reach below 25.55 °C. The largest internal step after the first 2 s is 0.0733 °C. The cause of the dips is unknown. Neither the fitted equations nor the nominal 298.15 K transport calculation use this channel. Removing that channel from the predictor leaves its output unchanged.
- The interruption gap spans 121.8–126.2 ms. The last 300 s difference scale is zero on 35 pauses and 0.200 mV on pulse 25. The robust median late slope is zero on all 36. Quantization can conceal drift. A zero estimate does not establish noiseless readings.
- The [synthetic fixtures](fixtures.csv) raised no alarms on two clean controls and identified 11 of 13 planted challenges. A constant offset without a comparison trace and an interpolated segment after requantization escaped detection. The sample counts describe these fixtures only.
- The independently recomputed net extraction is 11.168478 mAh and the positive-electrode integral is 0.04337553 Wh. No counter field exists in the structured Parquet. See the separate [CSV counter audit](../raw/README.md) for the source comparison. The historical column name **instrument_A** in our excerpts denotes the signed Parquet value. The source workflow reverses Charge current when writing that member.

Dropping one protocol block from all 36 pulses gives the following descriptive coupled MAEs. These averages combine different phases of the study. They retain the original calibration and earlier electrical history. The two subgroup columns above show the corresponding omissions within evaluation alone.

| Omitted pulses | Retained count | Fixed, mV | Secant, mV |
|---|---:|---:|---:|
| 1–10 | 26 | 3.851 | 2.984 |
| 11–26 | 20 | 3.567 | 2.858 |
| 27–36 | 26 | 4.501 | 4.027 |

Removing MJ1 leaves these results unchanged. Removing 2327, alone or together with MJ1, removes the sole measured cathode target, its calibration anchors and this comparison. Only uncalibrated simulation results and explicitly synthetic tests can stand without the experimental records. Repeated pulses with changing inventory are not independent replicates.

## Verification

Run `python -B verify.py` from this folder with Python 3.11 or later. The standard-library check reconstructs all seven matched predictions from the retained physical contributions, electrical states and native data for pulses 10, 25, 26, 27 and 36. It re-integrates both slope variants on full charge and recovery grids and verifies case totals, comparison tables and decision arithmetic across the package. The largest representative score difference was 2.22 × 10⁻⁹ mV. See [METHODS.md](METHODS.md) for scope, data units and full replay.
