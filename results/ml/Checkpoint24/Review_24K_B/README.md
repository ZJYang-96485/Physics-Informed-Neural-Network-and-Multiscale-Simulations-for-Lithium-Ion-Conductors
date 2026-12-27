# 24K-B | Where does lithium flow after two different extraction histories?

**Keep the 64³ solver for screening. Defer microstructure selection.** Across four texture assignments in two new simulated grain networks, the median conservative whole-particle error fell from **20.21% to 11.54%**. No assignment cleared the strict 10% test both globally and near the slot.

[One-page brief](24K-B_Review.pdf) · [Illustrated report](reports/Findings.md) · [Equations and units](reports/Methods.md) · [All figures](figures/Contact_sheet.png) · [Executed analysis](Review.ipynb) · [Decision table](results/Decisions.csv)

**Explore the signed flow.** [Download the offline viewer](Explore.html) using GitHub's **Download raw file** button and open the saved HTML in Chrome or Edge. Switch between the wall-by-history interaction and the absolute open-wall flux, change the component and section, or inspect the error at a point. The file contains 27 D48F sections at 900 s.

![Signed interaction and absolute flux in a D48F section](figures/01_Flux.png)

The first row shows how admitting electrolyte to the same slot changes the effect of prior extraction. The second shows the actual simulated flux under the modified history and open wall. Each row compares the fine solution, direct coarse prediction and signed error. These are particle simulations. The separate experimental cell records have no paired microstructure.

## What passed?

| Test | Result |
|---|---|
| Signed prediction | The prospective 64³ conservative error was 11.17–12.46% globally and 10.09–14.64% near the slot. D112F near the slot was numerically unresolved. |
| Conservation | The direct solver passed all 39,048 production time steps. The independent checks detected a circulating current that satisfied mass balance but violated the local current law. |
| Frozen learning | On compatible blocks, median raw interaction error changed from 4.28% with linear interpolation to 4.22% with frozen transfer. Interface concentrations did not agree, so this correction failed physical qualification. |
| Hotspot location | Median overlap on the broad matched grain-boundary support was 66.16% with direct 64³ physics and 68.44% with centered gradients. On the smaller compatible subset a flat split beat frozen transfer on three of four prospective assignments. |

D48 is retrospective. D111 and D112 were locked together before either fine solution was opened. Each has two textures, so the four assignments represent only **two independent new networks**. D48 recovered the historical grid-dependent reversal. Its 160³ uncertainty interval includes zero. A smaller predicted concentration gap under prescribed extraction does not establish faster full-cell charging.

**Next test.** Couple a patch that crosses a grain sheet and the slot through shared interface potentials. Verify it against the unpartitioned solution and shifted partitions. Resolve mesh uncertainty and establish independent physical validation before ranking designs.

## Reproduce the comparisons

Run `python -B check_review.py` in this directory with Python 3.11+ and NumPy. It checks the manifest, recomputes the registered decisions, replays eight D48F comparisons from signed vectors, and checks the prospective and conservation counts. Run `python -B plot_review.py` with NumPy, pandas, Matplotlib and Pillow to regenerate the seven figures in `redrawn/`. The notebook uses the same local files.

[Verification scope and limitations](reports/Verification.md) · [Raw and conservative errors](results/Benchmark.csv) · [Model comparisons](results/Paired.csv) · [Reference failures](results/Failed_references.csv) · [Mesh sensitivity](results/Mesh_leverage.csv) · [SHA-256 manifest](SHA256SUMS.txt)

This review includes derived data and selected numerical witnesses. The full native states, solver environment and private workstation logs remain local.
