# Checkpoint 22C — Larger-volume RVE qualification

Start with the executed [review notebook](Checkpoint22C_RVE_Qualification.ipynb), [executive report](Checkpoint22C_Executive_Report.md) and [decision](Checkpoint22C_Go_NoGo_Decision.md).

**NO-GO:** representative-volume qualification is not achieved. All 132 bounded pore-FVM calculations pass numerical acceptance, but 9/24 largest-size checks, all three spatial gates and all 24 CBD reconstruction pairs fail the frozen 5% rule. All 24 boundary-condition pairs pass. Largest-block spatial relative ranges remain 16.4–17.2%.

The eight 126³ blocks tile the acquired image. Their separate reservoir-driven solves are not a coupled full-image solve, and the blocks are not eight independent electrode specimens. Results are dimensionless pore factors, D_eff/D0, with impermeable AM/CBD. No absolute diffusivity, experimental conductivity or solid-state Li mobility is inferred. The image is 100.296 µm through thickness versus 160 µm nominal coating thickness.

## Contents and preservation

- Eight `Checkpoint22C_*.md` reports, six PNG/SVG figures and individual captions.
- Frozen `RVE_protocol_v1.json`, `roi_sampling_manifest.csv`, `case_manifest.csv`, source registry and resource estimates.
- All 132 attempts, numerical diagnostics, incremental resource log, grouped descriptive summaries and individual acceptance checks.
- Existing 22B analytical tests, independent saved-result integration tests and a completed-study resume verification.
- Executed notebook, environment/execution summaries, source/input/output hashes and final preservation verification.

All new work is confined to this folder. CP17–22B source/results are protected by a fresh baseline using actual HEAD `c1d9bc7147896fd9048f596aba6348920559482e`; historical manifest hashes are checked without calling obsolete HEAD assertions. The original 22B FVM solver is unchanged. Original TIFF files are reused in place, not copied. Small per-attempt JSONs and all review evidence remain visible to Git; only local caches/runtime and bytecode are ignored. No commit or push is performed.

## Offline reproduction

Use the existing repository `.venv` from the repository root. No packages or datasets need to be installed or downloaded. Set `PYTHONDONTWRITEBYTECODE=1`, `OPENBLAS_NUM_THREADS=1` and `OMP_NUM_THREADS=1` for these commands.

```sh
.venv/bin/python results/ml/Checkpoint22/22C_RVE_Qualification/preflight.py
.venv/bin/python results/ml/Checkpoint22/22C_RVE_Qualification/freeze_sampling.py
.venv/bin/python results/ml/Checkpoint22/22C_RVE_Qualification/run_analytical_tests.py
.venv/bin/python results/ml/Checkpoint22/22C_RVE_Qualification/run_study.py
.venv/bin/python results/ml/Checkpoint22/22C_RVE_Qualification/analyze_results.py
.venv/bin/python results/ml/Checkpoint22/22C_RVE_Qualification/test_qualification.py
.venv/bin/python results/ml/Checkpoint22/22C_RVE_Qualification/verify_resume.py
.venv/bin/python results/ml/Checkpoint22/22C_RVE_Qualification/write_reports.py
.venv/bin/python results/ml/Checkpoint22/22C_RVE_Qualification/make_figures.py
.venv/bin/python results/ml/Checkpoint22/22C_RVE_Qualification/build_notebook.py
.venv/bin/python results/ml/Checkpoint22/22C_RVE_Qualification/execute_notebook.py
.venv/bin/python results/ml/Checkpoint22/22C_RVE_Qualification/finalize.py
```

`run_study.py` is a no-op after the registered study completes. It skips saved accepted and failed attempts; it never selects locations based on results. Time charges persist across interruptions, with a conservative 90-second charge if interrupted elapsed time cannot be established. Only the two preselected octants receive optional segmentation stresses. A separate child process per case enforces the unchanged solver budget and live memory guard. Do not delete attempts/results to obtain a more favorable outcome.

Rebuilding the notebook overwrites only this checkpoint's review notebook; execute it afterward. Notebook execution may need permission for a localhost Jupyter socket. It reviews saved outputs and does not launch transport solves. `finalize.py` refreshes the new checkpoint's manifests after any regenerated artifacts; timestamps and rendered figure hashes may change on reproduction. Original frozen sampling hashes and prior-checkpoint inputs must remain unchanged.

## Source and interpretation

Existing [DOE/NLR Battery Microstructure Library](https://www.nlr.gov/transportation/battery-microstructure-library-data) NMC532 1-UNCAL omega = 0.01/0.99 reconstructions. Original notice is retained in `NLR_source_notice.txt`; both image hashes and the reused solver hash are frozen. The different binary pore-plus-CBD crop is not part of this population.

Physical context: [Usseglio-Viretta et al. (2018)](https://doi.org/10.1149/2.0731814jes), [Cooper et al. (2016)](https://doi.org/10.1016/j.softx.2016.09.002), and [Usseglio-Viretta et al. (2025)](https://doi.org/10.1149/1945-7111/adee50). Literature motivates distinctions between geometry, reconstruction and electrochemical representativity; it does not supply our transport labels or the project's 5% rule.

Retain local responses and reconstruction/segmentation sensitivity as scientific evidence. Add zero independent ML training rows. Next recommend verified through-thickness/independent-specimen imaging and matched physical transport validation. After review, 22D should improve the existing atomic XGBoost/AIGINN generalization independently of this RVE outcome. No 22D training is executed here.
