# Learning directional transport and selecting structures

**Prediction improved while the design rule got worse.** The ridge correction reduced the error on directional conductance, including on axial transport alone. Yet applying it separately to the two twins led to two false passes on the 95% retention screen. Use the paired coarse solution to prioritize verification. Keep the resolved paired calculation as the gate.

[Transport plots](../figures/03_Texture_and_prediction.pdf) · [Where errors cancel](../figures/13_Conductance_screen.pdf) · [Predictions](../results/Held_predictions.csv) · [Screen outcomes](../results/Held_screen.csv)

## Objective 1 | Predict a resolved response for an unseen parent

A synthetic network supplies two paired masks and three directional responses per texture. D01–08 with random Cartesian crystal axes trained the predictors. D09–12 calibrated an absolute error envelope. D13–16 test random axes (R), challenged radial fast planes (F) and a permutation of the same nine F axis labels (S). F and S have the same grain-count orientation distribution. Unequal grain volumes can change their volume-weighted distribution. The four networks are the independent test units. The three suites give 72 comparisons, including 48 in the two primary textures. The meshes and axes do not multiply the parent count.

| Predictor | R MAE | F MAE | S MAE | Interval width | Coverage R / F / S |
| --- | ---: | ---: | ---: | ---: | ---: |
| Directional orientation average with regression | 0.05132 | 0.02893 | 0.03815 | 0.23533 | 23 / 24 / 22 |
| Coarse physics at 32³ | 0.03909 | 0.04684 | 0.04040 | 0.25339 | 23 / 24 / 24 |
| Coarse physics plus ridge | 0.01439 | 0.01211 | 0.01520 | 0.09960 | 24 / 24 / 24 |

Each coverage entry counts observations within the envelope out of 24 for that texture. $G$ and its errors are dimensionless. For each calibration network we computed the maximum over both masks and three directions. The envelope is the maximum of four such scores. A finite distribution-free 90% quantile would require an unavailable fifth order statistic. This capped envelope is descriptive. The radial and shuffled distributions were absent from both development and calibration. Four successes cannot establish 90% reliability.

The 24C audit shows why that distinction matters. In the [historical 96³ texture comparison](../results/Prior_ridge.csv), ridge MAE was 0.00370 and 0.00299 for P11 and P12 but its interval of width 0.00488 contained 0/7 and 2/7 respectively. The physics interval of width 0.03216 contained 7/7 in each. These are two parents and a different suite. A coverage gain across suites cannot be assigned solely to the current calibration.

The coarse and reference solves cost 2.63 versus 26.38 s on R and 5.35 versus 30.15 s on F, summed over each set of 24 [recorded solves](../results/Predictors.csv). The timings omit shared preparation and model fitting. Surface contact discretization affects the two transverse directions. At fixed direction and mask the mean Spearman rank of coarse predictions was 0.967 in each primary texture. Ridge gave 0.933 for R and 0.967 for F. Lower mean error did not improve this rank statistic. Full [per-axis and per-parent results](../results/Held_by_axis.csv) are provided.

## Objective 2 | Does this help choose a cathode?

Let $G_o$ and $G_i$ be the open and intact axial conductances. For additive forecast errors $e_o,e_i$, the exact ratio error is

$$\hat r-r=\frac{e_o-r e_i}{G_i+e_i},\qquad r=G_o/G_i.$$

Among the eight primary contrasts the coarse ratio MAE was 0.00222. Independent ridge predictions gave 0.01419. The [paired error table](../results/Error_cancellation.csv) shows the common coarse bias largely canceling. The corrected model predicted 0.9514 for D14R and 0.9572 for D15F, whose reference ratios were 0.9366 and 0.9440. Neither qualifies. All eight retain 96.71% solid before compensation. Six pass both screens, including a lower bound formed with the separate 64³ to 96³ movements. D13 and D16 pass in both primary textures. The [permutation control](../results/Permutation.csv) changes retention by −1.55 to +3.75 percentage points compared with F. Two changes are positive, two negative. Crystal placement matters for this synthetic set without a uniform advantage for radial fast planes.

**Post-test diagnostic.** We then fit ridge directly to $\log(r_{96}/r_{32})$ using only D01–08 random-axis pairs. The inputs were coarse retention, intact conductance, orientation average and c-axis projection. After viewing the error pattern this became exploratory. [This fit](../results/Ratio_exploratory.csv) reduced primary ratio MAE to 0.00082 but its calibration envelope covered just 3/8. The analogous coarse ratio envelope covered 5/8. For a future study reserve new parent networks, train on paired log retention and separately calibrate the screen on more parents near the threshold.

## Equal-budget design feedback

The frozen development pool had 16 realizations over eight networks and two orientation assignments. Six initial fine pairs on three networks were shared. Each rule proposed one new pair for the same 0.25 µm cut. The GP picked D06R and retained 0.99008. Ridge picked D05P at 0.99095 and the seeded random rule picked D07P at 0.95626. All passed the axial screen. Gaps to the best verified retention among those three were 0.00087, 0 and 0.03470 respectively. This is regret on the verified union only.

[Refitting once](../results/Policy_update.csv) moved two remaining GP ranks and no ridge or random ranks. Excluding the chosen pair, the best remaining index stayed 9, 10 and 7 for GP, ridge and random respectively. The original [forecast receipt](../results/Feedback.csv) was retained unchanged. One choice per rule cannot discriminate acquisition strategies. The expensive selection criterion was conductance, with size, access, thermal and packing alternatives tested subsequently in the cell study. This is a reduced design loop. We have no prospective optimization of a full-cell sign boundary, no experimental texture holdout and no evidence justifying a larger neural model.
