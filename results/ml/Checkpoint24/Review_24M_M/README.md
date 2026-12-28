# 24M-M | Does particle diffusion improve a four-minute charging forecast?

**Keep the area-only control for the next comparison.** On four previously studied LG MJ1 cells at 3C, a spherical diffusion model cut charge error from 25.22 to 5.10 mAh relative to the rate rule. Removing the particle concentration lag at the same active area gave 5.09 mAh and improved taper current on all four cells.

[Charging errors and signed contributions](Charging.csv) · [Paired improvements and 95% intervals](Paired.csv)

## What the forecast got right and wrong

The models used the known charging program and measurements through 240 s. They predicted the rest of the charge through 900 s. The table reports mean absolute errors over the four historical cell IDs.

| 3C forecast | Switch (s) | Added charge (mAh) | Taper current (A) |
|---|---:|---:|---:|
| Empirical rate rule | 16.26 | 25.22 | 0.332 |
| Joint timing and decay correction | 11.62 | 27.38 | 0.340 |
| Area only | 22.84 | 5.09 | 0.188 |
| Spherical diffusion | 21.85 | 5.10 | 0.196 |
| Legacy geometry proxy | 4.74 | 31.49 | 0.462 |

![Mean measured and predicted voltage, current, temperature and added charge at 3C. The shaded range covers twelve model scenarios.](figures/forecast.png)

**The sphere switched 21.85 s late on average.** Its late switch contributed +2.16 mAh while the control modes differed and +27.70 mAh from the time offset during shared taper. Comparing equal elapsed durations after each switch gave −32.70 mAh from faster predicted decay. Common constant-current and integration terms added 0.009 mAh, leaving a **−2.83 mAh signed bias**. This retrospective alignment uses the observed event only after scoring. The split depends on the alignment convention.

The joint correction improved switch timing relative to the rate rule while increasing both primary errors. All four corrections reached their fitted bounds at 3C. The legacy control approximates an intact isotropic geometry because the original physical coefficients were unavailable.

## How much evidence supports a transport effect?

At 3C, the sphere's paired improvement over area alone was **−0.008 mAh** [−0.931, +0.914] for charge and **−0.0080 A** [−0.0100, −0.0066] for taper current. At 2.5C both intervals included zero against both controls. At 2C all measured records were still under constant current at 900 s, so timing and taper scores are blank.

![Changes in mean voltage, current and added charge under particle, area and nuisance perturbations.](figures/sensitivity.png)

Changing diffusivity from half to twice its assumed value changed mean added charge by 1.46 mAh. Varying electrolyte polarization and relaxation together moved it by up to 51.75 mAh. The charge contrast between 20% more and 20% less wetted area changed from −5.37 mAh with individually estimated voltage offsets to +27.97 mAh with the sphere offset held fixed. The figure's planning screens add three historical standard errors to the largest absolute mean shift in twelve selected scenarios. They carry no detection probability.

**Transfer remains unverified.** All four 3C cases exceeded the 42.67 °C development maximum by the forecast origin. The solver represents one effective layer. No measured cell had an independently matched particle geometry. Freeze the offset policy and both comparators before testing a direct 3D response and an independent cohort.

## Scoring and provenance

- The first measurement at or above 4.1995 V serves as a switch proxy. Controller flags were unavailable. Taper MAE covers the observed constant-voltage window through 900 s, including any late prediction. Signed errors are prediction minus measurement.
- Paired gains equal comparator MAE minus sphere MAE. Percentile intervals use 10,000 paired resamples of four IDs with seed 240301 and a fixed fit. Repeated rates add no cells.
- The charging table counts temperature excursions and first-pass controller failures. The revised solver holds the current ceiling when the voltage target is briefly unreachable. The final forecasts covered 900 s. A local offline replay reproduced 148 files byte for byte.
- The charts and tables summarize [Dain Kim et al., v1](https://doi.org/10.17632/75dyz5mt6d.1), via [24E historical exports](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/4b856e8d9058ccc9d4c4c560007df656586cfbae/results/ml/Checkpoint24/Review_24E), and new 24M-M forecasts. [Kuhn et al.](https://zenodo.org/records/15496570) supplied material priors. Both datasets use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Figure footers identify the underlying local analysis tables.
