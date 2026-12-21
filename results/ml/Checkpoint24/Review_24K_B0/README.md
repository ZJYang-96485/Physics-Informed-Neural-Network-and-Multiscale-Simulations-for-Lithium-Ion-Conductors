# 24K-B0 · How much lithium flux can a coarse model recover?

[Eight-page review](24K-B0_Review.pdf) · [Six figures](figures/Contact_sheet.png) · [Equations](reports/Mathematical_methodology.md) · [Benchmarks](results/) · [Validation plan](reports/Conservative_reconstruction.md)

**The 32³ model misses important variation inside grains and at their boundaries.** A learned correction reduced relative error on the saved sections of every held-out parent. It still missed many high-flux locations at grain boundaries. The original conservative 10% test remains unmet.

[![Simulated lithium concentration, signed vertical flux and the interaction between loading history and wall access on D48F](figures/F1_signed_fields.png)](24K-B0_Review.pdf)

## What can be compared?

This retrospective analysis uses archived simulations from 24G–24J. The primary vector at 900 s measures how opening the slot changes the difference in flux between two extraction histories. Both histories reach the same cumulative extraction at 800 s and follow identical increments afterward. Across 12 parent geometries, an average of [45.4% of the interaction amplitude](results/history_memory.csv) remains after another 100 s.

Each row compares methods on the same samples. The rows use different spatial supports or targets. The two texture assignments of a parent stayed together in every learning split.

| Comparison | Baseline | Reconstruction | What limits the result |
|---|---:|---:|---|
| [160³ saved cuts, 12 parents](results/cut_paired.csv) | 25.04% | 20.30% | Cuts cover the central plane and exposed surfaces. Coarse support covers 77.16% of saved voxels. |
| [D45R blocked-slot volume](results/D45R_error_partition.csv) | 21.63% | 17.76% | One direct full-volume case with 97.82% coverage. It measures the blocked-slot history difference only. |
| [Interior tiles, 12 parents](results/paired_patch.csv) | 18.70% | 11.84% | Shared currents and a fixed total inventory allow individual cell means to move. A linear face profile already gives 12.32%. |

The average reduction on matched cuts was **4.74 percentage points**. The paired 95% bootstrap interval was 4.33–5.13 points across 12 parents with fixed predictions. This is a simulation study. Experimental validation and prospective testing on new geometries remain open.

## Where does prediction fail?

- [Spatial resolution](figures/F2_resolution_limits.png) limits even perfect cell averages. A constant representation of the D33R interaction has a 14.95% error floor at 32³, 10.55% at 64³ and 8.48% at 80³. These are projection bounds on the same 160³ solution.
- [D48F, D51F and D56R](figures/F3_reconstruction.png) had no positive near-slot error allowance at 128³. With the 160³ comparisons, conservative errors still reached [24.47%, 21.50% and 26.49%](results/three_cases.csv). Their complete interior fields were unavailable.
- [Parent-wise prediction](figures/F4_parent_transfer.png) improved in both cohorts. [Conservation tests](figures/F5_interface_balance.png) supported further testing of shared currents. They did not establish transient mass balance across the whole particle.

[![Absolute vector errors at grain boundaries and loss of hotspot overlap compared with local slopes](figures/F6_hotspots.png)](reports/Flux_targets_and_hotspots.md)

For absolute flux with an open slot, the dedicated model found **37.8%** of the strongest tenth of grain-boundary vectors. Simple local gradients found **52.6%**. Weighting the training hotspots increased overlap to 42.6%. The [sensitivity analysis](reports/Flux_targets_and_hotspots.md) covers three thresholds and accounts for ties.

## Decision for 24K-B

Keep the full campaign on hold. Test a 64³ physics baseline and conservative reconstruction on new parent geometries. Save adjacent states and face currents to test storage, finite resistance and continuity. Evaluate high-flux locations separately from whole-field error. The [memory and storage analysis](reports/Storage_and_reproduction.md) estimates a minimum of 5.95 GiB free for selective retention, including the reserve. The campaign has not been launched.

## Check the published results

Run `python -B check_review.py` in this directory with Python 3.10 or later. It uses the standard library to verify the [manifest](Review_manifest.csv), recompute the main comparisons and check the numerical decisions. To redraw Figures 2, 4, 5 and 6 from the tables, run `python -B plot_review.py` with NumPy, pandas, Matplotlib and Arial installed. The [figures directory](figures/) includes all six PNG and SVG exports.

The report and figure exports preserve the original bytes. The public methods refer to local source modules by name. The two inventory tables use relative input identifiers. Native arrays, solver workspaces, workstation logs and the full training environment stay local. The review checks operate on the published numbers.

[Previous 24J review](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/c475d18b57a6ecd913c6d7d23f7788cf44832a40/results/ml/Checkpoint24/Review_24J) · [Companion 24K-A review](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/6c486bfd48fb7c029883a8e0c2477853f4c61818/results/ml/Checkpoint24/Review_24K_A)
