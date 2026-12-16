# NMC811 transport | Checkpoints 23Z, 24A and 24B

**Which particle should we test next?** Test the 0.25 µm slot alongside intact and sealed controls, and measure how much of the slot actually exchanges lithium. The narrow slot reduced time to remove the same lithium inventory by **13.11%** in the full-contact simulation. It retained **96.13% of axial conductance** and **96.71% of capacity**. The speed advantage was unresolved under weak exchange.

[Start with the 24B decision](24B/START_HERE.pdf) · [21-figure discussion atlas](24B/figures/Discussion_atlas.pdf) · [Measurement plan](24B/reports/Measurement_plan.md) · [All decision criteria](24B/results/Decision.csv)

| Trial | Question and result | Figures | Analysis |
|---|---|---|---|
| [23Z](23Z/) | Does wetting the same slot help? The accessible slot filled faster in all 45 matched simulations. Late concentration spread improved in 27, worsened in 12 and remained unresolved in six. | [11 figures](23Z/figures/23Z_Figure_Atlas.pdf) · [Movie](23Z/figures/23Z_Uptake.mp4) | [Decision](23Z/START_HERE.pdf) · [Notebook](23Z/notebooks/Review_23Z.ipynb) |
| [24A](24A/) | Does slot width change the ranking? The wide slot reached 80% of its own capacity first. At equal inserted inventory, the narrow slot won all nine original comparisons and saved 12.96% on average versus intact. | [15 figures](24A/figures/Team_atlas.pdf) · [Movie](24A/figures/24A_Equal_inventory.mp4) | [Decision](24A/START_HERE.pdf) · [Notebook](24A/notebooks/Review_24A.ipynb) |
| [24B](24B/) | Does the advantage survive extraction? On four held networks, mean savings for the narrow slot fell from 13.11% at full contact to 9.55% under finite supply. | [21 figures](24B/figures/Discussion_atlas.pdf) · [Movie](24B/figures/24B_Extraction.mp4) | [Decision](24B/START_HERE.pdf) · [Notebook](24B/notebooks/24B_Review.ipynb) |

[![Simulated extraction in intact, narrow-slot and wide-slot NMC811 particles at matched removed inventory](24B/figures/08_eq80_3D.png)](24B/figures/08_eq80_3D.pdf)

**Reading the figure.** Each simulated particle has released 80% of the intact particle's original lithium inventory. The elapsed times differ. Compare [the same particles at one time](24B/figures/10_sync_3D.pdf) to see how the choice of reference changes the interpretation. [Figure descriptions and sources](24B/reports/Figures.md)

## What the models establish

- **Prediction depends on the target.** On four held synthetic microstructures at 64³, the ridge correction reduced mean absolute error in dimensionless axial conductance from 0.00751 to 0.00068. It also helped on the finer 96³ grid. Coarse physics gave the smallest error for the time contrast on that grid. [Model comparison](24B/figures/21_Mesh_transfer.pdf) · [Methods and equations](24B/reports/Methods.md)
- **Design selection still needs controls.** The frozen search policies abstained on the 10% speed requirement. Testing the narrow control directly identified a feasible design under full contact. [Inverse test](24B/figures/15_Inverse_test.pdf) · [Selection rules](24B/reports/Design_rules.md)
- **The full-cell target remains open.** The experiments constrain individual components. No independent study measured the required orientation, contact and lithium response together on the same particles. No result here verifies 80% state of charge within 900 seconds for the project cell. [Evidence and exclusions](24B/reports/Experimental_evidence.md)

The three studies use different denominators. In 23Z each accessible slot is paired with a sealed slot of the same geometry. In 24A and 24B the common inventory is defined by the intact particle. Repeated settings and mesh refinements share parent networks. These comparisons cannot be pooled as independent experimental replicates.

## Using the review

Open a checkpoint folder for its figure index, methods, tables and offline viewer. For movies and interactive HTML use **Download raw file** on GitHub, then open the saved file locally. The relative links embedded in PDFs work best with the folder structure intact. Each figure is available as PDF, editable SVG and PNG.

This review contains original graphics, analysis reports, executed review notebooks and selected derived results. Private team links, raw experimental files, third-party source files, original kits, complete field archives and large TIFF masters stay local. References marked “local” identify items in the research archive. Original evidence terms and citations are documented with each study. This is a review package, with the full solver replay maintained separately.

Run `python check_review.py` from this folder with Python 3.9 or newer to check the distributed files against the [SHA-256 manifest](Review_Manifest.csv). The notebooks recalculate comparisons from included tables and use summaries for the field audits. File hashes for the original forecast locks were also checked in the research archive.

[Previous review, 23W through 23Y](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/3f45e97322d676d7095d195f7477f176f514e55d/results/ml/Checkpoint23/Review_23W_to_23Y)
