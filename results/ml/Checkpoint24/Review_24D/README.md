# Checkpoint 24D | Can particle openings shorten the time to 80% charge?

**The opening saved 26.5–56.7 seconds in eight matched simulations when the connected pore volume was preserved. All eight missed the 15-minute target.** The fastest open design reached **71.20%** state of charge from a 10% start. It needed another **0.453 Ah** and **270 seconds**. Its modeled temperature reached 75.6 °C by the deadline, outside the range supported by the electrolyte data.

[One-page brief](START_HERE.pdf) · [Group meeting slide](figures/12_Group_meeting.pdf) · [Evidence report](reports/Evidence.md) · [All 14 figures](figures/Contact_sheets.pdf) · [Equations and assumptions](reports/Methods.md)

[![The proposed particle opening, matched simulated charge curves and deadline gap](figures/12_Group_meeting.png)](figures/12_Group_meeting.pdf)

## Why the result changes with packing

Electrolyte on the walls of a 0.25 µm opening in a 4 µm NMC811 particle gives lithium a shorter path through the solid. Replacing the lost active material can also reduce the connected pore volume available to carry ions through the electrode. With the full modeled pore penalty, **all eight open cases reached the voltage limit earlier** than their intact controls. Without the penalty, all eight reached it later. The sign reversal is a model result. Only four pairs resolved both signs after numerical uncertainty.

[![Modeled transition between delayed and earlier current taper under a pore penalty](figures/09_Access_and_packing.png)](figures/09_Access_and_packing.pdf)

## What to review

| Question | Finding | Evidence |
| --- | --- | --- |
| Can the particle model predict a measured fast charge? | On four held MJ1 cells at three unseen rates, a simple rate extrapolation predicted the switch to voltage control more accurately, with 11.17 s mean absolute error versus 75.50 s. The particle model predicted taper current more accurately. These cells do not test the opening. | [Measured curves](reports/Experimental_evidence.md) · [Scores](results/MJ1_scores.csv) |
| Did machine learning improve design selection? | Across the two primary textures on four held synthetic networks, the ridge correction reduced directional conductance error from 0.0430 to 0.0133. It also falsely accepted two designs on the axial retention test. The coarse paired ratio classified all eight correctly. | [Prediction study](reports/Prediction.md) · [Retention screen](figures/13_Conductance_screen.pdf) |
| How reliable is the effect? | Time savings cleared the numerical bounds in eight pairs. Only one pair resolved an increase in charge at 900 s. Six initial 3D comparisons failed. Finer calculations qualified all 30 snapshots of one matched network. | [Matched bounds](results/Decision_intervals.csv) · [Field audit](reports/Fields.md) · [Numerical checks](reports/Numerics.md) |
| Does an opening enable 80% by 900 s? | Three pairs crossed only under an alternative electrolyte model while their controls missed. All three left the supported property range. No experiment confirms the target. | [Five verdicts](results/Verdicts.csv) · [Property limits](figures/07_Liquid_support.pdf) · [Current limits](figures/14_Rate_limit.pdf) |

**Next experiment.** Compare intact, blocked and wetted openings at matched measured usable capacity per area. Measure connected porosity and wetting on the same specimens, with synchronized current and temperature. [Study proposal](reports/Experiment.pdf) · [Sample size assumptions](results/Power.csv)

## Explore the fields

[![Lithium concentration and flux at three simulated electrode depths](figures/10_Local_fields.png)](figures/10_Local_fields.pdf)

[Download the offline viewer](https://raw.githubusercontent.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/review/checkpoint-24d/results/ml/Checkpoint24/Review_24D/Flux_viewer.html) and save it as `Flux_viewer.html`. Open the saved file in a browser to rotate the particle, move the cut plane and compare signed flux components. If the browser shows source text, use **Download raw file** on the [GitHub file page](Flux_viewer.html).

[Figure captions, PDF, SVG, PNG and plot data](reports/Figures.md) · [CT and orientation evidence](reports/Structure.md) · [Sources and attribution](reports/Sources.md) · [Frozen protocol](Protocol.md) · [Execution record](reports/Execution.md)

## Verify the review

Download this branch and run `python -B check_review.py` from `results/ml/Checkpoint24/Review_24D` with Python 3.9 or newer. The script checks the [SHA-256 manifest](Review_manifest.csv), local links and headline results using the Python standard library. It recalculates comparisons from the published tables. The full solver rerun was tested separately in the local archive using saved GPU responses.

This review covers the 16 December 2026 run ending in `164319`. The eight primary cases share four independent synthetic networks. The MJ1 measurements and M50-based simulations concern different cells. No design is recommended for physical operation. The local archive retains raw data, third-party papers, simulation workspaces, production scripts and the full reproduction package. The source records identify original inputs, including files outside this review. The review copies use portable references and environment labels. [Previous 24C review](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/b0964500546c005455ed0c0fc051d2bc12652476/results/ml/Checkpoint24/Review_24C).
