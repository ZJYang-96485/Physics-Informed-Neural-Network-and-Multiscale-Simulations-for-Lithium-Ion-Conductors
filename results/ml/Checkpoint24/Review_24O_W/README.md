# Checkpoint 24O · Does 3D lithium transport improve charging predictions?

**The simulated particle retained a memory of earlier current. The measured curves did not establish a reliable predictive gain from 3D transport.** The comparison uses one previously examined working electrode and four previously examined evaluation cells. Neither experiment has a measured assignment to the simulated grain network.

[Decisions](DECISION.md) · [Illustrated report](REPORT.md) · [Physics and equations](METHODS.md) · [Poster recommendation](POSTER_DECISION.md) · [Claim index](claims.csv)

| Question | Result | Evidence |
|---|---|---|
| Does 3D improve voltage under load? | On the last 12 pulses, the fitted coupled model achieved 3.214 mV MAE versus 3.289 mV for the selected area sphere. The 0.075 mV gain was inside the 0.106 mV sensitivity allowance. | [Pulse scores](scoring/final/errors.csv) · [Sensitivity](scoring/final/guards.csv) |
| Does it explain relaxation? | The prescribed calculation gave 0.488 mV of the measured 2.209 mV mean drop. After fitting, the curve improved slightly but the endpoint error increased by 0.034 mV versus the sphere. | [Measured recovery](scoring/FINDINGS.md) · [Simulated histories](physics/PAIRED.md) |
| Does the empirical filter predict 3C taper? | The extra gain reached zero. Charge error was 63.38 mAh versus 7.72 mAh for a same-rate mean. Excluding 3C from calibration increased the filter error to 82.85 mAh. | [Four-cell comparison](cell/diagnosis.md) · [Paired intervals](cell/scores/paired.csv) |

## Figures

![Four figures showing simulated surface current, loaded electrode voltage, recovery and MJ1 taper](figures/Contact.png)

| Figure | PDF | PNG | Editable SVG |
|---|---|---|---|
| 1 · Signed surface current and solid-side depletion | [PDF](figures/01_Surface.pdf) | [PNG](figures/01_Surface.png) | [SVG](figures/01_Surface.svg) |
| 2 · Charging voltage versus charge and time | [PDF](figures/02_Loaded.pdf) | [PNG](figures/02_Loaded.png) | [SVG](figures/02_Loaded.svg) |
| 3 · Measured recovery and simulated loading order | [PDF](figures/03_Recovery.pdf) | [PNG](figures/03_Recovery.png) | [SVG](figures/03_Recovery.svg) |
| 4 · Cell voltage, current and delivered charge | [PDF](figures/04_MJ1.pdf) | [PNG](figures/04_MJ1.png) | [SVG](figures/04_MJ1.svg) |

## Scope and verification

[24N Windows review](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/370ee6d271115c54f23745ca7139b3ac2d8cb161/results/ml/Checkpoint24/Review_24N_W) · [What changed](physics/bridge.csv) · [Experimental sources](sources.csv) · [Eligibility](scoring/ELIGIBILITY.md) · [Execution and limits](EXECUTION.md)

All admitted production runs finished before the 15-hour deadline. After a connection interruption, the final scoring, verification and reporting were completed separately. The new paired study lacks a 64³ refinement and a second simulated parent. Sensitivity bars in the particle and electrode results describe numerical and measurement scenarios. The full-cell intervals resample four complete cells.

Run `python -B replay.py` in this folder with the [recorded Python environment](environment.json) to verify the [review manifest](SHA256SUMS.txt), paired simulation tables, electrode summaries and whole-cell intervals. Preserve file bytes on checkout. The [verification record](verification.json) summarizes the separate native replay performed locally, which also checked two independent solver trajectories, 2,232 electrode score rows and both Cell 5 calibration regimes.

This branch contains the review subset, including plot coordinates and plotting scripts. Original workbooks, the full measured record, large arrays, private paths and run checkpoints remain local. [Reproduction notes](REPLAY.md) distinguish portable checks from procedures that require the full local bundle. File hashes in the source receipts describe the original computation. The GitHub manifest covers these publication copies.

**Next test.** Compare independent electrodes with indexed orientation, measured loading and matched wetted area under equal-charge histories. Freeze the model comparison before collecting the held-out results.
