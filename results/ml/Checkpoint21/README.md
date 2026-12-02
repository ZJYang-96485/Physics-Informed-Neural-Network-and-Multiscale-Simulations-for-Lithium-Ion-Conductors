# Checkpoint 21 — controlled migration-barrier research

Start with [the integrated notebook](Checkpoint21_Integrated_Analysis.ipynb) and [the executive report](Checkpoint21_Executive_Report.md). Results are exploratory; the project does not yet predict conductivity or select experimentally qualified cathodes.

- `Literature/`: six primary studies, pinned source-code audit, method/feature/validation comparisons and adaptations.
- `Data/`: 1681 verified DFT paths and paired BVSE preconditioners,867 parent crosswalks, feature definitions, geometry certificates,14525 known-parent BVSE input checks.
- `XGBoost/`: independent classical models, original and corrected diagnostics, native JSON XGBoost models, group-aware predictions and provenance.
- `IonPath_ALIGNN/`: frozen bulk representations, trainable readouts, virtual attention, synthetic ordered sensitivity, actual bounded BVSE-transfer/partial-layer pilots, and independent neural inference.
- `Hybrid/`: fold-local embedding fusion, inner-selected ensembles, and separate prospective acquisition/retrospective revalidation lists.
- `Tests/`: geometry, leakage, weight/metric replay, interfaces, notebook and preservation results.

The fresh-kernel notebook reads actual saved outcomes rather than rerunning expensive training. Read the individual scripts for exact commands. Main scripts run with `.venv/bin/python` from repository root; graph encoding and the partial-layer pilot use the read-only CP20B `IonPath_ALIGNN/.venv/bin/python`. The exact original DFT archive is preserved under `Data/sources/nebDFT2k.zip` with a verified alias to its former temporary path; only the BVSE 122 k archive was newly acquired. Both source ZIPs are ignored by Git while their SHA 256 values,URLs, processed CSVs, source registries and scientific supplements remain reviewable. No commit or push was made.

Independent interfaces:

```sh
.venv/bin/python results/ml/Checkpoint21/XGBoost/predictor_interface.py --task A --request results/ml/Checkpoint21/Tests/inference_request_A.json
.venv/bin/python results/ml/Checkpoint21/IonPath_ALIGNN/predictor_interface.py --task A --request results/ml/Checkpoint21/Tests/inference_request_A.json
```

Both require independently available ordered endpoints and an explicit mover. B/C also require a specified periodic edge; C requires a separately calculated corresponding BVSE range with explicit eV units. They reject target energies/forces/path images. Outputs are developmental estimates in eV, not calibrated uncertainty or material recommendations.

Frozen original protocols and v 1 results are preserved. Prefer classical `fit_lineage_v2.csv`/`training_partitions_v2.json`, corrected C top-removal v 2, and the separately documented radius-v 2 sensitivity. Failed initial integrity checks remain available with their corrections; they are not hidden.
