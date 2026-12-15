# 23Y · Experimental transfer and larger 3D microstructures

[One-page decision](reports/START_HERE.pdf) · [Illustrated report](reports/Decision_and_figures.pdf) · [Results and limits](reports/Results_and_audit.md) · [Equations and sources](reports/Methods_and_evidence.md) · [Executed notebook](notebooks/Review_23Y.ipynb)

Opening the internal slot shortened simulated time to 80% uptake in every tested network. The effect on concentration uniformity changed with size. A separate conductance study found five supported ranking reversals when normal resistance changed. The measured data do not yet establish an experimental ML benefit.

[![Matched simulated 3D flux at half uptake](figures/04_3D_flux.png)](figures/04_3D_flux.pdf)

| Evidence | Files |
|---|---|
| Measured observations | [Ledger and attribution](data/experimental_ledger.csv) · [Cell results](data/experimental_scores.csv) · [Optical test](data/observed_delay.csv) · [Follow-up after sign audit](data/optical_summary.csv) |
| Reliability | [Startup](data/large_startup.csv) · [Nominal and F03](data/resolution_pairs.csv) · [Primary steps](data/primary_step_checks.csv) |
| Design | [Paired rankings](data/margins.csv) · [64³ follow-up](data/second_margins.csv) · [Surface access](data/all_access_checks.csv) |
| ML | [Frozen forecasts](data/hold_forecasts.csv) · [Scores](data/prediction_scores.csv) · [Cost](data/active_cost.csv) |
| Field data | [Four final simulations](fields/) · [Dictionary and example](reports/Field_dictionary.md) · [Current checks](data/field_independent.csv) |
| Review | [Nine figures](figures/Contact_sheet.pdf) · [Captions and exports](reports/Figure_guide.md) · [Measurement request](reports/Data_request.md) |
| Verification | [Execution record](reports/Execution_record.md) · [Local receipt](bundle/Verification.json) · [Numerical and analysis code](scripts/) |

The public subset includes the three inputs for the selected CPU replays. Its [hash index](SHA256.json) covers this review folder. In a clean copy with byte-preserving checkout and the [review environment](requirements-review.txt), run `python -B scripts/cleancheck.py` from this folder. This optional check replays three numerical cases and verifies the supplied fields and prediction tables. The full campaign requires additional local dependencies.

[All three checkpoints](../)

This review includes the original executed notebook and figures. The methods and run logs refer to the historical local campaign. Raw deposits, full ZIP archives, machine-specific setup and bulk solver histories remain local. Historical scripts document the analysis and may depend on the original tree. See the [review checks](../README.md) for the scope of this branch.
