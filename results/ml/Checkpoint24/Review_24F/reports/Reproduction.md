# Checking the 24F review

The review covers the simulation and analysis run started on 17 December 2026 and completed on 18 December. The [run record](Runtime.md) includes the interrupted interval and the two active sessions. The public folder contains the derived evidence used for scientific review. Raw measurement archives, local environments, the full solver workspace, complete native fields, job logs and the raw replay bundle remain in the research archive.

## Recheck the results

1. Download the review folder with its directory structure intact. Use Python 3.11 or newer. Run `python -B check_review.py` in the folder. The script verifies the [manifest](../Review_manifest.csv), local links, forecast digests and scientific counts. It recomputes the charge balance, the cell comparison and errors by grain network from the individual results.
2. Open the [executed notebook](../notebooks/Review_24F.ipynb) in Jupyter or VS Code. The reader uses the standard library. Its first nine code cells reproduce the archived reader outputs. The adapted final cell compares two records of the local CPU replay and its saved transcript.
3. Use the [figure guide](Figure_guide.md) to locate the source tables and [plot arrays](../figures/data/). Files ending in .csv.gz are gzip-compressed tables. The .npz files contain numerical arrays readable with NumPy. Script names in the reports refer to the full local workspace.

The local [five-test replay](Replay.txt) checked a Schmitt charge record, a pulse, an inclined interface, a native 3D field and a held flux prediction. A fresh extraction reproduced the same output. [Replay record](../results/Replay_confirmation.json) · [Historical integrity at closeout](../results/postintegrity.json). A successful repeat verifies reproducibility. The 64³ replay field still fails the initial grid comparison.

The [locked plan](../protocol/locked_plan.json) records the original assignment fingerprint and eligibility criteria. The [electrochemical](../protocol/electrochem.json) and [spatial](../protocol/spatial.json) records bind the forecasts to their saved hashes. The [follow-up projection](../protocol/exploratory.json) was specified after inspecting results. The [public source ledger](../results/Evidence.csv) retains DOI records, exclusions and input hashes with workstation paths removed. Numeric source files with the same DOI can come from one study.

## Measurement sources and changes

These measurement datasets were released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Each link points to the source record and original author credits. The reported comparisons use aligned clocks, derived residuals, aggregated measurements, registered spatial subsets and model projections. The original authors did not produce these comparisons.

- Kim et al. [MJ1 initial charging](https://doi.org/10.17632/75dyz5mt6d.1) and Schmitt et al. [external charging records](https://doi.org/10.14459/2022mp1690455). The 3.5 Ah commercial cell and the modeled 5.1532 Ah cell use different capacity windows.
- Kim, An and Choi. [Pulse relaxation](https://doi.org/10.17632/p5vbbytz3x.1). The analysis groups repeated settings within 81 physical IDs.
- Kuhn et al. [Anode GITT](https://doi.org/10.5281/zenodo.15520724), [cathode GITT](https://doi.org/10.5281/zenodo.15537285), [anode impedance](https://doi.org/10.5281/zenodo.15520734) and [cathode impedance](https://doi.org/10.5281/zenodo.15537281). The component records share a measurement lineage.
- Xu et al. [Single-particle optical data](https://doi.org/10.17863/CAM.89944). The comparison uses a registered optical profile on one particle.
- Battery Imaging Library. [Native Site 5 EBSD](https://doi.org/10.5281/zenodo.18037709) and [processed maps](https://doi.org/10.5281/zenodo.18037703). Figure 6 uses an indexed 16 × 16 crop. The extrusion is synthetic.

See [parameter provenance](../results/Provenance.csv), [measurement methods](Methods.md) and [transport equations](Transport.md) for conventions, modeling assumptions and limitations.
