# 24I · Predicting lithium transport on new grain networks

[One-page review](START_HERE.pdf) · [Technical report](Technical_report.pdf) · [Twelve figures](figures/Contact_sheets.pdf) · [Offline 3D viewer](Explore_24I.html) · [Next measurements](Acquisition.pdf)

**Use the frozen correction for the simulated concentration gap within the tested domain. Keep inverse design on hold.** A 4 µm slotted solid with nine grains, grid-aligned mobility tensors and prescribed lithium loss is the domain. Twelve distinct simulated networks share the same outer shape. No experiment directly validated their internal transport fields.

[![Concentration prediction errors and sensitivity to numerical uncertainty on the primary and repeat networks](figures/02_Prediction.png)](figures/02_Prediction.pdf)

## What transferred

The gap is solid mean lithium concentration minus the area-weighted exterior surface concentration. For each network the same geometry was evaluated under two orientation assignments and two wall conditions. Rb is the reference history. M changes early loading and then matches Rb for the last 100 s. Each error below is in mol m⁻³ at 900 s. We weighted the six networks in each cohort equally.

| History and cohort | Coarse MAE | Corrected MAE | Wins | Mean minimum gain within numerical allowances |
|---|---:|---:|---:|---:|
| M, primary | 96.38 | 28.10 | 6/6 | +53.87 |
| M, repeat | 95.43 | 31.91 | 6/6 | +45.82 |
| Rb, primary | 95.04 | 28.93 | 6/6 | +51.32 |
| Rb, repeat | 94.71 | 33.13 | 6/6 | +43.53 |

The correction multiplies the 32³ prediction by 0.969643. The richer ridge model did not meet the criterion against this slope. The fitted coefficients, input features and both cohorts were frozen before new fine outcomes. [Scores](scored/by_history.csv) · [Each network](results/Parent_error.csv) · [Omit-one analysis](results/Leave_one_out.csv)

**Orientation and access.** The interaction is the change in the F minus R orientation contrast when internal walls are activated. On M, the slope reduced interaction MAE from 18.88 to 14.79 and from 16.44 to 10.67. Its mean minimum gains were −5.26 and −5.80. The improvement is inconclusive under numerical sensitivity. On D34 the contrast fell from +231.3 to +116.0, giving a resolved negative interaction of −115.3 ± 57.6. D37 and D41 were unresolved. Only 4/6 primary and 5/6 repeat networks showed a resolved positive interaction under both histories. The sign of a change and a reduction in magnitude answer distinct questions. [Wall contrasts](results/Wall.csv) · [Exploratory geometry check](results/Normal_test.csv)

**History.** At 900 s all 48 signed M minus Rb flux differences on 12 networks exceeded their numerical allowances, even after equal lithium inventory and 100 s of common forcing. The median remaining RMS difference was 38.8% of that at 800 s, with a 35.0–46.2% range. The concentration difference norm decreased for every pair. This is evidence for redistribution under the imposed histories. [Paired results](results/Persistence.csv) · [Regional data](results/Field_grid_sensitivity.csv.gz)

**Wall strength.** On the six primary networks, quarter-strength exchange on the full internal area produced 32.5–37.3% of the blocked-to-open gap change. All 24 curvature intervals were negative, with mean curvature −72.85 mol m⁻³. The rate multiplier carries no measured wetting interpretation. [Quarter exchange](results/Quarter.csv) · [Orientation contrast](results/Quarter_texture.csv)

[![History effects on the three signed components of simulated lithium flux in D33R](figures/10_Signed_D33R.png)](figures/10_Signed_D33R.pdf)

[Concentration sections](figures/04_Sections.pdf) · [History and decay](figures/05_Memory.pdf) · [D34 counterexample](figures/11_Signed_counterexample.pdf) · [Measured charging curves](figures/07_Fast_charge.pdf)

## What remains untested

On 35 held 3C protocol files from [Jeong, Mendeley Data, version 1](https://doi.org/10.17632/npjy7vdgky.1), the average of eight development traces beat a separately calibrated diffusion model on voltage MAE, 6.05 versus 14.18 mV at 10–900 s. The model reduced the error in the first observed taper time from 12.86 to 4.57 s on a 10 s clock. True initial SOC, intervening rest and cell temperature were unverified. These files do not demonstrate 35 independent specimens or validate the simulated particles. See the [measurement audit and data attribution](reports/Measurements.md) and [evidence ledger](results/Evidence.csv).

For the 5.153198326 Ah reference cell, a 10% to 80% SOC change requires 3.60724 Ah. At 10 A only 2.5000 Ah can be supplied in 900 s. The resulting ceiling is 58.51% SOC. All [21 archived simulated traces](results/Cell_qualification.csv) reached 80% after 1,312–1,366 s. This charge bound applies independently of the simulated grain arrangement.

The next falsifiable test requires a registered lithium measurement on a grain-indexed particle with measured internal-wall access, or a complete cell record with independently documented start, thermal state and controller history. The [acquisition specification](Acquisition.pdf) gives signal, alignment and timing requirements. The original 35 min optical sign conflict remains unresolved.

## Audit and replay

- [Scope](results/Scope_matrix.csv) · [Equations](reports/Methods.md) · [Parameter sources](results/Provenance.csv) · [Figure captions and data](reports/Figure_guide.md)
- [Run and storage](reports/Execution.md) · [Forecast receipt](protocol/issued.json) · [Experimental receipt](protocol/NCA_predictions.json) · [Coverage](results/Coverage.csv) · [Two exclusions](results/Exclusions.csv)
- [Executed notebook](notebooks/Forward_review.ipynb) · [Review checker](check_review.py) · [Manifest](Review_manifest.csv) · [Recorded local CPU replay](results/Clean_replay.txt)

### Open the interactive viewer

Open [Explore_24I.html](Explore_24I.html) on GitHub, choose **Download raw file** and open the downloaded file in a browser. The viewer works offline. It includes D33R at 800, 850 and 900 s and the D34F counterexample at 900 s. The [figures directory](figures/) contains vector PDFs, editable SVGs, 360 dpi PNGs and the plot data.

### Verify the published results

From the extracted Review_24I directory, use Python 3.11 or later, NumPy 2 and pandas with assertions enabled.

```text
python -B check_review.py
```

The checker verifies the manifest, regenerates the five score files from the issued forecasts and reference intervals, and checks the interaction, history, partial-exchange, measurement and charge calculations. It verifies all 36 figure exports. The notebook uses the same numerical checks. To redraw the figures and viewer, use a disposable copy with Matplotlib, Pillow and Arial.

```text
python -B scripts/fig_main.py
python -B scripts/fig_cell.py
python -B scripts/views.py
python -B scripts/viewer.py
```

This public review omits raw archives, native volumes, full solver dependencies and workstation logs. The local CPU reproduction archive is separate. Public receipts retain the original forecast seal and original record hashes, with workstation paths and Git metadata removed. Access tables omit temporary URLs, query parameters and raw error messages. The source screen omits abstracts. The numerical intervals describe sensitivity to mesh and time step.

[Previous 24H review](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/f7c88b9859bd95f56b6e86cc647b77e5c95eaee8/results/ml/Checkpoint24/Review_24H) · [Jeong 3C data](https://doi.org/10.17632/npjy7vdgky.1) · [Kim and Choi partial charges](https://doi.org/10.17632/h2y7mj4kt7.2) · [Xu optical data](https://doi.org/10.17863/CAM.89944) · [Data processing and attribution](reports/Measurements.md) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
