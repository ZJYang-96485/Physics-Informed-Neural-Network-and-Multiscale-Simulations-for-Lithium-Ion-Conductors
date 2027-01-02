# Independent verification

From the unmodified review directory on a Windows D drive with the recorded Python, NumPy and SciPy environment, run

```powershell
python -B .\code\check_windows.py
```

The read-only launcher checks the Windows resources before and during its child. Keep the directory clean and preserve original file bytes. Tested with Python 3.13.5, NumPy 2.1.3, SciPy 1.15.3 and a single numerical thread. Plotting separately uses Matplotlib 3.10.0. `plan.json` records the environment, deadlines and inputs. `kit/docs/WINDOWS.md` describes the Windows guard for new work. Never target this review directory as a fresh run.

Expected output includes 83 receipts, eight repeated integrations and prediction digest `3a00b604ee9a7deae39ff5efb5671dd15ab624dbc5a2a5f6c9e70d8150313d9d`. Check the exit code. Exact byte verification covers file contents and membership, solver and kit manifests, plan, locks and held predictions. A fresh process regenerates the geometry fingerprints, the 24530100 A and B pair with the original coarse, repeated coarse, 25 nm and half-step solves, then compares event values and checks native balances. Event replay tolerates absolute 10⁻¹² and relative 10⁻⁹ differences. The draft replay recorded zero change. It also checks the saved DFT MAEs, field tables and paired calculations. Platform differences are reasons to investigate. Do not weaken the digest checks.

## Evidence and reconstruction

* The supplied `kit/` is unchanged. `seed24Q/` holds the small pinned input subset. `receipts/` contains 40 coarse jobs, 40 fine verification jobs, the primary and supplemental locks, and scores. Read the wire digest and JSON with `kit/tools/run_panel.py` function `read`. The private identity receipt and local controller containing drive paths are excluded. `code/instrument.py` adds diagnostics via `worker24.py` to the unmodified supervised runner. The volume key and private paths are unnecessary for scientific replay.
* `tables/ml_rows.csv` uses the kit's `blind` label for both held contexts. Read `context` or the explicit group in `ml_predictions.csv`. See `ml_metrics.csv`, `ml_ranges.csv` and `ml_timing.csv` for scores, ranges and timing. `data/report.json` is the supplied summary. Coefficients are in `receipts/additional.rcpt`.
* `tables/field_tests.csv` records all events. `mesh` and `step` refer to 50 vs 25 nm and 0.5 vs 0.25 s at 50 nm. `mesh23` and `step2` use the finer solutions projected to native support. `data/time_*` contains the additional native time-step tests. `field_solves.csv` retains audits. `post_local.csv` contains regional shares with overlapping masks. Only complete pairs enter `post_sensitivity.csv` and `post_compared.csv`.
* `FIGURES.md` identifies the two detailed histories. The other cases retain settings, seed or measured window, event summaries, convergence and numerical audit. Only one EBSD specimen is represented.

## Optional recalculation using historical sources

The following modules under `code/` emit stdout. Use a new admitted run directory with the original resource supervisor for long work. Q and R denote the original 24Q and 24R review roots, D the archive root. Their manifests and revisions are in `kit/inputs.json`. The compact solver inputs replace Q for pulse replay only.

| Module and arguments | Function |
|---|---|
| `exposure.py Q [roots...]` | Parent fingerprints and a bounded exposure search. Search results depend on the contents of those roots. |
| `site_map.py D Q` and `morph_check.py Q D seeds...` | Rebuild the measured map and ideal plus observation-stressed sections. Development 240700, then 24530000–007, 24530100–107, 24530200–207 in batches of up to four. |
| `path_screen.py Q D` and `atom_transfer.py D` | Reprocess the profile table, endpoints, identity registry and 23V fields. |
| `map_input.py D` and `integrity.py D Q` | Measured crop and nine-domain controls, morphology summaries and independent endpoint checks after the DFT and morphology outputs exist. |
| `extra_fields.py Q case history [ext]` | Names in `data/case_*` before the terminal history letter. P plus seed ends with m or p for placement. ext requests the finer-grid triple or P240700m A checks. |
| `temporal.py Q case` | Three time steps on two meshes for triple, P240700m or iso0. |
| `extended_panel.py Q receipts seed history` and `blocksolve.py Q receipts seed history` | Extra grid tests after both held splits. Original implementation through 24530103 A. Blocked implementation for 24530103 B and 24530104 A. |
| `reduce.py receipts ml`, `reduce.py receipts audit` and `reduce.py receipts test` | Reproduce scores, solution summaries and field comparisons as JSON with CSV strings. Timing varies. |
| `postmortem.py` and `interpret.py` | Paired refinement analysis, localization, feature contributions and placement sensitivity. |
| `plates.py 0 pdf`, `plates.py N png` and `export_svg.py N` | Base64 PDF, PNG or gzip-compressed editable SVG. N from 1 to 5. |

The full historical checks need 21 `IonPath_ALIGNN/encoder_requests_v1.json`, 22N `path_identity_registry.csv`, 22P `data/dft_endpoint_descriptors.csv`, 24Q `materials/profiles.csv.gz`, 23C registration, 23S measured channels and fields, and 23V trajectory and phase-field manifests with the referenced arrays including CI5 and the vacancy cell. The historical 24Q demonstration is `ebsd/demo.py` in that release. There are no runtime downloads. Check third-party reuse terms before public distribution.
