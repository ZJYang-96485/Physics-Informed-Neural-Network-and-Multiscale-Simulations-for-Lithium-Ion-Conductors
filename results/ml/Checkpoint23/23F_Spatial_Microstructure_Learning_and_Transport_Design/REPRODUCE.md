# Reproduce Checkpoint 23F

Extract the ZIP to a writable folder. The scientific results, input geometry example, selected fitted models, FE case cache, plans, and rendering inputs are included. The local workspace and archive paths in the historical handoff are used only when re-auditing Checkpoint 23E. See [verified package versions](reports/Runtime_and_Verification.json) and [dependency requirements](requirements.txt).

## Predict from geometry using the supplied example

The input NPZ contains an integer two- or three-dimensional grain raster and a 3-vector per grain. Label −1 is exterior. Nonnegative input labels refer to the corresponding rows of u. Orientations are unit vectors in sample coordinates. For axial classes these give the principal axis. The example is a normalized Cartesian face-drive geometry. It carries no target labels or simulated fields.

~~~powershell
python -B scripts/descriptors.py data/Descriptor_Example_Input.npz example.json --ratio 7.635204178867991 --beta .06 --axis 1
python -B scripts/spatial_gp.py models/GP_spatial_graph.npz example.json prediction.csv
~~~

The descriptor JSON includes the features, adjacency facet normals and areas, centroids, tensors and drive contacts. The GP CLI also accepts a CSV with all feature columns for its model and the input-derived energy bound F_upper. `lower` and `upper` retain the original calibration, which is scope-specific. Compare to the provided independent prediction row with case ID 9219f9598d154003f7. A general crystal tensor can be created with `DiffusionInput`, then passed with the raster and sample-frame axes into `extract`. The standalone graph interface is `GrainGraph.build(Geometry.build(grain)).network(k, axis, beta, fast)`. Lead with the constitutive assumptions when applying it to a new material.

## Regenerate qualified cases, models and figures

Run from the extraction root with the environment active. Pin BLAS threads before using Windows process workers. The case scripts use existing JSON records for resume. For a from-scratch solve, make a fresh copy of the bundle and use a new, empty runs/fe directory in that copy. Keep the included source NPZ file in sources. Original full data, model outputs and registered plans remain available as comparison references.

~~~powershell
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:MKL_NUM_THREADS='1'
python -B scripts/campaign.py Core --workers 4
python -B scripts/campaign.py Sensitivity --workers 4
python -B scripts/additional_checks.py
python -B scripts/robust_design.py
python -B scripts/robust_mesh_audit.py
python -B scripts/learn.py
python -B scripts/analyze.py
python -B scripts/statistical_audit.py
python -B scripts/figures.py
python -B scripts/verify_figures.py
python -B scripts/build_notebook.py
~~~

When rerunning the simulations without the cache, use the archived plans and compare numerical values tolerantly, since software and solver versions can change rounding. Cached cases do not reproduce original timings when rerun. The direct figure scripts use values stored in CSV and the selected original field files. The historical audit is optional and uses the archived tree through `python -B scripts/history_check.py` on the original Windows workstation. The portable workflow instead uses the preverified compact snapshot. The active case-registration JSONs contain split roles, meshes and model scope. All results here are numerical.
