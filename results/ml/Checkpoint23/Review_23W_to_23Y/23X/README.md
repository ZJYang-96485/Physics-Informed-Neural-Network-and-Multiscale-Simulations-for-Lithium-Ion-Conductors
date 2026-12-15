# 23X · Cell transfer and bounded uptake

[One-page decision](reports/START_HERE.pdf) · [Illustrated report](reports/Decision_and_figures.pdf) · [Results](reports/Results_and_audit.md) · [Methods and sources](reports/Methods_and_evidence.md) · [Executed notebook](notebooks/Review_23X.ipynb)

The revised solver passed the concentration and balance tests for all 36 reserved trajectories. Those bounds alone could not justify a map of the earliest flux. The [23Y study](../23Y/) checks startup directly. On the second NMC811 cell, a voltage-only Gaussian process tied interpolation on charge and trailed ridge on discharge.

[![Simulated flux on matched 3D particles](figures/03_Matched_3D.png)](figures/03_Matched_3D.gif)

[Open the animation](figures/03_Matched_3D.gif) · [Contact sheet](figures/Contact_sheet.pdf) · [Figure captions](reports/Figure_guide.md) · [Field dictionary](reports/Field_dictionary.md)

| Evidence | Files |
|---|---|
| Transfer across cells | [Cell scores](data/experimental_scores.csv) · [Predictions](data/observed_predictions.csv) |
| Numerical checks | [Step audit](data/every_step_audit.csv) · [Field changes](data/field_changes.csv) · [Comparisons](data/paired_design.csv) |
| Traceability | [Execution](reports/Execution_record.md) · [Original verification](bundle/Final_receipt.json) · [Tables](data/) · [Analysis source](scripts/) |

The [Chien measurements](https://zenodo.org/records/5569522) and [Xu optical data](https://doi.org/10.17863/CAM.89944) carry CC BY 4.0 terms. These results include transformed and summarized observations. The two optical studies in 23X and 23Y used different compositions and objects.

[All three checkpoints](../)

This review includes the original executed notebook and figures. The methods and run logs refer to the historical local campaign. Raw deposits, full ZIP archives, machine-specific setup and bulk solver histories remain local. Historical scripts document the analysis and may depend on the original tree. See the [review checks](../README.md) for the scope of this branch.
