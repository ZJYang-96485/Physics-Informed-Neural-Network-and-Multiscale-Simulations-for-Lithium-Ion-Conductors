# Checkpoint 22C — Executive report

**NO-GO — Representative-volume qualification not achieved.** The unchanged CP22B finite-volume solver was used with a pre-registered eight-octant design. The largest uniform ROI is 126³ native voxels(50.148 µm per side); the nested schedule is 96³, 112³, 126³. The largest blocks cover 100.0% of the acquired image, but their separate reservoir-driven solves do not equal a full 252³ solve.

The study attempted 132 of 132 registered cases: 132 accepted, 0 rejected and 0 not attempted. Numerical validity, ROI-size convergence, spatial consistency, BC sensitivity and CBD sensitivity were evaluated separately. Computational acceptance does not by itself qualify a representative material coefficient.

## Largest-block directional distribution

These are descriptive responses of eight spatial blocks from **one** NMC532 1-UNCAL imaging source, omega = 0.01, impermeable AM/CBD and insulating transverse boundaries. All factors are dimensionless D_eff/D0. Mean values are not promoted coefficients.

| Direction | Mean | Median | SD | CV | Minimum | Maximum | Relative range | Accepted |
|---|---|---|---|---|---|---|---|---|
| z | 0.270 | 0.270 | 0.019 | 6.9% | 0.244 | 0.293 | 16.9% | 8/8 |
| y | 0.267 | 0.265 | 0.016 | 6.1% | 0.243 | 0.294 | 17.2% | 8/8 |
| x | 0.255 | 0.251 | 0.017 | 6.7% | 0.229 | 0.274 | 16.4% | 8/8 |

9 of 24 individual largest-size checks and 3 of 3 directional spatial checks fail the pre-registered 5% criterion. Paired BC and CBD differences remain explicitly conditioned on their boundaries/reconstruction; no omega-averaged preferred answer is constructed.

The acquired image is 100.296 µm through thickness versus 160 µm nominal coating thickness. Even a successful geometric RVE inside this image would not automatically establish whole-coating transport. Absolute electrolyte D0/conductivity, saturation and matched experimental response are unavailable.

The unchanged analytical tests passed; resource/acceptance tests, executed notebook, figures and provenance are supplied. Charged worker wall time is 1022.3 s against 1,800 s, including child startup/source reads. Peak recorded worker RSS is 0.69 GiB. Exact elapsed project time and final test counts are in `execution_summary.json`.

Checkpoint 22D should improve the existing atomic XGBoost/AIGINN models and their grouped generalization independently of the electrode RVE outcome. No models, atomic/MD/PFM simulations, new material populations, downloads, commits or pushes were performed. All prior CP17–22B artifacts remain unchanged. [Decision and next steps](Checkpoint 22C_Go_NoGo_Decision.md).
