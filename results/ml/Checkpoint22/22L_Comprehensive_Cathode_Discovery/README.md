# Checkpoint22L — comprehensive cathode discovery

Start with [the executed review notebook](Checkpoint22L_Review.ipynb) and [executive report](Checkpoint22L_Executive_Report.md).

The study includes a reconstructed computational universe, 36 annotated candidate systems, 15 research members, 66 DOI-verified references, typed literature evidence, 67 audited frozen model bundles, 143 actual frozen predictions, input/domain/overlap and comparison audits, 15 material reports, 9 original UIUC figures, microstructure/RVE assessment, quarantine manifest and roadmap. Seven shortlisted systems plus one reserve control have actual predictions. GP has archived results but no retained posterior for new queries. No independent new external path validation is claimed.

From the repository root, using existing environments:

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
.venv/bin/python results/ml/Checkpoint22/22L_Comprehensive_Cathode_Discovery/run_study.py
.venv/bin/python results/ml/Checkpoint22/22L_Comprehensive_Cathode_Discovery/build_review.py --execute
.venv/bin/python results/ml/Checkpoint22/22L_Comprehensive_Cathode_Discovery/finalize.py
.venv/bin/python results/ml/Checkpoint22/22L_Comprehensive_Cathode_Discovery/verify_study.py
.venv/bin/python results/ml/Checkpoint22/22L_Comprehensive_Cathode_Discovery/finalize.py
```

The offline orchestrator resumes completed stages after input/output hashes are verified. It does not rerun network searches, install packages or execute earlier checkpoint mains. Public metadata and primary access audits are cached; `fetch_metadata.py --retry-failed` is an explicit optional network operation. It uses paced requests after 429 responses. Original-page 403 failures remain documented and are not bypassed. Existing isolated ALIGNN Python is used for frozen encoding; no dependency installation occurs. Review notebook execution needs local Jupyter IPC in restricted environments.

Data are separate in [harmonized/](harmonized/) with [a dictionary](harmonized_data_dictionary.csv). Main evidence links: [selection](Material_Selection_and_Sensitivity.md), [models](ML_Predictive_Screening.md), [literature](Literature_Enrichment_Report.md), [validation](Independent_Validation_and_Leakage.md), [microstructure](Microstructure_Integration_Assessment.md), [structural issues](NAMP_and_NVP_Structural_Status.md), [roadmap](Future_Model_Training_Roadmap.md). Source and artifact manifests, actual [execution time](execution_summary.json), [verification results](verification_tests.json) and [test details](verification_test_log.txt) accompany the deliverables. PNG/SVG figures retain source CSVs and captions. Endpoint requests and DOI metadata remain reviewable; transient encoder/publisher/Jupyter caches are ignored.

All historical datasets/models/protocols are read-only. This checkpoint performs frozen inference and deterministic geometry only: no new fits, hyperparameter optimization, physical simulations, software installation, commit or push. Stop for review.
