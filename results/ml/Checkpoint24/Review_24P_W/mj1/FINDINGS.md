# MJ1 findings

**The charge dependence of the fitted voltage law matters much more than the choice of terminal memory.** Adding one bounded resistance parameter reduced 3C error on these four cells, even with 3C excluded from development. It made 2.5C forecasts worse. No 37-mode specification cleared every control. These results describe one exposed run. Removing the Kim source leaves no measured MJ1 forecast test. Removing 2327 changes none of these calculations.

## Can we trust the measurement targets?

**Confirmed scope.** All eight [workbooks](data/books.csv.gz) matched their archived identities. Their 2,375,352 record rows paired by DataPoint and date with T1. The test start is identical in all eight exports, 2026-07-29 01:05:07. The channel labels run from 33 5 1 through 33 5 8 in cell order. Cell and channel are confounded. Common ambient, instrument and acquisition effects can persist across the train and evaluation split. Separate IDs do not establish independent runs.

All 40 fitted or evaluated dynamic blocks cover seconds 0–900 exactly. No required counter reversed, no conflicting interior duplicate occurred and no endpoint failed its gate. No increment or auxiliary clock alert occurred by 900 s. All 24 high-rate blocks lasted 3,600 s with current above the 0.175 A cutoff. Step 4 on cells 1, 2 and 4 had a repeated terminal second beyond 3 Ah. The earlier row is retained in [alerts](data/alerts.csv.gz). These records do not change the 0–3 Ah reference. Step 4 terminal increment alerts on cells 1 and 4 remain visible.

[Counter checks](data/steps.csv.gz) integrate the logged I and I×V independently on Step Time. The gate is the larger of 0.2% of absolute integral and 0.010 mAh or 0.10 mWh. Across all 24 high-rate steps the maximum absolute counter discrepancies were

| Interval, s | Capacity, mAh | Energy, mWh |
|---|---:|---:|
| 0–240 | 0.000370 | 0.10873 |
| 0–900 | 0.003646 | 0.14754 |
| 240–900 | 0.003434 | 0.04808 |
| 0–3600 | 0.188604 | 0.90375 |

The largest instantaneous logged power minus I×V magnitude was 0.526 mW or less. Shared sensors and counters can agree even with a common scale error. These are consistency checks.

**Clock and range anomalies.** Every 3C trace had a Date discrepancy of −1 or −2 s between 2159 and 3587 s, at or within one row of a logged RTC synchronization. The analysis clock remained continuous. C/20 Date fields also repeat or reverse. At 2.5C, Cell 5 at 975 s and Cell 6 at 977 s exceeded their one-second integrals by 0.16657 and 0.16687 mAh and 0.70010 and 0.70074 mWh. Both currents were close to 6 A. In the [post-score range check](diagnostics/range.csv.gz), these were the only two of 24 first descending 6 A crossings with a discrepancy above 0.0015 mAh within ±2 s. At 3 A the worst among 24 crossings was 0.00221 mAh. At 0.3 A two of 16 crossings exceeded 0.010 mAh, step 32 on cells 1 and 6. The table reports the increment with largest absolute charge error in each window. No range-change messages appeared. Range switching, counter timing and acquisition delays remain unresolved. None of these events occurs in the forecast horizon.

**Sampling and instrument limits.** High-rate V and T1 lie on 0.1 mV and 0.01 K grids. These are display or recording increments. The separate device accuracy, drift, absolute temperature error and within-cell repeatability remain unknown. No high-rate off-plateau voltage freeze, prolonged T1 freeze or jump met the locked alarm. The 4.2 V plateau is consistent with feedback control, well below the 5 V channel limit. The coldest and hottest readings across the 24 complete steps were 25.63 and 65.13 °C. [Between-cell sample SDs](diagnostics/dispersion.csv.gz) at 3C for cells 5–8 include 5.56 mV at 240 s and 0.05 mV at 900 s, when current SD is 0.067 A and T1 SD is 2.47 K. The voltage clamp suppresses observed scatter. These spreads combine cell, channel and condition variation.

The [audit](data/audit.json) checked 580 aligned nonconstant 60 s voltage windows and 163,836 cross-step pairs for exact or positive affine copies within 1 µV and found none. It covers dynamic blocks from step 12, with complete high-rate tails, aligned windows, at least ten levels and 2 mV span. It cannot rule out off-grid copies, nonaffine transformations or coherent drift. Shared schedules and repeated column headings are expected. No dynamic interpolation was required. Midpoint runs flagged four used development blocks and unused Cell 4 step 8. [Synthetic tests](data/fixtures.csv.gz) triggered the intended alert in 14 of 15 defective fixtures. A gradual 1 mV drift escaped the energy test and triggered only the nonspecific midpoint alarm. One of two clean fixtures also triggered that alarm after quantization. These flags justify sensitivity analysis. They cannot establish alteration or intent.

## Device events and scoring

[Event records](data/events.csv.gz) identify a sheet 6 entry for CV at a set value of 4.195 V in all 24 high-rate steps. The native current remains near command at that instant. The registered first voltage ≥4.1995 V is an observation proxy. Both are distinct from a sustained current decline and from the model's first solved voltage limit.

| Cell | 3C device marker, s | First ≥4.1995 V, s | First 1% drop, s |
|---|---:|---:|---:|
| 5 | 579 | 587 | 589 |
| 6 | 581 | 589 | 591 |
| 7 | 574 | 583 | 584 |
| 8 | 594 | 602 | 603 |

At 2.5C the device marker leads the proxy by 9 s on all four cells. At 2C all markers are beyond 900 s, so the taper loss stays undefined. There are no missed or false events among the 204 main cases. The device marker was found during audit and only used as an additional sensitivity. For all-rate quadratic BE37 at 3C, taper MAE is 0.14810 A by the planned proxy, 0.14453 by the device marker, 0.14842 by 1% drop, 0.14827 on the two-second clock and 0.14801–0.14825 under ±0.1 mV. Replacing the charge counter by the integrated target shifts its mean loss from 5.15254 to 5.15287 mAh.

## What changed in the prediction?

[Mean losses](scores/summary.csv.gz) below use absolute added-charge error in mAh followed by taper current MAE in A.

| Test | BE37 linear | BE37 quadratic | Area quadratic | Same-rate mean |
|---|---:|---:|---:|---:|
| 2C | 0.037 / — | 0.037 / — | 0.037 / — | 0.035 / — |
| 2.5C | 3.352 / 0.1674 | 14.507 / 0.3938 | 13.264 / 0.3528 | 3.242 / 0.0959 |
| 3C | 63.375 / 0.7356 | 5.153 / 0.1481 | 7.335 / 0.1441 | 7.725 / 0.0841 |
| 3C excluded from training | 82.847 / 0.9616 | 7.982 / 0.1617 | 19.715 / 0.2388 | unavailable |

The [receipts](scores/receipt.json) confirm 204 exact historical trajectories and 9,216 exact historical score entries in the original environment. The expanded forecast set contains 1,008 digests. All 204 main suffix tests agreed. The all-rate and lower BE37 training voltage RMSE changed from 16.46 and 12.72 mV to 9.21 and 8.89 mV. The fitted memory gain moved from the lower bound to 13.217 and 15.375 mΩ. In the quadratic fits 98.5% and 98.4% of the training feature variance is linearly explained by the common regressors. Identifying a separate memory mechanism is difficult. A positive RC branch implementation agrees within 5.0e−11 across native output units, including fits with appreciable gains. No new particle coefficients were learned.

The [per-cell table](scores/primary.csv.gz) and [omission analysis](scores/leave_one_out.csv.gz) show where signs and rankings move. Individual entries below are signed mAh / absolute taper A. Omission entries are mean absolute mAh / absolute taper A for the other three cells under the same quadratic BE37 fit.

| Cell | 3C all-rate | 3C lower | Omit cell, all-rate | Omit cell, lower |
|---|---:|---:|---:|---:|
| 5 | +2.524 / 0.1398 | +7.302 / 0.1528 | 6.029 / 0.1509 | 8.209 / 0.1647 |
| 6 | +5.671 / 0.1449 | +10.628 / 0.1643 | 4.980 / 0.1492 | 7.100 / 0.1609 |
| 7 | +8.632 / 0.1530 | +13.575 / 0.1788 | 3.993 / 0.1465 | 6.118 / 0.1560 |
| 8 | −3.783 / 0.1547 | +0.424 / 0.1511 | 5.609 / 0.1459 | 10.502 / 0.1653 |

The quadratic improvement over linear BE37 is 58.223 mAh and 0.58748 A at 3C with all rates. [Paired](scores/pairs.csv.gz) 95% percentile intervals are 53.867–60.524 mAh and 0.54206–0.62520 A. With 3C excluded, gains are 74.865 mAh and 0.79990 A, intervals 73.101–76.003 mAh and 0.75190–0.83459 A. Both improvements survive all specified omissions and challenges. In contrast, the all-rate quadratic charge advantage over the empirical template can reverse on omitting one cell. Its mean taper error is already larger. At 2.5C quadratic BE37 predicts the voltage proxy 30 s early on average, with charge errors accumulating in shared taper. A same-rate template can learn an acquisition or controller signature common to the run.

## Where does the voltage sign reversal come from?

[Mean anchors](diagnostics/anchors.csv.gz), [individual states](scores/state.csv.gz) and the [figure](diagnostics/mj1.pdf) compare the free forecast with a retrospective substitution. Hold each fitted coefficient and its prefix offset fixed. Replace the state inputs by measured q, T1, I and current history. To reconstruct free minus observed-state voltage, change instantaneous current at measured q, then q at forecast current, then thermal and memory terms. The assignment of interaction terms depends on this order. The arithmetic below is in mV for all-rate linear BE37 at 3C.

| Second | Free error | Recorded-state error | Current | Charge | Thermal | Memory |
|---:|---:|---:|---:|---:|---:|---:|
| 300 | +19.361 | +19.554 | −0.007 | −0.001 | −0.185 | ≈0 |
| 580 | −21.129 | −16.580 | −0.010 | −0.007 | −4.533 | ≈0 |
| 900 | −0.125 | −66.048 | +61.298 | +16.499 | −11.874 | ≈0 |

All four free errors are positive at 300 s (+18.07 to +21.18 mV) and negative at 580 s (−24.78 to −15.75 mV). The sign change persists with recorded states. In that law U minus measured voltage falls by 26.31 mV between those anchors. The charge trend and measured-temperature terms fall by 14.00 and 33.80 mV, while the resistance term rises by 37.97 mV. Kinetic and offset changes are negligible. Thus voltage-law mismatch remains, with thermal forecast error adding at 580 s. These terms cannot identify a unique electrode mechanism.

At 900 s the forecast drives +1.118 A excess current on average under the clamp. Of the +63.375 mAh mean signed charge error, +61.684 mAh accrues after both proxies. The average proxy timing error is +19 s. Even aligning elapsed taper times leaves 0.465 A MAE. The quadratic all-rate law reduces the free errors to +11.139, −10.575 and −0.125 mV and recorded-state errors to +11.355, −5.455 and −15.803 mV. The 900 s current excess falls to +0.309 A and proxy delay to +5 s. The same apparent endpoint voltage accuracy hides different currents.

## Does BE37 beat the controls?

**No complete gate passes.** Against the corrected seven-mode kernel, BE37 gains +0.00834 mAh and +0.0000815 A in the 3C all-rate test. The half-step allowances are 0.03172 mAh and 0.0001107 A. Under lower-rate training the corresponding gains are −0.00462 mAh and +0.0000635 A against allowances 0.03625 mAh and 0.0001676 A. The [paired table](scores/pairs.csv.gz) provides individual contrasts and the [screen](scores/screen.csv.gz) gives the joint decisions.

**Prespecified trim.** Two whole C/20 reference traces, cells 1 and 4, are removed. Two entire 2.5C development blocks, cells 2 and 3 step 32, are removed. No individual samples are selected. All-rate training changes from 28 to 26 blocks, 5,040 to 4,680 voltage observations and 1,260 to 1,170 thermal observations. Lower-rate training changes from 24 to 22 blocks, 4,320 to 3,960 voltage observations and 1,080 to 990 thermal observations. Cells 5–8 remain in every comparison. In the lower-regime 3C quadratic rows of [pairs](scores/pairs.csv.gz), compare mean with trim_gain. BE37 gains against sphere flip from +2.590 mAh / +0.00910 A to −2.484 / −0.01754. Against electrical they flip from +5.974 / +0.03152 to −2.653 / −0.02122. Against area the gains shrink from +11.733 / +0.07710 to +4.603 / +0.00840. The [post hoc 2×2 split](explore/README.md) attributes the ranking change mainly to the two dynamic blocks. The trim is sensitive to calibration composition and cannot distinguish artifacts from ordinary variation.

**Separate post-score exclusion.** Even omitting Cell 5 and Cell 6 step 32 from evaluation because of *later* 6 A alerts leaves 2.5C quadratic BE37 worse than linear, 14.630 / 0.40114 versus 3.061 / 0.16725. [Omission table](diagnostics/omit_late_alerts.csv.gz). This changes no 3C coverage. Removing every 3C trace with a late Date discrepancy would leave zero cases. There was no in-window hard failure to justify this.

## Limits

Lower-rate dynamic development reaches 8.7503 A, 2.1626 Ah and 57.64 °C. All measured 3C cases exceed those current and charge limits. The wider 3 Ah C/20 reference grid does not remove dynamic extrapolation. The conditional historical D48 all-active ceiling of 5.113216 A at 4.19900106 cm³ is exceeded at the start of all 12 evaluation steps. Real loading, electrode reference, starting stoichiometry, particle assignment and thermal depth remain unresolved. No physical-only MJ1 forecast or independent microstructure attribution follows from this comparison.

For the separate 5.1532 Ah design, 10% to 80% needs 3.60724 Ah. The ideal 10 A × 900 s ceiling is 2.500 Ah, ending at 58.51% and leaving 1.10724 Ah missing. This bound survives all source exclusions. The empirical forecast ranking requires Kim et al. It needs fresh cells, crossed channel assignments, independent reference and current checks, known starting inventory and a held-out protocol before generalization.
