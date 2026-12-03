# Checkpoint22B physics feasibility

Start with [the executive report](Checkpoint22B_Executive_Report.md) or the executed [review notebook](Checkpoint22B_Physics_Feasibility.ipynb). Original inputs remain in CP17–22A;this folder contains only the bounded22B work. The new normalized pore study and separate atomic no-go are not a joined ML dataset.

Run from the repository root with the existing `.venv`,using `PYTHONDONTWRITEBYTECODE=1`,and one numeric thread for reproducible resource use:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/preflight.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/freeze_contracts.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/test_physics.py
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/pore_pilot.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/atomic_and_interfaces.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/run_existing_tests.py
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/summarize_results.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/write_reports.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/make_figures.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/test_integration.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/create_notebook.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/execute_notebook.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python results/ml/Checkpoint22/22B_Physics_Feasibility/finalize.py
```

`bounded_source_probe.py` is optional online verification for one same-condition CBD variant and at most2MiB of the existing EBSD source. The obtained variant and cached ZIP-directory metadata allow offline reruns. It never downloads the full EBSD archive. Source license/credit notice is retained;large inputs are referenced without duplication.

The notebook reads the completed calculation outputs and verifies consistency;it does not silently rerun69solves. `physics_protocol_v1.json` declares every ROI,BC,scenario,accuracy gate and time/unknown bound. One source volume is stored in z,y,x order;398nm comes from the source page,not TIFF display resolution. CSV output numbers retain numerical precision,but material conclusions must respect failed RVE and physical-input gates. Rejected cases remain visible.

No new packages are required: existing numpy,scipy,Pillow,pandas,threadpoolctl,matplotlib,ASE,pymatgen,nbformat/nbclient/ipykernel plus standard-library modules. Optional EBSD indexing dependencies are absent and were not installed. Jupyter execution may require localhost kernel socket permission;all caches stay in this checkpoint's ignored `runtime/` directory. No old notebook or source is edited. Figures are PNG/SVG with captions and source attribution.
