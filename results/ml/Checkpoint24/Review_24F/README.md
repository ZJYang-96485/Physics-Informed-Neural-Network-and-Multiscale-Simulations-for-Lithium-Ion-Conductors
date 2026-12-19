# Checkpoint 24F | When does the lithium flux correction fail?

**The ridge correction improved early flux predictions on two unseen simulated grain networks, then lost accuracy as charging continued.** The fixed 10 A simulation reached **58.51% state of charge in 900 s** from a 10% start. Independent experimental confirmation of rapid charging and the signed 3D flux field remains open.

[One-page verdict](START_HERE.pdf) · [16-figure contact sheets](figures/Contact_sheets.pdf) · [Scientific assessment](reports/Assessment.md) · [Executed notebook](notebooks/Review_24F.ipynb) · [Flux viewer](Flux_24F.html)

[![Mesh and time-step tests, rechecks of all nine failures, and the change in prediction error as the particle loses lithium](figures/16_Depth.png)](figures/16_Depth.pdf)

## Does the correction transfer?

Mean absolute error in RMS flux is in µmol m⁻² s⁻¹. The table weights D19 and D20 equally and includes every eligible comparison across three electrode depths. The sensitivity analysis uses finer references only for initially excluded cases.

| Clock | Initial passes | After refinement | Coarse physics MAE | Ridge MAE |
|---|---:|---:|---:|---:|
| 100 s | 29/36 | 36/36 | 0.1405 | 0.0826 |
| 0.4 Ah at 144 s | 34/36 | 36/36 | 0.1397 | 0.3444 |
| 900 s | 36/36 | 36/36 | 0.1548 | 5.1587 |

At 900 s all 36 normalized inputs were below the training range. Ridge added a median 5.311 µmol m⁻² s⁻¹ when the fine model required only 0.156. Removing the intercept gave a promising **exploratory** MAE of 0.0554 at 900 s. That test followed inspection of the failure. A new held-out network is needed before claiming an improvement.

The one-page verdict reports the **frozen middle-depth test**. The all-depth comparison above extends that test with the same networks and prescribed current histories. [Initial results](reports/Coverage.md) · [Refinement sensitivity](reports/Reference_sensitivity.md) · [Error analysis](reports/Depth_interpretation.md) · [Source table](results/Secondary_by_clock.csv)

## What can we establish physically?

| Evidence | Finding |
|---|---|
| [Charging measurements](figures/02_Taper.pdf) | On four previously disclosed 3C cells, the empirical model had 16.25 s switch-time MAE and 25.83 mAh charge MAE. The particle model had 85.75 s and 85.53 mAh. An untouched 2–3C cohort is still needed. |
| [Numerical verification](figures/05_Tensor.pdf) | The rotated transient test reached 0.51% vector error at 64³. The finite-resistance staircase representation of an inclined interface still showed 16.9–19.9% error at 32³. |
| [New grain networks](results/Wave_status.csv) | 171 of 180 snapshots passed initially. All nine exceptions involved the open wall and the y component. All passed the 128³–160³ retest and independent time-step check. These observations share two synthetic networks. |
| [Spatial redistribution](figures/10_Slot.pdf) | On the two historical networks, the fraction of squared flux change within 0.25 µm of the slot fell from 55.1% to 39.3% between 100 and 900 s. All twelve matched paths showed a decline. |
| [Optical observation](figures/11_Optics.pdf) | The measured contrast on one particle reversed sign at 35 minutes. The model missed the reversal. The measurement cannot identify the three flux components independently. |
| [Fixed cell](figures/12_Cell.pdf) | The 5.1532 Ah model accepted 2.500 Ah in 900 s. Reaching 80% required 3.607 Ah. The corrected shortfall is **1.107239 Ah**. See the [24E erratum](reports/Erratum.md). |

## Explore the simulated flux

[![Matched simulated lithium flux cutaways in 4 micrometre particles](figures/09_Cutaways.png)](figures/09_Cutaways.pdf)

Open [Flux_24F.html](Flux_24F.html), choose **Download raw file** on GitHub, then open the saved file in a desktop browser. Drag either view to rotate both. Select a depth and snapshot, then compare the open and blocked walls at the same time. The viewer samples the historical D17 and D18 simulations. [Figure 16](figures/16_Depth.pdf) covers D19 and D20.

## Review the evidence

[Measurement methods](reports/Methods.md) · [Transport equations](reports/Transport.md) · [Figure guide](reports/Figure_guide.md) · [PDF, PNG and SVG files](figures/) · [Figure data](figures/data/) · [Sources and verification](reports/Reproduction.md)

Run `python -B check_review.py` in this folder to verify the [manifest](Review_manifest.csv), frozen predictions, coverage and headline scores using the Python standard library. The [previous 24E review](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/4b856e8d9058ccc9d4c4c560007df656586cfbae/results/ml/Checkpoint24/Review_24E) remains available separately.
