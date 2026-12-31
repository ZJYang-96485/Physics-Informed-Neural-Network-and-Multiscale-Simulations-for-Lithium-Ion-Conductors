# 24P decision | Retain the physical comparison and withhold the experimental claim

**The model resolves an orientation effect whose sign depends on the grain network. The available measurements do not demonstrate a predictive advantage from microstructure.** Keep the existing poster. Use this package to plan a paired measurement and review model sensitivity.

| Question | Decision | Decisive evidence |
|---|---|---|
| Does orientation change the computed voltage without a voltage fit? | **Yes, conditionally** | Blocked F−R at 240 s was −234.9, −150.8, +31.5 and −233.2 µV on four networks under A. Both 64³ placements cleared the numerical sign screen. One sign reversed across networks. Wetting reduced the absolute contrast and left one wetted sign unresolved. |
| Could the observation chain recover the effect? | **Only under some assumptions** | In the two registered 64³ unshifted tests, ±5 µV readings yielded 100% detection. Quantization at 191 µV gave 33.5% and 13.0%. The combined disturbances gave 5.5% and 1.5%. An unmodeled reference step made every null trial look positive for a detection. |
| Does the hybrid improve measured predictions beyond strong controls? | **No supported general advantage** | On a single electrode, the corrected coupled model gained 75.5 µV on the area sphere under a 105.7 µV sensitivity allowance. On four held full cells, changing the electrical resistance law mattered much more than the choice of memory. Omitting the 13 flagged voltages left the ranking intact. Omitting entire steps [reversed it for four of six pairs](source/influence/README.md). |

## What survives removal of each source?

The [executable source-removal test](withdraw.py) recomputes [these numbers](source_removals.csv) from the retained branches. Every earlier evaluation was already exposed. The electrode and full-cell targets cannot replace each other.

| Measurements retained | Coupled electrode loaded MAE, fixed → corrected | 3C corrected charge / taper MAE, all-rate fit | Unfitted numerical result |
|---|---:|---:|---|
| Both | 3.214 → 2.546 mV | 5.153 mAh / 0.148 A | Same four signed contrasts |
| Kim only | Unavailable | 5.153 mAh / 0.148 A | Same |
| Kuhn only | 3.214 → 2.546 mV | Unavailable | Same |
| Neither | Unavailable | Unavailable | Same |

The synthetic comparison survives without either voltage series under the prescribed physics. The full two-null detection study uses an electrical control fitted previously on 2327. Its interpretation remains conditional on that calibration and assumed observation errors.

**Next decision-changing experiment.** Independently index paired electrodes, control accessible area, randomize channel and order, and cross pulse current with duration at matched starting lithium. Measure reference stability and replicate variance before committing a sample size. Require a held-specimen improvement over strong electrical and spherical controls. [Proposed design and engineering limit](POSTER_DECISION.md)
