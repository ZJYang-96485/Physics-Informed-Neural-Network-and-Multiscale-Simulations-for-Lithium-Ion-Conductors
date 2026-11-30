"""Offline consolidation of source-integrity audits; never rewrites source data."""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path.insert(0,str(R))
from checkpoint18_preflight import verify


def main():
    verify()
    rec=pd.read_csv(R/'checkpoint18_litraj_barrier_reconciliation.csv')
    geo=pd.read_csv(R/'checkpoint18_path_geometry_integrity.csv')
    motion=pd.read_csv(R/'checkpoint18_path_mechanism_audit.csv')
    mic=pd.read_csv(R/'checkpoint18_image_motion_MIC_validation.csv')
    counts=json.loads((R/'checkpoint18_litraj_count_reconciliation.json').read_text())
    energy=json.loads((R/'checkpoint18_litraj_energy_reference_summary.json').read_text())
    equiv=json.loads((R/'checkpoint18_structure_equivalence_summary.json').read_text())
    internal=int(rec.minimum_is_internal.sum())
    all_flags=int(rec.mechanistic_review_required.sum())
    bad_ci=int((rec.reconstructed_CI_NEB_fmax_eV_A>.1).sum())
    bad_end=int((rec[['raw_endpoint_fmax_initial_eV_A','raw_endpoint_fmax_final_eV_A']].max(axis=1)>.1).sum())
    assert len(rec)==1681 and rec.edge_id.is_unique and rec.original_equals_source_range.all()
    assert geo.exact_source_hop_verified.all() and mic.certified_complete.all()
    text=f'''# Checkpoint18 — LiTraj source integrity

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

Across {len(mic)} successive-image intervals, {int(mic.atomic_displacements_checked.sum()):,}
atomic increments were compared with an independent singular-value-bounded
periodic-image search. All are certified; maximum MIC distance disagreement is
{mic.independent_MIC_maximum_distance_error_A.max():.3g}Å. This checks archived
image-to-image geometry, not any unresolved movement between sparsely saved images.

Motion screening flags {int(motion.multi_atom_or_reconstruction_review_flag.sum())}
paths before and {int(motion.translation_removed_multi_atom_review_flag.sum())}
after removing the median non-Li host translation. These flags prompt review;
they neither establish concerted diffusion nor invalidate a path automatically.
No record is removed. Stable vacancy basins remain unverified for all source paths.

## Barrier convention and262 discrepancies

The pinned official `get_barrier` computes

`E_index = max(all image energies) - min(all image energies)`.

All1,681 labels agree to1e-8eV. In {internal} cases the discrete minimum is
internal and below both endpoints. Consequently the original label exceeds the
barrier referenced to the lower endpoint. This explains the historical262
differences; it is not a forward/reverse or KRA relabeling. The CSV independently
preserves the original value, all-image range, initial/final/max/min energies,
forward barrier, reverse barrier, KRA and optional interpolation diagnostics.

There are {all_flags} energy-profile mechanistic flags, comprising the262
internal minima and other paths whose discrete maximum lies at an endpoint.
These energy-profile flags are distinct from the motion flags above. Internal
minima can require separate basin relaxations and a split event mechanism.
A discrete maximum or interpolated maximum is not a verified first-order saddle.
No separately identified climbing image or convergence log is supplied.

Reconstructed CI-NEB maximum force norms exceed the nominal0.1eV/Å source
threshold for {bad_ci} paths; at least one endpoint exceeds it for {bad_end} paths.
These are independent diagnostics reconstructed from archived images/forces,
not original optimizer termination records or automatic rejection decisions.

## Two archived energy fields

All {energy['images']:,} images contain both `energy` and `free_energy`.
Reconstructing each path with each convention gives a median absolute forward-
barrier difference of {energy['median_absolute_forward_barrier_difference_eV']:.8f}eV
and maximum {energy['maximum_absolute_forward_barrier_difference_eV']:.8f}eV.
Differences exceed10meV for {energy['paths_absolute_forward_difference_above_0p01eV']}
paths,50meV for {energy['paths_absolute_forward_difference_above_0p05eV']} and
100meV for {energy['paths_absolute_forward_difference_above_0p1eV']}. In
{energy['maximum_image_sets_disjoint_paths']} paths the two maximum-image sets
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
| Species-aware parent equivalence components |{equiv['species_aware_parent_equivalence_components']} |

The official train/validation/test split has1,220/241/220 paths and607/124/136
parent IDs, with no literal-ID overlap. However, {equiv['equivalent_components_spanning_official_splits']}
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
'''
    (R/'checkpoint18_litraj_source_integrity_report.md').write_text(text)
    verify();print('Consolidated source report; source labels changed:0; mobility labels created:0')


if __name__=='__main__':main()
