# Kuhn 2327 · CSV and counter audit

**All 1,375,794 rows matched after conversion.** A [full streaming pass](full_digest.json) verified the deposited MD5, recorded a complete SHA-256 and checked sequential row IDs, commands and the four mapped numeric channels. The eleven selected numeric CSV columns contained no nonfinite values. Both cumulative counters had exactly 36 decreases, one at the initial current reversal of each charge. Neither counter changed between consecutive pause rows. The original CSV was streamed in order with range continuation. An independent local-file replay can verify these claims from the original deposit.

The earlier targeted audit reached all 48,384 Charge rows across 36 pulses. It also checked the adjacent readings, both record endpoints and selected rest data, totaling 83,443 distinct rows. The deposited CSV contains cumulative charge and energy channels absent from the Parquet. Those counters end about 40 parts per million below integrals of the processed samples. The largest contribution comes from the assumed switch timing.

## Independent checks

Run from the review root with Python 3 and the standard library.

```text
python -B raw/verify.py
```

The checker validates the table hashes, source scopes and joins. It derives current integrals and energy by interval quadrature from the five retained raw pulse windows, reconstructs 70 loaded errors using the compact forecast data and checks the 36-pulse summaries and all 504 reported baseline Q values. Expected output includes `Raw rows 7939 paired observations [7354, 595]` and `PASS`. Recomputing the entire transfer and every counter increment needs the original files.

For a read-only external replay, supply the original 2327 charge CSV and Parquet named below, using Python 3.11+, NumPy and PyArrow. Set their paths in place of `charge.csv` and `charge.parquet`. The optional final argument points to the 24O reproduction package.

```text
python -B raw/source.py charge.parquet --csv charge.csv
python -B raw/source.py charge.parquet --csv charge.csv --nominal 24O_Reproduce/electrode/nominal.npz
```

Both forms verify the two interrupted prefix hashes, every nonempty sparse range digest, retained source bytes, sparse field summary, deposited MD5 and full row mapping. They print the supplied CSV's complete SHA-256. The second also reruns the 36-pulse counter and error calculations from the original data, once with the sparse selection and again using the full CSV. The compact verification, direct Parquet cross-check of all retained rows and numerical replay from extracted counters passed locally. The separate full stream also yielded identical retained excerpt bytes and numerical counter arrays. The random-access CLI for an entire local CSV was not run end to end because no full CSV was stored.

## Traceability and rights

Yannick Kuhn, Bhawna Rana, Micha Philipp, Christina Schmitt, Roberto Scipioni, Eibar Flores, Dennis Kopljar, Simon Clark, Arnulf Latz and Birger Horstmann, Zenodo, 2025, version 1.0.0. Reused under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes here consist of row selection, gzip packaging, field comparisons, unit/sign conversions and derived analyses. No affiliation or endorsement is implied.

- [INR18650-LG-3500-MJ1 Cathode GITT Raw Data](https://doi.org/10.5281/zenodo.15536952) includes `18650-LG-3500-MJ1-Cathode GITT_ch ohne EIS(2327).csv`, 272,569,809 bytes, deposited MD5 `5dfc30192e168ac0fd15b4deb129f5ba`.
- [Preprocessing workflow](https://doi.org/10.5281/zenodo.15535256) includes `18650-LG-3500-MJ1-Cathode_GITT_ch_2327_data_preprocessing.flow`. The workflow specifies ep_bolfi 1.8, one header line and comma-separated fields. The audit independently implements the mapping.
- [Structured data](https://doi.org/10.5281/zenodo.15537295) includes `18650-LG-3500-MJ1-Cathode GITT_ch ohne EIS(2327).parquet`. Its 76 groups contain 1,375,794 rows. See the [structured audit](../kuhn/README.md) for pulse qualification, target construction and uncertainty.

[Source receipts](tables/source.json) record complete Parquet and workflow SHA-256 values, the 122-byte CSV header hash and two **prefix-only** SHA-256 values. Interrupted reads reached 8,126,464 and 166,199,296 contiguous bytes respectively. Connection failures ended the latter attempt. Neither digest identifies the whole CSV. The Zenodo file metadata gave the MD5 and the RO-Crate entry confirmed the size. These are receipts for the earlier partial transfers only. Use the [full receipt](full_digest.json) for member identity.

The subsequent sparse pass processed 19,417,214 bytes including overlaps. Its 130 receipts include 126 nonempty responses. Offsets are zero-based and sizes count bytes accepted into the parser, including boundary fragments. For each nonempty receipt, hash the interval from `offset` through `offset + size − 1`. Interrupted entries cover only the bytes consumed. A range starting inside the file discards its first potentially partial line. The last partial line is ignored unless the range ends at EOF. The field `n` counts complete lines, `first` is the first parsed ID and `last` tracks the last newly accepted ID at that point. Overlapping probes explain 4,448 repeated IDs. The comparison uses the first occurrence per ID. Range boundaries and counts do not serve as proof against source duplicates elsewhere.

## Row-level mapping

[Original excerpts](tables/instrument.csv.gz) preserve the header and 7,939 original lines in ID order for pulses 10, 25, 26, 27 and 36. The unnamed first column is the zero-based row ID. Join to [excerpts](../kuhn/excerpts.csv.gz) by `row_index`, or use [group starts](../kuhn/groups.csv.gz) plus `row_in_group` for both excerpts and [rest fill](../kuhn/rest_fill.csv.gz). The auxiliary `DataSet` exceeds the ID by 2 or 3 on inspected rows. The full pass found one stride of two at row 1444, group 2, before any Charge event. Its cause is unknown. Use the sequential index as the join key.

Every structured excerpt row is represented, including the preceding final five seconds, the full Charge, first zero, sparse recovery and late readings. Ten rows have two roles for consecutive pulses. The 595 extra readings come from rest fill, using zero-based group rows below 30, every 100th row, or within eight rows of 100, 500, 1500, 3000 or 6000. Other rest intervals and other pulses' original waveforms are omitted from the compact CSV. No retained value is resampled or rounded.

Use CSV fields 1, 7, 6, 12 and 17 counting the ID as field 0. Multiply `Time_h` by 3600. Preserve `U_V`, `T1_C` and `Command`. Multiply `I_A` by −1 for Charge only to obtain the signed Parquet value called `instrument_A` in the structured excerpts. Thus the extraction current on Charge equals the original CSV `I_A`, including one small negative reading per onset. Other checked currents are zero. For pulse p, the zero-based Charge group is 2p+2. The following group is Pause. Maximum absolute differences after these conversions were zero in all four numeric channels and every command matched.

## Counter and timing evidence

[Per-pulse results](tables/counter.csv) use inclusive row IDs. The transition window runs from the last preceding pause sample through the first zero following the load. Sustained windows run from the first positive sample through the last loaded sample. Compute charge by trapezoidal integration of extraction current. Integrate energy exactly under piecewise-linear current and voltage. The product of two linear segments is quadratic. The table also reports the trapezoid of endpoint powers. Counters are differences in `Ah_Ah` × 1000 and `Wh_Wh`. Residuals are counter minus integrated.

| Window summed over 36 pulses | Counter mAh | Integrated mAh | Counter Wh | Integrated Wh |
|---|---:|---:|---:|---:|
| Including transitions | 11.1680360175 | 11.1684782441 | 0.043373810450 | 0.043375531095 |
| Sustained only | 11.1680275449 | 11.1680259028 | 0.043373777704 | 0.043373767530 |

The [switch intervals](tables/switch.csv) separate prior pause to reversal (`pre`), reversal to first positive (`on`) and last loaded to first zero (`off`). Both source counters stay flat across all 36 off intervals of 0.12181–0.12616 s. Linear interpolation adds 0.000448132 mAh and 0.00000174730 Wh there. This accounts for most of the endpoint discrepancy of −0.000442227 mAh and −0.00000172064 Wh. The amounts correspond to approximately 60–63 ms per pulse at that pulse's mean current. This conversion cannot establish a timing correction. The record endpoint changes equal the summed transition-window changes. The subsequent full pass found no change in either cumulative counter between any two consecutive Pause rows. The separate Ah_Set field changed 35 times within pauses. It is not used as the cumulative extracted charge.

Sustained readings show no flat or decreasing cumulative increments. `Ah_Step` resets at step boundaries. Both `Ah_Step` and `Ah_Set` increments match `Ah_Ah` to within 3.2 × 10⁻¹⁵ mAh during sustained extraction. As an additional diagnostic, bounding current between each adjacent pair of readings places the pulse 18 and 26 counter changes above the resulting integral bounds by about 2.66 × 10⁻⁹ and 1.03 × 10⁻⁸ mAh, respectively. The bounds rely on an unverified between-sample assumption. Internal integration clocks, unsampled current variation and resolution remain unresolved. No independent instrument calibration or acquisition authenticity follows from agreement between channels in one export.

## Evaluation sensitivity

[Reweighted Q](tables/reweight.csv) changes only the interval measure for the integrated absolute voltage error over sustained samples. It preserves all fixed and secant predictions, including the original current-derived forecast progress. Each interval integrates a linear error exactly, splitting at sign changes. All 36 pulses support positive counter weights. The seven matched models across both modes reproduce the [reference errors](../kuhn/case.csv.gz) within 4.52 × 10⁻¹⁰ mV. The largest absolute change across 504 errors is 5.49 × 10⁻⁶ mV. On pulses 25–36 the coupled fixed mean shifts from 3.21395046 to 3.21395008 mV and the coupled secant mean from 2.54635699 to 2.54635691 mV. See [block means](tables/blocks.csv) and [diagnostics](tables/stats.json). This test isolates weighting sensitivity. It leaves the registered decision and the uncertainty about within-gap dynamics unchanged.
