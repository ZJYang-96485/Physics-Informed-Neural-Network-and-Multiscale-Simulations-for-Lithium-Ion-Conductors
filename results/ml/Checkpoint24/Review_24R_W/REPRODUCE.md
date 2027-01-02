# Verify the review

Use this review branch with `Review_24R_W` and `Review_24Q_W` next to each other under `results/ml/Checkpoint24`. Run from the 24R directory with Python 3.10 or later. Preserve file bytes on checkout. The review reuses the original 24Q files without copying the archived arrays.

```powershell
python -B verify.py
```

The standard-library check verifies SHA-256 for this folder and all 149 listed 24Q files. It recomputes the paired scores, trained coefficients, leakage checks, predictions, timing ratios and EBSD discrepancy summaries. It independently checks the M50 charge bound and the consistency of the three archived grid rows. It does not reintegrate those cell trajectories.

For the case ledger and two traces use NumPy. The section and chemistry checks additionally use SciPy. Each script accepts an optional path to a separate byte-identical 24Q review as its first argument.

```powershell
python -B retention.py
python -B checks.py
```

For a separate copy of the technical figure use Matplotlib and a fresh output directory. The PNG preview is for local inspection.

```powershell
python -B plot.py ../new_24R_figure
```

[The original reproduction guide](../Review_24Q_W/REPRODUCE.md) describes the full numerical solver. For an optional independent reconstruction of the two archived examples run the following from the 24R folder in a fresh checkout with adequate disk, CPU and memory. The commands calculate and compare the signed plane and the sparse curve.

```powershell
python -B ../Review_24Q_W/simulation/planes.py --case 48_BF_A_64_0_1_base
python -B ../Review_24Q_W/simulation/planes.py --case 48_SF_A_64_0_1_base
```

## Sources and scope

- The publication base is [24Q at 34e0a78](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/34e0a78a895d91b573b60d5147d531b34d6bc1b8/results/ml/Checkpoint24/Review_24Q_W). Its [manifest](../Review_24Q_W/SHA256SUMS.txt) hashes to `ad6801d1818251c5d26fa122af03d38a70a9f518db57ec9d5dca04bbbe64e9e0`. The [material register](../Review_24Q_W/MATERIALS_AND_STRUCTURE.md) contains original DOIs, assumptions, data licensing and provenance. Credit for the Site 5 section goes to Gott et al., Battery Imaging Library, Zenodo 18037703 and 18037709, CC BY 4.0. The original [LiTraj notice](../Review_24Q_W/materials/LICENSE.LiTraj) remains with the archived profiles.
- The 24R Foundations assignment archive has SHA-256 `e5033cc37733e0e49e62295794144ecbdce1f0f9ae8c79c1a03e97d3e8d23603`. No private briefing or workstation paths are needed. The chemistry diagnostic holds all entries of a normalized composition together in one of five folds, seed 240901. Parent means have equal weight. A unit-penalty ridge uses elemental fractions and space group with a free intercept. No calculated energy enters the inputs.
- Virtual sections use the [fixed 24Q envelope](STARTS.md), 50 nm spacing, ±¼-pixel sampling shifts and 4-neighbor connectivity within slices. Count each connected profile with ≥12 pixels and use equivalent-circle diameter. Synthetic external edges remain visible in the surrounding field. The Site 5 measurement excludes field-truncated grains. Synthetic labels omit indexing losses, experimental orientation merging and instrument noise. No 3D reconstruction is identified by this check.
- [M50 rows](data/m50.csv) select the three 10 A, 10% initial SOC, unchanged-parameter runs with solver tolerance 3 × 10⁻⁷ from `24C_Electrochemical_Curves_and_Fast_Charging/run_20261216_064941/results/DFN_stress.csv`. The original file SHA-256 is `f68a5bc6fbcaffa63c0b694780b1aa72c1dba3a726d6239cd3dcdd73574af781`. Nominal 2C uses 5 Ah. The SOC window uses 5.153198326 Ah. Reintegrating requires the separate 24C solver environment. The limited phase-field and MD findings come from the archived 23V reports `Phase_Field_Evolution_and_Transport_Report.md` and `MD_Kinetic_Qualification_Report.md`.

## What ran

The original 15-hour campaign never passed the storage guard. No prospective test results, fresh 3D solutions or experimental comparisons were produced. After space was restored in a separate review session, the supplied kit integrity test and 24Q hash check passed. The screen, benchmark, four- and eight-neighbor section checks and 800-site trial reproduced the supplied printed values. The 24Q plane verifier checked eight stored slices and traces. The optional two full integrations above were not part of this review. The independent scripts here were tested with Windows Python 3.13.5, NumPy 2.1.3, SciPy 1.15.3 and Matplotlib 3.10.0.
