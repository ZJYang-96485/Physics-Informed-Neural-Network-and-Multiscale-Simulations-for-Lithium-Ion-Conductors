# Checkpoint 22F — review package

Start with [the executed notebook](Checkpoint22F_Review.ipynb), [executive report](Checkpoint22F_Executive_Report.md), and [ten gate decisions](Checkpoint22F_Go_NoGo_Decision.md). This folder contains evidence recovery and a future calculation specification. No models, predictions, physical calculations, messages, commits or pushes were executed.

Reproduce from the repository root with the recorded `.venv` and packages in `execution_environment.json`:

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
.venv/bin/python results/ml/Checkpoint22/22F_Provenance_and_Cathode_Qualification/reconcile_source_scope.py
.venv/bin/python results/ml/Checkpoint22/22F_Provenance_and_Cathode_Qualification/adjudicate_overlap.py
.venv/bin/python results/ml/Checkpoint22/22F_Provenance_and_Cathode_Qualification/qualify_records.py
.venv/bin/python results/ml/Checkpoint22/22F_Provenance_and_Cathode_Qualification/prepare_pilot.py
.venv/bin/python results/ml/Checkpoint22/22F_Provenance_and_Cathode_Qualification/build_review.py
.venv/bin/python results/ml/Checkpoint22/22F_Provenance_and_Cathode_Qualification/build_review.py --execute
.venv/bin/python results/ml/Checkpoint22/22F_Provenance_and_Cathode_Qualification/finalize.py
.venv/bin/python results/ml/Checkpoint22/22F_Provenance_and_Cathode_Qualification/verify_checkpoint22f.py
.venv/bin/python results/ml/Checkpoint22/22F_Provenance_and_Cathode_Qualification/finalize.py
```

The preserved `/tmp/checkpoint17_nebDFT2k.zip` is an existing temporary dependency, with exact hash/member checks in `pilot_input_manifest.csv`. If absent, preparation fails explicitly rather than downloading it. Earlier checkpoint mains are never called. `preservation.py` checks the current HEAD and byte hashes, not historical HEAD assertions. The fixed conditional policy cannot silently change on a rerun.

`retrieve_sources.py` defaults to dry-run; explicit `--fetch` uses recorded URLs and skips previously attempted requests. Genuine public failures are not repeatedly retried. `recover_deposit_header.py` is a separate bounded network operation and is **not** needed for a cached reproduction. Do not execute the downloaded upstream generation notebooks; they are inspected evidence and may generate jobs.

Source receipts distinguish original downloaded bytes, compiled metadata, inherited evidence and local audit paraphrases. `source_provenance_manifest.csv` and `input_provenance_manifest.csv` cover evidence and previous inputs; `artifact_provenance_manifest.csv` hashes every reviewable file except itself, excluding transient runtime/cache files. These exclusions avoid a circular self-hash. Final manifest verification can read and compare its listed SHA256s.

`.gitignore` retains supplemental review material: reports, CSVs, source documents, scripts, notebook, figures and manifests are visible to Git. Only runtime/kernel/font caches, bytecode and notebook checkpoints are ignored. No cleanup or modification of CP17–22E was performed.
