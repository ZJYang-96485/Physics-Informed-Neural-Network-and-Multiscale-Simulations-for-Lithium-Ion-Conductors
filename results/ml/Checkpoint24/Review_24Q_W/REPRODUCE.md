# Reproduce 24Q

The review is self-contained for numerical reanalysis, independent observation draws, selected slow solves and complete section simulations. It also includes checks that can only run against the original archives. Everything here ran on native Windows using CPU processes with one numerical thread each. No downloads, new electronic-structure calculations, GPU model or physical measurements are needed. [Versions](provenance/environment.json) were recorded at execution.

## Portable checks

Use an unmodified folder extracted somewhere new. Start in `Review_24Q_W`. Python 3.13.5, NumPy 2.1.3 and SciPy 1.15.3 are the tested versions. Use UTF-8 and keep assertions on. The portable verification routes are read-only. No Git checkout or computer-specific path is needed.

```powershell
$env:PYTHONUTF8 = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
python -B verify.py
```

- `python -B verify.py --hash-only` checks listed files and registered solver and observer hashes. The parser receipt restores the two exact pre-correction hashes in memory. SHA-256 pins bytes. It cannot independently timestamp the plan.
- Default verification additionally checks case membership, matching assignments, complete required grids, 1,515 arm audits, margins and algebra floors, geometric areas and identities, signed snapshots, voltage accounting, compact measurements, material joins, crystal means, EBSD reductions, the exact channel fault enumeration, all detector draws and the headline decision counts. It does not reintegrate every trajectory.
- `python -B verify.py --sample` adds all four D48 B/S × F/R arms under A on 32³, independent bath elimination for SF, the rotated-tensor demonstration and twelve same-normal half-mask cases. These runs take minutes. Independent elimination shares the geometry but uses different matrix construction and nonlinear equations.
- `python -B simulation/planes.py --case 48_SF_A_64_0_1_base` reconstructs the original full-resolution 240 s slice and sparse 360 s trace and compares them to the release. Substitute `240416_BR_A_64_0_1_base` for a repeated historical control.
- `python -B simulation/surface.py --case 240416_SF_A_64_0_1_base` regenerates the 240 s active current and concentration arrays. The default surface verifier independently integrates the stored arrays and reconstructs the kinetic law without a new time evolution.

### Any single arm or full block

An ID is `parent_maskTexture_history_n_placement_substeps_configuration`. For example `240419_PF_B_64_1_1_base` is the positive cap, F orientation, history B, nominal 64 grid, half-cell offset, one step per 0.5 s. `substeps=2` gives 0.25 s. A configuration can include an underscore. The first three segments of the schedule are followed by 120 s of open-circuit recovery. The stored event labeled 240 is still loaded. `zero` uses the identical bulk state one instant later.

```powershell
python -B simulation/location.py 240419_PF_B_64_1_1_base
python -B simulation/location.py 48_SF_A_32_0_1_base --independent
python -B simulation/assessment.py
python -B synthesis.py
```

To independently reintegrate any entire block, use its `finished` IDs in [blocks.json.gz](provenance/blocks.json.gz) in the same way, one at a time. For `cross_` entries remove that prefix and add `--independent`. Each run checks against the original event record. The complete set represents many hours of CPU time. For a reverse check of the stored tables run [assessment.py](simulation/assessment.py) directly. It recomputes the complete set of arm, coarse, endpoint, margin and location rows from [cases.json.gz](simulation/cases.json.gz). The 188 retained controls can also be recomputed with [location.py](simulation/location.py). [reproduction.json](simulation/reproduction.json) lists four repeated controls. Their event outputs replace redundant old rows. Historical control exterior currents come from total minus slot. The new per-region positive/negative fields exist on new arms only.

### Full EBSD replay from the package

Use a new output directory outside the review folder. Check available space and the original workstation guard before any new run there. For an offline copy use the following commands. Outputs are sparse. No full field histories are required.

```powershell
$fresh = Join-Path (Split-Path (Get-Location).Path -Parent) 'new_site5_replay'
python -B ebsd/campaign.py --out $fresh
python -B ebsd/halves.py --out $fresh
python -B ebsd/verify.py --against $fresh
python -B ebsd/verify_halves.py --against $fresh
```

The fresh route above compares the compact steady summary, the pulse evidence and stored fields. Add `--archive $archive` to the campaign command to check all five original 24F solution arrays in the same run. [Section details](ebsd/EBSD.md) list scripts for optional recalculations of the native source joins, tilt scenarios and demonstrations.

### Figures

Matplotlib 3.10.0 was used. The optional contact sheet uses pypdfium2 5.13.0 and Pillow 11.1.0. Give each target a fresh path outside this package. [Camera code](simulation/project.py) calculates an orthographic projection of the analytic outline and slot. Projected pixels inherit their actual mesh face values. Lighting applies only to categorical structure, never the scalar color scales. [Figure guide](RESULTS.md) explains the physical surfaces, x component sign and depth of each section.

```powershell
python -B simulation/visual.py ../new_24q_figures
python -B simulation/page.py ../new_24q_decision.pdf
python -B ebsd/figures.py ../new_24q_site5.pdf
python -B figures/overview.py ../new_24q_overview.png
python -B experiment/figure.py
```

The last command compares the generated bytes in memory on the matched software stack. Font rasterization, PDF byte ordering and library versions can affect figure bytes. The scientific checks operate on numbers. The one-page editorial summary is fixed to this release and redraws its comparison from the released margins.

## Original data checks

Use the local 24P release pinned to `48927dfea110fa1304e17f8770af935e157cba44` under `results/ml/Checkpoint24/Review_24P_W/`. [Source hashes](sources.json) identify the 18 required inputs, six historical plans and further scripts and tables. Preserve original bytes and line endings. The 24P directory contains the calibrated reference, prefixes, scored suffixes and development records used by [experimental replay](experiment/evidence.py). No raw MJ1 workbook or original Kuhn parquet is redistributed here.

```powershell
$p24 = Read-Host 'Existing 24P release directory'
$archive = Read-Host 'Existing Cathode-Archive root'
$bridge = Read-Host 'Extracted supplemental kit'
python -B verify.py --archive24p $p24
python -B materials/reconcile.py --archive $archive --p24 $p24 --bridge $bridge
python -B materials/native.py $archive
python -B ebsd/sources.py $archive
```

`--archive24p` verifies the original manifest, historical numerical rows and 240 comparator terms, and regenerates the pulse and cell diagnostics. [Experimental instructions](experiment/README.md) include the original raw-source extraction check via `experiment/extract.py` with the 2327 parquet and historical nominal NPZ. Rechecking the original cell workbook transformations requires the upstream archived 24P data provenance and extraction chain. Rechecking EBSD, grain labels and original energy tables requires the local Git blobs and archived numerical inputs listed in [materials/sources.csv](materials/sources.csv) and [ebsd/sources.json](ebsd/sources.json).

On the original workstation the input checks included `python -B kit/tools/verify.py`, `python -B kit/tools/review.py --review $p24 --pilot --detect` and `python -B $p24/verify.py --extended`. The [candidate search](simulation/exposure.py) takes the original user home, 24N review root, 24O run root, 24P release and this simulation folder as five arguments. It scans named methods and metadata files, then checks the prior catalog digest. Its result is confined to that historical catalog.

## Audit boundaries

The production scheduler ran bounded native processes and verified complete groups. [Job records](provenance/jobs.csv.gz) contain attempt times, sampled CPU and working memory, script hashes and exits. [Block records](provenance/blocks.json.gz) distinguish attempted IDs from deferred groups. The original scheduler, device-level volume identifiers, private paths, raw terminal logs, temporary fields and complete prior archives remain local. The portable scripts run the same scientific operations with explicit IDs. See [failure and storage record](FAILURES.md) and [replay scope](VERIFICATION.md).
