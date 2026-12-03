# Checkpoint 22E review bundle

Open [the executed notebook](Checkpoint22E_Review.ipynb) or [the executive report](Checkpoint22E_Executive_Report.md). Ten reports, the source/admission/feature/role registries and three PNG/SVG figures document the audit. No model training, inference scores, new dataset download or physical simulation is included.

The strict external test population is empty. Numerical reconstruction, conditional source inputs and original labels remain available for review. The 93-path Li recovery list is a metadata-recovery shortlist, not a verified test set. Read the [decision report](Checkpoint22E_Go_NoGo_Decision.md) before using any output.

From the repository root, reproduce with the existing environment:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22E_External_DFT_Validation/run_checkpoint22e.py --run
```

The default invocation without `--run` is a dry run. `--verify-only` runs scientific tests and final preservation/provenance checks. Source files are read locally; the recorded bibliography queries can be repeated manually. No network dataset retrieval or model-fit stage exists. Notebook execution uses local IPC sockets, which may require a sandbox execution exception. Python/library versions are recorded in `execution_environment.json`.

`conditional_pre_target_features.csv` uses only the unrelaxed source endpoint branch. Target images, forces and energies occur only in reconstruction/integrity tables, never in an inference request. Initial-only composition/cell inputs and endpoint/edge-dependent inputs have separate registry requirements. Genuine frozen encoder vectors were not fabricated or extracted before admission. GP/RF fitted inference states were not present and no unauthorized replacement fit was made.

`retrospective_DFT_revalidation_queue.csv` may use known errors. `prospective_new_calculation_queue.csv` preserves a target-free geometric ordering. `minimum_mobility_calculation_queue.csv` is a dependency-ordered physical calculation specification; none of those jobs was run.

All previous checkpoint bytes are checked against a fresh baseline at HEAD `a3e67f8b5fa7ce976213623183a71eea762d7659`. The inherited, already documented CP19 notebook-output discrepancy is retained at its current bytes. Old checkpoint mains and their historical HEAD assertions are never called. New manifests contain SHA-256 checks; the output manifest excludes itself and the execution summary to avoid a circular checksum dependency. The execution summary hashes both manifests. Supplemental CSVs, figures, captions, reports, scripts and notebook remain reviewable; only temporary runtime caches/sockets and notebook/Python caches are ignored locally.

No commit or push. Stop for review.
