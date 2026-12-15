# NMC811 transport | Checkpoints 23W–23Y

**The strongest design result is the effect of electrolyte access.** An open internal slot reduced simulated time to 80% filling in all 27 networks. Mean reductions were 17.3%, 20.2% and 23.5% at bounding lengths of 4, 8 and 16 µm. The effect on late-stage concentration uniformity changed with size. Measured NMC811 data have yet to establish an ML advantage from adding microstructure.

[Start with the one-page decision](23Y/reports/START_HERE.pdf) · [Latest illustrated report](23Y/reports/Decision_and_figures.pdf) · [Recommended measurements](23Y/reports/Data_request.md)

| Trial | What changed | Illustrated report | Figure index | Notebook |
|---|---|---|---|---|
| [23W](23W/) | Orientation changed the ranking. The initial transient method failed the concentration bounds. | [4 figures](23W/reports/23W_Decision_and_Figures.pdf) | [Contact sheet](23W/figures/Contact_Sheet.pdf) | [23W](23W/notebooks/Checkpoint23W_Review.ipynb) |
| [23X](23X/) | All 36 reserved uptake histories passed after repair. A second electrochemical cell exposed limits in the voltage-only model. | [8 figures](23X/reports/Decision_and_figures.pdf) | [Contact sheet](23X/figures/Contact_sheet.pdf) | [23X](23X/notebooks/Review_23X.ipynb) |
| [23Y](23Y/) | The finer startup field passed. Tests on 657 loads separated the effects of resistance, size and access. | [9 figures](23Y/reports/Decision_and_figures.pdf) | [Contact sheet](23Y/figures/Contact_sheet.pdf) | [23Y](23Y/notebooks/Review_23Y.ipynb) |

[![Matched 4 and 8 micrometre particle simulations at half filling, showing the effect of an accessible slot on simulated lithium flux](23Y/figures/04_3D_flux.png)](23Y/figures/04_3D_flux.pdf)

**How to read the comparison.** Each pair shares the same geometry and orientations. The accessible slot exchanges ions with the bath. The sealed slot does not. Times differ because the panels show the same mean filling. Colors show dimensionless flux magnitude on a common scale. The lower arrows show the in-plane direction. [Field definitions](23Y/reports/Field_dictionary.md) · [Size and access results](23Y/figures/06_Size_and_access.pdf)

## Decisions for review

1. **Test access and uniformity together.** Opening the slot increased spread at 80% filling in eight of nine 4 µm scenarios and reduced it in eight of nine 16 µm scenarios. Slot width also scaled with box length. [Paired comparisons](23Y/data/all_access_checks.csv)
2. **Retain all three designs.** On the secondary 64³ conductance check, five of 24 reserved draws changed winner from V9548 to V9430 with increasing normal resistance. U12 had lower spread at 80% filling than V9548 at all three resistance levels on 20 draws. These are repeated orientation scenarios from a single bank. [Reversals](23Y/figures/09_Paired_reversals.pdf) · [Numerical margins](23Y/data/second_margins.csv)
3. **Keep ML claims tied to their target.** Ridge improved approximation of the numerical solver within the reserved orientation task. Neither learned correction transferred reliably to peak spread at 16 µm. The two-cell comparison in 23Y reuses the 23X cells. The optical sign test failed, and the adjusted comparison is exploratory. [Measured evidence](23Y/data/experimental_ledger.csv) · [Simulation scores](23Y/data/prediction_scores.csv)
4. **Defer absolute charging-time estimates.** Normal resistance remains uncalibrated. The next experiment needs registered orientations, a calibrated spatial signal and synchronized current on the same NMC811 particle. [Physical equations and sources](23Y/reports/Methods_and_evidence.md)

## Scope and checks

This review collects 21 scientific figures in individual PDF, PNG and SVG files, a [3D animation](23X/figures/03_Matched_3D.gif), the reports, derived tables, three executed notebooks and four selected 23Y simulated fields. The [23V study](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/f0ee872501f5a510f7071e58eae80337bd8da129/results/ml/Checkpoint23/23V_Coupled_Multiscale_Modeling_and_Robust_Inverse_Design) is the preceding design review.

The historical execution records refer to the original local campaigns. Their ZIP checksums describe the full local bundles. This branch contains review subsets and a [separate manifest](Review_Manifest.csv). Source credits and restrictions are in the individual methods reports. The branch excludes third-party raw deposits, pretrained weights, private task briefs and bulk solver histories.

Run `python -B check_review.py` from this folder for a read-only check with the Python standard library. Preserve original bytes when checking hashes. Each notebook can be opened with its existing outputs or run from its respective checkpoint folder using the scientific Python environment. The optional [23Y verification](23Y/) also refits the saved numerical forecasts and repeats three selected CPU solves.

