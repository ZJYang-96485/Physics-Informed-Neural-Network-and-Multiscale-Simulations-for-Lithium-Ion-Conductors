# What the earlier experiments establish

The team outline defines the material-to-design loop. The supplied brief asks for a separate 900 s full-cell verdict. The 24A archive is the historical source, preserved at run_20261215_175708. Inputs and hashes (local) document the read-only extracts. The replay (local) recalculates numerical metrics from the row data.

| Item | Status and reproduction | Remaining issue |
|---|---|---|
| 23Y design replay | Verified against the packaged rows. Of 72 repeated settings, all three policies chose correctly on 61 resolved cases. Fixed V9548 chose correctly in 42 of those 61. | Eleven unresolved. The 24 orientation draws and three resistances share two templates. |
| 24A branch | Verified 45 insertion rows and five extraction rows. | The reverse check was S1 at β = 0.06 only. It tests linear symmetry. |
| Full-access rankings | Verified 9 of 9 original and 18 of 18 subsequent settings with narrow earlier than wide and wide earlier than intact. | These are three plus six synthetic parents crossed with three β values, not 27 specimens. |
| Two disconnected masks | Verified failed S1M, narrow, 50% strip, 32³ and 64³ at β = 0.06. | Both inherited the same failed placement. No historical replacement or imputed score. New deep paths have their own identities. |
| 24A electrochemistry | Verified six training and three comparison particles. The constant, area and facet-ridge MAEs are 0.4692, 0.1613 and 0.0897 dex. | Same study. No new batch. |
| 24A optical test | Verified archived signal, nominal offset and shape metrics. | Sign failure and clock uncertainty remain in the 1C transfer. |
| Size and structure | Verified the archive tested separate parent, family and 16 µm omissions. | A 16→32 computational correction is not a 32→64 reconstruction prediction. The old late SD uses own filling. |
| 900 s | Verified conditional scale inversion and joint scaling. | Starting SOC, capacity definition, temperature, protocol and cutoffs for the project cell remain unspecified. |
| Mechanism link | Verified prior barrier chemistry, zero-hop MD limitation and fixed-mass phase-field sensitivity. | No rate or evolving interface compatible with the new NMC811 geometry was established. |

## Original arithmetic

These are **means of nine paired ratios** in the original insertion set. Each sign is calculated from the matched times in [A_replay.csv](../results/A_replay.csv). The later 18 settings check the ordering and do not enter these percentages.

| Insertion control | Time relative to intact | Axial G relative to intact | Retained volume | Peak SD | SD at 80% intact |
|---|---:|---:|---:|---:|---:|
| Intact | 1.00000 | 1.00000 | 1.00000 | 0.12113 | 0.05112 |
| Narrow, open | 0.87036 | 0.96027 | 0.96755 | 0.10800 | 0.04527 |
| Narrow, sealed | 1.05941 | 0.96027 | 0.96755 | 0.11910 | 0.04456 |
| Wide, open | 0.91687 | 0.91840 | 0.93510 | 0.10869 | 0.03970 |
| Wide, sealed | 1.13732 | 0.91840 | 0.93510 | 0.11808 | 0.03786 |

Thus the narrow opening saved 12.96% of intact time, cost 3.97% of axial G and removed 3.25% of usable inventory. At a fixed intact time the rounded ratio 0.8704 permits 14.89% growth relative to the narrow time before a tie. This arithmetic cannot be mapped to a lost wet fraction. The sealed counterparts isolate the contribution of lost solid.

## Two unresolved historical comparisons

The original near-ties were both **wide** insertion slots with full wall coverage. Each was rerun using the original 125 nm raster at 32³ and 64³, an independently rebuilt 62.5 nm raster at 64³, and two dimensionless steps, 0.00125 and 0.000625. Positive means wide arrived earlier.

| Case | β | Relative exchange | Gap across checks | Rebuilt final gap | Numerical allowance |
|---|---:|---:|---:|---:|---:|
| S1 | 0.02 | 0.5 | −0.003127 to +0.000879 | +0.000879 | 0.015978 |
| S3 | 0.06 | 0.5625 | −0.001245 to +0.000162 | +0.000162 | 0.018508 |

Both signs reverse when the actual particle is reconstructed. In both cases domain rebuilding moves the comparison more than time refinement. Field gates also fail. The [numerical breakdown](../results/tie_resolution.csv) retains the signed decision and both member contributions. Neither is promoted to a win.

## What the previous ML gains mean

[Recomputed scores](../results/A_ml.csv) use the locked numerical predictions. For axial G on the six new 24A parents, the initial coarse, ridge and GP MAEs were 0.004555, 0.000358 and 0.000703. For equal-inventory time the corresponding errors were 0.003939, 0.000553 and 0.000425. After one round GP time MAE was 0.000426. The numerical correction helped in that test. Extra acquisition did not improve that average. The 16 µm omission yielded G MAEs of 0.006998, 0.000046 and 0.000039. For excluded axial, equiaxed and radial families the ridge errors were 0.001279, 0.000972 and 0.001733, while GP gave 0.002003, 0.002436 and 0.001147. No single correction is best for all families.

The preflight compared 51,989 archived and 3,275 additional protected entries without mismatch. All 2,490 entries in the 24A reproduction manifest matched. The 23Z packaged Git snapshot differs from its live final snapshot as documented by 24A. The live snapshot matched that pre-existing exception. This is reported independently of scientific reproducibility.
