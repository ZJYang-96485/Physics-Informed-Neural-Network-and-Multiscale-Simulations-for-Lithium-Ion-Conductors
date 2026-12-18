# Checkpoint 24E | Can we predict where lithium moves during fast charging?

**Refining the grid brought all 180 simulated fields within the signed-component tolerance. The experimental tests still expose a charging error.** At 3C the particle model missed the voltage transition by 85.75 seconds on average, compared with 16.25 seconds for the empirical rate model. We recommend measuring the transition and subsequent taper on a new cell cohort before ranking particle geometries.

[10-page review](START_HERE.pdf) · [Figure contact sheets](figures/Contact_sheets.pdf) · [Scientific assessment](reports/Assessment.md) · [Methods and equations](reports/Methods_and_equations.md) · [Executed notebook](notebooks/24E_Review.ipynb)

[![Simulated x, y and z fluxes at three electrode depths at 100 seconds. The same color scale applies to all nine images.](figures/08_Signed_cutaways.png)](figures/08_Signed_cutaways.pdf)

## What changed with resolution?

Each comparison tests the vector, concentration, overlap of high- and low-flux regions, and each signed component. **50 of 180** passed on 64³–96³ grids. **180 of 180** passed the follow-up on 96³–128³ grids, including a separate time-step check. Maximum component movement was **9.62%** against a 10% limit. These are paired tests on **two synthetic grain networks** with two textures, three wall conditions, three depths and five charge events. The numerical agreement applies to the tested transport law. Direct experimental validation of the three components remains open.

[![Comparison of full-vector and component movement under refinement](figures/13_Mesh_transfer.png)](figures/13_Mesh_transfer.pdf)

## Which results matter for design?

| Question | Result | Evidence |
|---|---|---|
| Does the correction help on new networks? | On 12 middle-depth fields at 100 s, the ridge correction reduced MAE in RMS flux from 0.157 to 0.047 µmol m⁻² s⁻¹. The y moment worsened slightly for D18. | [Spatial predictions](figures/12_Spatial_prediction.pdf) · [Paired errors](results/Spatial_paired.csv) |
| Can the particle model predict charging? | On ten paired external cells the first 900 s voltage MAE fell from 35.69 to 22.76 mV. Switch-time MAE rose from 52.55 to 209.25 s. On four held 3C cells the particle model had 85.53 mAh charge MAE versus 25.83 mAh for the rate model. | [External transfer](figures/01_External_transfer.pdf) · [3C taper](figures/03_Taper_balance.pdf) |
| Does the model reproduce experimental recovery? | After a short pulse the measured change from 2 to 1,200 s was 30.04 mV, versus 6.17 mV predicted. A separate optical line on one Ni-rich particle showed a late change of contrast sign that the model missed. | [Pulse recovery](figures/11_Pulse_recovery.pdf) · [Optical profiles](figures/04_Optical_test.pdf) |
| Does opening the slot meet the deadline? | The simulated opening saved 13–26 s relative to blocking the same slot. All 10 A twins reached 58.51% SOC at 900 s from a 10% start. The required 14.43 A average took the historical simulations outside electrolyte support after about 34–36 s. | [Charge limit](figures/09_Charge_limit.pdf) · [Six decisions](results/Decisions.csv) |

## Explore the fields

Download [Charge_events.html](Charge_events.html) using **Download raw file** and open the saved file in a desktop browser. It works offline. Select a network, texture, slot, depth and charge event. Choose a signed component, drag to rotate, then adjust the cut plane. The viewer subsamples for display. Use the [paired case table](results/All_case_decisions.csv) for numerical decisions.

## Evidence and reproducibility

- [Figure guide](reports/Figure_guide.md) and [all 14 figures](figures/) in PDF, SVG and 360 dpi PNG.
- [Additional tests](reports/Additional_tests.md), [limitations and deviations](reports/Deviations.md), [source ledger](results/Source_ledger.csv) and [frozen plan](locks/plan.json).
- [Verification record](reports/Verification.md), [file hashes](Review_manifest.csv) and [review checks](check_review.py). Run `python -B check_review.py` from this directory with Python 3.9 or newer. It uses the standard library. The [notebook](notebooks/24E_Review.ipynb) uses pandas, NumPy, Pillow and IPython.

This review covers the 17 December 2026 run ending in 115949. It includes selected derived tables, the complete plots and the interactive review. The original workbooks, third-party source archives, full-resolution fields, production code, machine logs and clean-extraction replay packages remain in the local research archive. The source ledger uses portable identifiers. Some reports describe those local verification files.

The derived measurements and comparisons use [Kim et al., MJ1 initial charge](https://doi.org/10.17632/75dyz5mt6d.1), [Schmitt et al., external charge](https://doi.org/10.14459/2022mp1690455), [Kim, An and Choi, pulse relaxation](https://doi.org/10.17632/p5vbbytz3x.1) and [Xu et al., single-particle optics](https://doi.org/10.17863/CAM.89944) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Traces were aligned, resampled or aggregated for comparison. The MJ1 experiments and the 5.1532 Ah modeled cell have different capacity windows.

[Previous Checkpoint 24D review](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/62566a8c0de6a90dc310915777418fd17aad37c1/results/ml/Checkpoint24/Review_24D)
