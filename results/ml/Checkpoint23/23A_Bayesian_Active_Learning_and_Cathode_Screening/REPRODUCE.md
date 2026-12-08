# Reproduce Checkpoint 23A on the workstation

Run from this checkpoint directory inside `D:/Research/Cathode-Archive`. The scripts use relative Checkpoint22 paths and read historical inputs. Write only within this checkpoint. The verified dependencies are the D: portable ML environment for training and the existing Anaconda plus the D: review/PDF dependencies for local artifact generation.

## Replays and paired acquisitions

```powershell
$ML23 = 'D:/Research/BatteryCathode/envs/portable-ml/Scripts/python.exe'
$Review23 = 'C:/Users/Joe Yang/anaconda3/python.exe'
$env:PYTHONIOENCODING = 'utf-8'
& $ML23 -B scripts/run_transport.py
& $ML23 -B scripts/run_structural.py --replay-only
& $ML23 -B scripts/run_structural.py --fold 0
& $ML23 -B scripts/run_structural.py --fold 1
& $ML23 -B scripts/run_structural.py --fold 2
& $ML23 -B scripts/summarize.py
& $ML23 -B scripts/cost_retrain.py 0
& $ML23 -B scripts/cost_retrain.py 1
& $ML23 -B scripts/cost_retrain.py 2
& $ML23 -B scripts/cost_uncertainty.py
& $ML23 -B scripts/crystal_system_transfer.py
& $ML23 -B scripts/refine_transport.py
& $ML23 -B scripts/multifidelity.py
& $ML23 -B scripts/export_domains.py
```

The three main structural fold commands can run concurrently after the archived replay. They skip a case when its runtime marker exists because the run records are written before that marker. Transport skips a cell/seed when its metrics exist. Keep previous output revisions by moving the corresponding entire run directory to a new folder before changing seeds or config. Cost refits overwrite only their own exact-cost paths and should be rerun after the primary metrics are available. Original structural AIGINN artifacts are copied from the pinned Git blobs into this checkpoint.

## Public source curation and structure artifacts

The release files and supplements are already archived. To recover them when absent, run `& $ML23 -B scripts/acquire_datasets.py`. The broader read probes use Anaconda `requests` and include publisher endpoints that may be inaccessible. The Gemmi module is from the prior local review dependency export.

```powershell
$Q22 = Get-ChildItem ../../Checkpoint22 -Directory -Filter '22Q*' | Select-Object -First 1
$env:PYTHONPATH = Join-Path $Q22.FullName 'technical/review_dependencies'
& $Review23 -B scripts/qualify_lnmo.py
& $ML23 -B scripts/curate.py
& $ML23 -B scripts/predict_transport.py data/interface_requests.json --out data/interface_results.json
```

## Figures, executed review and final verification

```powershell
$env:MPLCONFIGDIR = Join-Path (Get-Location) 'technical/matplotlib'
$env:IPYTHONDIR = Join-Path (Get-Location) 'technical/ipython'
$env:JUPYTER_RUNTIME_DIR = Join-Path (Get-Location) 'technical/jupyter'
$env:PYTHONPATH = 'D:/Research/BatteryCathode/envs/cp22p-report-tools'
& $Review23 -B scripts/build_figures.py
& $Review23 -B scripts/qa_figures.py
& $Review23 -B scripts/build_review.py
Remove-Item Env:PYTHONPATH
& $ML23 -B scripts/execution_record.py
& $ML23 -B scripts/verify_checkpoint.py
```

The final verifier checks source hashes, acquisition outcomes, original split and prospective artifacts, manifests and notebook execution. It also runs the acquisition test suite. Review `technical/figure_page_checks.json` and both contact sheets after rendering.
