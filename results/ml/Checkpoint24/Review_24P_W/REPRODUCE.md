# Reproduce the compact review

Extract the release once into a writable directory or open its folder. Keep the directory structure, binary files and original line endings. From this directory, with Python 3.11 or newer, NumPy 2.x and SciPy installed, run

~~~sh
python -B verify.py
~~~

No network, GPU, Windows path, manuscript repository or original data is required by this command. Avoid `-O`, which disables assertions. [Recorded versions](environment.json) and [a pip environment specification](requirements.txt) are provided. To build an isolated environment, use `python -m pip install -r requirements.txt` in a fresh Python 3.12 or 3.13 environment. The package list includes optional drawing and Parquet libraries. Older interpreters and newer numerical libraries may change solver tolerances or produce different bytes. Verification of stored bytes is exact. Recreated floating-point quantities use numerical tests except where explicitly checking immutable input bytes or reruns within one environment.

## What the command checks

| Component | Work repeated | What is held fixed |
|---|---|---|
| Files | All listed SHA-256 values before and after verification, frozen plan digests | Hashes establish byte integrity relative to this copy. They cannot authenticate the laboratory. |
| Measurements | Instrument-to-structured excerpts, native electrode calculations on the five priority pulses, stored score aggregation and cell charge identities | Omitted intervals and previously calculated physical feature arrays |
| Cell models | Refit and forecast from compact development rows and prefixes, independent 37-mode checks, causal and omission tests | Cell assignment, development data and previously selected model forms |
| Simulation | Recompute all signed tables, sensitivities and marginal allocations. Solve D48 FB and RB under A at 32³, checking events and signed samples | Most fine grids are represented by reduced receipts. These are checked algebraically. |
| Observation study | Link the event levels back to simulations, rerun the blinded detector, null tests and all uncertainty scenarios | Specified noise distributions and previous calibration of the electrical null |
| Source removal | Recompute scores with each source branch present or absent | A missing measurement target remains unavailable. |

The final line begins with `PASS 24P`. A failed integrity assertion invalidates the replay. Preserve the original folder when investigating. The verifier uses subprocesses with the same interpreter, no shell-specific commands and single-threaded numerical libraries.

## Optional checks

~~~sh
python -B verify.py --quick
python -B verify.py --extended
python -B physics/experiment.py --case 240416_FB_coupled_64_0_1_A_0
python -B physics/grains.py 240416 B 1
python -B withdraw.py
~~~

Quick mode omits fresh solves, the full cell refit and both post hoc calibration tests. Extended mode solves all four A arms and independently reconstructs all four via bath elimination. The named simulation can take several minutes. Choose any key from [cases.json.gz](physics/cases.json.gz) for another resolution, history, kinetics setting or parameter variant. Each value contains the exact driver arguments, geometry digest, events and peak residuals. The primary key order is parent, arm, boundary, grid count, placement, steps per 0.5 s, history and strict flag. For a marginal replay, the final integer is a bit mask over the differing grains in ascending order. Zero gives R, all bits set gives F.

## When the original records are available

Supply the files listed in [DATA_PROVENANCE.csv](DATA_PROVENANCE.csv) without spreadsheet resaving or CSV conversion. Substitute actual locations for the uppercase argument names.

~~~sh
python -B source/prepare.py PARQUET
python -B raw/source.py PARQUET --csv ORIGINAL_CSV --nominal O24_ROOT/electrode/nominal.npz
python -B kuhn/native.py verify PARQUET O24_ROOT N24_ROOT
python -B mj1/verify.py --full --books DIRECTORY_WITH_INITIAL_XLSX
python -B source/mj1/verify.py --books DIRECTORY_WITH_INITIAL_XLSX
~~~

- Keep the structured metadata JSON next to the Parquet file, with the same stem. The first command reconstructs all 36 charge histories and compares anchor voltage and pre-pulse charge. The [publisher's flow](source/2327.flow) is provided unmodified under a shorter filename. Omit `--nominal` and its argument to compare the raw rows without the 24O score reweighting. The [CSV guide](raw/README.md) describes the supported original-source checks and the scope of the retained range data.
- The third command repeats all electrode stages from the native Parquet and the original **24O native reproduction bundle** plus the **24N review root**. These supply the prior solver features, causal forecast builder and locked calibration. Use the historical native directory with the electrode and physics subdirectories. The smaller [24O Git review](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/73eb0886b5e24b9bcbbda0f32a72e8782d4e0266/results/ml/Checkpoint24/Review_24O_W) is a reference for the earlier findings. Native archives are separate dependencies. Identity hashes appear in [the exposure record](exposure.json).
- The workbook directory must contain Cell1_Initial.xlsx through Cell8_Initial.xlsx. The original replay checks row joins, original member hashes, step clocks and calibration inputs. The last command compares [additional cell excerpts](source/mj1/README.md) to their original records. Unreleased clocks outside the extracts require those files. [Cell reproduction](mj1/README.md) explains how the development and evaluation tables are constructed.
- Rebuilding claims about long-term drift or proving between-run reliability requires new reference checks and independent measurements. No software replay supplies those missing observations.

## Redraw the review

Use a new output folder named `plots` for the two physical figures. The electrode script creates a separate new destination. Optional dependencies are Matplotlib and ReportLab for the one-page PDF. Source coordinates are in the matching tables or NPZ samples.

~~~sh
python -B -c "from pathlib import Path; Path('plots').mkdir()"
python -B physics/figure.py plots
python -B physics/compensation.py plots
python -B kuhn/figure.py --render plots/kuhn
python -B mj1/draw.py plots/mj1.pdf
python -B source/influence/plot.py plots/influence.pdf
python -B onepage.py plots/decision.pdf
~~~

These are local plot commands. Generated PDF metadata and plotting-library versions may change exported file hashes. Compare the numeric coordinates first.
