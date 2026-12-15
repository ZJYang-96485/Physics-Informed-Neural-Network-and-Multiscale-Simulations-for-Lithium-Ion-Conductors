# Individual figure captions for the synthetic 3D study

The numbered figures below use the fixed Checkpoint 23I benchmark. The separate [EBSD captions](EBSD/README.md) describe 2D calculations with measured orientation inputs. The [equations report](Physics_informed_transport.pdf) distinguishes their boundary conditions and sources.

## 1. Equal texture can hide a slow band

**Report caption.** Cutaway views of one synthetic 27-grain polycrystal after equal-volume swaps of complete grain orientation frames. Panels a, b and c show the connected, mixed and interrupted assignments. Color gives the normalized diffusivity projected along the indicated x direction, with light shading to distinguish faces. The arrows indicate the coordinate axis. All 729 voxels enter each calculation. The layered anisotropy ratio is 100. The numbers below the cubes give the qualified perfect-contact transport factors. The mean axial projection is 0.503 in all three arrangements.

**Short caption.** Rearranging a fixed set of orientations changed x transport by a factor of eight in this example.

**Interpretation and data.** A low-diffusivity transverse band impedes the interrupted case. This contrast is specific to geometry 331100 and the applied direction. [Voxel data](../data/example_voxels.csv) · [Transport factors](../data/test_predictions.csv)

## 2. Increasing polynomial order on a fixed microstructure

**Report caption.** One hexahedral element shown with trilinear, triquadratic and tricubic Lagrange interpolation (a to c). Blue points denote nodes on the element boundary and red points denote interior nodes. Lines show the nodal lattice. Each element carries 8, 27 or 64 local values. The global counts include prescribed degrees of freedom (DOFs) on the full 9 × 9 × 9 voxel map at perfect contact. The reported factors use the interrupted arrangement of Fig. 1c.

**Short caption.** Higher-order elements refine the concentration field on the same grain geometry.

**Interpretation and data.** The last relative change is 1.89%, within the benchmark’s 2% tolerance. This check cannot resolve uncertainty from rasterizing the grain geometry itself. [FEM levels](data/fem_levels.csv)

## 3. Where the concentration difference develops

**Report caption.** Central plane at z/L = 0.5 for the connected (a) and interrupted (b) assignments in Fig. 1. Filled contours show the normalized concentration evaluated from the tricubic solution. White contours are spaced by 0.1. Arrows indicate the in-plane component of the flux at voxel centers, normalized to a common length for direction only. Concentration rises from zero at the left terminal to one at the right terminal. The net flux points toward decreasing x.

**Short caption.** Closely spaced contours reveal where the concentration gradient concentrates in the interrupted grain map.

**Interpretation and data.** A large gradient can coexist with low flux in a low-diffusivity region. A single section does not show out-of-plane flow. [Connected field](data/connected_plane.npz) · [Interrupted field](data/interrupted_plane.npz) · [Replay checks](data/audit.json)

## 4. Conducting boundaries partly bypass the constriction

**Report caption.** Dimensionless x transport for three orientation arrangements on the same synthetic geometry. Perfect contact uses β = τ = 0. Normal resistance uses β = 0.085 and τ = 0. The third condition retains the resistance and adds sheet diffusion with τ = 0.014. Whiskers give the final absolute refinement change, often smaller than the marker. Lines connect related cases across discrete settings.

**Short caption.** Adding a conducting sheet raised the interrupted response from 0.0482 to 0.1915.

**Interpretation and data.** The relative effect depends on the arrangement. These are assumed interface parameters. [Refinement data](data/fem_levels.csv) · [Responses](../data/test_predictions.csv)

## 5. Separating global scaling from the learned GP correction

**Report caption.** Geometry-level mean absolute error (MAE) in the base-ten logarithm of the transport factor. Thin lines follow each of 32 held-out geometries through direct coarse FEM, the fitted scaled mean and the full GP correction. The heavy line gives the arithmetic mean. Whiskers show pointwise 95% percentile intervals from 10,000 paired geometry resamples. The vertical axis is logarithmic.

**Short caption.** Scaling reduced error from 0.0567 to 0.0284 dex. Learning the remaining discrepancy reduced it to 0.0183 dex.

**Interpretation and data.** The final correction improved on the scaled mean for 25 of 32 geometries. Its paired reduction averaged 0.0101 dex (95% interval 0.0049 to 0.0160). This is a post hoc decomposition of the frozen model. [Stage predictions](data/corrections.csv) · [Checks](data/audit.json)

## 6. GP predictions against qualified finite-element solutions

**Report caption.** The physics-assisted GP predicts the dimensionless directional transport factor for 574 accepted cases from 32 held-out geometries. Open circles show model predictions. The red line denotes exact agreement. Both axes are linear. Each geometry has equal weight in the logarithmic MAE. Responses overlap, including repeated inputs. The test set contains 526 distinct physical inputs.

**Short caption.** The FEM-assisted GP achieved 0.0183 dex MAE on unseen grain maps.

**Interpretation and data.** The axes include all reference values, including 20 above one because the sheet supplies an additional pathway. Agreement is with a simulation target. [Held-out data](../data/test_predictions.csv)

## 7. Prediction error at matched simulation budgets

**Report caption.** Mean test error across six randomized training orders at four nominal budgets. Whiskers span the observed minimum and maximum across orders. The dashed line gives direct coarse FEM. The input-only GP used 8, 16, 32 and 48 development geometries. Charging the assisted GP for all 574 test solves left 7, 15, 31 and 47 training geometries. The test set was fixed across all runs.

**Short caption.** The coarse calculation helped at each tested solver budget, including the smallest.

**Interpretation and data.** At the smallest budget, mean MAE was 0.0237 versus 0.1375 dex. The comparison excludes the time to fit the models. The six orders are correlated and their ranges are descriptive. [Budget trials](../data/learning_curve.csv)

## 8. Generalization to unfamiliar structures and loading conditions

**Report caption.** Baseline MAE minus assisted GP MAE for each of four groups of eight unseen geometries. Open circles compare with the input-only GP, squares with direct coarse FEM. Horizontal intervals use 5,000 paired geometry resamples within each group. Positive values favor assistance. The combined group changes void pattern, anisotropy and interface settings together.

**Short caption.** The largest improvement over the input-only GP occurred when several conditions changed together.

**Interpretation and data.** For this combined group, error fell from 0.2399 to 0.0263 dex, a paired gain of 0.2136 dex (95% interval 0.1579 to 0.2754). The design cannot isolate one cause for the change. [Paired differences](../data/paired_gains.csv) · [Cohort errors](../data/scores.csv)

## 9. Does the correction select a better grain arrangement?

**Report caption.** Predicted change in transport versus the reference change, with both contrasts defined as connected minus interrupted. Points show 92 resolved comparisons across 23 geometries. The inset magnifies the region near zero on the same axes. The diagonal shows exact agreement, gray lines mark zero and the cross marks the one reversed ordering. Of the original 192 contrasts, 48 had identical physical inputs and 52 did not exceed the sum of the last refinement changes.

**Short caption.** Coarse FEM and the assisted GP correctly ranked the same 91 of 92 resolved pairs.

**Interpretation and data.** Both methods reversed a y-directed comparison for geometry 332106. The reference difference was +0.00216 and the predicted difference was −0.00126. Lower error in magnitude gave no extra correct rankings on this set. [All paired comparisons](../data/orientation_pairs.csv)

All nine plates were generated with [the plotting script](scripts/draw.py). [The archive verification script](scripts/verify_physics.py) reconstructs the FEM sections and checks the GP independently against stored predictions.
