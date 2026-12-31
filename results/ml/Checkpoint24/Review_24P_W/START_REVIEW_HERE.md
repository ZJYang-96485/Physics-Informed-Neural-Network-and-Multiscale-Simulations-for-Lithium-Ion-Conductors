# Checkpoint 24P | Can voltage reveal a change in lithium transport?

**Start with the [decision](DECISION.md) or the [one-page PDF](DECISION.pdf).** The simulation gives different signs on different grain networks. The measured errors depend strongly on voltage reference and electrical calibration. The evidence does not identify a transferable microstructure benefit.

## Five figures for independent review

1. [Orientation, wetting, local flux and voltage detection](physics/orientation.pdf) shows why the terminal signal and local current are different quantities. [Mesh comparisons](physics/screen.csv.gz) · [Detection coordinates](detection/tables/coordinates.csv)
2. [Opposing grain contributions](physics/compensation.pdf) explains the sign reversal on D240416 through a post hoc decomposition. [Signed grain terms](physics/grains.csv)
3. [Electrode pulses](kuhn/diagnostic.pdf) shows the shared improvement and the failure on pulse 26. [Per-case scores](kuhn/case.csv.gz)
4. [Full-cell charging](mj1/diagnostics/mj1.pdf) shows how a voltage clamp can mask current error. [Recorded and predicted trajectories](mj1/scores/plot.csv.gz)
5. [Which training voltages change the ranking?](source/influence/influence.pdf) compares the flagged voltage segments with all six equally sized training omissions. [Matched records](source/mj1/README.md) · [Recalibration test](source/influence/README.md)

## Three paths through the evidence

| Review question | Start here | Strongest attempted falsification |
|---|---|---|
| Can the measurements support these targets? | [Provenance and hashes](DATA_PROVENANCE.csv) · [Integrity audit](EXPERIMENTAL_AUDIT.md) | [Instrument checks](raw/README.md) · [Counter differences and anomalies](mj1/FINDINGS.md) · [Electrode source chain](kuhn/SOURCE.md) |
| Can the simulation be reproduced without a fitted voltage trace? | [Physical results](PHYSICS_VALIDATION.md) · [Equations and array dictionary](physics/METHOD.md) | [Independent solver](physics/independent.py) · [Boundary-law comparison](physics/boundary_difference.csv.gz) · [Synthetic observation challenge](detection/README.md) |
| Could a model learn a measurement or protocol effect? | [Predictive tests](ML_VALIDATION.md) · [Limits](LIMITATIONS.md) | [Crossed training omissions](mj1/explore/README.md) · [Protocol split](kuhn/README.md) · [Source withdrawals](source_removals.csv) |

## Offline verification

With Python 3.11 or newer, NumPy 2 and compatible SciPy, open a terminal in this folder and run

~~~sh
python -B verify.py
~~~

The command checks digests, experimental excerpts, scores, calibration sensitivity, detection simulations and a fresh pair of signed 3D solves. It needs no local project paths or network access. [Reproduction instructions](REPRODUCE.md) distinguish compact checks from full external-data work. See also [locked design](PLAN.md), [execution record](EXECUTION.md), [poster decision](POSTER_DECISION.md) and [file checksums](SHA256SUMS.txt).

This is a local review release. Original data credit and adaptations are documented in the [audit](EXPERIMENTAL_AUDIT.md).
