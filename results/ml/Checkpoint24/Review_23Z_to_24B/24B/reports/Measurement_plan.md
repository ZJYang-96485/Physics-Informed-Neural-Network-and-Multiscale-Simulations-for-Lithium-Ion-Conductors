# Measurement that would change the recommendation

**Measure exchange at the mouth and tip on the same particle.** Verify the ion-sensitive signal with a calibrated concentration reference, a wetting-sensitive scan and local kinetics. A structural map and total current alone leave competing explanations.

## Calibration and split

1. Select intact, sealed and exchanging variants for each opening, made from the same particle feedstock. Record the fabrication history, state window, temperature, initial SOC, mass loading, dose, scan geometry and voltage limits. Include a sham cut and a sham wetting treatment. Confirm the solid remains connected. Stratify by grain orientation, reconstructed volume and shape. Include the wide control even if it misses a retention floor.
2. Group by fabrication batch, then particle. Set aside a separate batch for blind testing, with the number of additional batches chosen from a pilot variance and a predefined decision margin. Keep every section, pulse, direction, repeat and descendant together. Use independent repeat scans and instrument standards to fix error tolerances before revealing held outcomes. A single matched set can diagnose a mechanism but cannot establish transfer.
3. Use independent recovery markers outside the exchange region. Fit a rigid transform from at least three non-collinear fiducials with a fourth set aside. Repeat with additional distributed markers for a 3D distortion test. Report held-marker error and the imaged thickness. Resolve a 0.25 µm mouth with several independent resolution elements. A useful acquisition target is 50 nm or finer in every resolved direction. Report the measured point-spread function and drift. Exclude any aperture for which the propagated mask displacement reaches half its width. This prospective design target does not certify the archived images.
4. Before opening the change maps, freeze exterior support, the first and last quarter of true channel depth, a central core away from all walls and the exterior at least two independent resolution elements from the rim. Distinguish connected void, liquid-filled wall and active exchange using registered structural tomography, a solvent-sensitive marker and a local reaction readout. Quantify marker and kinetic uncertainty independently. Test erosion and dilation by a measured resolution element and shift the coordinate transform within its errors.
5. Prefer a wired, isolated particle with an independently verified low-leakage current path. If a composite electrode is used, directly validate how current is partitioned. Synchronize clocks against a common stimulus, log signed current and potential through all pulses and rests, and acquire a pre-pulse frame and repeated images bracketing 10%, 50% and 90% of the drive. Check lag by moving each exposure by one frame interval. Calibrate the signal sign on controlled states with independently known lithium content. Include beam-dose and relaxation controls.

## Comparison in measurement space

An observation at detector coordinate $u$ and frame $j$ would use

$$
y_j(u)=b_j+\frac{1}{\Delta t_j}\int_{t_j}^{t_j+\Delta t_j}
\left[\mathcal P\ast\frac{\int M(x,u)\,S(c(x,u,t),T)\,dx}{\int M(x,u)\,dx}\right]dt+\epsilon_j ,
$$

where $\mathcal P$ the calibrated point-spread function, $M$ material support, $S$ a calibrated spectroscopy or imaging response, $b_j$ dark/background signal and $\epsilon_j$ noise. Use a ratio of blurred numerator and blurred support when that is how the instrument normalizes a projection. Treat an unresolved thickness as a nuisance variable. A nonlinear diffraction or intensity response needs its own calibration. A map of rocking-angle center of mass does not provide $S(c,T)$.

Use the same transfer function for persistence, a geometry-free kinetic reference, uncorrected transport and the frozen ridge residual. Keep the signed profile residual and core-to-exterior contrast. Report particle-level MAE, signed bias, coverage and width, and paired change over the strongest admissible baseline. Average within particle before comparing batches. Require both MAE and absolute bias within the registration's independently measured repeatability limit. Do not infer a vector field from an integrated scalar.

## Synthetic feasibility calculation

The measurement sensitivity script (local) solves nine new P01 narrow-slot conditions at 32³. It perturbs the logs of four positive quantities individually by ±0.10 about a 50% connected mouth mask, relative exchange 0.60, $\chi=10.93905$ and $\beta=0.06$. These are deliberately illustrative, with discrete mask changes. The local diagnostic uses five integrated-current rates at scaled times 0.03, 0.06, 0.10, 0.15 and 0.20. The added spatial observations use an instantaneous synthetic projection of $1-c$ along $x$ with a 0.25 µm Gaussian full width at half maximum. The entrance, deep, exterior and core weights follow the voxel support. No optical signal transfer was fitted.

Define a noise-scaled finite-difference Jacobian $A$. Illustrative independent errors are 1% of each current, 0.01 normalized profile units, and 5% each for wet fraction and exchange. If $A=U\Sigma V^T$ and $h$ is the gradient of the paired time gap with the exterior reference held fixed, the local time displacement per unit weighted discrepancy is $\|\Sigma^{-1}V^Th\|_2$. A very weak direction invalidates a large global extrapolation.

| Synthetic information | Smallest singular value | Condition number | Local time displacement |
|---|---:|---:|---:|
| Current only | 0.000043 | 188,544 | 0.0676 |
| Current and projected profile | 0.00183 | 6,230 | 0.00292 |
| Add wet area and local exchange | 0.402 | 57.3 | 0.00235 |

The nominal candidate is slower by 0.00641 scaled time units in this illustrative setup. Current alone leaves a direction capable of changing that sign locally. Spatial data shrink the linear ambiguity. The least constrained direction still lies largely along supply. This sensitivity is conditional on the coarse model and assumed noise, not a measured uncertainty or resolved design verdict. In particular, the $\beta$ perturbation is local to the tested particle. It does not simultaneously perturb a different baseline measurement.

For a [separate image-placement check](../results/profile_contrasts.csv) at fixed $t^*=0.10$, a full-contact narrow versus wide comparison at 96³ predicts entrance removal fractions around 0.650 versus 0.672, and deep fractions around 0.433 versus 0.450. Resolving the entrance contrast requires combined uncertainty below roughly 0.022 in this normalized projection. A ±0.25 µm shift alone can move the narrow estimate by about 0.04. The overlapping ranges make a registration check essential. A calibrated local scan across the slot depth, coupled to an isolated current and an independent wetting assay, is the next useful test. Measure time to equal removed amount and the independent conductance penalty on matched controls. Only then evaluate a separate cell CC–CV protocol with declared anode, starting state, usable capacity, electrolyte, temperature, losses and voltage cutoffs.
