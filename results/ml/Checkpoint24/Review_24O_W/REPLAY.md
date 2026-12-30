# Checkpoint 24O • Windows review

Read [the three decisions](DECISION.md), [scientific report](REPORT.md), [methods](METHODS.md), [poster decision](POSTER_DECISION.md), [claim index](claims.csv) and [execution limits](EXECUTION.md). The four individual PDF figures and their [contact sheet](figures/Contact.png) are under figures. This review also includes editable SVGs and 350 dpi PNGs. The native replay requires the separate local reproduction bundle.

## One-command verification

Run from the root of this review directory or either extracted local ZIP with the Python installation matching [environment.json](environment.json). The portable check takes no native inputs. It verifies package and plan hashes, reconstructs the paired tables from original compressed receipts, tests scoring, rechecks every summary and paired gain, and checks censoring, charge accounting and bootstrap intervals.

~~~powershell
python -B replay.py
~~~

The reproduction ZIP additionally contains the completed transport arrays, nominal forecasts and 204 cell trajectories. Supply the three external locations below as PowerShell variables, then run one command from the extracted folder. Do not enable Python optimization. All replay outputs go to the console. The script inherits temporary paths and caps numerical libraries at one thread.

~~~powershell
python -B replay.py --legacy "$N24" --parquet "$Kuhn" --books "$Kim"
~~~

- `$N24` points to the verified 24N Windows `N_W` directory containing `solver`, `numerics`, `physical` and `SHA256SUMS.txt`. The manifest identity is in [lock.json](lock.json).
- `$Kuhn` points to the native 2327 `charge.parquet` with adjacent `charge.json`. [Input identity](electrode/ledger.json) · [Kuhn v1.0.0](https://zenodo.org/records/15537295)
- `$Kim` points to the directory holding `Cell1_Initial.xlsx` through `Cell8_Initial.xlsx`. [Source hashes](cell/forecast/inputs.csv) · [Kim v1](https://doi.org/10.17632/75dyz5mt6d.1)

The extended replay runs the production two-face test in memory and an independent D48 FB solution of A and B. It reconstructs the 36-pulse prediction payloads using the cached signed histories, independently integrates all native electrode scores, rereads Cell 5 and checks free 3C forecasts for both calibration regimes. The complete production queue is deliberately excluded from this command. The portable ZIP can audit scores without the large binary arrays. Use the reproduction ZIP for native verification.

## Recalculation and figures

The [monitored job list](jobs.csv) records script arguments, status, resource samples and source hashes. External locations are symbolic. The Windows-only machine coordinator files are archived separately in the reproduction bundle as reference source. Their original machine and deadline interlocks make them unsuitable for a fresh run. Use the portable replay above for verification. The underlying solver accepts the following positional arguments with `N24_ROOT` and `O24_RAW` set to the source locations. Give solver outputs a fresh, metered destination. Conditions and reservations in the assignment still apply.

~~~text
physics/legacy.py ARM DRIVE PLACEMENT GRID SUBSTEPS DEST
physics/run_particle.py synthetic DEST ARM LAW GRID PLACEMENT SUBSTEPS HISTORY PARENT STRICT
physics/run_particle.py measured DEST TAG ARM LAW GRID PLACEMENT PULSES
physics/reduce_o.py DEST [WORK_HOLDING_anchors_AND_syn]
physics/diagnostics.py PARQUET DEST
~~~

Use `FB FO RB RO`, integer placement indices 0 or 1, and the exact successful settings in jobs.csv. Production stored rolling states every six pulses and after pulse 2. A restart checks the setting, forcing, geometry and source identity. Completed signed scalar traces and event receipts suffice for forecast replay. Three surface snapshots are retained per displayed arm. In `physics/facets.npz` the facets columns are x, y, z in µm, area in m² and grain ID. Each arm and time array contains signed outward current in A m⁻² and depletion in mol m⁻³. In the solution arrays the event columns are pulse ID, read index, seconds from first zero, excess mV, concentration lag in mol m⁻³ and wet-face minimum and maximum current in A m⁻².

To regenerate the four main figures in a fresh output folder from either ZIP use the following two commands. A separate optional proof utility `figures/gallery.py` uses Pillow, pypdfium2 and Arial on Windows to make the contact sheet from adjacent PDFs.

~~~powershell
python -B figures/plates.py 123 figures_rebuilt pdf svg png
if ($LASTEXITCODE -ne 0) { throw "Figure generation failed" }
python -B figures/plot.py 4 figures_rebuilt pdf svg png
~~~

See [the electrode replay](electrode/FINAL.md), [scoring](scoring/METHODS.md) and [MJ1 procedure](cell/README.md) for the longer fit, sensitivity and bootstrap reproductions. The original inputs remain in their own caches and are excluded from both ZIPs. The extracted figures and compact derived coordinates retain the source attribution in [METHODS.md](METHODS.md).
