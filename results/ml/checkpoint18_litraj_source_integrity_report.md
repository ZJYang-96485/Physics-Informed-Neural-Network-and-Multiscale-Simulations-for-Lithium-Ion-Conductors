# Checkpoint18 — LiTraj source integrity

**Outcome:** all1,681 indexed values reproduce the official all-image energy-range
definition. The262 former discrepancies are explained without changing a label.
The distributed count is867 parent MP identifiers; the paper's876-structure count
has not been reconciled to a documented release. Neither result establishes a
complete, converged physical rate network.

## Identity, ordering and mechanism construction

All1,681 path IDs are unique and map to their exact parent ID, full-parent atom
indices and integer periodic hop image. Parent indices are **not Li-only ordinal
indices**; they must be converted through the original element/order mapping.
Initial and relaxed trajectories retain atom identity/order and periodic cells.
The reconstructed supercell removes exactly one Li atom in every path. The source
places the moving Li first in the trajectory. The original `freezed` field marks
that atom; inspection of the official VASP driver shows that this field is not
converted into an ASE `FixAtoms` constraint. Framework relaxation is therefore
not silently described as frozen-host DFT.

Across 7580 successive-image intervals, 903,966
atomic increments were compared with an independent singular-value-bounded
periodic-image search. All are certified; maximum MIC distance disagreement is
6.66e-16Å. This checks archived
image-to-image geometry, not any unresolved movement between sparsely saved images.

Motion screening flags 59
paths before and 61
after removing the median non-Li host translation. These flags prompt review;
they neither establish concerted diffusion nor invalidate a path automatically.
No record is removed. Stable vacancy basins remain unverified for all source paths.

## Barrier convention and262 discrepancies

The pinned official `get_barrier` computes

`E_index = max(all image energies) - min(all image energies)`.

All1,681 labels agree to1e-8eV. In 262 cases the discrete minimum is
internal and below both endpoints. Consequently the original label exceeds the
barrier referenced to the lower endpoint. This explains the historical262
differences; it is not a forward/reverse or KRA relabeling. The CSV independently
preserves the original value, all-image range, initial/final/max/min energies,
forward barrier, reverse barrier, KRA and optional interpolation diagnostics.

There are 281 energy-profile mechanistic flags, comprising the262
internal minima and other paths whose discrete maximum lies at an endpoint.
These energy-profile flags are distinct from the motion flags above. Internal
minima can require separate basin relaxations and a split event mechanism.
A discrete maximum or interpolated maximum is not a verified first-order saddle.
No separately identified climbing image or convergence log is supplied.

Reconstructed CI-NEB maximum force norms exceed the nominal0.1eV/Å source
threshold for 37 paths; at least one endpoint exceeds it for 18 paths.
These are independent diagnostics reconstructed from archived images/forces,
not original optimizer termination records or automatic rejection decisions.

## Two archived energy fields

All 9,261 images contain both `energy` and `free_energy`.
Reconstructing each path with each convention gives a median absolute forward-
barrier difference of 0.00261442eV
and maximum 0.23668566eV.
Differences exceed10meV for 303
paths,50meV for 32 and
100meV for 2. In
16 paths the two maximum-image sets
do not overlap.

The current official ASE VASP parser separates `free_energy` (TOTEN) from the
sigma-to-zero extrapolated energy. The exact original ASE/VASP release remains
unknown. VASP documents forces/stress as derivatives of the smearing free energy.
Neither field is a nuclear vibrational partition function. In particular,
`energy_zero` is **not vibrational zero-point energy**, and Gaussian SIGMA=0.1eV
is not the ionic or experimental temperature. These measured differences are
energy-convention diagnostics, not corrected labels, uncertainty estimates or a
smearing-convergence study. Both fields are preserved and explicit smearing/
k-point convergence requests have been added to the calculation manifest.

## Count and release reconciliation

| Definition | Count |
| --- | ---: |
| Publication-reported structures |876 |
| Unique distributed index paths |1,681 |
| Unique index parent MP IDs |867 |
| Unique parent IDs from initial filenames |867 |
| Unique parent IDs from relaxed filenames |867 |
| Unique parent IDs from centroid frames |867 |
| Unique material/lattice pairs |867 |
| Unique material/atom-count pairs |867 |
| Species-aware parent equivalence components |826 |

The official train/validation/test split has1,220/241/220 paths and607/124/136
parent IDs, with no literal-ID overlap. However, 16
species-aware equivalence components span splits. A separate conservative
role/prototype grouping proposes305 families across867 parents; those are
**grouping proposals**, not experimentally verified phases or valid mobility
labels. Neither deduplication nor grouping explains nine additional IDs.

The release audit inspected the original scientific archive/index, relevant
public repository history and publisher correction status. The repository's
"remove duplicate" change removes a repeated Python dictionary key, not nine
scientific records. The inspected code-history comparison contains no changed
scientific index/archive that documents the missing nine structures. The
in-progress alternate DFT README provides no matching876-ID release. No cause
for the discrepancy is asserted without a manifest. Counts remain separately
labeled and the gap is explicitly unresolved.

## Protocol and physical-use boundary

The pinned source driver specifies PBE, nonspin ISPIN1,520eV cutoff, Gamma-only
sampling, Gaussian ISMEAR0/SIGMA0.1eV, EDIFF1e-5eV, PREC normal, PAW recommended
with one-valence Li, FIRE up to100steps, improved-tangent climbing-image NEB,
and5eV/Å² springs. It uses the MP-derived lattice and relaxes atoms. A protocol
script does not prove individual convergence, spin-state accuracy or stable
minima; exact PAW/VASP releases and optimizer logs remain missing.

No source label is changed or silently discarded. No source/UMA/BVSE/experimental
fidelity is merged. **Zero real-material mobility labels are generated.** The
verified parent/path mappings support transparent preparation of missing
calculations, not an automatic conversion from one path barrier to conductivity.

## Reproduce and inspect

Primary links: [LiTraj paper](https://doi.org/10.1038/s41524-025-01571-z),
[pinned utility](https://github.com/AIRI-Institute/LiTraj/blob/c3ca5c2afbc13ffc823306f546dcee24486ade2a/litraj/utils.py),
[pinned VASP driver](https://github.com/AIRI-Institute/LiTraj/blob/c3ca5c2afbc13ffc823306f546dcee24486ade2a/scripts/ase_run_vasp.py),
[VASP smearing documentation](https://vasp.at/wiki/index.php/Smearing_technique),
[ASE VASP parser](https://docs.ase-lib.org/_modules/ase/calculators/vasp/vasp.html).

Versioned evidence: `checkpoint18_litraj_barrier_reconciliation.csv`,
`checkpoint18_litraj_count_reconciliation.json`, `checkpoint18_path_geometry_integrity.csv`,
`checkpoint18_path_mechanism_audit.csv`, `checkpoint18_image_motion_MIC_validation.csv`,
`checkpoint18_litraj_energy_reference_audit.csv`, `checkpoint18_litraj_named_image_energies.csv`,
and the release/history evidence under `checkpoint18_sources/`.
Run the individual audit scripts in dependency order, then this offline report
consolidator. Original Checkpoints1–17 remain hash-verified.
