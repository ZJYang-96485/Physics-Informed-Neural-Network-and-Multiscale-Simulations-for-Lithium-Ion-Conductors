# Checkpoint 22A — Executive report

**Decision: proceed to a bounded Checkpoint 22B physics-feasibility study; do not begin an integrated multiscale ML model.** The repository has useful atomic-scale supervision and a verified electrode-geometry starting point, but **zero newly verified atomic–particle–electrode transport tuples**. No model or physical simulation was run in this checkpoint.

## What the audit established

| Evidence | Verified scope | Practical meaning |
|---|---:|---|
| LiTraj DFT | 1,681 paths; 867 material IDs; 826 coordinate blocking groups | Useful source-domain energy-range prediction; not automatically cathodes or mobility labels |
| Current literature cathode cohort | 61 paths: 28 Li, 33 Na; 23 framework groups, 12 papers, 4 conservative components | Small effective sample size; preserve exploratory status |
| BVSE known-parent audit | 14,525 checked source frames on known parents | Reuse representation evidence; not 14,525 complete optimized paths |
| Experimental conductivity inventory | 906 rows; 159 verified structure-training pairs | Mainly solid-electrolyte controls; no accepted direct cathode conductivity labels |
| NLR electrode library | 7 NMC532 conditions; 2 representative volumes downloaded and every frame checked | Best near-term electrode geometry source; reconstructed CBD must be explicit |
| BIL EBSD | Requested dataset14 is raw slice14, 1,706,587,959 bytes | Indexing and registration still required; no numeric 3D orientation map acquired |
| CP17–18 physics preparation | 7 candidate reports; 0 qualified material-mobility labels | Reuse existing tested physics tools; geometry networks alone lack accepted rates |

The historical 71-path cathode selection and 284-path Li/Na leads remain intact. The current 61-path cohort is nested within the 619 original literature records, rather than a separate set of new measurements. The 1,681 paired BVSE preconditioner values differ from the separate BVSE122k values for **all** shared records at 1e−8 eV tolerance; those scalars remain separate.

## New source investigation

- **Ready after preprocessing:** [NLR NMC532 electrode images](https://www.nlr.gov/transportation/battery-microstructure-library-data). The source resolves active material versus pore-plus-CBD; the three-phase CBD is numerically reconstructed. Seven conditions represent one chemistry and four loading-designation families.
- **Requires source recovery:** [virtual NMC811 particles](https://www.nature.com/articles/s43246-024-00728-5). The paper is available, but its advertised DOE geometry landing page and metadata endpoint returned 404 during this audit. Morphological radial alignment does not establish crystallographic texture.
- **Requires indexing:** [BIL raw EBSD slice14](https://zenodo.org/records/17944360). The small processed 2D representative inspected contains six rendered images, not Euler/quaternion arrays; it does not solve the orientation-data gap.
- **Requires actual case access:** [1,200 synthetic LCO cases](https://doi.org/10.1016/j.jpowsour.2026.240694). The reported target is pore transport. Zero case geometries, generation tables or output labels were obtained; published correlation scores do not establish independent generalization.
- **Selective future acquisitions:** [UCL pristine/charged NMC811 tomography](https://doi.org/10.5522/04/22120061.v1) and [EBSD strain source data](https://doi.org/10.6084/m9.figshare.30879488.v1). Persistent file lists and licenses are verified; large scientific files were not downloaded.

## What was implemented

The populated SQLite registry has 14 related tables, source-qualified identifiers, enforced foreign keys, explicit quantity/fidelity fields and CSV exports. Empty particle and grain tables deliberately reflect the absence of verified individual segmentations or indexed grain records. Counts in the registry include provenance and fidelity views, **not a single pool of independent training samples**.

All audit results are documented in the executed `Checkpoint22A_Dataset_Audit.ipynb`. Source bytes, checksums, failed acquisition outcomes, schema, tests and a reproducible offline rebuild are supplied. Earlier checkpoints and source data are preserved; execution timing and final test results are in `execution_summary.json`.

Next: specify separate atomic/particle/pore transport contracts, choose one defensible pilot at each scale, and expose missing parameters before running calculations. See [the go/no-go handoff](Checkpoint22A_Go_NoGo_Decision.md). Stop at 22A for review.
