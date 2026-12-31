# Can a detector recover a synthetic particle contrast?

This is a forward design calculation. The virtual specimens, shifts, noise and randomized trials are synthetic. No experimental A/B pair exists. No measured record was used as a test label. The solver's error allowance, variation between simulated parents and the observation scenarios here measure different uncertainties. Passing this detector does not settle numerical convergence, establish electrode identity or demonstrate that a real specimen has the simulated contrast.

## Replay

Run `python -B detection/challenge.py` from the review root using Python 3.11+ and NumPy. With no arguments the script reads the compact event levels and sealed [plan](PLAN.md), verifies source and data hashes, reruns the randomization and detector in memory and compares every table. Use the original LF bytes. It writes nothing. No prior runs or native measurements are required. This replay verifies the observation challenge. See the separate physics validation for regenerating the particle solution.

- [signals.csv](tables/signals.csv) retains pre-pulse, last loaded and rest +2, +10, +120 levels in mV. Labels give parent, grid, placement index (1 means half-cell shift), integration step in seconds, history and arm. A case such as D48_64_p0_h50 denotes parent 48, 64³ grid, placement 0 and step 0.50 s. Only complete paired blocks enter the test.
- [coordinates.csv](tables/coordinates.csv) is the primary plot table. [summary.csv.gz](tables/summary.csv.gz) adds every secondary contrast. Each row gives simulated sphere, RC and coupled values, effect above the sphere, calibrated radius, nominal detection rates, Monte Carlo limits, minimum tested passing scale and the corresponding increment and total contrast. The interval radius is in µV, rates are fractions. Blank minimum means no reliable scale on this grid or failed null control.
- [rates.csv.gz](tables/rates.csv.gz) gives all call counts, correct and opposite directions, raw sign reversals and coverage counts at each scale. Look up any count in [wilson.csv.gz](tables/wilson.csv.gz) for its fraction and 95% limits. Counts share a denominator of 4096. Null labels sphereA and RC have no designated direction. Their calls are false alarms. Other labels are k, including 0.5 for a weak effect and 1 for the full signal.
- [examples.csv.gz](tables/examples.csv.gz) gives the first primary trial for both nulls and the weak and full effects with residual, interval and decision. [blinding.csv](tables/blinding.csv) records random-order and decision digests and invariance tests. [receipt.json](tables/receipt.json) gives the programs and decoded table digests. The larger input CSV hash covers the local input before block selection.

## Frozen design

The test asks whether an observed contrast separates from both no-orientation controls. The equal-area sphere retains area effects. The electrical control has no orientation or access effects. It uses only the 24O B series and polarization terms, without a new fit. Start the electrical state at zero and update it exactly as I + (p−I) exp(−Δt/3 s). Its increment in mV is 5.80578536 I + 5.84280028 p for mA. The fitted resistances come from the already exposed 2327 development data. Sphere and coupled levels come from prescribed physical calculations. Thus the electrical benchmark has prior experimental calibration. The blocked F−R null is zero for either control by construction.

The historical 48³ D48 comparison determined the contrast choices. Neither a coupled effect size nor its sign enters the classifier. The challenge uses separate meshes or held parents. For A the current sequence is 1, 0.25 and 0.5 mA for 90, 90 and 60 s. B swaps the first two levels. Each synthetic trial contains both histories on FB, FO, RB and RO at the same initial inventory. F and R specify grain-axis assignments. B and O in arm names specify blocked and open internal walls. Each history uses pre-pulse, loaded end and within-rest events on the simulated clock, with no interpolation of an experimental trace.

Let L be last loaded level minus pre-pulse level, and D(t) be the level t seconds after interruption minus the +120 s level. Compute the following before classification.

| Test | Signed observable | Role |
|---|---|---|
| A_FR_B | L(FB)−L(RB) on A | Sole primary |
| B_FR_B and A/B_FR_O | F−R at fixed access | Secondary |
| A/B_OB_F and A/B_OB_R | Open minus blocked at fixed orientation | Secondary |
| A/B_interaction | [L(FO)−L(RO)]−[L(FB)−L(RB)] | Secondary |
| AB_load, AB_drop2 | Mean over four arms of A−B on L or D(2) | Secondary |
| AB_drop10 | Same difference for D(10) | Timing sensitivity |

These are 13 prespecified readouts. There is no selection of the strongest outcome or family-wide inference from secondary comparisons. An A−B response can arise from electrical or spherical memory alone. A wall response can arise from wet area alone. The primary test concerns orientation at fixed blocked access in the specified virtual experiment.

## Noise, calibration and scoring

[Injection](inject.py) uses PCG64 seeded from (240416, scenario index, stream index). Each null gets its own calibration stream and a separate test stream. Alternative gains share disturbances within a trial to expose changes in sensitivity. Matching random numbers across solver settings makes those comparisons paired. None of the draws counts as an independent electrode. The nonzero sequence in [the lock](PLAN.md) scales entire voltage histories from the area sphere toward the coupled signal. Only k=1 represents that full coupled solution. Extrapolated k above one expresses a hypothetical detection requirement and has no status as a particle solution.

| Scenario | Applied change |
|---|---|
| clean | No added error |
| read1, read5, read20 | Independent uniform error on each reading bounded by 1, 5 or 20 µV |
| q191 | Round to nearest 191 µV using one uniform unknown quantizer phase per arm, shared across events and histories |
| jitter | Independent ±10 ms within-phase perturbations multiplied by slopes 0, +95.35, −476.74, −95.35 and −95.35 µV/s in event order |
| bracket | Same timing errors with all three rest slope magnitudes raised to 9535.4 µV/s for an extreme step-based stress |
| common, separate | Linear drift, zero initially and up to ±150 µV at 360 s, shared across all arms or independent per arm |
| reference | One static ±1000 µV reference error per arm |
| thermal | ±5 K per arm, times 20 µV/K, times [0, 1, 0.9, 0.8, 0.2] |
| combined | read5, nominal jitter, common and separate drift, thermal, reference, then q191 |
| adversary | read5 calibration, followed by an unmodeled −300 µV reference step on both F channels after the pre-pulse sample |

All bounded random disturbances are symmetric uniform, independent by source. Arm-level draws are shared across A/B. Common linear drift cancels at matched times, and a static arm offset cancels within each rise or drop before quantization. A drift shared across histories on the same arm cancels in their difference. The adversarial step is indistinguishable from a persistent F-specific voltage shift in the primary readout. A high null alarm rate in that case indicates confounding. It is neither proof of a data defect nor an observed reference error. The thermal term perturbs observation alone. Rest slopes are rounded planning proxies from 24O, with the +10 s secant magnitude reused for the assumed loaded slope. Crossing the interruption is outside the timing model. Quantized plateaus can mask slopes, and individual step edges can inflate them. Actual between-electrode variability is unknown.

The [blind detector](blind.py) receives mixed rows of contrasts and one rule per readout. For each scenario and each control take rank 3995 of 4096 sorted absolute calibration errors. The radius r is the larger of these two values, with a 10⁻⁶ µV roundoff floor. Given both null predictions, declare a negative or positive call only if the full [observation−r, observation+r] lies below or above their closed span. Ties within 10⁻⁹ µV stay unresolved. Withholding or swapping the labels and reversing row order must leave the calls unchanged up to row order. The [evaluator](study.py) then compares the call direction with the known sign of the increment above the sphere. A raw reversal means the observed increment has the opposite sign beyond roundoff, even if no call was made. Coverage means the interval contains the generating contrast. Null calibration does not guarantee coverage for shifted or quantized alternatives.

Each trial contributes once per condition. The two-sided 95% Wilson intervals quantify finite Monte Carlo sampling conditional on the calibration sample and scenario. The decision requires the larger of the two upper false-alarm limits ≤5% and the lower correct-direction detection limit ≥80%. The minimum is the smallest tested absolute increment meeting this criterion at its scale and every larger tested scale. The first passing grid point can exceed the true transition. If the smallest passes, no positive lower bound follows. These are scenario-specific screens. Neither a nominal 97.5th percentile calibration nor these Monte Carlo intervals supplies a measurement uncertainty floor.

## Earlier inputs

All numerical inputs to this replay are included or literal in code. The original [24O review](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/73eb0886b5e24b9bcbbda0f32a72e8782d4e0266/results/ml/Checkpoint24/Review_24O_W) supplied the following development context. The instrument and timing summaries derive from [Kuhn et al., 2327 charge, version 1.0.0](https://zenodo.org/records/15537295), CC BY 4.0. The 191 µV spacing is an observed increment rounded for a scenario. The other error distributions are assumptions.

| 24O source | SHA-256 |
|---|---|
| physics/paired/contrasts.csv | 2882004f56371bd870ebe84cecc53df5f03ea7dd4ffa4d84846c183cf6b94893 |
| electrode/model.json | af9963ae2a181c57a9e5a541e3577550eadc602410cca62a3d0c2b92c7e758d6 |
| scoring/final/timing.csv | 892eb62df5a62809676eba7d44377e643213846659f0da8413bf18c10118a0e8 |
