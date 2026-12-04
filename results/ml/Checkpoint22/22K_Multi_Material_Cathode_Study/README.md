# Checkpoint 22K — multi-material cathode study

Start with [the executed review notebook](Checkpoint22K_Review.ipynb) and [executive report](Checkpoint22K_Executive_Report.md). The selected five are LMSO, LFP, LCO, olivine NaFePO4 and NVP. NVP has no local DFT path and remains an acquisition member. All earlier checkpoints remain frozen.

Key deliverables include the complete source-qualified candidate index, raw-archive recount, twelve-system discovery table, phase/framework tables, source-integrity findings, DOI bibliography and typed experimental evidence, five material reports, feature/validation audit, microstructure assessment, unweighted scorecard and roadmap. CSV/GZIP files retain source IDs and explicit evidence limits. Figures are supplied as PNG/SVG with captions; no payload archives, model copies or PP files are added.

From the repository root, use the existing environment:

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
.venv/bin/python results/ml/Checkpoint22/22K_Multi_Material_Cathode_Study/run_study.py
.venv/bin/python results/ml/Checkpoint22/22K_Multi_Material_Cathode_Study/build_review.py --execute
.venv/bin/python results/ml/Checkpoint22/22K_Multi_Material_Cathode_Study/finalize.py
.venv/bin/python results/ml/Checkpoint22/22K_Multi_Material_Cathode_Study/verify_study.py
.venv/bin/python results/ml/Checkpoint22/22K_Multi_Material_Cathode_Study/finalize.py
```

Stages verify their input/output hashes and resume completed work. Missing or changed prerequisites remain visible; no previous checkpoint main is executed. Literature curation is offline/reproducible and does not claim a refreshed search on rerun. Notebook execution needs local Jupyter IPC permission in restricted environments. Runtime caches are ignored; supplemental tables, source registries, copied endpoint structures and figure vectors remain reviewable.

This checkpoint computes static geometry and inventories only. StructureMatcher.fit is a crystallographic correspondence predicate, not statistical/model fitting. No model/encoder inference, DFT/NEB, phonon, MD/KMC, PDE/PFM solve, new dataset download, software installation, WSL configuration, commit or push occurs. Actual elapsed time, static-stage times, source limits, tests and byte-preservation checks are included. Stop for review.
