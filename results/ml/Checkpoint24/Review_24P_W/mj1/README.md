# MJ1 charge forecasts and data audit

The [findings](FINDINGS.md) cover reliability, the voltage sign change, all control comparisons and their sensitivity. The [figure](diagnostics/mj1.pdf) shows why terminal voltage alone can mislead. The [plan](PLAN.md) records the original gates. The four evaluation cells and previous forecast errors had already been examined in 24N and 24O. This is retrospective.

## Run from the review root

```sh
python -B mj1/verify.py
python -B mj1/verify.py --full
python -B mj1/verify.py --books PATH_TO_INITIAL_WORKBOOKS
```

The first command needs Python 3.11+ and NumPy. It checks four sealed stages, channel hashes, endpoints by independent summation, Cell 5 excerpts, quality fixtures, leakage receipts, censoring, signed charge identities, omission means and 10,000-draw paired intervals. It separately smooths the C/20 curves, advances BE37 states and temperature, bisects the voltage root and checks all 16 primary 3C BE37 forecasts against plotted coordinates, event times, charge, work and taper scores. It imports no production fitter, controller or scoring function. Tolerances include 1e−7 mAh for charge, 1e−8 A for taper and 1e−6 in stored plot units. Successful checks print to the console.

The second command adds a refit, replay of 1,008 forecasts, reversal of the main-case suffixes, and comparison of all stored per-case outcomes. This requires NumPy 2+ and SciPy. Subject to coefficient tolerances of 1e−6 for voltage and 1e−7 for temperature, comparisons allow 1e−4 in mV and mAh columns and 1e−5 in other score units. Cross-platform floating-point differences can change byte digests. This command reports the count of exact trajectories separately. The third command also needs NumPy 2+ and the eight external books. It verifies original hashes, channel joins, clocks and coverage, then compares all dynamic clocks and C/20 grids. The two flags combine. The environment used Python 3.13.5, NumPy 2.1.3 and SciPy 1.15.3, one numerical thread. All three checks passed, including 1,008 exact trajectories.

To regenerate the vector figure with Matplotlib, run `python -B mj1/draw.py new_mj1.pdf` with an unused output name. The review includes [10 s and onset coordinates](scores/plot.csv.gz) and [mean substitution terms](diagnostics/anchors.csv.gz). The line plot uses the common 10 s grid. The original steps, scoring and calculations retain 1 s timing. Source code uses LF line endings, which must be preserved for method checksums.

### Full original acquisition lineage

[Data source](https://doi.org/10.17632/75dyz5mt6d.1) by Dain Kim and coauthors, Mendeley Data v1, published 1 December 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [project register](../DATA_PROVENANCE.csv) credits the authors. [Workbook identities](data/books.csv.gz) include filenames, initial channel and test IDs, export names, dates, programmed ranges, event counts and SHA-256. These local derivatives select and join charge records, normalize time and capacity, interpolate low-rate reference curves, estimate model parameters and report scores. Original workbooks are external. There is no use of the aging or resampled exports, and no 2327 measurements in this model.

The released test description identifies a Neware BTS-4008Q, 5 V, ±15 A, a room near 25 °C without climate control, and a central type K thermocouple. T1 is a surface reading in °C. The workbook units are A, V, Ah, Wh, W and elapsed seconds. Charging is positive. Each high-rate block follows 1.75 A discharge to 2.5 V and 30 min rest. The 3.5 Ah nominal basis gives steps 28, 32 and 36 at 7, 8.75 and 10.5 A. The nominal 4.2 V limit, 0.175 A cutoff and one-hour ceiling are checked against the program.

[Reader](workbook.py) and [audit](audit.py) stream XLSX XML, checking worksheet units, commands and step order. Sheet 5 DataPoint and Date must match sheet 9 T1. Steps follow consecutive Step Type labels and the schedule. Step Time is the analysis clock. Date and Total Time are separate checks. Repeated whole seconds retain the last row, with displaced terminal data in [alerts](data/alerts.csv.gz). No measurement in the dynamic analysis is resampled. [Events](data/events.csv.gz) also match CV entries from sheet 6 by DataPoint. [Step diagnostics](data/steps.csv.gz) cover 48 blocks, comprising development step 4 in full, step 8 to 900 s for context only, steps 12, 16, 20 and 24 to 900 s and all 24 high-rate steps through 3,600 s.

- [Native and transformed excerpts](data/excerpt.csv.gz) contain 499 Cell 5 rows across all three high rates. They retain record fields and T1, timestamps and IDs, capacity changes from 0 and 240 s, and input and score masks. Charge windows include ±10 s around 0, 240, 300, 580, 900, 3599 and 3600 s, both CV markers and flagged times, clipped to step limits and combined. Eleven rows of adjacent rest on each side show onset and interruption. Intervening rows are omitted from this excerpt.
- [Development](data/development.csv.gz) contains all 28 fitted blocks at 0–900 s. [Prefix](data/prefix.csv.gz) and [suffix](data/suffix.csv.gz) contain all 12 evaluation blocks at 0–240 and 241–900 s. [Reference](data/reference.csv.gz) contains the four separately interpolated step 4 voltages at 0–3,000 mAh in 1 mAh increments. Full step 4 traces and complete late tails require the books.
- [Screens](quality.py) implement the gates in the plan. Alert bits 1 and 2 denote incremental capacity and energy discrepancies. Bits 4 and 8 denote Date and Total Time increment disagreements with Step Time. RTC entries locate synchronization messages. For a terminal duplicate, aux holds the earlier ID, date, current, voltage, Ah, Wh and T1. The named endpoint flags and quarantine field take precedence over descriptive flags.

The command sequence below is for reproducing the original staged acquisition and 24O byte comparison. It additionally requires the exact 24O reproduction bundle containing `cell/forecast`, `cell/scores` and `cell/plan.json`, plus Matplotlib for the last command. Work in a fresh folder containing only copies of the supplied MJ1 Python scripts and PLAN.md. Replace uppercase placeholders with external paths. Each stage creates a new directory and refuses to overwrite one. The compact verification commands above work without that bundle.

```sh
python -B audit.py BOOKS ROOT_24O data
python -B forecast.py ROOT_24O frozen
python -B score.py ROOT_24O scores
python -B diagnose.py BOOKS diagnostics preview.png
```

The first pilot stopped on a missing import before data extraction. A corrected unsealed audit preceded the enhanced final clock audit. No pilot fit or exclusion was used. The data stage checks acquisition quality including evaluation clocks. The [forecast](forecast.py) stage reads only the audit receipt, static settings, development arrays and prefix for fitting and inference. It compares historical predictions after each case. No suffix labels enter its fit or trial controller. The [score](score.py) stage rebuilds and matches every frozen trajectory digest before loading evaluation suffixes. [Diagnostics](diagnose.py) add descriptive checks after scoring.

## Model and control definitions

Let q be the step counter change in Ah, x = q/3 and J the mean current across an interval. The reference U is the median development C/20 curve, Gaussian-smoothed with σ = 3 mAh and made nondecreasing. It includes low-rate polarization. x is a regression coordinate. U is evaluated by linear interpolation within the grid. The voltage regression in [models.py](models.py) uses

```
V = U(q) + b0 + bq x + I R(x) + ba asinh(I/3.5) + bt (T−25) + g·Z + offset
Rlinear(x)    = Rl (1−x) + Rh x
Rquadratic(x) = Rl (1−x)² + 2 Rm x (1−x) + Rh x²
dT/dt = a J² + k J − λ(T−25)
```

The linear basis includes an intercept, charge trend, two ohmic terms, a kinetic shape and a temperature term. The nested quadratic adds one resistance parameter. Voltage coefficients are ordered b0, bq, Rl, Rh, ba, bt, optional Rm, then projected memory gains. Resistances are bounded at 1–200 mΩ, gains at 0–200 mΩ. [Base settings](data/base.json) give the other 24O bounds. The [coefficient archive](frozen/fit.json.gz) includes thermal parameters a, k, λ, active bounds, fit diagnostics and training hashes for each regime, form and trim choice. All regressions are bounded least squares. Voltage fits sample 5 through 900 s every 5 s. The thermal fit uses 20 s blocks of mean midpoint features and measured net T1 change per second. The same thermal calibration serves every controller for the selected training set.

Each memory state starts at zero at step start. The update is z′ = α z + (1−α) J. The projected features Z are weighted sums of these currents. For backward Euler α = τ/(τ+h), otherwise α = exp(−h/τ), with α = 0 for an instantaneous tail. The [frozen basis](data/basis.json) reproduces the 24O input exactly. No D48 transport, geometry, kinetics, time constants or weights are relearned.

| ID | Memory states | Fitted gains | Definition |
|---|---:|---:|---|
| area | 0 | 0 | Memory-free electrical law |
| electrical | 2 | 2 | Exponential, 20 and 200 s |
| sphere | 65 | 1 | 64 roots of tan u = u with 10/u² weights and residual instantaneous tail |
| kernel | 7 | 1 | Historic exponential kernel |
| be37 | 37 | 1 | Fixed nonnegative projections, backward Euler |
| exp37 | 37 | 1 | Same projection with exponential integration and refit |
| rate | 0 | 0 | Empirical development same-step average trajectory, available only for all rates |

The seven- and 37-mode weights average four separately normalized historical arm projections. BE37 fits 7 or 8 voltage coefficients in total, plus the shared three thermal coefficients. A single area offset per prefix, regime and law is the median measured minus modeled voltage over 180–240 s. It serves all dynamic controllers in that comparison. The template uses relative capacity and work from 240 s and replaces its first row with the measured endpoint. These are fitted terminal models. A physical prediction of MJ1 from a specific D48 particle has no justified mapping.

The all-rate regime fits cells 1–4 on steps 12, 16, 20, 24, 28, 32 and 36. The lower regime omits 36 from every training set, thermal and offset calibration model and template. It tests 36 only. Both consume the evaluation prefix through 240 s from cells 5–8. There is no validation search. The trial controller takes the programmed current unless voltage would exceed 4.2 V. It then solves for current on [0, command] by Brent's method, tolerance 1e−10 A. Each trial starts from the last accepted state. Integration uses midpoint current, exact thermal evolution for that midpoint and trapezoidal terminal work. Step size is 1 s with a 0.5 s suffix challenge, scored on integer seconds. [Controllers](frozen/controllers.csv.gz) record root and conservation residuals, offsets, trajectory digests, historical comparisons and a separate RC recurrence. [Leakage checks](scores/leakage.csv.gz) cover the 204 main cases with deleted, original and independently shuffled suffix columns including time.

## Scoring and sensitivity

[Per-case outputs](scores/primary.csv.gz) include predicted and observed increments, proxy times, terminal states, residuals, phase and time-alignment diagnostics. [Scoring code](metrics.py) uses forecast minus record. Charge loss is absolute error in the 240–900 s counter increment in mAh. Current loss is trapezoidal MAE in A from the first measured sample ≥4.1995 V through 900 s, retaining any continuing predicted constant current. No onset or zero support gives an undefined taper. A measured event without a predicted one counts as missed. The reverse counts as false. Timing requires both events. The direct signed charge split integrates current error up to the earlier onset, between onsets and after the later one, plus numerical and counter closure differences. Its middle interval is a phase mismatch. An alternate accounting compares current at matched times since onset, assigning unmatched heads and tails separately.

[Challenges](scores/sensitivity.csv.gz) include half steps, ±0.1 mV on evaluation voltage and a development trim. The [means](scores/summary.csv.gz) and [pairs](scores/pairs.csv.gz) also compare integrated charge, a 2 s observation clock, a 1% command drop and the post-audit device log marker. The latter is descriptive. Challenges are assumptions with no measured probability. [Omissions](scores/leave_one_out.csv.gz) remove each evaluation cell across programs without refitting.

Paired gain equals reference loss minus candidate loss. The same 10,000 draws of four whole cells with replacement, seed 240301, give 2.5th and 97.5th percentiles throughout. Empty taper support is ineligible. Each lower percentile must exceed the maximum absolute cell-level movement of its paired gain under the half-step change. A robustness flag additionally requires positive omission and challenge means. [Promotion](scores/screen.csv.gz) requires both losses to pass against every eligible comparator. There is no interpretation of these four-cell intervals as independent-run validation.
