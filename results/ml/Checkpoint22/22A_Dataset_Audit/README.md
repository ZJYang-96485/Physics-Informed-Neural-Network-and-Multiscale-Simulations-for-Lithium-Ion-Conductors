# Checkpoint22A dataset audit

Start with [the executive report](Checkpoint22A_Executive_Report.md) or the executed [audit notebook](Checkpoint22A_Dataset_Audit.ipynb). The schema registers source-qualified observations and unresolved links; it is not a merged training matrix. Original arrays remain in their original files.

Offline reproduction from the repository root:

```sh
.venv/bin/python results/ml/Checkpoint22/22A_Dataset_Audit/repository_audit.py
.venv/bin/python results/ml/Checkpoint22/22A_Dataset_Audit/build_audit.py
.venv/bin/python results/ml/Checkpoint22/22A_Dataset_Audit/write_reports.py
.venv/bin/python results/ml/Checkpoint22/22A_Dataset_Audit/validate_schema.py
.venv/bin/python results/ml/Checkpoint22/22A_Dataset_Audit/create_notebook.py
.venv/bin/python results/ml/Checkpoint22/22A_Dataset_Audit/execute_notebook.py
.venv/bin/python results/ml/Checkpoint22/22A_Dataset_Audit/finalize_audit.py
```

`acquire_metadata.py` is optional online acquisition, limited to metadata and three small representatives; existing original files are reused. It does not retrieve full EBSD or imaging libraries. Original successful responses, DOI metadata and source notices are in `sources/`; `metadata_acquisition_manifest.json` records successes/failures and bounds. Source MD5s and local SHA256s are both retained when available. The reports distinguish file verification from inferred scientific accuracy.

SQLite foreign keys are enabled by the supplied scripts; other clients must also execute `PRAGMA foreign_keys=ON`. Query `record_contexts` for provenance and missing context, and use `transport_labels.quantity`/`fidelity` before comparing values. Crosswalks never pool labels; only separately verified paired-source paths can be used as lower-fidelity inputs. CSV exports use blank fields for SQL NULL. `grain_records` and `particle_samples` intentionally have headers only.

No added packages, model fitting, physical simulations or old notebook changes are required. Python dependencies come from the existing repository `.venv`: pandas,numpy,BeautifulSoup,Pillow,pyarrow,matplotlib,nbformat,nbclient,ipykernel,requests; SQLite/hashlib/unittest are standard library. macOS `bsdtar` lists the small7z representative without extracting it. Jupyter execution requires a local kernel socket. All runtime caches stay inside this checkpoint.

Tests and final source/output hashes are in `integrity_test_results.json`, `data_provenance_manifest.csv` and `execution_summary.json`. The provenance manifest excludes itself,execution_summary and transient runtimes to avoid recursive hashes. Earlier checkpoints are checked against `preservation_baseline_v1.json`. Do not commit/push or proceed to22B without review.
