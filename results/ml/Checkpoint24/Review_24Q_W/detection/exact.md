# Pure 300 µV step with no read noise

This supplementary check isolates the fault in the frozen [observer design](plan.json). The original hidden and moving step scenarios include ±5 µV read errors. Here every other disturbance is zero. No primary threshold, signal or verdict changes.

[All 48 conditions](exact.csv) · [Exact enumeration](exact.py)

**A fixed fault cancels under balanced assignment. A moving fault can survive that swap.** With identical responses in all four arms, a fixed assignment gives a false call in every allocation for a stationary step. For a moving step it abstains in every allocation. With balanced assignment the same null gives the following counts.

| Fault with balanced assignment | Calls shrink | Calls growth | Abstains |
|---|---:|---:|---:|
| Stationary | 0 | 0 | 24 |
| Moving | 4 | 4 | 16 |

The four arms in order are FB, RB, FS and RS. Assign the four instrument channels in every possible order in run one. In run two either keep the order or exchange F and R within each mask. Add +300 µV to the loaded reading of physical channel 0 in run one, then channel 0 again for the stationary fault or channel 1 for the moving fault. Both pre-pulse levels start at 4 V. The balanced reference design also subtracts an independent constant-potential witness's change on each channel. With no read noise the witness sees exactly the same step, so its correction is ideal.

Each arm's two voltage rises are averaged before computing S = |FB − RB| − |FS − RS|. The clean nulls are exact, so the clean radius from [scorer.py](scorer.py) is its 0.000001 µV floor. The pure-step check applies this fixed threshold without calibrating on the fault. Values strictly above or below the band call shrinkage or growth. Values inside the band abstain.

The zero control has no voltage rise. The other controls share an arbitrary 10,000 µV rise and add half of each signed contrast to F while subtracting half from R. The common level cancels exactly. The table includes identical nonzero responses, equal and opposite orientation contrasts of 150 and 300 µV in the two masks, and signed S templates of +150 and −150 µV. These algebraic templates do not depend on a current history. For each row divide counts by 24 for the exact proportions under uniform assignment. Blank counts are inapplicable. The 24 permutations exhaust the design, so there is no Monte Carlo interval or estimate of experimental power.

From the review root run `python -B detection/exact.py` to regenerate every count in memory and compare with the table. This check requires only the Python standard library.
