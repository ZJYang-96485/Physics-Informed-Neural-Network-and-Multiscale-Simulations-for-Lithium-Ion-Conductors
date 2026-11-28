# Checkpoint 11 — Physics-Informed Feature Engineering for DFT Cathode Migration Paths

## Decision

The 71 provisional cathode paths and their 11 framework/paper connected validation groups were preserved exactly. A reproducible, leakage-classified path table is ready for a subsequent grouped XGBoost **feature ablation**, but the repository does not contain exact DFT endpoints or NEB images. Therefore, no site-coordination, local-anion, or geometric-bottleneck descriptor can be calculated honestly for these records.

The new complete feature block improves data hygiene and adds a bulk packing descriptor, volume per atom. It does not resolve the main generalization weakness identified in Checkpoint 5 because it still lacks local path geometry.

No model was trained, no source data were changed, no new data were downloaded, and unmatched UMA or composition-only MP structures were not used.

## 1. Preserved modeling population

- Paths: **71**, with 71 unique `source_record_id` values.
- Mobile ions: 38 Li and 33 Na.
- Connected validation units: **11**, reproduced with the Checkpoint 3/4 framework–paper union rule.
- Dominant group: A-C01 has 32/71 paths (45.1%).
- Target: `migration_barrier_eV`, retained only as a label.
- Source: Devi et al. migration-barrier collection, DOI [10.1038/s41597-025-06196-x](https://doi.org/10.1038/s41597-025-06196-x).

The connected groups remain metadata for grouped validation and are never encoded as features.

## 2. Exact structure audit

| Required structural information | Available records | Coverage |
|---|---:|---:|
| Exact initial DFT structure linked to the path | 0/71 | 0% |
| Exact final DFT structure linked to the path | 0/71 | 0% |
| Explicit migration endpoint indices | 0/71 | 0% |
| Exact DFT NEB image sequence | 0/71 | 0% |
| Native structure/path identifier suitable for joining | 0/71 | 0% |

The existing table contains formulas, system names, source papers, cell volumes, hop lengths, and barrier labels, but not coordinates or endpoint atom/site mappings.

`cathode_barrier_mp_framework_matches.csv` supplies Materials Project candidates for 58/71 records. Every row is explicitly labeled “mobile ion + rounded non-mobile elemental proportions; no structural match,” and all 58 have `phase_match_verified=False`. These records cannot provide DFT path geometry. The remaining 13 paths have no MP candidate row. The five UMA trajectories from Checkpoints 8–10 also have no verified DFT structure/path match.

## 3. Periodic geometry implementation

The script implements the exact triclinic minimum-image method validated in Checkpoint 10:

\[
d=\min_{n\in\mathbb{Z}^3}\left\|(\Delta f-n)L\right\|_2.
\]

The rounded image provides an upper bound, and the smallest singular value of the lattice bounds the finite integer search. A radial first-shell coordination routine uses these robust distances, a 5 Å search radius, a 0.15 Å shell-gap rule, and the same bounded cutoff documented in Checkpoint 9.

Because there are no record-linked DFT structures, these routines are not applied to substitute structures. The kernel was tested on 256 random pairs in a skewed triclinic cell against an independent \([-3,3]^3\) image enumeration; the maximum difference was 0.0 Å. A synthetic coordination test returned the expected coordination number of 3.

## 4. Available path-level feature block

All 27 `feat_` columns in the path table have 71/71 coverage. They comprise:

- Mobile-ion identity.
- Source-provided hop length and cell volume.
- Mobile-ion count, occupied-ion number density, and atomic fraction.
- Parsed total and host atom counts.
- Volume per atom and volume per host atom.
- Transparent transforms of density and cell scale, retained for redundancy audit.
- Fourteen normalized host elemental fractions matching the original baseline representation.

The source mobile-ion count exactly matches the parsed formula count for all 71 records. Recomputed number density agrees with the stored field to floating-point precision.

### Selected distributions

| Feature | Minimum | Median | Maximum | Mean ± SD |
|---|---:|---:|---:|---:|
| Hop length (Å) | 2.705 | 3.663 | 8.950 | 4.190 ± 1.355 |
| Occupied-ion density (10²² cm⁻³) | 0.020 | 1.061 | 3.213 | 1.062 ± 0.891 |
| Volume per atom (Å³/atom) | 8.961 | 11.270 | 15.034 | 11.287 ± 1.204 |
| Mobile-ion atomic fraction | 0.0026 | 0.1216 | 0.3298 | 0.1133 ± 0.0911 |
| Cell volume (Å³) | 350.6 | 1698.9 | 4995.4 | 2144.8 ± 1439.2 |

Cell volume and atom counts are supercell-dependent. Volume per atom is the one new bulk-geometric feature recommended for testing because it removes the leading supercell-size scaling, although it remains a bulk packing proxy rather than a bottleneck descriptor.

## 5. Missing local descriptors

The following physically preferred descriptors remain unavailable for all 71 paths:

- Initial and final mobile-ion coordination.
- Coordination change between endpoints.
- Initial/final nearest-anion distances and their asymmetry.
- Endpoint-local Voronoi/free volume.
- A path-independent geometric bottleneck based on verified endpoints.
- Local anion triangle/face geometry along the proposed hop.

These are pre-target descriptors when calculated from exact relaxed endpoints and a candidate-time geometric path. They do not require target DFT-NEB energies, but they do require structures and endpoint identities that are absent here.

Descriptors computed from the target DFT highest-energy image, transition-state bottleneck, completed DFT path, or DFT relaxation response are post-target mechanistic quantities and are prohibited inputs. Separately generated UMA or BVSE descriptors would form an independent low-fidelity block only after exact structure and path pairing.

## 6. Missingness, redundancy, and group coverage

### Missingness

- Current 27-column tabular block: 100% coverage for every feature and every connected group.
- Preferred local endpoint/bottleneck block: 0% coverage.
- Formula-only MP candidate flag: 58/71, with 0 verified phase matches.

### Redundancy

Nine numeric pairs have absolute Spearman correlation at least 0.95. Important examples are:

- Cell volume versus cube-root cell scale: ρ = 1.000.
- Ion density versus inverse-cube-root spacing proxy: ρ = −1.000.
- Cell volume versus host atom count: ρ = 0.989.
- Total versus host atom count: ρ = 0.989.
- Ion density versus mobile-ion atomic fraction: ρ = 0.986.

The deterministic transforms should not enter the same model together. Absolute cell volume, total atoms, host atoms, and cell scale mainly encode supercell size and are not recommended.

### Coverage across validation groups

Hop length varies within 9 of 11 connected groups. Ion density and volume per atom vary within only 6 of 11. Most host fractions are constant within groups: O, V, Al, B, C, F, and S fractions are constant in all 11 groups. Mobile-ion identity varies only inside A-C01.

This structure means the model can use composition to distinguish known families but receives little within-family local-path information. Grouped validation is essential because random splitting would reward memorization of group-level chemistry.

## 7. Leakage classification and recommended matrix

### Recommended next grouped baseline

Use these 18 columns for a controlled ablation:

1. `feat_mobile_ion_Na`.
2. `feat_hop_length_A`.
3. `feat_mobile_ion_density_1e22_cm3`.
4. `feat_volume_per_atom_A3`.
5. Fourteen `feat_host_fraction_*` columns.

This preserves the Checkpoint 4 baseline and adds only volume per atom. Compare the baseline and augmented matrix under the same 11 connected groups; do not tune a model in this checkpoint.

### Exclude from the next matrix

- Source IDs, paper keys, system names, connected groups, and formula strings: provenance/grouping only.
- Migration barrier: target only.
- Absolute cell volume, cell atom counts, and cell-scale transforms: supercell-size proxies.
- Density-derived spacing proxy: deterministic duplicate of density.
- Mobile-ion atomic fraction: highly correlated with density and composition; test only through a separate ablation.
- Fractional displacement and displacement margin: preserve the prior exclusion until their extraction meaning and candidate-time availability are verified.
- All target-path transition-state descriptors: direct leakage.

## 8. Does this address poor held-out-chemistry generalization?

Only marginally. Volume per atom gives a physically interpretable bulk packing signal and avoids absolute supercell-size scaling, but it cannot distinguish migration environments with the same composition and similar density. The weak Checkpoint 4/5 result was attributed to missing local coordination, bottleneck geometry, vacancies, and state-of-charge/path information. None of those is recovered here.

The dataset is ready for a small grouped feature ablation, not for claiming a materially improved physics-informed barrier model. The highest-value next data action is to recover record-linked endpoint structures and site indices from the original DFT source workflow. If that cannot be done, local geometry should not be fabricated from Materials Project or UMA records.

## Deliverables and reproducibility

Run:

```bash
python results/ml/checkpoint11_dft_physics_feature_engineering.py
```

The script writes:

- `dft_cathode_path_physics_descriptors.csv`: 71 path records × 48 columns.
- `dft_descriptor_provenance_registry.csv`: 35 descriptors with units, methods, coverage, provenance, and recommendations.
- `dft_feature_leakage_classification.csv`: 43 predictive, low-fidelity, post-target, target, and metadata classifications.
- `dft_group_feature_coverage.csv`: 297 group–feature rows with coverage and distribution statistics.

Completion checks:

- 71 source records and 11 groups preserved.
- No current numeric feature has missing or non-finite values.
- No unmatched structure was used.
- Robust geometry kernel passed independent tests.
- No model training, tuning, target-derived feature extraction, or dataset download occurred.
