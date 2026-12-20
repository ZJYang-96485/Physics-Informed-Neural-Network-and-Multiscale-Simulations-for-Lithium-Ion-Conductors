# Checkpoint 24G | Does lithium flux prediction transfer to new grains?

**A fixed calibration reduced error in simulated RMS flux by 69.7% across six new grain networks. It increased error when predicting the effect of opening the same slot.** The distinction matters when using a model to compare microstructures.

[One-page decision](START_HERE.pdf) · [Illustrated technical report](Technical_report.pdf) · [Figure contact sheets](figures/Contact_sheets.pdf) · [Executed notebook](notebooks/Forward_review.ipynb)

[![Absolute RMS errors and changes in error for the wall and texture contrasts across three clocks](figures/05_Transfer.png)](figures/05_Transfer.pdf)

## What transferred at 900 seconds?

The values below are equal-parent mean absolute errors in µmol m⁻² s⁻¹. The calibration multiplies the 32³ RMS prediction by 1.0183748970923594. It was fixed before the new reference solves. Its positive sign preserves the direction of every predicted difference.

| Prediction | Admitted | Coarse | Scaled | Interpretation |
|---|---:|---:|---:|---|
| RMS level across three depths | 108/108 | 0.16970 | **0.05144** | All six parent means improved. |
| RMS level under the reserved N1 history | 24/24 | 0.20004 | **0.05853** | The gain survived mesh and time-step checks. |
| Open minus blocked, same blocked history | 12/12 | **0.02236** | 0.05904 | Scaling worsened error in every parent. |
| Open minus blocked, same open history | 12/12 | **0.02243** | 0.05936 | Changing the shared history did not restore the gain. |
| Radial minus random, common Rb history | 12/12 | 0.05916 | **0.05268** | The deadline gain did not hold reliably at 100 s. |

These are repeated comparisons on **six synthetic networks**. The 504 planned observations include 324 original-history fields and 180 interventions. Of 453 initial passes and 51 initial failures, refinement recovered 26, giving **479/504 eligible observations**. The remaining 25 failures were early y components in D21. The numerical sensitivity bounds in the [assessment](reports/Assessment.md) describe discretization changes. They do not establish statistical superiority across materials.

[Coverage](figures/04_Coverage.pdf) · [Per-parent decisions](results/Parents.csv) · [Exclusions](results/Exclusions.csv) · [Model comparisons](results/Decision_table.csv) · [Frozen forecasts](results/Forecasts.csv)

## What changes around the slot?

[![Signed 3D flux components on the same simulated D21F solid at 900 seconds with blocked and open walls and their signed difference](figures/09_Signed_D21F.png)](figures/09_Signed_D21F.pdf)

Each row uses the same prescribed current history. The bottom row subtracts the signed blocked field from the open field on the same 160³ grid. Under the blocked history, the region within 0.25 µm of the slot occupied 9.35% of the 128³ active volume and accounted for a median 49.15% of squared change at 100 s and 34.44% at 900 s. These medians cover nine and eleven eligible pairs, respectively. The 160³ recovery shown above is reported separately.

[Wall and current decomposition](reports/Wall_and_field.md) · [Random texture at 128³](figures/08_Signed_D21R.pdf) · [Four wall controls](results/Wall_controls.csv) · [Current history](figures/10_History.pdf) · [Interruption](figures/03_Interruption.pdf)

## Which claims remain open?

- **Interface physics.** The cut-plane solver passed 24/24 transient analytical checks. The staircase passed 0/24. Verification on those two planes does not transfer automatically to the particle graph or curved grain junctions. [Equations](reports/Methods.md) · [Inclined plane](figures/01_Interface.pdf)
- **Conductance.** All 24 axial checks passed. All 48 original transverse tests failed as the electrode footprint changed on refinement. The axial ridge improvement fell within numerical sensitivity. [Conductance figure](figures/07_Conductance.pdf)
- **Experiments.** The full common taper favored the particle forecast on four disclosed MJ1 cells. The common window through 900 s favored the empirical forecast. No independent high-rate cohort or registered particle measurement qualified. [Measured comparison](figures/02_MJ1.pdf) · [Evidence audit](reports/Measurements.md) · [Needed measurements](reports/Measurement_request.md)
- **Application benchmark.** From 10% SOC, 10 A for 900 s can bring the separate 5.1532 Ah simulated cell to at most 58.51%. The ideal time to 80% is 1,298.6 s. No design rankings were produced.

## Check the results

Run `python -B check_review.py` in this folder using Python 3.11 or newer. It verifies the [review manifest](Review_manifest.csv), the frozen numerical inputs and the split, then recomputes coverage, equal-parent errors, interface checks and cell metrics. The [notebook](notebooks/Forward_review.ipynb) works from its directory or this folder. To regenerate the derived score tables, run `python -B scripts/scores.py` with NumPy and pandas in a disposable copy.

The [figures](figures/) include PDF, editable SVG, 360 dpi PNG and [plot data](figures/data/). The [run record](reports/Execution.md) describes the full local campaign before this publication. This review omits solver installations, full volume stacks, raw experimental archives, replay bundles and workstation logs. The [issued record](protocol/issued.json) preserves original hashes, including those of local solver files. The public checks cover the exported data and protocol. The source-screen table omits article abstracts.

The plotted MJ1 current traces use interpolated observations from [Kim et al., Mendeley Data v1](https://doi.org/10.17632/75dyz5mt6d.1) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), combined with modeled currents and residuals. [Parameter provenance](results/Provenance.csv) · [Source decisions](results/Evidence.csv) · [Previous 24F review](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/c6d238e9e673965a8b028e5a1d8188564b5eda97/results/ml/Checkpoint24/Review_24F)
