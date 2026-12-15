# Figure descriptions

## Figure 1. A transverse band of slow grains restricts lithium transport

**Report caption.** (a–c) Cutaways of the same simulated 27-grain polycrystal after three permutations of the same layered grain tensors. Color gives the local diffusivity projected along the x drive, normalized by the fast principal diffusivity. The fast-to-slow ratio is 100. The cut exposes the interior for display only. (d) Mean axial diffusivity in each transverse slice of the full volume. The dashed line marks the common volume mean of 0.503. (e) Higher-order FEM transport factors for perfect contact, normal resistance alone (β = 0.085) and the same resistance with a conducting boundary sheet (τ = 0.014). Whiskers show the last absolute refinement change and are often smaller than the symbols. All quantities are dimensionless.

**Interpretation.** In the interrupted arrangement, the central slice averages only 0.030 along x. With perfect contact, the connected, mixed and interrupted arrangements have F values of 0.430, 0.215 and 0.053. The connected arrangement therefore transports lithium about eight times as readily as the interrupted one under this load. Adding tangential transport to resistive boundaries raises the interrupted response from 0.048 to 0.192. This example illustrates how a boundary path can partly bypass a slow region. It does not estimate a typical effect across all geometries.

**Short caption.** Equal mean texture can hide an eightfold difference in transport when slow grains form a transverse band.

**Source.** Geometry 331100, the first equiaxed layered example in the high-anisotropy test. [Voxel values](data/example_voxels.csv) · [Simulation and prediction values](data/test_predictions.csv) · [Plot](scripts/figures.py)

## Figure 2. A coarse transport calculation improves predictions on unseen grain maps

**Report caption.** Predicted versus reference transport factors for (a) a Gaussian process using microstructure and grain-network descriptors, (b) direct coarse FEM and (c) the FEM-assisted GP. The dashed line indicates equality on matched logarithmic axes. Colored points show the 144 cases combining new void patterns, high anisotropy and stronger interface settings. Gray points show the remaining 430 cases. The printed errors are means of the 32 geometry-level mean absolute errors in log₁₀ F. There are 574 accepted responses and 526 distinct physical inputs. Coincident responses can overlap.

**Interpretation.** Coarse FEM overestimated all 574 reference values. Learning its discrepancy reduced the overall error from 0.0567 to 0.0183 dex. The assisted GP improved on coarse FEM in 31 of 32 geometries. The input-only GP had an error of 0.1011 dex. With repeated physical inputs counted once within each geometry, the corresponding errors were 0.0568, 0.0184 and 0.1010 dex. The ordering therefore survives this sensitivity check.

**Short caption.** The GP corrected a systematic coarse-mesh bias and retained the spatial information captured by FEM.

**Source.** [Test responses](data/test_predictions.csv) · [Geometry-level metrics](data/scores.csv) · [Plot](scripts/figures.py)

## Figure 3. Coarse FEM is most useful when geometry and interface conditions change together

**Report caption.** (a) Prediction error versus the nominal number of training geometries. Each point on a line averages six randomized training orders. Small symbols show individual orders on the same test set. Charging 574 coarse test solves to the same simulation budget left the assisted GP with 7, 15, 31 and 47 training geometries at the four levels. The dashed line marks direct coarse FEM. (b) At full training size, each marker gives baseline MAE minus assisted GP MAE for eight held-out geometries. Whiskers are paired 95% bootstrap intervals from 5,000 geometry resamples. Positive values favor the assisted GP.

**Interpretation.** At the smallest budget the assisted GP averaged 0.0237 dex, compared with 0.1375 dex for the input-only GP. At full training size on the combined test, the error fell from 0.2399 dex for the input-only GP to 0.0263 dex for the assisted GP. The decrease was 0.2136 dex (95% interval 0.1579–0.2754). Against direct coarse FEM, the decrease was 0.0543 dex (0.0415–0.0681). The assisted model still needs a coarse solve at inference. The four budget comparisons reuse test geometries and measure solver time, excluding model fitting.

**Short caption.** Coarse FEM retained predictive value even when its test-time cost reduced the available training set.

**Source.** [Learning curves](data/learning_curve.csv) · [Paired gains](data/paired_gains.csv) · [Plot](scripts/figures.py)

## Figure 4. Better magnitude estimates do not guarantee better design choices

**Report caption.** (a) Each cell compares the connected and interrupted arrangements at a fixed geometry, drive and interface condition. Rows index different geometries within each cohort. B denotes perfect contact, R normal resistance and S additional sheet transport. Green and orange identify the higher reference transport factor. The equals sign marks identical physical inputs. Gray marks distinct cases whose difference did not exceed the summed refinement changes. (b) Fraction of resolved pairs ranked correctly for each drive. (c) The marked exception is a split-lobe geometry with anisotropy 800 and normal resistance under y loading. Both coarse FEM and the assisted GP reverse the reference ordering.

**Interpretation.** Of 192 comparisons, 48 had identical physical inputs and 52 were numerical near ties. Among the 92 resolved comparisons across 23 geometries, the connected arrangement won 73 and the interrupted one won 19. The input-only GP ranked 70 correctly. Coarse FEM and the assisted GP each ranked 91 correctly and missed the same pair. The counts describe correlated simulations. The interrupted arrangement won 12 of 29 resolved y comparisons but only 7 of 63 along x, the direction used to construct the connected arrangement. For close design choices, retain refinement as the deciding test.

**Short caption.** The correction improved transport magnitudes while leaving the coarse solver’s ranking accuracy unchanged on the resolved pairs.

**Source.** [All 192 contrasts](data/orientation_pairs.csv) · [Test responses](data/test_predictions.csv) · [Plot](scripts/figures.py)
