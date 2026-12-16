# Checkpoint 24C • Electrochemistry and fast charging

[One-page decision](../START_HERE.pdf) · [Electrochemical atlas](Illustrated_report.pdf) · [Poster](../figures/24_Poster.pdf) · [Equations](Methods.md) · [Offline fields](../Flux_explorer.html) · [Executed review](../notebooks/24C_Review.ipynb)

## Engineering answer

**The modeled reference misses the 15-minute target.** A 16 A request from 10% reaches the 4.2 V ceiling in 227.1 s. By 900 s the cell has accepted 2.819 Ah, of which 1.810 Ah came during the hold. The remaining gap is 0.788 Ah or 15.30 percentage points. At 1,507.3 s the model reaches 80%. Temperature at the deadline is 61.0 °C. The negative-electrode potential difference goes below zero and the minimum predicted electrolyte concentration by the deadline falls to 0.0066 M. These are serious model-validity and operating concerns. The experiment would need its own approved conditions.

[Rate table](../results/Rate_cases.csv) · State and control traces (local archive) · [Excluded paths](../results/Failure_audit.csv)

| Start | Nominal rate | CC duration (s) | SOC at 900 s | Time to 80% (s) |
|---|---:|---:|---:|---:|
| 10% | 0.5C | 5708.9 | 22.13% | 5194.4 |
| 10% | 1C | 2270.4 | 34.26% | 2678.3 |
| 10% | 2C | 767.5 | 57.64% | 1691.0 |
| 10% | 2.8C | 347.9 | 63.75% | 1535.7 |
| 10% | 3.2C | 227.1 | 64.70% | 1507.3 |
| 10% | 4C | 96.4 | 65.45% | 1482.4 |
| 0% | 2C | 952.6 | 48.51% | 1872.5 |
| 0% | 3.2C | 314.6 | 60.04% | 1636.2 |
| 0% | 4C | excluded | unresolved | unresolved |

All rows above are numerical DFN trials at 32 points per domain. Of 22 requested rate, mesh and model cases, 19 solved and three failed. A failed trajectory cannot be reinterpreted as a time miss or a success. The SPMe is unsuitable when electrolyte state bounds fail. Repeated refinement of the problematic settings did not supply an admissible prediction.

## Which data test a forecasting model?

On first archived charge at familiar temperatures the lookup, RC, raw transferred DFN and discrepancy-corrected DFN gave 2.47, 11.21, 118.59 and 58.56 mV MAE. At 55 °C the corresponding values were 18.36, 20.56, 141.15 and 69.14 mV. This comparison uses the full supported charge. The supplied integrated summary uses a different first-900 s interval. Those pilot cells are already known. An exact schedule match does not validate a taper forecast. Keep the 234 repeated duration and threshold predictions as a controller identity control.

For the later charge test a fitted correction improved the familiar-temperature mean by about 0.58 mV but won on only two of six cells. It lost on all seven extrapolation cells. Model selection from the aggregate improvement alone would be misleading. For the three same-study LG reference cells the unmodified model's on-clock CC error averages 42.39 mV and discharge 69.71 mV. Time weighting gives 32.10 and 63.58 mV. CV voltage agreement largely follows the imposed 4.2 V rule. The integrated report contains the distinct fresh blind charge comparison.

[Cell errors](../results/Cell_means.csv) · [Forecast test](../results/Forward_means.csv) · [Later contrasts](../results/Later_contrasts.csv) · [LG controls](../results/LG_cells.csv) · [Assumed SOC sensitivity](../results/Conditional_deadline_intervals.csv)

## What changes the decision?

Isolated diffusion and exchange perturbations cannot establish a measured route to 80%. Increasing positive diffusion 100-fold gave 71.98%. On the ray that scales both electrolyte coefficients, refined 2.921875× and 2.925781× gave 79.9956% and 80.0050%. The 0.22 s separation between their arrival times is far below the 5 s reporting resolution. This is a local numerical bracket. Changes to heat removal and negative transport shift the outcome. No independent measurements establish that the requisite electrolyte exists for these cells.

The original cell and particle branches answer different questions. At fixed absolute removal and unchanged solid properties the selected 0.25 µm, full-depth, fully contacted slot gives nominal current gains of 3.77–6.99% across P07–P12. Its retained volume is 0.9671. The lowest conductance bound stays above 0.95. Direct particle solves on either side of the 96³ critical rates recovered all 24 expected limiting events. P07 failed the primary vector comparison, leaving five of six supported. All four P07 secondary field states passed at 96³→128³ with temporal refinement. Their clock is a prescribed one-way waveform. Never use its particle time as a multiplier on the cell.

Sealing the opening makes the mean limiting current about 14% worse than intact. Weak access also loses. The 0.5 µm opening sacrifices too much volume. X01 with deep-only contact offers no consistent advantage. At equal nominal active capacity the fully open particle-level rate proxy changes by 24–28%, but added particles, pore access and the controller intervene before it becomes a cell gain. A volume-only loading ablation at fixed current spans approximately −0.55 to +0.14 points. The historical 24B bath-controlled extraction saving of 12.84–13.54% in four held parents still refers solely to that different drive.

[Current screen](../results/Particle_pairs.csv) · [Direct brackets](../results/Brackets96.csv) · [Compensation](../results/Particle_loading.csv) · [Field checks](../results/Field_comparisons.csv) · [Secondary checks](../results/Field_secondary.csv)

## Forward error, selection and cost

At 96³ the ridge correction reduced mean conductance error from 0.01180 to 0.00058 on four fresh axial parents and from 0.00852 to 0.00335 on two texture challenges. Its training-derived uncertainty envelope covered only 14.3% of texture cases. Even an accurate point predictor can be poorly calibrated. Both point policies selected the same narrow design, confirmed five times with one unresolved case and no resolved false success. The conservative uncorrected policy missed five opportunities, while the conservative ridge policy retained them. The cost and regret ledger records both verification times and abstentions. The selection impact does not warrant larger model families at present.

[Parent errors](../results/Ridge_parents.csv) · [Regret and cost](../results/Policy_verification.csv) · [Numerical study](../results/Particle_jobs.csv) · [Decisions](../results/Decision_register.csv)

**Disposition.** Keep one test hypothesis and zero recommended project designs. The most useful next evidence is a paired open, blocked and intact voltage comparison with measured usable loading, wetting and heat rejection. No simulated result in this run demonstrates the project target.
