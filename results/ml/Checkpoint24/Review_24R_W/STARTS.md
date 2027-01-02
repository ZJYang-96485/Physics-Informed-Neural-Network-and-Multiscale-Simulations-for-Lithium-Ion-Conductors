# Precise simulation starts and retention

[Case ledger](data/cases.csv) · [Two retained traces](data/two_traces.csv) · [Original methods](../Review_24Q_W/simulation/METHODS.md) · [Material and evidence register](../Review_24Q_W/MATERIALS_AND_STRUCTURE.md)

Each row specifies a complete case when combined with the constants below and the immutable [24Q solver](../Review_24Q_W/simulation). The original revision is `34e0a78a895d91b573b60d5147d531b34d6bc1b8`. The ledger includes 64 arms at each of three grid settings, giving 192 records from eight parent networks. The `source` column distinguishes inherited 24P controls from runs originally calculated for 24Q. All rows predate this review.

## Initial value problem

| Quantity | Definition |
|---|---|
| Geometry | Coordinates in µm. Use −2 ≤ x ≤ 2 and $ \lvert y\rvert^{2.4}+\lvert z\rvert^{2.4} \le 1.94^{2.4} $. Remove the intersection of $ \lvert x\rvert<1.5 $, y > −0.25 and $ \lvert z\rvert<0.125 $. Solid volume 48.66523463 µm³. |
| Sites | [shape.py](../Review_24Q_W/simulation/shape.py) draws nine distinct eligible centers from a 16³ grid in the uncut envelope with NumPy default_rng(24160000 + parent), then adds independent uniform ±0.09 µm jitter. Assign cut-cell centroids to the nearest site with x multiplied by 0.45 in the distance calculation. |
| Texture | F places the slow Cartesian direction along the smallest absolute site coordinate. R draws one index 0–2 per site with default_rng(24170000 + parent). [Actual sites and axes](../Review_24Q_W/simulation/grains.csv). |
| Reactive area | B exposes the 74.84315843 µm² exterior and blocks the slot. S activates the complete 14.97810885 µm² slot and keeps the fraction 1 − 14.97810885/74.84315843 of every exterior facet reactive. Inactive subfaces carry zero current. |
| Initial state | Uniform filling 0.7949617296261753, maximum concentration 63,104 mol m⁻³, 298.15 K, uniform bath at 0 V and equilibrium reference 4 V. |
| Transport | Assumed fast diffusivity 4 × 10⁻¹⁵ m² s⁻¹. Slow diffusivity is one eighth as large. The full normal interface resistance is 6 × 10⁷ s m⁻¹, equivalent to 240 nm at the fast diffusivity. Lateral weight is 0.006 times incident edge length divided by host tangential width. [Operator](../Review_24Q_W/simulation/fv.py). |
| Reaction | With face filling X, U = 4 + (X₀ − X) V and j = 4 i₀ √[X(1 − X)] sinh[ℱ(Vₛ − U)/(2RT)]. Exchange scale i₀ = 1 A m⁻². Positive j means outward Li extraction. The potential is relative to the assigned bath. |
| Loading | History A applies 1, 0.25, 0.5 mA for 90, 90, 60 s respectively. History B applies 0.25, 1, 0.5 mA for the same durations. Both rest for 120 s. The particle receives the layer current multiplied by particle volume divided by π(0.009 m)² × 74 × 10⁻⁶ m × 0.77 × 0.92. |
| Numerics | Coupled finite-volume model with nominal 32³ or 64³ grid, cut cells and fixed physical geometry. Placement indices 0 and 1 mean zero and half-cell grid shifts. Step 0.5 s, 720 accepted steps over 360 s. Base configuration and tolerances come from [location.py](../Review_24Q_W/simulation/location.py) and [solver.py](../Review_24Q_W/simulation/solver.py). |

## Two detailed examples

Only `48_BF_A_64_0_1_base` and `48_SF_A_64_0_1_base` have curves in this review. Both use parent 48, seed 24160048, texture F, history A, grid 64 and placement 0. One matched pair isolates access at fixed total area, without selecting a best-performing parent. The two examples illustrate the mechanism and share one geometry.

[Trace CSV](data/two_traces.csv) contains the initial sample, five-second samples through 360 s, the immediate post-interruption state and a 242 s sample. The repeated 240 s entries distinguish load and rest. The initial entry is the equilibrium state. Positive local exchange can coexist with zero net current during rest. Surface lag equals the mean volume concentration minus the active-area-weighted face concentration.

## Retention rule for subsequent simulations

1. Save the immutable solver revision, input hashes, units, seeds, geometry, initial conditions, drive, tolerances, numerical choices and environment once. Keep a unique reference to that record for every case.
2. Keep scalar endpoints, conservation errors, bounds, acceptance status, runtime and failure reason per attempt. Keep unresolved runs visible in the decision ledger. Preserve original experimental measurements, reference inputs and protected historical manifests.
3. Stream intermediate states through the required conservation, localization and convergence checks. Default to two trace IDs selected as a matched comparison before examining outcomes. Keep additional transient states in memory only. Preserve a restart file until a run is verified.
4. Test recovery from the compact record before retiring regenerable scratch data. New replays belong in a separate directory. Never edit a historical field in place.

[retention.py](retention.py) applies this rule to the selected historical cohort. It checks the completed steps and conservation fields, preserves the distinct load and rest samples, and verifies the exact two-case selection. No dense state histories are copied into this review.
