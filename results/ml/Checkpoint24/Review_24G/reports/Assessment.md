# What transfers to unseen grain networks?

**Use the positive multiplier for scalar RMS flux under the tested inputs. Retain the direct coarse calculation for wall contrasts.** The texture result depends on clock and resolution. Do not substitute a scalar estimate for a spatial prediction, a cell response or an experimentally verified design rule.

## Anchor and scope

The [24F recheck](../results/audit/all_qualified.csv) reproduced 171/180 initial passes. Nine open-wall follow-ups were admitted after refinement. The original 100 and 144 s subsets contained 29 and 34 of 36 eligible observations. Only the middle-depth D19/D20 forecast was prospective there. In the later all-depth 900 s analysis, coarse, legacy ridge and rescaled MAEs were 0.154752, 5.158728 and 0.055367 µmol m⁻² s⁻¹. Scaling helped 33/36 levels but worsened all 12 wall differences (0.026475 to 0.069668). Both methods recovered the 12 signs. The wall MAE increase of 0.04319 was about 1.86% of the mean absolute signal.

24G froze predictions before solving fine fields for six new synthetic parents. The analysis below gives each parent equal weight after averaging admitted absolute errors. [Initial and qualified tables](../results/Performance.csv.gz) retain both contrasts and levels. Intervals are mesh and time sensitivity bounds, not statistical confidence intervals.

## Prediction on the new families

| 900 s test | Admitted | Absolute signal | Coarse MAE | Scaled MAE | Change in MAE, coarse minus scaled |
|---|---:|---:|---:|---:|---:|
| All depths, original histories | 108/108 | 11.6810 | 0.16970 | 0.05144 | +0.11826 |
| Middle depth, common Rb | 24/24 | 11.1753 | 0.16576 | 0.04880 | +0.11697 |
| Middle depth, new N1 | 24/24 | 13.5305 | 0.20004 | 0.05853 | +0.14151 |
| O − B, own histories, all depths | 36/36 | 2.4185 | 0.02256 | 0.05903 | −0.03647 |
| O − B under Hᵦ | 12/12 | 2.4438 | 0.02236 | 0.05904 | −0.03667 |
| O − B under Hₒ | 12/12 | 2.4424 | 0.02243 | 0.05936 | −0.03693 |
| O − B under N1 | 12/12 | 2.8827 | 0.02557 | 0.06126 | −0.03569 |
| F − R, own histories, all depths | 54/54 | 0.4670 | 0.06331 | 0.05589 | +0.00742 |
| F − R under Rb | 12/12 | 0.4117 | 0.05916 | 0.05268 | +0.00648 |
| F − R under N1 | 12/12 | 0.4572 | 0.07437 | 0.06734 | +0.00703 |

All entries in the last four columns are in µmol m⁻² s⁻¹. “Own” uses the separate D17 input prescribed for each arm, a confounded control. Common inputs isolate the geometry or orientation intervention. The middle-depth subset has two textures for each wall comparison and two wall conditions for each texture comparison. N1 is an unused prescribed history on these same networks. It provides no independent cells or extra parents.

**Magnitude.** The 1.0183748970923594 multiplier reduced 900 s error by 69.7% to 0.44% of the mean signal. Its equal-parent reduction remained positive over 0.07681–0.14706. Substituting the lower mesh or the lower-mesh half-step yielded gains of 0.07945 and 0.07978. Initial-only MAEs were 0.17231 and 0.05008 on 102/108. Every family improved nominally. D22 had the largest scaled error, 0.08763, and its individual reduction could cross zero (−0.00349 to +0.06788). Omitting one parent at a time gave scaled MAEs of 0.04420–0.05801. Earlier gains were positive at 100 and 144 s, including the reserved history. These results support conditional use on this synthetic series.

**Wall access.** At fixed Hᵦ, all 12 resolved changes in RMS were negative. Overall MAE increased by 1.50% of the effect under the multiplier. No parent improved at 900 s. The sensitivity interval on the change (−0.04516 to +0.00996) spans zero. The Hₒ and N1 results likewise fail to justify scaling the effect. The earlier positive nominal changes also span zero under numerical perturbations. An overall decrease in RMS can coexist with locally intensified flux around the slot.

**Orientation.** The 900 s common-history gain remained positive under the numerical check (0.00372–0.00648 for Rb). Scaled error is still 12.8% of the absolute Rb effect and 14.7% for N1. At 100 s only three of ten eligible common Rb contrasts have resolved direction and the gain interval includes zero. Limit any preference to the stated clock. The 900 s sign counts are 12/12 resolved for Rb and 11/11 resolved for N1, with one N1 sign uncertain. Any improvement is in scale alone. A positive multiplier cannot change a contrast sign.

## Failure attribution

- Of 504 scheduled observations, 453 passed initially. Of the 51 mesh failures, 47 came from y and four from z. None came from the distinct half-step test. The largest original mesh change of the vector normed error was 9.21%, while y reached 13.47%. Half-step changes for all three components stayed below 0.60%.
- Refinement recovered 26 labels. All 25 residual failures came from y on D21, including two intact cases. Slot discretization alone cannot explain them. In the D21F exchanging case at mid-depth and 100 s, the boundary region covered 6.58% of common volume and contributed 52.99% of squared y mismatch. The lower-grid slot layer alone covered 1.29% with 28.46% of mismatch. This one-layer error diagnostic is distinct from the physical 0.25 µm redistribution band.
- At 900 s, all 108 normalized base inputs (0.493–0.730) fell below the development range of 3.945–4.934. The legacy additive and proportional terms averaged +5.921 and −0.591. Mean loss grew from 0.0351 to 0.2894 between 100 and 900 s while mean instantaneous loss rate changed from 0.000332 to 0.000317 s⁻¹. The additive term scales with accumulated extraction. The orientation-only and residual ridge MAEs at 900 s were 72.90 and 5.160. This is an extrapolation failure of the representation.
- Coarse signed moment MAEs were 0.02311, 0.02457 and 0.01661 µmol m⁻² s⁻¹ along x, y and z. The concentration lag MAE was 90.51 mol m⁻³. The residual model gave 0.15757, 0.28401, 0.19845 and 404.58, respectively. No multiplier was trained on these targets.

## Contacts and effective transport

For the six fresh families all 24 axial comparisons survived the two movement checks. Coarse, orientation-only and residual MAEs in scaled G were 0.01123, 0.01750 and 0.00896. The residual advantage of 0.00227 has a numerical range of −0.00391 to +0.00785. No robust advantage was established. All 48 fresh transverse comparisons failed. The sampled end area changes from 0.583–1.333 µm² at 96³ to 2.500–3.250 µm² at 128³, with up to 44.54% G movement. Withhold these labels. The archived D19/D20 original result remains 0/16. The separate finite-area contact passed 16/16 at 96→128 with 0.31–0.50% movement and 3.25–4.00 µm² contacts. The changed footprint cannot rescue the original test.

## Next discriminating evidence

Run a conservative cut-interface transient through a rotated multi-grain junction with a prescribed physical contact footprint, first without tangential transport and then with the independent sheet law. Verify normal current and jump locally, then repeat the early D21 signed y test at matched loss. Before any material or charging conclusion, obtain the [independent measurement set](Measurement_request.md). These controls establish no design recommendation.
