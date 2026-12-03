# Checkpoint 22G — preparation and feasibility review

Start with the [executed notebook](Checkpoint22G_Review.ipynb), [executive report](Checkpoint22G_Executive_Report.md), and [ten final decisions](Checkpoint22G_Go_NoGo_Decision.md).

The user confirmed no authorized VASP/POTCAR/HPC allocation and explicitly withheld physical-calculation approval for an alternative engine. The existing QE 7.6 / WSL2 / RTX 5080 installation is user-reported and is not accessible from this macOS session. This checkpoint prepares geometry, magnetic seeds, literature, candidate PP metadata and acceptance specifications. It does not establish a converged electronic protocol or relax endpoints.

The nine reports cover the executive decision, phase/literature, environment/QE feasibility, primary benchmark plan, magnetic/polaron preparation, endpoint geometry, electronic consistency, NEB readiness and final decisions. `frozen_DFT_protocol.json` is a frozen **review specification**, with unknown selected settings explicitly null. `per_run_convergence_manifest.csv`, `energy_force_summary.csv`, `magnetic_polaron_state_comparison.csv` and `resource_usage.csv` have no physical-result rows.

Reproduce cached preparation from the repository root using the recorded environment:

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
.venv/bin/python results/ml/Checkpoint22/22G_Li2MnSiO4_Electronic_Qualification/prepare_structures.py
.venv/bin/python results/ml/Checkpoint22/22G_Li2MnSiO4_Electronic_Qualification/qualify_protocol.py
.venv/bin/python results/ml/Checkpoint22/22G_Li2MnSiO4_Electronic_Qualification/build_review.py
.venv/bin/python results/ml/Checkpoint22/22G_Li2MnSiO4_Electronic_Qualification/build_review.py --execute
.venv/bin/python results/ml/Checkpoint22/22G_Li2MnSiO4_Electronic_Qualification/finalize.py
.venv/bin/python results/ml/Checkpoint22/22G_Li2MnSiO4_Electronic_Qualification/verify_checkpoint22g.py
.venv/bin/python results/ml/Checkpoint22/22G_Li2MnSiO4_Electronic_Qualification/finalize.py
```

No command above runs DFT. Structure preparation reuses the existing CP21 source ZIP by exact hash, with `/tmp/checkpoint17_nebDFT2k.zip` only as an existing-cache fallback; it does not download it. `audit_environment.py` performs read-only system queries. `retrieve_sources.py` records and skips previously attempted targeted URLs. `recover_QE_PP_metadata.py` reads at most 16 KiB of each catalog-verified public UPF and saves only extracted metadata; it reuses cached metadata thereafter. Neither is needed for cached reproduction. No full UPF payload or run-ready VASP/QE deck/job script is included.

Official QE documentation is retained unchanged, with source URLs, version `qe-7.6`, Git blob SHA1s and local SHA256s. QE is distributed under GPLv2; upstream copyright/license terms apply. The copied documentation is inspected evidence and is never executed. Paper access failures remain documented; indexed primary methods and full-text evidence have different registry labels. Candidate prefix hashes must never be interpreted as full UPF hashes or approval.

Reviewable structures, CSVs, registries, figures, reports, notebook and provenance remain visible to Git. `.gitignore` excludes local runtime/cache and potential future bulky raw calculation/restart files and POTCAR payloads. No such physical outputs or licensed data were generated here. Exact paths and hashes would be required before accepting future raw outputs. No previous checkpoint was modified; no commit or push was made. Stop for review before any physical execution.
