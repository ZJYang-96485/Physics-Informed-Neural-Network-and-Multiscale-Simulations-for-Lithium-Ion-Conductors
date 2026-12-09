# Checkpoint 23F executive report

## Three scientific findings

1. **Fast pathways improved transport at identical weighted texture.** Reconnecting high-diffusivity grains increased simulated normalized transport by a mean of 0.112 across 15 fresh irregular 2D geometry parents (95% parent bootstrap interval 0.094–0.131). All 30 matched directional contrasts exceeded their combined mesh-change envelopes. The full-tensor irregular 3D suite reproduced the direction in 16 of 16 comparisons over eight other parents, with a mean gain of 0.162 (0.129–0.201). In a separate waisted geometry family, the gain was smaller and one contrast reversed. Under the tested anisotropy ratio of 8, increasing normalized interface resistance from 0 to 0.20 shrank the connected advantage by 63%.
2. **Spatial descriptors improved prediction, with different models favored across geometries.** On fresh 2D parents, the combined spatial and graph GP achieved 0.0106 log₁₀ MAE, versus 0.0496 for the conventional GP and 0.0910 for Hill. The paired gain over the conventional GP was 0.0390 (95% interval 0.0313–0.0473). The incremental gain over the spatial-only GP was 0.00022 (−0.00069 to 0.00118). The graph-prior GP had the lowest MAE on the five waisted parents, while XGBoost had the lowest MAE on the eight 3D parents. Parent-level intervals for the preferred waisted model covered three of five parents.
3. **The design result supports connectivity.** The selected connected architecture scored 0.392 on the mean of its two worst fresh scenarios, versus 0.377 for the matched mixed control and 0.361 for radial texture under face-to-face drive. A simple connectivity heuristic and the nominal and Bayesian objectives selected the same arrangement. Bayesian acquisition improved over random search in the tested pool, and the interval for its improvement over space filling included zero. Radial alignment also won one face-driven scenario and performed best in a separate annular radial-drive calculation.

## Decision record

| Question | Decision | Evidence and scope |
|---|---|---|
| Spatial descriptor usefulness | **GO** | Advance input-only spatial descriptors for this numerical regime. Parent-clustered ablations support the gain beyond conventional statistics. |
| Connectivity-based transport prediction | **CONDITIONAL** | Use topology and weighted paths for matched ranking and as candidate features. Absolute graph-only transport and transfer depend on geometry. |
| Independent geometry generalization | **CONDITIONAL** | Fresh 2D donors support the result. Waisted errors and three of five joint interval coverage for the graph-prior GP limit extrapolation. |
| 2D-to-3D numerical transfer | **CONDITIONAL** | Eight irregular 3D parents support the paired mechanism. Several models lost accuracy or had very wide intervals. |
| Interpretable microstructure design rules | **GO** | Advance conditional rules for directional connectivity, interface resistance, and drive. Retain geometry and texture counterexamples. |
| Robust Bayesian design | **CONDITIONAL** | Same design as heuristic and nominal objectives. Four independent scenarios and the registered 30-design pool limit scope. |
| Experimental physical transport validation | **NO-GO** | No specimen-matched transport labels or qualified registered experimental 3D orientation volumes entered the study. |
| Multiscale parameter integration | **CONDITIONAL** | The tensor interface and class comparisons run. The five cathodes and LNMO reserve lack compatible state-resolved constitutive inputs in the archive. |

The main database contains 932 qualified labels over 70 registered geometry parents. The mechanism sweeps add 816 qualified labels. A qualified-mesh repeat added 112 discovery labels and independent architecture verification added 20. A separate coarse pilot contains 112 case records, of which 25 are search-only previews outside the mesh admission limit. The [technical report](Technical_Report.md) records counts, failures, numerical criteria and physical scope.
