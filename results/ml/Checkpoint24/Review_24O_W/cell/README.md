# MJ1 charging forecasts

**The 37-mode filter supplied no detectable forecast gain.** At 3C it matched the area controller within numerical precision. A mean trajectory from four development cells tested at the same rate did much better. Excluding 3C from calibration left the area and 37-mode forecasts tied and increased their errors. The four evaluation cells were already examined in 24N. These comparisons describe that cohort.

[Diagnosis](diagnosis.md) · [Locked design](plan.json) · [Per-cell errors](scores/per_case.csv) · [Paired gains](scores/paired.csv) · [Plot coordinates](scores/plot.csv) · [Replay receipt](replay_receipt.json)

## Data and data access

Derived from Dain Kim et al., [Mendeley Data v1](https://doi.org/10.17632/75dyz5mt6d.1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This analysis synchronized channels, selected and transformed initial characterization records, estimated statistical models and generated derived trajectories, scores and plot coordinates. The original eight workbooks remain external.

The [source ledger](forecast/inputs.csv) binds each initial workbook and each allowed input array to SHA-256. The reader checks the worksheet program, channel positions, step clock, row IDs, dates, charge sign and voltage limit. The record reports positive charge current and one combined CCCV label. Use the last row of a duplicate second. Native integer clocks have full coverage in every scored interval, so no interpolation of observations is needed there. The 3.5 Ah nominal basis gives 7, 8.75 and 10.5 A commands for steps 28, 32 and 36. Each follows a 1.75 A discharge to 2.5 V and 30 min rest. Each command limits voltage to 4.2 V and terminates at 0.175 A or 3,600 s. The [termination audit](checks/termination.csv) found the time limit in 24 of 24 steps. Aging records and resampled exports were excluded.

Cells 1–4 supply the C/20 reference and all fitted coefficients. Cells 5–8 supply only the measured prefix through 240 s, inclusive, before prediction. At the XML gate the reader uses type and clock to skip disallowed observations. Evaluation suffix measurements enter scoring only after checking the [frozen manifest](forecast/manifest.json), every forecast payload and script identities. The historical regime uses development steps 12, 16, 20, 24, 28, 32 and 36. The separate lower-rate regime receives only the first six of those steps for both electrical and thermal fitting. It has no 3C template. Both regimes use step 4 from cells 1–4 for the low-rate reference. The lower-rate offsets use the newly calibrated lower-rate area law on the allowed evaluation prefix. Model definitions and bounds remain fixed.

## Terminal law and controls

The model follows the 24N Windows cell specification. Let q be the change in native capacity since the beginning of the step in Ah and x = q / 3 Ah. This x is a regression coordinate. The low-rate reference U is the median of the four development C/20 charging traces interpolated on a 1 mAh grid from 0 to 3 Ah, Gaussian smoothed with a 3 mAh standard deviation and made nondecreasing. It retains low-rate polarization.

~~~text
V = U(q) + b0 + bq x + [Rl (1−x) + Rh x] I
    + ba asinh(I / 3.5 A) + bT (T−25 °C) + Σ gk Zk + δ
dT/dt = a I² + b I − k (T−25 °C)
~~~

Use I in A, V in V, T as the T1 surface reading in °C, time in s and Z in A. Fit bounded voltage least squares at 5 s increments from 5 to 900 s, 5,040 rows or 4,320 without 3C. Fit the lumped thermal law separately to nonoverlapping 20 s changes using interval midpoint current and temperature. [Bounds](plan.json) include 1–200 mΩ resistances and 0–200 mΩ memory gains. [Parameters and ranks](forecast/fits.json) include calibration ranges. All voltage controllers apply the same within-regime residual offset δ, the median measured minus area voltage at 180–240 s.

Every mode starts at zero at step origin. The update uses the midpoint current J = (Iold + Itrial)/2. Mode states z have units of A and the projected feature is Z = Σ wj zj. The [basis](forecast/basis.json) lists every weight and time constant.

| Key | Model |
|---|---|
| area | Six common terms, no memory |
| sphere | 64 roots of tan λ = λ, weights 10/λ², residual weight at zero time constant, τ = 1/(λ²ω) with ω the geometric mean of four 24N archived sphere parameters |
| electrical | Independent gains on 20 s and 200 s states |
| kernel | One gain on the previous seven modes |
| be37 | One gain on the 37 frozen modes, backward Euler |
| exp37 | Same weights with exponential update and separate development fit |
| rate | Pointwise mean of four same-step development trajectories, with charge and work measured from 240 s and the observed prefix endpoint retained |

For both archived filters normalize each arm's nonnegative coefficients by that arm's sum before averaging across the four arms. The 37 weights agree with the kit terminal weights. The backward Euler recurrence is z′ = (τz + hJ)/(τ+h). Exponential updates use z′ = exp(−h/τ) z + [1−exp(−h/τ)] J, with the zero-time tail set to J. The historical, electrical and spherical controls use the exponential update. These filters operate on cell amperes. They make no particle assignment.

The free forecast carries the full prefix to 240 s. At each trial current, integrate q by hJ/3600, propagate T with the exact constant-J solution and form candidate memory states from the last accepted values. If commanded current violates 4.2 V, solve on the interval from 0 to the command with Brent's method. Commit only the accepted trial and integrate terminal work by endpoint-power trapezoids. A first limiting interval, a sampled voltage onset and a 1% current decline are stored separately. The primary clock uses h = 1 s. A 0.5 s sensitivity retains the same measured prefix and fit and samples forecast output at integer seconds. [Controller checks](forecast/controller.csv) include 192 free-controller trajectories and 12 same-rate trajectories. The compressed payload keys are the SHA-256 of row-major little-endian float64 arrays with rows at seconds 240 through 900 and columns I in A, V in V, added charge in Ah, T1 in °C and work in Wh.

## Errors, integrity and replay

The primary charge loss is 1000 times the absolute error in the 240–900 s native counter increment, in mAh. The current loss is trapezoidal mean absolute error in A from the first measured sample at or above 4.1995 V through 900 s, including continuing predicted CC. A missing observed onset or zero duration leaves this metric undefined. The drop proxy uses the first sample after 5 s below 99% of commanded current. Timing and signed errors use forecast minus measurement. The [paired gains](scores/paired.csv) use control loss minus be37 loss. Apply the same matrix of 10,000 four-cell draws with replacement, seed 240301, to every rate and contrast. Use percentile endpoints at 2.5 and 97.5%. Promotion requires both lower endpoints to exceed maximum absolute cell-level shifts of the corresponding paired gains under half steps, with complete pairing and against every eligible control. The [screen](scores/screen.csv) is descriptive and never promotes on a single comparison.

The [historical predictions](forecast/replication.csv) and [rescored results](scores/replication.csv) cover 108 comparable primary and half-step trajectories. The largest historical trajectory discrepancy across any channel was 4.27 × 10⁻¹⁴ or less in native units. Metric differences were below 1.3 × 10⁻¹². The 24N alternative per-model offset is outside this shared-offset test. [Leakage checks](checks/leakage.csv) passed on all 204 trajectories with real suffixes retained, removed or independently permuted field by field through 3,600 s. Synthetic junk suffixes also passed before scoring. [Synthetic event tests](checks/event_tests.csv) include missed and false events and zero taper duration. No forecast or bracket failed. Maximum root, thermal, charge and work residuals were below 1.68 × 10⁻¹² V, 1.0 × 10⁻¹⁴ K, 4.82 × 10⁻¹⁴ Ah and 1.69 × 10⁻¹⁴ Wh respectively. Thermal consistency checks only the specified sensor equation. Native counter and work discrepancies with 0–900 s numerical integration remained below 0.00365 mAh and 0.00015 Wh.

Use Python 3.11+ with the recorded NumPy 2 and SciPy environment. From the cell directory, set $books to the directory containing Cell1_Initial.xlsx through Cell8_Initial.xlsx. Set $legacy to the verified 24N N_W directory, $kit to the original 24O_Windows directory and $new to a fresh approved output directory. The [pinned inputs](forecast/inputs.json) cover the kit reference/events.json and four 24N files under solver, numerics, cell/forecast and cell/scores. Under the local coordinator, run through its monitored launcher with the guard enabled. Standalone commands in a prepared local replay environment are below.

~~~powershell
python -B verify.py --books "$books"
python -B replay.py --books "$books" --legacy "$legacy" --kit "$kit" --out "$new"
~~~

The first command uses an independent reader, state update, bisection and scoring path to verify Cell 5 at 3C in both regimes. Omitting the books argument runs table checks. Add the flag --review for a compact review without prediction arrays. The independent workbook replay needs forecast/reference.npy. The second command rebuilds all fits, clocks, scores, leakage checks and secondary diagnostics and runs the independent verification. Files are created only at a new destination. In the recorded environment, all four manifests regenerated byte-for-byte. Archive timestamps, numerical libraries or line endings can affect bytes in another environment. Verify identities and numerical tolerances before interpreting a change.
