# Integrity of the two experimental sources

[Source register](DATA_PROVENANCE.csv) · [Instrument rows and counters](raw/README.md) · [Electrode dictionary](kuhn/SOURCE.md) · [Workbook evidence](mj1/FINDINGS.md)

A matching digest establishes byte identity within the stated scope. It cannot certify instrument calibration, acquisition history or operator intent. These records remain suitable for the specified retrospective comparisons, subject to the observable-specific limits below. Neither experiment provides a measured F−R contrast.

## 2327, one positive working electrode versus lithium

Kuhn and coauthors report a coin cell with an NMC working electrode, lithium metal reference and composite graphite/silicon oxide counter. The [original CSV](https://doi.org/10.5281/zenodo.15536952), [workflow](https://doi.org/10.5281/zenodo.15535256) and [structured data](https://doi.org/10.5281/zenodo.15537295) are stages of one chain. The datasets use version 1.0.0. Their acquisition timestamps are elapsed times. The record publication date is separate. The source measurement system's calibration certificate, reference stability and a separately measured equilibrium function are unavailable here.

The public [workflow](source/2327.flow) converts elapsed hours to seconds and changes the Charge polarity. The structured `currents [A]` are opposite to the CSV's `I_A` on Charge. The `instrument_A` heading in the structured excerpts retains that Parquet convention. Analysis uses positive extraction, negating this structured current and retaining the brief reversal at onset. Use [prepare.py](source/prepare.py) for command segmentation, pre-rest medians, signed trapezoidal charge and electrical states. [The audit](kuhn/audit24p.py) and [scores](kuhn/score24p.py) document selection, time averaging and rest interpolation. A structured observation should never be counted twice by also counting the corresponding CSV record.

### Coverage and timing

All 1,375,794 structured rows and 76 command groups were checked. Each of the 36 pulses has pre-pulse support and a following pause through +120 s. No nonfinite input, reversed or duplicated timestamp or unexplained discontinuity crossed the eligibility gate. None of the 630 pairs of loads or 630 pairs of rests matched the specified exact or affine tests. The 121.8–126.2 ms gap across interruption limits localization of the switch. Rest values use interpolation on supported brackets. The data do not resolve the instantaneous zero-current field.

The [structured excerpt](kuhn/excerpts.csv.gz), [rest fill](kuhn/rest_fill.csv.gz), [predicted load](kuhn/fixed_loaded.csv.gz) and [rest](kuhn/fixed_rest.csv.gz) support pulses **10, 25, 26, 27 and 36**. The native data start in the preceding final five seconds and run through the first bracketing +120 s sample. Other pulses and long intervening intervals have summary records. The [components](kuhn/components.csv.gz) retain the five precomputed transport features. [Initial states](kuhn/initial.csv) carry earlier history across omitted intervals. Per-pulse verification uses the stored initial states. It does not reconstruct those prior states from a shortened trace.

### Resolution and drift

The modal nonzero voltage change rounds to 191 µV in every load and pause. Zero first differences are common, including 94.33% of transitions within pauses. Robust late drift estimates are zero on this grid. Small drift remains unidentified. Two early pauses reached below 25.55 °C, with minimum 25.089 °C. Neither the electrical nor the baseline particle calculation uses these temperature readings. The ±5 K perturbation is a scenario. Pulse-to-pulse residuals cannot estimate repeatability at fixed inventory.

### Independent instrument check

A [separate full streaming verification](raw/full_digest.json) later covered all 272,569,809 original bytes, matched the deposited MD5, measured the complete SHA-256 and compared 1,375,794 rows. The four converted numeric channels agreed exactly at every row and all commands matched. The eleven inspected numeric input columns had no nonfinite entries. All 36 decreases in each cumulative counter were at the first reading of a Charge block. The exact retained instrument excerpt agrees byte for byte after decompression with the earlier range selection. The [earlier range receipt](raw/tables/source.json) preserves its original scope of 126 nonempty HTTP ranges. Its partial-file status describes that first test. [Provenance](DATA_PROVENANCE.csv) uses the full pass.

The [raw excerpts](raw/tables/instrument.csv.gz) preserve 7,939 unique deposited rows. The targeted audit read 83,443 distinct rows including every one of the 48,384 Charge records, adjacent samples, selected pauses and both endpoints. All compared time, voltage, signed current, temperature and command fields passed the published transformation check. The unnamed CSV index is the source row key. The DataSet field has more than one offset from this index.

Cumulative counters changed by 11.16803602 mAh and 0.04337381045 Wh. Corresponding integrals were 11.16847824 mAh and 0.04337553110 Wh. The capacity gap is about 40 ppm. On all 36 last-load to first-zero intervals the counters were flat while linear interpolation added 0.00044813 mAh in total. This observation largely localizes the discrepancy. It does not identify the instant of switching. Tiny apparent excursions from assumed monotone between-sample bounds on pulses 18 and 26 depend on that unverified assumption. Reweighting 504 loaded scores by the recorded charge increments changed any error by at most 0.00000549 mV. The [counter methods](raw/README.md) distinguish measured counters from integrations.

## MJ1, eight cylindrical full cells

The [Kim et al. v1 deposit](https://doi.org/10.17632/75dyz5mt6d.1) describes Neware BTS-4008Q acquisition in a 25 °C room. Use the **initial** workbook for each cell. The later aging schedule is a different experiment. The [book identities](mj1/data/books.csv.gz) contain the original workbook metadata, instrument channels, start and end dates, ranges and program. All eight start together. Channel labels follow cell identity. A held-out cell also changes channel and does not create an independent laboratory run.

The [reader](mj1/workbook.py) and [audit](mj1/audit.py) pair 2,375,352 records by DataPoint and date to T1. Step Time is the analysis clock. The [Cell 5 records](mj1/data/excerpt.csv.gz), [matching examples from cells 2, 3 and 6](source/mj1/README.md), [prefix](mj1/data/prefix.csv.gz), [evaluation suffix](mj1/data/suffix.csv.gz) and [event table](mj1/data/events.csv.gz) retain the 2C, 2.5C and 3C onset, load and transition evidence. See the [selection and unit dictionary](mj1/README.md) for the exact intervals and decimation. Prefix rows through 240 s support the forecast. Subsequent observations enter scoring or explicitly labeled diagnostics. A device log entry into CV precedes the 4.1995 V proxy by roughly 8–9 s at 3C. Both times are retained. All 2C taper observations are censored by 900 s.

For elapsed seconds and current in A, independently compute $\Delta Q=\sum\Delta t(I_{i+1}+I_i)/7.2$ in mAh and $\Delta E=\sum\Delta t(I_{i+1}V_{i+1}+I_iV_i)/7.2$ in mWh. Compare with **changes** in the measured counters. At each endpoint the tolerance is 0.2% of integrated magnitude with floors of 0.010 mAh and 0.10 mWh. Across the 24 high-rate steps, maximum absolute 240–900 s discrepancies were **0.003434 mAh and 0.04808 mWh**. All 40 fitted or evaluated dynamic blocks have complete support through 900 s. Shared sensors can agree internally under a common scale error.

| Status | Observation | Treatment |
|---|---|---|
| Confirmed clock differences | All 3C Date clocks shift by one or two seconds near synchronization at 2,159–3,587 s. Several C/20 steps have a duplicated terminal second beyond 3 Ah. | Preserve alerts, use continuous Step Time, keep the last equal second. No evaluated prefix or suffix needs clock repair. |
| Confirmed counter residuals, unresolved cause | At 2.5C cells 5 and 6 exceed one-second trapezoids by 0.16657 and 0.16687 mAh and 0.70010 and 0.70074 mWh at 975 and 977 s near 6 A. Other increments occur near 0.3 A. | Preserve the readings and the [range audit](mj1/diagnostics/range.csv.gz). No range-switch logs confirm the cause. These alerts occur after the primary horizon. |
| Possible interpolation or quantization | Midpoint patterns flag development blocks. High-rate voltage and T1 have 0.1 mV and 0.01 K recording grids. | Keep the primary analysis and repeat without flagged blocks. A quantized clean fixture also triggered the rule. |
| No detected copy under the specified test | Among 580 aligned nonconstant windows, none of 163,836 cross-step pairs matched exactly or up to positive affine rescaling. | This test does not cover arbitrary time shifts or every possible resampling. |
| Unresolved measurement uncertainty | Run, channel and cell effects are entangled. No independent calibration log resolves slow drift. | Preserve whole cells in resampling. Do not assign observed scatter or simulated nuisance widths as instrument accuracy. |

## Did the checks detect known defects?

The [electrode fixtures](kuhn/fixtures.csv) caught 11 of 13 planted targets. An unreferenced offset and requantized interpolation escaped. Both clean fixtures remained clear. The [cell fixtures](mj1/data/fixtures.csv.gz) missed the target for small drift and flagged the clean quantized control as resampled. These deliberately small synthetic examples test the rules. They provide no frequency estimates for genuine acquisitions. The [voltage-only and matched-size omissions](source/influence/README.md) show that the flagged readings alone do not account for the ranking reversal. The [crossed omission analysis](mj1/explore/README.md) isolates sensitivity to two dynamic calibration blocks, with no evidence that statistics alone identify how those readings were produced.

## Rights and changes

Kuhn et al. and Kim et al. license the cited inputs under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Author lists, filenames, versions and hashes appear in the register. This review selects and compresses readings, aligns channels, converts units and signs, derives net charge and work, aggregates observations, fits models and generates new visualizations. It does not imply endorsement by the original authors. Original measurements, processed values, fitted estimates and synthetic signals retain distinct identifiers.
