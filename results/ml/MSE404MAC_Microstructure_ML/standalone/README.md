# MSE 404 MAC | Individual figures and physics-informed modeling

**[Download the four W01 EBSD figures as individual PDFs](W01_individual_PDFs.zip)** · [View all EBSD examples and captions](EBSD/README.md) · [Download the full figure and report set](MSE404_MAC_PDFs.zip)

[Read the equations report](Physics_informed_transport.pdf) · [Edit the equations in Markdown](Physics_informed_transport.md) · [Read the figure captions](Figure_captions.md)

## From measured orientation to simulated lithium flux

| 1 | 2 | 3 | 4 |
|---|---|---|---|
| [Measured orientation](EBSD/W01/W01_01_Measured_orientation.pdf) | [Registered grains](EBSD/W01/W01_02_Registered_grains.pdf) | [Directional diffusivity](EBSD/W01/W01_03_Local_directional_diffusivity.pdf) | [Simulated lithium flux](EBSD/W01/W01_04_Simulated_lithium_flux.pdf) |

![The four stages for W01, W03 and W05, all from Site 5](EBSD/Preview.png)

W01 is the original example. W03 and W05 provide a within-specimen comparison. W03 illustrates why favorable local diffusion directions alone cannot predict the transport of a connected microstructure. The masked geometry is especially important because only one pixel in its narrowest column is part of a path across the map.

The measured orientations come from [Gott et al., Battery Imaging Library, Zenodo](https://doi.org/10.5281/zenodo.18037709), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [the library](https://www.batteryimaginglibrary.com), [the associated paper](https://doi.org/10.1039/D6DD00321D) and [the data and processing notes](EBSD/README.md). The project derived the segmentation, assigned diffusion tensors and calculated flux. These 2D examples were excluded from the 3D model benchmark.

## From synthetic microstructure to a tested model

**For a shorter report**, use Figs. 1, 3, 5 and 6 to show a physical mechanism, the calculated field, the contribution of each modeling step and the final prediction quality. Figure 9 explains why lower prediction error does not always change a design decision. Use the separate EBSD sequence to show how orientation measurements enter a related 2D model.

![Nine figures for the synthetic 3D study](Preview.png)

| Figure | PDF | Editable SVG | PNG at 600 dpi |
|---|---|---|---|
| 1. Grain arrangement | [PDF](figures/01_Grain_arrangement.pdf) | [SVG](figures/01_Grain_arrangement.svg) | [PNG](figures/01_Grain_arrangement.png) |
| 2. Finite elements | [PDF](figures/02_Finite_elements.pdf) | [SVG](figures/02_Finite_elements.svg) | [PNG](figures/02_Finite_elements.png) |
| 3. Concentration and flux | [PDF](figures/03_Concentration_and_flux.pdf) | [SVG](figures/03_Concentration_and_flux.svg) | [PNG](figures/03_Concentration_and_flux.png) |
| 4. Interface transport | [PDF](figures/04_Interface_transport.pdf) | [SVG](figures/04_Interface_transport.svg) | [PNG](figures/04_Interface_transport.png) |
| 5. Error correction | [PDF](figures/05_Error_correction.pdf) | [SVG](figures/05_Error_correction.svg) | [PNG](figures/05_Error_correction.png) |
| 6. Prediction accuracy | [PDF](figures/06_Prediction_accuracy.pdf) | [SVG](figures/06_Prediction_accuracy.svg) | [PNG](figures/06_Prediction_accuracy.png) |
| 7. Training budget | [PDF](figures/07_Training_budget.pdf) | [SVG](figures/07_Training_budget.svg) | [PNG](figures/07_Training_budget.png) |
| 8. Unfamiliar structures | [PDF](figures/08_Unfamiliar_structures.pdf) | [SVG](figures/08_Unfamiliar_structures.svg) | [PNG](figures/08_Unfamiliar_structures.png) |
| 9. Design ranking | [PDF](figures/09_Design_ranking.pdf) | [SVG](figures/09_Design_ranking.svg) | [PNG](figures/09_Design_ranking.png) |

## Reproduction

The plot scripts run offline. Keep this folder next to [the original benchmark tables](../data) in its parent directory. The data folder here adds the tensor fields, projection inputs, corrections and independent verification summaries. No full training archive or primary microscopy files are required to draw the figures.

From this directory, use Python 3.13 with NumPy, SciPy, pandas, Matplotlib 3.10 and Pillow. The report also uses ReportLab and pypdf with Windows Times New Roman and Arial. An optional first argument to the report script specifies another Python executable with Matplotlib installed.

```shell
python scripts/draw.py
python scripts/ebsd_maps.py
python scripts/report.py
python scripts/package.py
```

[Preview checks](scripts/preview.cjs) take a scratch directory as the first argument and use Chrome, Playwright and sharp. The PDF proofs were rendered separately with Poppler. The vector files retain axes, mathematical text and boundaries. EBSD samples remain discrete at their native or calculation grid resolution.

The optional [3D check](scripts/verify_physics.py) and [EBSD check](scripts/verify_ebsd.py) require the original scientific archive with Checkpoints 23C, 23D, 23E, 23H and 23I. They read the original artifacts and regenerate the small data extracts in this directory. [Fitting diagnostics](data/audit.json) and [EBSD checks](data/EBSD.json) document the numerical comparisons.
