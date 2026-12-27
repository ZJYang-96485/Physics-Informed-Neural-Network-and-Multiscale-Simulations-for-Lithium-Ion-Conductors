# What this review verifies

The production study ran 24 physical arms. Each combined a network, texture, wall state and extraction history. Each was solved on seven spatial and temporal schedules. The 168 trajectories contain 39,048 steps. All original 40 coarse and 200 fine event hashes for D48 agreed on regeneration. Scientific thresholds and forecast receipts were frozen before the two new fine-grid tests. [Protocol](../predictions/lock.json) · [Issued files](../predictions/both_issued.json) · [Run provenance](../predictions/provenance.json)

## Acceptance and sensitivity

A pass requires admitted contributors, a positive allowable forecast error and an actual signed error strictly below it, separately for both regions. The registered benchmark contains both grid pairs. The conservative error includes numerical motion and a fixed floor. It is not a statistical confidence interval. The 26 rejected early reference comparisons remain in the [failure table](../results/Failed_references.csv). Admission and escalation are separate from the predictive decision.

The near-slot D111R conservative error of 10.0875% is a miss. The D112F near-slot reference leaves negative room before any prediction is considered. These cases call for different diagnoses. See [the full numerical budgets](../results/Benchmark.csv).

The largest normalized local node residual was 3.34 × 10⁻¹⁰ or less. Twelve first steps at 160³ showed a larger diagnostic sum across an entire grain. Its maximum was 1.65 × 10⁻¹¹ of total extraction. A 100-fold reduction in the linear solver tolerance failed the setup convergence test. A separate 10-fold reduction succeeded for all 12 steps and changed flux by at most 1.57 × 10⁻⁹ µmol m⁻² s⁻¹. The original trajectories and decisions were retained. [First-step comparison](../results/Grain_probe.csv) · [Production counters](../results/Solves.csv)

## What the files contain

- `results/` contains the native error and registration tables, per-arm temporal and spatial checks, admission decisions, independent SI ledger summaries, negative controls and timings. Physical units and geometry conventions follow [Methods](Methods.md).
- `data/bins128.npz` and `data/bins160.npz` contain 900 s D48F common-support bin indices, volumes in µm³ and signed vectors in µmol m⁻² s⁻¹. Both use the 32³ registration. The reference, lower nominal, lower half-step and two direct forecasts are stored separately.
- `data/slice.npz` stores the D48F sections used in Figures 1 and 3. `data/conservation.npz` contains per-node rates, residuals and selected index sets for Figure 2. Figures 4–7 use the CSV tables.
- `predictions/` contains the original study lock and receipt hashes. Many entries refer to retained local inputs. Only the published files can be verified with this review's manifest. The time order was recorded locally and was not externally timestamped.
- A separate offline replay in the source run solved the tiny independent bath systems, checked complete 64³ adjacent-state ledgers for both wall states and reconstructed eight signed-field decisions. The public checker recalculates those eight registered decisions and the published table metrics. Repeating the full solver or adjacent-state replay requires the local archive.

## Measured costs and evidence

The local campaign took 90.5 minutes including verification. Production CUDA event windows totaled 3,638 seconds. Sampled CPU process counters totaled about 3,924 seconds. The two counters overlap. Median wall time at a nominal five-second step rose from 4.30 s per 32³ trajectory to 6.73 s at 64³. No speedup at certified 10% accuracy is established.

- [24J physical model and validation design](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/c475d18b57a6ecd913c6d7d23f7788cf44832a40/results/ml/Checkpoint24/Review_24J)
- [24K-B0 historical reconstruction controls](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/cbb0d1fa86fca1b20b8d477bf9695ca50ca13cc6/results/ml/Checkpoint24/Review_24K_B0)
- [24K-A.2 independent cell review](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/e7e4a677fd107eeea0cc32af25a1d2694f8aa9d9/results/ml/Checkpoint24/Review_24K_A2) and [Jeong v1 experimental data](https://doi.org/10.17632/npjy7vdgky.1)

The simulated particles and experimental cell records are unpaired. The cell evidence is included only for context.
