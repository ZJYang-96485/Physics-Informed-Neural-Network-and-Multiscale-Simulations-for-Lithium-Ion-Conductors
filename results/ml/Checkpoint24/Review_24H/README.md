# Checkpoint 24H | Does wall access weaken the effect of grain orientation?

**Opening an internal slot reduced the effect of texture on the outer-surface lithium gap in all six new simulated grain networks.** The effect survived both prescribed charge histories at 900 s. Only four networks showed a resolved reduction in the effect of texture on bulk concentration spread.

[One-page decision](START_HERE.pdf) · [Illustrated report](Technical_report.pdf) · [12 figures](figures/Contact_sheets.pdf) · [Executed notebook](notebooks/Forward_review.ipynb) · [Measurement plan](Acquisition.pdf)

[![Blocked and open texture effects on six synthetic grain networks and interactions for exterior lag and bulk concentration spread](figures/01_Texture_and_wall.png)](figures/01_Texture_and_wall.pdf)

## Matched predictions at 900 s

Each network supplies four simulations per history. Within each matched group the two orientation rules and two wall states share the same slotted solid, extraction history and inventory. Exterior lag is the mean solid concentration minus the mean surface concentration on the identical geometric exterior. The interaction subtracts the blocked texture effect from the open texture effect.

| Prescribed history | Mean interaction (mol m⁻³) | Coarse MAE (mol m⁻³) | Positive beyond numerical allowance |
|---|---:|---:|---:|
| Reference Rb | +185.30 | 19.83 | 6/6 |
| Front-loaded N2 | +165.98 | 17.04 | 6/6 |

Both histories use the **same six parents**. The 32³ graph overestimated all 12 magnitudes. Refining the four arms together raised qualified observations from 107 to 144 of 144. The supplementary N1 history qualified 72 of 72. The bars show summed numerical sensitivities. They do not estimate population confidence.

## What changes the interpretation?

- [Surface definition](figures/02_Surface_definition.pdf) — Counting the exchanging slot in the surface average raised the apparent mean Rb interaction from 185.3 to 349.0 mol m⁻³. The historical D21 and D23 sign reversals disappeared on the fixed exterior.
- [Spatial counterexample](figures/09_Signed_D29F.pdf) — D29 had a clear exterior response and an unresolved change in bulk concentration spread. Compare [D27](figures/08_Signed_D27F.pdf) and [the simulated sections](figures/12_Section.pdf).
- [Numerical checks](figures/04_Residuals.pdf) — Finer grids recovered 18 of 25 earlier failures. A separate projected-area exchange law passed all 25. The original failures remain recorded. [Contact study](figures/05_Patch.pdf) · [Junction checks](figures/06_Junction.pdf)
- [Experimental limits](reports/Measurements.md) — The 80 MJ1 files allow a conditional 10–300 s voltage-change replay. Unknown initial inventory precludes absolute validation. The earlier projected optical signal has the wrong sign at 35 min. A smaller lag cannot establish faster cell charging.

## Inspect and reproduce

[Physics and equations](reports/Methods.md) · [Figure guide](reports/Figure_guide.md) · [Scope](results/Scope_matrix.csv) · [Test counts](results/Register.csv) · [Parent scores](results/Decision.csv) · [Prediction errors](results/MAE.csv) · [Issued hashes](protocol/issued.json) · [Execution record](reports/Execution.md)

Run `python -B check_review.py` from this directory with Python 3.11 or later. It checks the [review manifest](Review_manifest.csv), verifies the exported forecasts, and recomputes sign decisions, numerical allowances, junction balances and conditional voltage errors. The [notebook](notebooks/Forward_review.ipynb) runs the same numerical checks. To redraw the 12 figures in a disposable copy, use NumPy, pandas, Matplotlib, Pillow and Arial.

~~~text
python -B scripts/fig_main.py
python -B scripts/fig_lab.py
python -B scripts/views.py
~~~

The [figure folder](figures/) includes PDF, editable SVG, 360 dpi PNG and [plot data](figures/data/). This review omits raw archives, native field volumes, workstation logs and the full production solver. The [public plan](protocol/review_plan.json) uses repository-relative historical source paths and omits local Git bookkeeping. The original [issue record](protocol/issued.json) preserves the local plan and solver hashes. Only exported inputs are verified by the public reader.

The conditional replay selects and transforms intervals from [Kim and Choi, Mendeley Data v2](https://doi.org/10.17632/h2y7mj4kt7.2). Earlier current comparisons use [MJ1 initial charge records](https://doi.org/10.17632/75dyz5mt6d.1), and the optical comparison uses [Xu et al.](https://doi.org/10.17863/CAM.89944). See [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [source decisions](results/Evidence.csv) and the [previous 24G review](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/277782ea26285ec158e5588da7a579aa9974448b/results/ml/Checkpoint24/Review_24G).
