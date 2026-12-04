# Checkpoint 22J — structural qualification

Read the [executed notebook](Checkpoint22J_Review.ipynb), [structural qualification report](Checkpoint22J_Structural_Qualification_Report.md), and [DFT readiness matrix](DFT_readiness_matrix.csv).

**Four pathways are qualified with limitations for further input preparation.** Their exact endpoint identities, atom correspondence and periodic displacements are verified. The four paths are distinct finite-cell geometric orbits; 0→16 and 0→18 are not duplicates despite nearly equal lengths. All endpoints remain unrelaxed, with no accepted defect minima, energies/forces or transition states for these missing paths.

The original 0→18 parent/supercell image discrepancy was resolved explicitly by the user in CP22I. CP22J retains that accepted resolution and documents the excluded 13.147 Å double translation. Vacancy and Li directions are opposite; the stored CP18 trajectories are inspected in reversed order to express the CP22I vacancy convention. No new images are generated or optimized.

Independent periodic distances agree with the previous endpoint values. New full-species symmetry/image and exact-integer winding audits reproduce the retained 0.01 Å network assumptions. Tighter symmetry tolerances alter orbit sizes and winding closure, so those priorities remain geometric hypotheses. Exact-reference coverage retains the 0→16/0→18 top tier; ideal archived-orbit expansion retains 0→25 as the third-direction link. No physical symmetry/rate reuse is approved.

Reproduce from the repository root with the existing environment:

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
.venv/bin/python results/ml/Checkpoint22/22J_Pathway_Structural_Qualification/audit_structures.py
.venv/bin/python results/ml/Checkpoint22/22J_Pathway_Structural_Qualification/audit_symmetry_priorities.py
.venv/bin/python results/ml/Checkpoint22/22J_Pathway_Structural_Qualification/qualify_paths.py
.venv/bin/python results/ml/Checkpoint22/22J_Pathway_Structural_Qualification/build_review.py
.venv/bin/python results/ml/Checkpoint22/22J_Pathway_Structural_Qualification/build_review.py --execute
.venv/bin/python results/ml/Checkpoint22/22J_Pathway_Structural_Qualification/finalize.py
.venv/bin/python results/ml/Checkpoint22/22J_Pathway_Structural_Qualification/verify_structures.py
.venv/bin/python results/ml/Checkpoint22/22J_Pathway_Structural_Qualification/finalize.py
```

These commands parse existing coordinates, compute static geometry, prepare review outputs and verify preservation. They never evaluate physical energies/forces or execute a model/optimizer/DFT/NEB/phonon/MD/KMC job. No previous checkpoint main is called. The review notebook only reads completed tables and figures. Eight endpoint JSONs are format copies of exact CP22I inputs; old source files remain read-only. Source hashes, the context inventory, execution record, tests and artifact manifest preserve provenance. Only runtime/kernel/font caches are ignored; supplemental tables, structures and figure sources remain reviewable.

No software installation, WSL2 configuration, model fitting/inference, fabricated mobility label, commit or push occurs. CP22H's archived environment qualification and separate user authorization still precede future physical calculations. Stop for review.
