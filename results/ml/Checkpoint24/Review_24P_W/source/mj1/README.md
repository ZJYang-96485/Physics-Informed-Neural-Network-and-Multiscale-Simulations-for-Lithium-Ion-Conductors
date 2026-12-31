# Matched MJ1 records for the flagged cases

[Native and processed table](tables/matched.csv.gz) · [Selection and checks](verify.py) · [Cell 5 companion](../../mj1/data/excerpt.csv.gz) · [Effect of excluding blocks](../../mj1/explore/README.md)

These excerpts add development cells 2 and 3 and evaluation cell 6 at 2C, 2.5C and 3C. They preserve 1,573 rows from the initial workbooks, including 198 adjacent rest samples. On the 975 rows overlapping the existing processed series, all five channel values match. This is a post-analysis audit of the same records. It changes no fit, exclusion or score.

## What to inspect

- **Development, 2.5C.** Cell 2 from 265 to 297 s and Cell 3 from 316 to 348 s each show 32 consecutive increments of +0.4 mV. Current varies throughout. Testing alternate voltage midpoints flags both parities, giving overlapping runs of 16 and 15 midpoints in each cell. Each pair is a single straight segment. The 0.1 mV grid and a [clean quantized control](../../mj1/data/fixtures.csv.gz) limit what this pattern can establish. Removing those two complete calibration blocks changes the ranking of the lower-rate quadratic models. It also halves the examples at the fastest training rate.
- **Evaluation, 2.5C.** At Cell 6 DataPoint 266548 (977 s), current falls from 6.0118155 to 5.9998498 A. Step Time and Date advance by one second while Total Time advances by two. Against a 1 s endpoint trapezoid the counter changes are greater by 0.16687315 mAh and 0.70074158 mWh. At 3496 s the corresponding residuals are +0.01445558 mAh and +0.06095012 mWh. At 3600 s Total Time repeats while Step Time advances. These anomalies are beyond the 900 s horizon. No range-change message identifies a switch.
- **Other rates.** The device log marker, observed voltage proxy and 1% current decline are kept separately, including 2C transitions after the scoring horizon. Windows around the 3C synchronization alerts allow simultaneous inspection of all clocks. See the [full audit](../../mj1/FINDINGS.md).

## Selection and columns

Join by cell and DataPoint to the [workbook register](../../mj1/data/books.csv.gz) and corresponding source rows. Native fields retain sheet 5 Step Type, step and total clocks, Date, I in A, V in V, Q in Ah, E in Wh and P in W. T1 in °C comes from sheet 9 matched on ID and Date. Charging is positive. The table preserves decoded XML values, including original numeric strings. It omits workbook formatting.

Steps 28, 32 and 36 are the 7, 8.75 and 10.5 A programs. The step field identifies the actual step and charge_step associates both adjacent rests with the charge. The processed_s field converts the charge step clock to seconds. Derived charge and energy columns give the indicated counter differences in Ah, mAh or mWh, computed with decimal arithmetic. Negative changes before 240 s use the later counter as a reporting origin only. The processed_table field indicates [development](../../mj1/data/development.csv.gz), [prefix](../../mj1/data/prefix.csv.gz), [suffix](../../mj1/data/suffix.csv.gz) or outside the dynamic analysis window. Use cell, charge_step and processed_s for the processed join.

The selection field lists all overlapping window labels. Retain ±10 s around 0, 240, 300, 580, 900 and 3600 s, [device, proxy and drop](../../mj1/data/events.csv.gz) and [alert times](../../mj1/data/alerts.csv.gz), clipped to the step. Include each qualifying midpoint run with four neighboring seconds on either end. Include the last 11 rest rows before charging and the first 11 after interruption. Windows are combined without repeating rows. There is no within-window decimation. Other times are omitted. Never integrate across the gaps.

## Verify from the review root

```sh
python -B source/mj1/verify.py
python -B source/mj1/verify.py --books INITIAL_WORKBOOK_DIRECTORY
```

The first command runs offline with Python 3.11+ and the standard library. It checks digests, window membership, processed values, midpoint runs, event brackets, clock and counter residuals. The second adds NumPy and the original Cell2_Initial.xlsx, Cell3_Initial.xlsx and Cell6_Initial.xlsx. It checks their full hashes, reconstructs the selected records in memory using the [XML reader](../../mj1/workbook.py) and compares every delivered field. Both passed. To regenerate the table in a new directory add `--output NEW_DIRECTORY` to the second command. The separate [MJ1 verification](../../mj1/README.md) covers all eight books and the complete analysis clocks.

Derived from Dain Kim and coauthors, [Mendeley Data v1](https://doi.org/10.17632/75dyz5mt6d.1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Full attribution and provenance](../../DATA_PROVENANCE.csv). Changes include record selection, channel synchronization, time conversion, counter differences and audit annotations.
