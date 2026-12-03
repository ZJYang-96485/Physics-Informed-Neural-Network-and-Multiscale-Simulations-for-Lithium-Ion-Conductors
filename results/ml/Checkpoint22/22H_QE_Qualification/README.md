# Checkpoint 22H — qualification review and tomorrow's handoff

Start with the [executed notebook](Checkpoint22H_Review.ipynb), [executive report](Checkpoint22H_Executive_Report.md), and [eight final decisions](Checkpoint22H_Go_NoGo_Decision.md).

**CONDITIONAL.** Complete PP identities, static contents, licensing, curated-source linkage and a proposed QE protocol are documented. WSL2 executable/build/GPU/MPI/memory/storage evidence is pending at the user's request until tomorrow. No physical calculation or execution approval is granted.

The full public GPL UPFs are stored only in the ignored `local_upf_cache/`. `full_PP_identity_registry.csv` records exact full SHA256s and paths; prefix hashes are not used as identity. Two current same-name Si/O files differ from the pinned SSSP checksums. Exact canonical copies were recovered from a verified streamed archive. The archive itself and unrelated member payloads were not retained. Five policy rows contain four unique PP identity quartets; SSSP efficiency and precision share files and differ in cutoffs.

Reproduce **cached** analysis from the repository root:

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
.venv/bin/python results/ml/Checkpoint22/22H_QE_Qualification/audit_UPFs.py
.venv/bin/python results/ml/Checkpoint22/22H_QE_Qualification/compare_sets.py
.venv/bin/python results/ml/Checkpoint22/22H_QE_Qualification/integrate_wsl_diagnostics.py
.venv/bin/python results/ml/Checkpoint22/22H_QE_Qualification/build_review.py
.venv/bin/python results/ml/Checkpoint22/22H_QE_Qualification/build_review.py --execute
.venv/bin/python results/ml/Checkpoint22/22H_QE_Qualification/finalize.py
.venv/bin/python results/ml/Checkpoint22/22H_QE_Qualification/verify_checkpoint22h.py
.venv/bin/python results/ml/Checkpoint22/22H_QE_Qualification/finalize.py
```

No command above runs QE, an atomic test, a model or a physical simulation. The source-acquisition scripts are separate explicit network operations: `retrieve_evidence.py`, `acquire_catalogs.py`, `acquire_UPFs.py`, and `recover_SSSP_members.py`. They retrieve only the recorded public licensing/validation sources and specified PP files. Software and PP generation are never installed or executed. Cached source responses are reused. If an ignored payload is absent after a future checkout, restore the exact recorded bytes and verify hashes before auditing; do not substitute an updated same-name file. A controlled cache-recovery review is needed rather than bypassing the identity gate.

For tomorrow, copy the [collector](collect_wsl_diagnostics.py) into actual Ubuntu WSL2 and follow [the instructions](WSL_DIAGNOSTIC_INSTRUCTIONS.md). Return the complete `cp22h_wsl_diagnostics.json`; the printed summary is only initial triage and can leave build/library evidence pending. After returning the full JSON to this workspace:

```sh
.venv/bin/python results/ml/Checkpoint22/22H_QE_Qualification/integrate_wsl_diagnostics.py --diagnostic /actual/path/to/cp22h_wsl_diagnostics.json
```

Use the actual returned-file path. The importer updates the existing environment report/build manifest, preserves the input checksum, and reports missing or inconsistent evidence. It never evaluates commands from JSON, connects to another machine or grants physical execution. Refresh the review notebook and manifests using the cached-analysis commands after integration. The current source-bound frozen protocol proposal remains unchanged; any scientific protocol revision needs an explicit version.

The eight reports cover executive findings, environment verification, complete PP qualification, alternatives, Hubbard compatibility, resource estimates, proposed protocol and final decisions. Full-file source checks, static integrity and published validation are separate evidence levels. No exact per-file ghost-free or oxide/polaron/GPU-force certificate is invented. Header/SSSP cutoffs and theoretical basis terms are not achieved material convergence, measured VRAM or timing.

Reviewable reports, CSV/JSON registries, figures, notebook, scripts and manifests remain visible to Git. Runtime/font/kernel caches, UPF payloads and archives are ignored. `local_payload_provenance_manifest.csv` records ignored-file hashes without staging payloads. Previous checkpoints and current HEAD remain unchanged. No commit or push was made. Stop for review; tomorrow's environment evidence and a later explicit approval are required before a bounded 32-atom benchmark.
