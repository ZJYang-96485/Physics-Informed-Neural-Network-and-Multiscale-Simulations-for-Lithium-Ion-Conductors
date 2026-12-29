# 24M-I Mac | Does particle diffusion improve the taper forecast?

**Keep the area-only baseline.** Adding spherical diffusion reduced the timing error by 2.48 s on average at 3C. It increased taper-current error on all four historical LG MJ1 cells. None of the measured cells had a verified match to a simulated grain network.

[One-page decision](Decision.pdf) · [Charging errors](Charging.csv) · [Paired comparisons](Paired.csv) · [Simulated diffusion fits](Diffusion.csv)

## Charging after four minutes of observation

We predicted from 240 to 900 s using the known charging program and the measured prefix. The two physical controls shared one voltage offset estimated from the area-only model for each cell and rate. The table gives mean absolute errors at 3C.

| Model | Taper onset (s) | Added charge (mAh) | Taper current (A) |
|---|---:|---:|---:|
| Area only | 22.84 | 5.088 | 0.188 |
| Sphere, shared offset | 20.36 | 5.777 | 0.206 |
| Sphere, own offset | 21.85 | 5.096 | 0.196 |
| Empirical rate rule | 16.26 | 25.213 | 0.332 |
| Bounded ridge | 11.62 | 27.383 | 0.340 |
| Voltage residual | 64.13 | 101.304 | 1.176 |
| Electrical spectrum | 33.88 | 20.234 | 0.417 |

The shared-offset sphere increased taper-current error by **0.018 A** (paired 95% interval 0.012 to 0.027 A). Its added-charge error increased by 0.689 mAh on average (−2.463 to 3.842 mAh). With a separate offset, the sphere's late taper contributed +29.86 mAh while its faster decay contributed −32.70 mAh. Those errors nearly cancelled.

At 2.5C the shared-offset sphere reduced charge error and increased current error. Both paired intervals included zero. At 2C no cell reached taper by 900 s. All forecasts exceeded the training temperature range. The four cells were previously studied and repeated across rates. These comparisons are descriptive.

## What the cathode measurements can test

In the first complete [harvested cathode pulse](https://zenodo.org/records/15537295), voltage against lithium fell 4.00 mV across the interruption and another **7.44 mV in 120 s**. A fixed sphere predicted only 0.032 mV of the later drop. All 36 pulses came from one record. The [equilibrium data](https://zenodo.org/records/15537435) and [material prior](https://zenodo.org/records/15496570) share calibration inputs. Loading, initial lithium and reference stability remain uncertain.

No measured trajectory qualified for the D48 comparison. Under the [illustrative coating geometry](https://publications.rwth-aachen.de/record/963798/files/963798.pdf#page=8), the model covers about 5.11 A and 0.635 Ah. The 3C records demand 10.5 A and cross that charge bound by 218 s. These are model limits only.

On one **simulated** parent, opening the same internal wall raised fitted D/R² by 35.5% for texture F and 66.1% for texture R at fixed intrinsic transport. With an area-matched radius, apparent D instead changed by −5.9% and +15.3%. The radius convention can change the direction of the inferred effect. The next test needs a synchronized cathode potential and lithium distribution on a specimen with verified loading, orientation and wetted walls.

## How to read the tables

- **Charging.** Charge uses native counter differences. Taper starts at the first one-second voltage sample at or above 4.1995 V because controller flags were unavailable. Time-weighted current error includes predictions still in constant current. Blank entries indicate no applicable observed window or event. Signed errors are predicted minus measured.
- **Paired.** Gains equal comparator error minus sphere error. Positive values favor the sphere. Intervals use 10,000 paired whole-cell resamples with seed 240301.
- **Diffusion.** B and O denote blocked and wetted walls. We fit D/R² to simulated surface lag through 240 s and tested through 900 s without resetting. Profile bounds allow a 5% increase in fit RMS. They describe fit sensitivity. The numerical controllers agreed over 3,600 intervals. Validation against new Windows direct traces remains pending.
- **Provenance.** Derived from [Dain Kim et al., v1](https://doi.org/10.17632/75dyz5mt6d.1) and the linked Kuhn et al. records under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with new analysis of [24M-W](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/1755a13b3e46833e2b02b70e9df20db31e96c8a4/results/ml/Checkpoint24/Review_24M_W) and [24M-M](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/ae315587dfedc878ba1c3863c8db35e552f186fb/results/ml/Checkpoint24/Review_24M_M). A clean local replay reproduced 312 files byte-for-byte. This review contains only summary results.
