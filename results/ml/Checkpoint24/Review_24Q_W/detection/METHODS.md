# Could an instrument recover the change in an orientation gap?

## Estimand and blinding

For each parent, history and fine-grid placement keep four absolute loaded potentials in the order FB, RB, FS, RS. Use the 4 V pre-pulse reading of each arm. Only after corrupting and optionally rounding the separate pre and load readings do we subtract the two. The blinded [scorer](scorer.py) accepts a tensor of shape (trials, 2 runs, 4 arms). It does not receive parent IDs, expected signs, nominal effect, mask-specific voltage baseline or nuisance parameters. It averages two rises in each arm, then calculates

$$
\widehat S=|\bar v_{FB}-\bar v_{RB}|-|\bar v_{FS}-\bar v_{RS}|.
$$

A positive call means shrinkage. Switching the two masks tests the reverse direction. This tests a difference of two **absolute contrasts**, distinct from detecting the orientation effect on a blocked particle. A zero true contrast can have a positive mean measured magnitude. [nulls.csv.gz](nulls.csv.gz) includes both component means and the mean of their signed difference. We include identical arms and equal nonzero orientation magnitudes with the same or opposite signs.

## Observation model

The [frozen plan](plan.json) and [implementation](study.py) define the following prospective disturbances, with all voltage amplitudes in µV. The two exposures to a given specimen share its drift. Distinct experimental runs are hypothetical.

| Scenario | Perturbation before subtraction |
|---|---|
| clean | Numerical roundoff only |
| read5 | Independent uniform read errors from −5 to 5 per absolute reading |
| offset | Channel offset uniform ±1,000, shared at baseline and load |
| channel | Channel change uniform ±150 at load, repeated across runs |
| common | Common change uniform ±150 |
| specimen | Separate specimen changes uniform ±150 at load, persisting in both runs |
| jitter | Independent ±10 ms at a fixed loaded slope of 95.35 µV/s, flat baseline |
| q191 | Round to the nearest 191 µV with independent channel phases uniform ±95.5, shared in time |
| hidden and moving | Fine read plus a +300 step on one channel at load. It persists on that channel or moves to another channel on the second run. |
| combined | All ordinary disturbances and rounding |
| combined_step and combined_moving | Combined case plus the stable or moving hidden fault |

In the fixed design a random channel map repeats. In the balanced design the second run swaps F/R within each mask. The order is unrelated to current histories A and B. The reference design also subtracts a stable witness's baseline-to-load change on the same channel, with independent read noise, common channel error and phase, no specimen drift and zero timing slope. It idealizes the witness's ability to experience the fault. A realistic reference can have its own instability.

The first nulls are zero, the matched-area sphere and an electrical model from 24P. The electrical null uses 5.80578536 Ω series, 5.84280028 Ω relaxation and 3 s. [Source pins](../sources.json) include `detection/inject.py` and `detection/PLAN.md`. The remaining nulls split signed 150 and 300 µV evenly around the sphere level, identical or opposite across masks. The time perturbation cannot cross the interruption. Mistaking the first rest reading for the last loaded reading is a separate failure mode.

## Decision rule

Each scenario, history and instrument design has independent calibration and evaluation streams. Use the maximum over seven nulls of order statistic $\lceil0.975(4096+1)\rceil$ of $|\widehat S|$, floored at $10^{-6}$ µV. Exceeding this radius produces a signed call. A tie abstains. Hidden faults inherit the corresponding radius without the step. No network outcome enters calibration. A second [pure-step enumeration](exact.md) removes read noise entirely and covers every one of the 24 assignments.

NumPy draws use seed 240422, the index of the noise family, the history character code and stream index. Streams 100–106 calibrate, 200–206 evaluate nulls, 300 tests effect size templates and 400 tests physical arms. Within each stream, draws are shared across designs where the model allows, networks and reversals. Reuse supports paired comparisons. Pooling these rows as independent trials would overstate precision.

All simulated counts use 4,096 draws per row. [signals.csv.gz](signals.csv.gz) reports correct, wrong and abstaining counts in `call`, `opposite` and `abstain`. In null rows `call` counts any false direction. For a proportion $p=x/n$, the two-sided Monte Carlo Wilson limits use

$$
\frac{p+z^2/(2n)\ \pm\ z\sqrt{p(1-p)/n+z^2/(4n^2)}}{1+z^2/n},\quad z=1.959964.
$$

The frozen gate requires a lower limit ≥0.80 for the correct direction and an upper limit ≤0.05 for false calls on **every** null. These are pointwise noise-simulation intervals. Reuse them for wrong or abstaining counts via `scorer.wilson`. [resolution.csv.gz](resolution.csv.gz) tests a distinct template with a nonzero orientation effect on only one side of the comparison. [thresholds.csv.gz](thresholds.csv.gz) reports the smallest tested magnitude passing in both directions at that and every larger grid value. A blank means no passing value through 2,000 µV or failed null control. Grid limits differ from performance on a specific network with two unequal nonzero contrasts.

Measurement feasibility remains conditional on the assumed errors. A detector can recover a numerically ambiguous sign from simulated voltages. Only the separate [mesh analysis](../simulation/METHODS.md) can address numerical sensitivity. The [measurement plan](../experiment/MEASUREMENT.md) requires repeatability and independent paired specimens before estimating real power.
