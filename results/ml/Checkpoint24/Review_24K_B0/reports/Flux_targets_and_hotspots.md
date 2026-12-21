# Absolute flux, history transfer and grain-boundary hotspots

## Which prediction is useful?

The primary signed vector $\mathbf H$ quantifies the interaction between wall state and forcing history. The physical field $\mathbf J_{M,O}$ is the absolute vector in a single state. Locating high-magnitude absolute flux is a further objective. Strong performance on one objective does not guarantee it on another. These are retrospective tests of numerical fields. They cannot identify a physical degradation threshold.

We evaluated 160³ sections at 900 s with identical covered voxels, using the same 12 parent exclusions, 32³ coarse physics, geometry and 22 centered bases as in the [main analysis](Mathematical_methodology.md). A fourth comparison reads the stored 16-dimensional reduced operator predictions on the 32³ cells. These are already in physical units and represent differences. Their signed O minus B prediction needs no further history subtraction or unit scaling. We checked each file against its 24J receipt. Re-evaluating the original learned interaction reproduced each held-out error to within $10^{-10}$. All figures below are means of parent-specific ratios, with the two orientations first averaged within a parent.

| Prediction on all matched cut voxels | Relative error | Physical RMS error in µmol m⁻² s⁻¹ | Vector cosine |
|---|---:|---:|---:|
| H, direct coarse physics | 25.04% | 0.03824 | 0.9680 |
| H, reduced operator | 25.10% | 0.03834 | 0.9678 |
| H, direct physics with residual correction | 20.30% | 0.03098 | 0.9791 |
| Absolute M, open slot, direct coarse physics | 24.11% | 2.867 | 0.9708 |
| Absolute M, open slot, local gradient | 22.65% | 2.693 | 0.9740 |
| Absolute M, open slot, existing contrast coefficients | 21.77% | 2.589 | 0.9760 |
| Absolute M, open slot, dedicated fit | 20.76% | 2.468 | 0.9782 |

The dedicated fit minimizes the squared residual for a single absolute state, reusing the 0.01 diagonal penalty. Its mean improvement over direct physics is 3.35 percentage points, with a paired 95% bootstrap interval of 3.16–3.53. The dedicated and transferred coefficients both improve on the constant baseline in all 12 parents. This is a conditional reconstruction from a supplied 32³ state. It does not close a transport equation. The 24J reduced operator wins against the direct baseline on H in only five parents. Primary comparison intervals use the fixed draws in `cut_paired.csv`. The separate follow-up uses seed 60522 and fresh draws.

## Does a fit at 900 s work at other clocks?

D45R has archived labels at the two additional clocks. We held out **all D45 states and both orientations** during fitting and used the 900 s coefficients unchanged. Each time uses its own contemporaneous 32³ inputs. These results assess transfer in time within one held-out parent. They cannot establish independent temporal extrapolation or transient mass conservation.

| Time | H constant | H corrected | Absolute constant | Absolute dedicated fit |
|---|---:|---:|---:|---:|
| 800 s | 24.17% | 18.06% | 24.45% | 20.96% |
| 850 s | 23.24% | 18.39% | 24.44% | 20.96% |
| 900 s | 23.86% | 19.46% | 24.44% | 20.96% |

## Why vector accuracy can miss the highest flux

The follow-up is exploratory. On grain-boundary voxels alone, the dedicated model reduced vector error from 43.83% with ordinary slopes to 42.39%. The ordering reversed for localization. We repeated the comparison by ranking $|\mathbf J_{M,O}|$ separately within each orientation's matched boundary subset. For a retained fraction $f$ and $N$ samples let $k=\lceil fN\rceil$. Membership $p_i$ equals one above the $k$th largest value and zero below. At the cutoff each tied voxel receives $(k-N_{\rm above})/N_{\rm tied}$. If $q_i$ is the predicted membership, the expected overlap under independent random tie breaks is $\sum_i p_i q_i/k$. This avoids favoring one scan order on constant cell predictions.

| Highest fraction | Direct constant | Local gradient | Dedicated fit | Weighted fit |
|---|---:|---:|---:|---:|
| 5% | 34.8% | **44.0%** | 26.5% | 33.3% |
| 10% | 47.1% | **52.6%** | 37.8% | 42.6% |
| 20% | 58.9% | **62.5%** | 52.7% | 53.5% |

The dedicated model loses top-decile overlap to local slopes in all 12 parents, by a mean 14.77 percentage points. The paired 95% interval for the loss is 11.27–18.06 points. The same ordering holds at 5% and 20%. Uncertainty uses 20,000 paired parent resamples with seed 230984 and fixed predictions. A boundary voxel here touches a different grain through a face. The subset differs from the whole cut and from the crossings in the interior tile test.

To test sensitivity to extreme amplitudes, add a second loss to the full-cut mean squared residual. Its value is the weighted mean squared residual on the strongest tenth of **training** boundary vectors. Apply the same ridge rule to the combined Gram matrix. The test labels never determine a training weight. The additional term increases the ratio $\sum_i p_i|\widehat{\mathbf J}_i|/\sum_i p_i|\mathbf J_i|$ at true boundary hotspots from 0.690 to 0.896. However, it increases boundary vector error to 48.35% and still misses locations. Magnitude suppression explains part of the behavior. Correcting magnitude alone does not explain the spatial ranking error.

For 24K-B, keep the local slope comparator. Record vector RMS, signed projection and hotspot overlap on fixed common supports, with separate boundary and near-slot scores. Predefine hotspot fractions and tie handling before new parents are evaluated. Do not select a method for identifying extreme flux from whole-field RMS alone.

[Figure 6](../figures/F6_hotspots.png) · [Scores by case and time](../results/target_transfer.csv) · [Target summary](../results/target_summary.csv) · [Hotspot summary](../results/hotspot_summary.csv) · [Parent data](../results/hotspot_parent.csv) · Transfer code (`transfer.py`) · Hotspot code (`hotspots.py`)
