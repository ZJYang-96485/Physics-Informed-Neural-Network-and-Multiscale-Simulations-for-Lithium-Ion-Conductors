# MSE 404 MAC | Machine learning for lithium transport

**[New individual figures and physics equations](standalone/README.md)** · [Four W01 EBSD PDFs](standalone/W01_individual_PDFs.zip) · [All EBSD windows](standalone/EBSD/README.md) · [Detailed report](standalone/Physics_informed_transport.pdf)

**Does a coarse physical calculation help a model predict transport in unfamiliar grain structures?** On 32 held-out simulated geometries, a Gaussian process (GP) corrected a systematic overestimate by coarse finite element modeling (FEM). That improved the predicted magnitude in 31 geometries. For deciding which orientation arrangement performed better, both methods correctly ranked 91 of 92 numerically resolved pairs.

[Read the methods and four figures together](MSE404MAC_ML_Methods_and_Figures.pdf) · [Editable methods with equations](Methodology.md) · [Report captions, takeaways and short captions](Figure_descriptions.md)

![Four original scientific figures showing grain arrangement, prediction, data efficiency and ranking](figures/Contact_sheet.png)

## Figure sequence

| Figure | Question | Main result | Files |
|---|---|---|---|
| 1 | Why does arrangement matter at fixed texture? | In one matched example, a slow band reduced directional transport eightfold. | [PDF](figures/01_Grain_arrangement.pdf) · [SVG](figures/01_Grain_arrangement.svg) · [PNG](figures/01_Grain_arrangement.png) |
| 2 | Can a GP correct the coarse solver? | Geometry-averaged log error fell from 0.0567 to 0.0183 dex. The input-only GP gave 0.1011 dex. | [PDF](figures/02_Transport_prediction.pdf) · [SVG](figures/02_Transport_prediction.svg) · [PNG](figures/02_Transport_prediction.png) |
| 3 | Does the improvement persist at matched solver budgets? | The assisted GP had lower mean error at all four budgets. Its largest gain over the input-only GP occurred on the combined test. | [PDF](figures/03_Generalization.pdf) · [SVG](figures/03_Generalization.svg) · [PNG](figures/03_Generalization.png) |
| 4 | Can the model select a better design? | Of 192 paired comparisons, 48 had identical inputs and 52 were numerical near ties. The assisted GP and coarse FEM missed the same resolved pair. | [PDF](figures/04_Design_decisions.pdf) · [SVG](figures/04_Design_decisions.svg) · [PNG](figures/04_Design_decisions.png) |

## Methodology in brief

We simulated directional transport in 104 three-dimensional polycrystals by varying the spatial arrangement of grain orientations, loading direction and grain-boundary transport. Coarse and higher-order solutions used the same grain maps. We split the data by geometry before fitting, so related responses always stayed together. A Gaussian process learned the discrepancy between the coarse calculation and a numerically qualified reference in log space. We used 60 geometries for model development, 12 for interval calibration and 32 for final testing. We evaluated predictive error, paired uncertainty, data efficiency and the ability to choose between orientation arrangements with a numerically distinguishable response.

This analysis uses the fixed development, calibration and test sets from Checkpoint 23I. Its target is a dimensionless, solid-state transport factor under steady loading. The results quantify agreement with a numerical reference. They do not validate a specific cathode composition or predict cell charging time. The 23W study used a different prediction target and was kept separate.

## Figure data and reproducibility

Run the following in this directory with Python 3.13, NumPy 2.1.3, pandas 2.2.3, Matplotlib 3.10.0 and Pillow 11.1.0. The figure script works offline. It regenerates all four 6.5-inch-wide plates as vector PDF, editable SVG and 600 dpi PNG, as well as the contact sheet and derived tables. It checks the paired bootstrap against the archived comparisons and verifies the decision counts.

```shell
python scripts/figures.py
```

[Example voxel map](data/example_voxels.csv) contains zero-based voxel coordinates, grain IDs and projected diffusivities. [Held-out responses](data/test_predictions.csv) contains transport factors, input hashes, prediction intervals and refinement changes. Directions 0 and 1 denote x and y. [Budget trials](data/learning_curve.csv) contain six orderings per budget and model. [Model scores](data/scores.csv) weight geometries equally. [Pair outcomes](data/orientation_pairs.csv) use connected minus interrupted and report descriptive counts. [Paired gains](data/paired_gains.csv) use the same geometry resamples for both methods.

[Archive extraction](scripts/extract.py) is an optional verification step for the original workstation with Checkpoints 23H and 23I and the project source tree. It refits both selected GPs, checks all 574 test predictions and interval endpoints, and reconstructs the example from its grain and tensor hashes. [Input fingerprints and verification](data/provenance.json) record the exact sources and fitted constants. The two refits reproduced archived predictions to within 3 × 10⁻¹⁶ in absolute transport factor. This folder includes the figure data and excludes the full training archive.

[Packet assembly](scripts/packet.py) uses Windows Arial and Times New Roman, ReportLab 4.4.9 and pypdf 6.21.4. Run `python scripts/packet.py` in an environment with those packages and Matplotlib, or supply a separate Matplotlib-enabled Python executable as the first argument. [Preview checks](scripts/preview.cjs) use Chrome, Playwright and sharp with a scratch directory supplied as the first argument.

The original plots use the project data throughout. The visual design draws on the coordinated microstructure views in [Müller et al., Fig. 8](https://doi.org/10.1038/s41467-021-26480-9) and the learning-curve comparisons in [Chen et al., Fig. 2](https://doi.org/10.1038/s43588-020-00002-x).
