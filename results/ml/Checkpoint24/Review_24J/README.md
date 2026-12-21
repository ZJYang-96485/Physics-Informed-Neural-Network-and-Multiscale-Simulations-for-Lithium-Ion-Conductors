# 24J · How grain orientation and wall access change lithium transport

[One-page decision](START_HERE.pdf) · [Technical report](Technical_report.pdf) · [16 figures](figures/Contact_sheets.pdf) · [3D viewer](Explore_24J.html) · [Executed notebook](notebooks/Forward_review.ipynb) · [Measurement plan](Acquisition.pdf)

**Keep the fixed correction for the simulated concentration gap. Defer microstructure selection.** The correction improved predictions on all six natural networks and all six geometry-selected networks under both loading histories. The new interaction model missed its transfer criteria, and neither vector model reached the conservative 10% accuracy goal at 900 s.

[![Predicted and simulated changes in the effect of grain orientation upon opening the slot, with numerical allowances](figures/06_Paired_predictions.png)](figures/06_Paired_predictions.pdf)

## What transferred to new networks?

The gap is the solid mean lithium concentration minus the mean concentration on the fixed exterior. The interaction measures how much opening the internal wall changes the gap difference between orientation assignments F and R. Rb is the original loading history. M changes the early loading, restores the inventory at 800 s and then matches the subsequent forcing.

All entries are mean absolute errors at 900 s in mol/m³. Each network has equal weight. The two histories share the same networks.

| Cohort | History | Gap, direct | Gap, fixed slope | Interaction, direct | Interaction, fixed slope | Interaction, two features |
|---|---|---:|---:|---:|---:|---:|
| Natural | Rb | 97.80 | 25.14 | 15.55 | 11.53 | 8.00 |
| Natural | M | 98.69 | 24.02 | 15.11 | 11.24 | 7.70 |
| Sign challenge | Rb | 95.16 | 20.56 | 7.19 | 5.23 | 3.95 |
| Sign challenge | M | 95.45 | 20.29 | 6.83 | 4.99 | 3.74 |

The two-feature model lowered average interaction error. Against the slope it won on four and three natural networks and two and two selected networks. Five wins were required for each comparison. Its mean worst-case gain under mesh and time-step allowances was negative in all four comparisons. The [decision matrix](reports/Scope_matrix.md) lists the worst errors, signed biases and leave-one-network-out sensitivity.

**Which sign rule held up?** The challenge made the exterior and slot rules predict opposite signs. The exterior rule matched 5 of 5 resolved Rb signs and 4 of 4 resolved M signs. The slot rule missed each of them. The remaining signs were unresolved. This is a predictive association within the simulated family. [Opposing predictions](figures/07_Opposing_signs.pdf) · [Mechanism table](results/primary/Mechanism.csv) · [D48 order reversal and 192³ checks](figures/16_Refinement.pdf)

## Where does the loading history persist?

[![Signed Cartesian flux differences for D45R under blocked and open conditions and their contrast](figures/03_Signed_D45R.png)](figures/03_Signed_D45R.pdf)

Opening reduced the native RMS history difference by a median **31.10%** in the natural cohort and **30.50%** in the sign challenge. Variation inside coarse cells would leave about 16–17% median native error even with perfect cell means. The 10% goal for registered cell averages is a separate test. [Error limits](results/primary/Field_limits.csv) · [Signed field scores](results/primary/Field_summary.csv) · [Concentration sections](figures/02_Sections.pdf)

To rotate the particle, download [Explore_24J.html](Explore_24J.html) with GitHub’s **Download raw file** control and open it in a browser. The viewer runs offline. Select the loading clock, wall condition and Cartesian component. Choose **Section** for a face-on view.

## What can measurements establish?

- **Imaging.** For the original R assignment, the projected signal kept its sign through the tested ±25 nm shifts on six of six blocked cases and two of six open cases. These are simulated measurement requirements. An independent experiment still needs registered grain orientation, quantitative lithium response and measured wall access. [Per-particle precision](results/natural/Precision.csv) · [Measurement evidence](reports/Measurements.md)
- **Charging.** The 53 held records from [Jeong et al., Mendeley Data v1](https://doi.org/10.17632/npjy7vdgky.1) span 32 channel labels. Equal channel weighting reversed the small D1 voltage advantage. Verified cell serials and controller states were unavailable. [Taper overlays](figures/12_Measured_tapers.pdf) · [Channel sensitivity](results/Channel_sensitivity.csv) · [Data and attribution](reports/Measurements.md) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- **Separate reference cell.** The 5.1532 Ah model needs 3.6072 Ah for a 10–80% change. Its 10 A ceiling in 900 s is 2.5000 Ah. All seven simulated pairs showed a shorter time to 80% with wall access and a longer negative-potential warning. No plating event was measured. [Reference comparison](figures/14_Reference_warning.pdf)

## Audit and reproduction

The 480 primary states and 60 supplemental W states passed the final numerical tests. First-pass failures and all escalations remain in the [ledger](results/Escalated.csv). Finer 192³ checks narrowed the intervals on D47 and D51 without resolving their signs.

[Equations and physical inputs](reports/Methods.md) · [Protocol](protocol/plan.json) · [Forecast receipt](protocol/issued.json) · [Measurement receipt](protocol/cell_issue.json) · [Timing](reports/Execution.md) · [Review manifest](Review_manifest.csv) · [Previous checkpoint](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/07a6775f20055b1aa34cfb2572955f5f1e22c946/results/ml/Checkpoint24/Review_24I)

From this directory, run the following command with Python, NumPy 2 and pandas installed.

```text
python -I -B check_review.py
```

It verifies the manifest, reproduces all 24 paired forecasts, recomputes uncertainty-sensitive decisions and checks the 48 figure exports. It also recalculates the held-file scores and the signed response from the public tables. [Plotting scripts](scripts/) and [figure sources](figures/data/) accompany the exports. To regenerate them in a disposable copy, use Matplotlib, Pillow and Arial and run the scripts below.

```text
python -B scripts/views.py
python -B scripts/fig_science.py
python -B scripts/fig_cells.py
python -B scripts/refined.py
python -B scripts/viewer.py
```

The complete simulation archive, raw source files, workstation logs and large CPU replay bundle stay local. The [independent CPU replay transcript](results/Clean_replay.txt) records the native verification. The public receipts replace absolute dependency paths with aliases and retain the original hashes. The published job register omits local commands. Query strings have been removed from access logs.
