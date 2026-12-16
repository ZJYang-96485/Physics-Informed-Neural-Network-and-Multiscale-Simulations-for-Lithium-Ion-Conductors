# Integrated 24C • Transfer, microstructure and the deadline

[One-page decision](../START_HERE.pdf) · [Illustrated report](Illustrated_report.pdf) · [Poster](../figures/14_Poster.pdf) · [Equations](Methods.md) · [Local 3D explorer](../Local_flux_explorer.html) · [Executed review](../notebooks/24C_Review.ipynb)

## Which results survived new observations?

The study [Kirkaldy et al.](https://doi.org/10.1016/j.jpowsour.2024.234185) supplied 40 distinct beginning-of-life cell records. Four trained the models, four tested the first forecasts, and 32 tested the voltage correction developed after that first test. Every cell appears in only one group. All share a study and similar preparation. The results test protocol transfer within that source. They cannot establish an electrode-design effect.

| Test and support | Lookup | One RC | Particle spectrum | Ordinary DFN |
|---|---:|---:|---:|---:|
| First four, 0.5 A charge | 1.63 | 26.46 | 23.50 | 39.58 |
| Next 32, original models | 2.30 | 27.48 | 24.45 | 40.54 |
| Next 32, corrected origin | 2.30 | 7.73 | 6.01 | 40.54 |
| Next 32, corrected first 900 s | 6.74 | 8.41 | 8.43 | 271.21 |

**Review correction.** The [complete 32-cell scores](../results/Extra_summary.csv) give 40.54 mV for the unmodified DFN. The archived draft used 40.48 mV from the [31-cell text-only subset](../results/Strict_text/Extra_summary.csv) in both full-curve rows. The additional cell passed [binary recovery checks](../results/Binary_recovery.json). The model ranking is unchanged.

Values are cell-weighted voltage MAE in mV over the common active interval unless limited to 900 s. The lookup and ordinary DFN are unchanged across the correction comparison. A low error over the whole branch can hide a poor initial transient. The training midpoint combines a loaded 2.5 V discharge end with charge after a long rest. A fixed training-derived origin correction reduces the first 900 s particle-model MAE from 172.87 to 8.43 mV in 32 of 32 new cells. On this interval it ties corrected RC within the paired interval. Over the whole curve the corrected particle model beats corrected RC on 31 cells but beats lookup on only three. It still predicts cutoff 108 s early on average. The lookup's duration estimate is a schedule proxy. Predicted time to 80% cannot be validated in these experiments from the commanded 0.5 A integral.

[Original blind comparisons](../results/External_scores.csv) · [Scores for the 32 further cells](../results/Extra_scores.csv) · [Cell identity and source checks](../results/Extra_cells.csv) · [Paired intervals](../results/Extra_pooled.csv) · [Binary recovery](../results/Binary_recovery.json)

When supplied the actual future current on the first four charge curves, the unmodified DFN yielded 39.43 mV MAE. The illustrative intact, open and sealed particle replacements yielded about 45.05, 45.95 and 45.21 mV. This replay gives no evidence that a prescribed slot describes these unregistered cells. Measured pulse steps constrain an effective voltage response. Their apparent resistance cannot distinguish intrinsic exchange from area. Voltage under fixed current resolved four of eight perturbation directions under the stated scaling.

## What changes when a slot is opened?

The model replaces positive spherical diffusion with a conservative transient kernel from the 3D particle while retaining the negative electrode, electrolyte and voltage controller. The comparator is the matched intact kernel. A spherical Chen reference has different area and transport terms. The change from 64.70% in that reference to roughly 70% with the intact kernel cannot be attributed to a slot.

| Newly reserved parent | P13 | P14 |
|---|---:|---:|
| Open minus intact voltage at 100 s (mV) | −17.55 | −12.05 |
| Voltage shift at earlier cutoff (mV) | −39.92 | −29.64 |
| Longer CC (s) | 18.85 | 13.39 |
| Intact → open SOC at 900 s (%) | 69.75 → 70.69 | 70.11 → 70.81 |
| Earlier arrival at 80% (s) | 48.06 | 35.95 |
| Temperature rise relative to intact at 900 s (K) | 2.91 | 2.22 |
| Open temperature at 900 s (°C) | 73.63 | 74.02 |

The small SOC gain falls inside the combined reporting margins. The paired time advance exceeds those numerical margins, yet both open cases arrive nearly five minutes late. Opening the surface permits a longer high-current stage and raises temperature. Internal and external transfer both matter. Treating every weakly active face as fully reactive made the cell-level gain nearly match the full-access case even though weak contact hurts the isolated current limit. Reweighting the wall by its transfer conductance changes the gain. No measured contact law selects either closure.

P13 and P14 improved the particle critical-rate estimate by 5.64% and 3.71%. P13 passed the predeclared checks. P14 failed the primary vector test at 10.13% and its lower rate ratio fell below one. The later 96³→128³ comparison gave 8.41%. Neither the refined field nor compensation promotes the original decision.

[Paired shifts](../results/Paired_shifts.csv) · [Layer currents](../results/Through_thickness.csv) · [Surface-law test](../results/Weighted_interface.csv) · [Fresh particle test](../results/Fresh_particles.csv) · [Secondary refinement](../results/Post_test_fields.csv)

## How reliable are the fields and controller?

The full nominal plan ran 274 cases. Of these, 264 passed directly. Nine initially exceeded the 1 mA current mismatch limit and passed on 32 and 40 point retries at tighter tolerance. M200, the 8 µm intact P13 case, retained 10.083% of its cutoff lag after 1,800 s. On both grids the first time below 10% was 1,810 s. It remains excluded. The stress plan added 42 distinct calculations. Repeated discretizations are technical checks.

The mixed 1 s and 2 s output clocks produced a false appearance of large first-second mesh error. The original failures remain in Cell_resolution. At matched output periods the 16 base designs passed. The largest voltage movement was 3.83 mV. The largest SOC movement was 0.040 points and the largest time-to-80 movement 2.04 s or less. The separate matched-clock stress rerun also passed. Use Final_margins for these comparisons. The original Decision_margins table precedes this diagnosis.

On P13 the full 96³ CC, CV and relaxation replay at one layer tracked the reduced surface fraction with MAE 0.000222 intact and 0.000165 open. Maximum errors were 0.00488 and 0.00407. These are concentration fractions. No external image validates them. Three primary fields at 100 s failed the 10% vector criterion, although mean concentration was close. All four 100 s cases passed the 96³→128³ and half-step checks with mesh movement below 8.8%. The switch and deadline passed on 64³→96³. The P13 open switch was particularly close to the limit at 9.997%. The explorer displays the qualified early 128³ and later 96³ samples, with both controller-specific times stated at the switch.

[Run inclusion](../results/Validity.csv) · [Extended relaxation](../results/Long_relaxation.csv) · [Matched clocks](../results/Matched_clocks.csv) · [Stress checks](../results/Stress_clocks.csv) · [All field tests](../results/Layer_tests.csv) · [Actual replay coverage](../results/Layer_runs.csv)

## Which time differences survive?

Along the particular P07 electrolyte sensitivity the numerical threshold is between 3.047× and 3.063× for intact and around 1.95–1.96× for open. The latter bracket is marginal even on its finer controller mesh. This post hoc path motivated a predeclared 2.5× test. It does not justify those material values.

| 2.5× electrolyte test | Intact SOC (%) | Open SOC (%) | Open with twice the heat loss (%) | Opposite classes outside numerical bounds |
|---|---:|---:|---:|---|
| P08, previously seen | 78.48 | 80.29 | 79.10 | No |
| P13, new | 78.81 | 80.67 | 79.50 | Yes |
| P14, new | 79.48 | 80.93 | 79.78 | No |

P13 is the sole resolved time separation. Its open SOC lower bound is 80.15%, intact upper bound 79.35%. Its modeled open temperature is 58.45 °C and minimum anode potential difference through the deadline is about −29 mV. Holding the model at 25 °C reduces open SOC to 76.96%. Substituting the lower positive diffusivity gives 74.99%. P14's intact upper bound reaches 80.08%. These are deterministic sensitivity ranges.

**Project decision.** Keep the open 0.25 µm slot as one hypothesis to test against sealed and intact controls. Award zero of five supported design positions. The strongest measured result concerns the voltage origin. The strongest simulated result concerns the switch to taper. The missing link is a replicated comparison with independently measured usable loading and registered wetting. The proposed controls and power calculation are in Methods.md.

[Final paired margins](../results/Final_margins.csv) · [Per-case constraints](../results/Constraint_ledger.csv) · [Scenario range after retries](../results/Qualified_envelope.csv) · [Power table](../results/Conditional_power.csv)
