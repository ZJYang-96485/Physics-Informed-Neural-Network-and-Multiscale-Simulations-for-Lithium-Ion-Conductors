# 24S tool guide

Use Python 3.10 or newer with the existing NumPy and SciPy environment. Always use `python -B` without optimization flags. Run commands from the extracted root after following WINDOWS.md. Tool outputs are console text or JSON unless explicitly indicated. Do not redirect a PowerShell JSON stream into a UTF-16 file for a UTF-8 consumer. The supervised runner handles its own binary-safe streams.

## What to run first

```powershell
$watch = @('--run',$run,'--token',$token,'--deadline',$deadline)
python -B .\tools\guarded_job.py @watch test_workflow
python -B .\tools\guarded_job.py @watch screen --review $q
python -B .\tools\guarded_job.py @watch remap --self-test
python -B .\tools\guarded_job.py @watch paired_ml --r $r
python -B .\tools\guarded_job.py @watch fields --self-test --q $q
python -B .\tools\guarded_job.py @watch sections --review $q
python -B .\tools\guarded_job.py @watch morphology --q $q --seed 240700
python -B .\tools\guarded_job.py @watch pulse24s --q $q --window original --refine
python -B .\tools\guarded_job.py @watch panel --plan
```

Check exit codes after each command. Use the live guard at admission and before writes. Supervise processes that can take more than 10 s. The examples describe individual jobs. The test suite uses generated mock outcomes for its 80 receipt tests. It creates a small self-contained mock directory under the admitted TEMP and removes only its own test fixtures.

## Reference checks

- `verify.py` first checks the extracted kit against its manifest and synthetic guard transitions. With `--q` and `--r` it also checks the two manifests against pinned hashes and verifies every listed file. Expected counts are 149 and 21, excluding each manifest itself. Reproduction uses exact historical bytes. Do not rewrite line endings or historical files.
- `screen.py` recomputes the 867-parent chemistry-grouped baseline. Reference MAEs for median, mean and ridge are about 0.4700, 0.5146 and 0.4901 eV. `remap.py --npy PATH` checks a verified 48³ float site-fraction array. It cannot infer units or chemistry.
- `paired_ml.py --r PATH` reproduces 256 prior grouped predictions. Historical voltage MAE is about 1.284 µV under the scalar correction. Peak-current-change error is about 2.178 points versus 2.004 for the constant control. Use `--schema` to see the optional standalone CSV format. With `--csv PATH`, leave all blind outcomes blank, record the prediction digest, then fill only blind outcomes and repeat with `--expect DIGEST`. Keep feature strings, code and environment identical. The supervised panel performs this procedure internally without requiring CSV conversion.
- `fields.py` checks the archived original z slice. The nearest-axis comparison gives a 20.78% vector difference at the same integrated 2.39886 fA. That is a constitutive comparison. Mesh discrepancies are separate. `restrict` handles registered nested volumes. `compare` reports signed component differences and angle coverage. `surface` integrates outward current and uses a fractional final face for exactly 5% of reacting area.
- `sections.py` produces the nine-site baseline. `morphology.py` gives uniform and weighted comparisons at two placements, three normals and pooled, with contact statistics. Development seed 240700 at −¼ pixel changes pooled Q90 from 0.550 to 0.702 µm, for an observed 0.707 µm. Its weighted axial Q90 values remain about 0.605, 0.838 and 0.844 µm. Only 693 site IDs remain visible. This exposed result motivated the control. The other seeds 240701–240703 are also development only.
- `pulse24s.py` imports the pinned 24Q pulse equations after byte checks. A process-local replacement of the cell assembly accepts arbitrary fixed 3D labels and is restored on exit. There are no edits to the source. The original window uses the archived grain rotation matrices, with one grain identity repeated over the two z layers. Compare all retained slices and currents to the 24Q reference at default settings. The 240 s rise should be about 3.168221 mV. Do not use the nearest-axis model as a reference for tensor convergence.

## Working with the particle solver

```powershell
python -B .\tools\guarded_job.py @watch pulse24s --q $q --window triple --history B --contact-nm 240 --refine
python -B .\tools\guarded_job.py @watch pulse24s --q $q --kind power --seed 240700 --ratio 1 --refine
python -B .\tools\guarded_job.py @watch pulse24s --q $q --kind power --seed 240700 --dt 0.25 --level 1
python -B .\tools\guarded_job.py @watch pulse24s --q $q --kind uniform --seed 240700 --phase 0.25 --refine
```

Use `--help` for all arguments. The primary drive uses the 24Q current per reference active volume. A uses 1, 0.25, 0.5 mA-equivalent steps lasting 90, 90, 60 s. B interchanges the first two steps. Particle currents scale with the patch solid volume. Current is interrupted at 240 s with 120 s recovery. Fields are in µmol m⁻² s⁻¹. Surface current is A/m² and outward is positive. The pulse solver keeps the 24Q global voltage origin and local kinetics, so use paired differences.

For selected detailed diagnostics, the function simulate returns both summary and in-memory field arrays. Use the arrays only for registered restriction, scalar reductions or one of the two representative histories. Plot common limits and signs, including flux reversal where present. For option `--level 3`, first estimate LU factor and face-response memory on the small triple window. Never feed a full 80³ parent into this dense-response patch tool.

## Panel and supervision

Follow WINDOWS.md to start `run_panel.py`. It creates a private local identity, lock and 80 digest-protected job receipts. Coarse and verification jobs each contain A and B. A verification job repeats the cheap pair and adds fine and half-step solves. One parent has eight integrations including repeats. Forty parents give 320 integrations if complete. They are conditional samples, not independent experiments.

Raw worker output is one JSON per job. Committed .rcpt files have a first-line SHA-256 and compact JSON payload. Read via `run_panel.read(folder,name)`. Never publish the private identity or volume token. The fit lock is an audit check, not external proof of when predictions were made. Check the independent case ledger and chronology too. Use `report.py --receipts PATH` for a fresh score check, with per-cohort field summaries and baseline errors. A missing arm blocks a full score. Report incomplete subsets as such and carry on with independent analyses.

For any other long tool, run the child with the Python helper `run_panel.supervise(command, inspect)` under the same coordinator, where inspect calls guard with the admitted directory, token and monotonic production deadline. It expects one JSON object, checks every 5 s, keeps the output in memory and stops the child on failure. For CSV/text tools pass as_text=True for UTF-8 capture with the same monitoring, bounded size and one writer. This is an implementation guide for Codex. The brief covers additional analysis outside the automated panel.
