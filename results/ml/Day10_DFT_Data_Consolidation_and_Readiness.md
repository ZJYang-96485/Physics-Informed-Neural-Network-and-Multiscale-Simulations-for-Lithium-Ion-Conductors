# Checkpoint 12 — DFT Cathode Dataset Consolidation and Modeling Readiness

## Decision

The DFT cathode dataset is frozen as version 1 and ready for Checkpoint 13 EDA. The canonical table contains exactly 71 source paths, the unchanged DFT barrier target, all 27 Checkpoint 11 descriptors, the original 11 connected validation groups, and the saved CP4 three-fold assignments.

The integrity audit has 124 PASS results and one expected WARN: exact endpoint/NEB structures remain unavailable for all 71 paths. No source record, prior checkpoint output, target value, group assignment, or descriptor value was modified.

No model, feature ablation, feature–target correlation, imputation, scaling, normalization, target transformation, or new data acquisition was performed.

## 1. Source lineage and inventory

| File | Dimensions | Type | Role | SHA-256 |
|---|---:|---|---|---|
| `data/processed/cathode_migration_barrier_leads.csv` | 284 × 23 | Original source | Authoritative DFT path IDs, targets, chemistry, source references, and provisional-cathode status | `e36fb44a4d05d2d3da14d4553a8503c916367ca016fa954188e020f7de44ad22` |
| `results/ml/dft_cathode_path_physics_descriptors.csv` | 71 × 48 | Derived dataset | Primary Checkpoint 11 feature values and record metadata | `03f01e5c3c21593fb12fd155fa29a166ecd4143324a4f17a9345f2a50b18e7c6` |
| `results/ml/dft_descriptor_provenance_registry.csv` | 35 × 10 | Audit output | Checkpoint 11 definitions, units, methods, coverage, and recommendations | `4376f48546fc07eb1e473f4f37fa1ef95116be466f06810498a3e8141c037644` |
| `results/ml/dft_feature_leakage_classification.csv` | 43 × 6 | Audit output | Predictive, low-fidelity, post-target, target, and metadata classifications | `f8637af0779a544754b7a1778390fdb15e006a7817f9a99e00968c66c451f6e5` |
| `results/ml/dft_group_feature_coverage.csv` | 297 × 12 | Audit output | Group-wise Checkpoint 11 feature coverage and distributions | `fd23ef7d7ada0a328fd135934f8db411727604fc6392d6131e94c5da72bbfbbb` |
| `results/ml/checkpoint4_cross_validated_predictions.csv` | 71 × 22 | Analysis output | Saved CP4 connected groups and three-fold assignments | `53674f5f38360b65c37420b4f450fb817b68a53380ac90e2221e4ece26b774c0` |
| `data/processed/cathode_barrier_mp_framework_matches.csv` | 58 × 30 | Derived dataset | Composition-only MP candidates; never treated as structural matches | `901785898b1eab3416625f4e3e5ec1cecaa36d042be3286d3a9b462adf3f74ff` |
| `results/ml/checkpoint4_xgboost_baseline.py` | Script | Analysis code | Authoritative CP4 feature/grouping workflow | `cd874d7362f01c67a5792a428f314faa0bacfd87e779deccad03b705d3812b49` |
| `results/ml/checkpoint11_dft_physics_feature_engineering.py` | Script | Analysis code | Authoritative 27-feature construction workflow | `a3b6e2f67defe1c221609cedb3ef1bd2b4d370c05a5496682d0baa382abf0cbc` |
| `results/ml/Day9_DFT_Physics_Feature_Engineering.md` | Report | Analysis output | Latest validated feature-engineering interpretation and limitations | `d72298bd0ca41ce49d0b63379207ec51d0391f2b13f20b6ebb8d413c62f812ea` |

Lineage:

1. The original 284-row inventory supplies authoritative `source_record_id` and `migration_barrier_eV` values.
2. `auxiliary_barrier_training_status == provisional_cathode_role` selects exactly 71 records.
3. Checkpoint 11 supplies the 27 descriptor values without changing the target or population.
4. The CP4 prediction manifest supplies the established connected groups and three-fold fold numbers.
5. Checkpoint 12 performs only one-to-one joins on `source_record_id`, validates row preservation, and writes the frozen version-1 outputs.

## 2. Canonical dataset

`dft_cathode_modeling_dataset_v1.csv` has 71 rows × 55 columns. Each row contains:

- A deterministic canonical ID: `dft-cathode::{source_record_id}`.
- The original source-record ID, mobile ion, formula, system name, crystal class, framework key, paper key/title, and dataset DOI.
- The original DFT migration barrier in eV, target status, and target provenance.
- The original connected group, CP4 three-fold fold, and LOGO held-out group.
- Structure-recovery tier and potential-repeat metadata.
- All 27 Checkpoint 11 `feat_` columns, copied without imputation or transformation.
- A reference to the version-1 feature registry.

Population checks:

- 71/71 unique canonical path IDs.
- 71/71 unique original source-record IDs.
- 71/71 unique `system_name` values.
- 38 Li and 33 Na paths.
- No unmatched records during the source, CP11, CP4, or structure-status joins.
- No one-to-many or many-to-many join occurred.

Records sharing a formula and publication remain separate source path records. Their system names and source IDs are distinct, but exact endpoint geometry is absent; therefore, the audit does not claim that apparently related records are structurally unique paths.

## 3. Target integrity

- Target: `migration_barrier_eV`.
- Units: eV.
- Coverage: 71/71.
- Range: 0.110–2.308 eV.
- Median: 0.479 eV.
- All values are positive and finite.
- Values match the original 284-row source exactly.
- No descriptor column is an exact copy of the target.
- Migration barrier, diffusivity, and conductivity remain distinct quantities; no conversion was performed.

## 4. Descriptor reconciliation

### Canonical feature block

All 27 Checkpoint 11 descriptors are present and numerically identical to the Checkpoint 11 output. Every feature has:

- 71/71 non-missing values.
- 71/71 finite values.
- Valid physical range under its documented definition.
- Complete coverage across all 11 connected groups.

No exact duplicate feature columns were found. Features were not removed for sparsity, redundancy, or lack of recommendation.

Six host-fraction features meet the audit’s near-constant definition, where one value occupies at least 95% of records while more than one value exists:

- `feat_host_fraction_Al`
- `feat_host_fraction_C`
- `feat_host_fraction_Cr`
- `feat_host_fraction_Ni`
- `feat_host_fraction_S`
- `feat_host_fraction_Si`

This flag is descriptive only. Correlation analysis and feature selection remain out of scope.

### CP4 baseline and Checkpoint 11 recommendation

The CP4 baseline maps to 17 version-1 features:

- Mobile-ion identity.
- Hop length.
- Occupied mobile-ion density.
- Fourteen normalized host elemental fractions.

Checkpoint 11 recommends those 17 plus `feat_volume_per_atom_A3`, for 18 total. The feature registry records baseline membership, recommendation status, present availability, and prospective eligibility separately; “eligible” does not mean “recommended.”

## 5. Definitive feature registry

The unified registry has 43 rows:

| Eligibility category | Descriptors | Current predictive use |
|---|---:|---|
| Predictive features | 27 | Present in the canonical dataset; all prospectively eligible for the enumerated-path task, subject to registry cautions |
| Independent low-fidelity features | 2 | Not currently available; require independent calculations and exact correspondence |
| Post-target mechanistic descriptors | 3 | Prohibited as prospective inputs |
| Unavailable structural descriptors | 8 | Require exact record-linked endpoints/structures |
| Metadata | 3 | Target, identifiers/groups, and excluded diagnostics; not automatic model inputs |

The registry preserves the 18-feature recommendation and flags all source IDs, paper/group labels, and target fields as non-features. It also retains the prior exclusion of fractional displacement diagnostics because their candidate-time provenance remains unresolved.

## 6. Validation integrity

All 71 paths retain the CP4 group assignment exactly:

| Group | Paths |
|---|---:|
| A-C01 | 32 |
| A-C02 | 10 |
| A-C03 | 6 |
| A-C04 | 5 |
| A-C05 | 5 |
| A-C06 | 3 |
| A-C07 | 3 |
| A-C08 | 2 |
| A-C09 | 2 |
| A-C10 | 2 |
| A-C11 | 1 |

Saved three-fold assignments are also preserved: fold 1 has 32 paths, fold 2 has 20, and fold 3 has 19. Group labels were not regenerated through composition similarity or clustering.

## 7. Structure-recovery status

No new local information changes the Checkpoint 11 result:

- Tier A, exact initial/final/NEB structures: 0/71.
- Tier B, exact initial/final structures: 0/71.
- Tier C, independently verified exact phase: 0/71.
- Tier D, composition-only correspondence: 71/71.

Tier D is separated into:

- D1: 58 records with composition-only MP candidates and `phase_match_verified=False`.
- D0: 13 records with source formula information but no external candidate row.

No structural file is linked to an exact DFT path. Upgrading a record requires the original calculation structure, endpoint atom/site mapping, ordered NEB images, lattice/PBC, and publication/path provenance, followed by independent formula, phase, cell, and path verification. Formula-only MP records and unmatched UMA trajectories remain prohibited substitutes.

## 8. Data-quality audit

The long-form audit contains 125 rows:

- Global population, target, validation, join, structure, and feature-count checks.
- One integrity result for every path.
- One integrity result for every canonical feature.
- Source-inventory hashes.
- Output-file hashes.

Result: 124 PASS and one documented WARN for 0/71 exact structures. There are no silent failures, dropped records, unmatched joins, target inconsistencies, feature inconsistencies, missing canonical values, or non-finite values.

## 9. Output hashes

| Version-1 output | Dimensions | SHA-256 |
|---|---:|---|
| `dft_cathode_modeling_dataset_v1.csv` | 71 × 55 | `b8d18afc5f93fef63e3a8c4d74e1f42146390421c6c46c4d1e58d1a74ff936cc` |
| `dft_cathode_feature_registry_v1.csv` | 43 × 20 | `3300f37c6cde352f337ceeb2072eb48436ff95807dab7a53cfb1b4e9116715a0` |
| `dft_cathode_path_manifest_v1.csv` | 71 × 22 | `ed616f93f0677e50834fe54e7311ed337e65f56eadf76b159cee5d4f1120ff71` |
| `dft_cathode_group_manifest_v1.csv` | 71 × 16 | `f844b01c7172f38a073a62918c2e43218890613f778b6b387440eee077d4753e` |
| `dft_cathode_structure_recovery_status_v1.csv` | 71 × 21 | `b5e8a3ccb88c58c6eca00be72eead72ee4fd9ab1e0c955d9954e1b7e58beccfb` |
| `dft_cathode_data_quality_audit_v1.csv` | 125 × 19 | `609e4ea73476e378c0ed4bcac7dc3b0e8321dd913099f12ac0ea6fb0349f5a18` |

The quality-audit hash is not recursively stored inside itself. The audit records hashes for the five earlier-generated version-1 CSVs and all important inputs; the report records the final audit hash.

## 10. Reproducibility and readiness

Regenerate with:

```bash
python results/ml/checkpoint12_data_consolidation.py
```

The script validates input population, target equality, CP11 feature equality, group/fold equality, one-to-one joins, finite values, physical ranges, duplicate columns, structure status, and file hashes before writing outputs.

Checkpoint 13 may now perform EDA against the frozen version-1 dataset. It should read feature roles from `dft_cathode_feature_registry_v1.csv`, preserve connected groups when summarizing coverage, and continue to separate predictive, low-fidelity, post-target, unavailable, metadata, and target fields.

The main unresolved limitation is scientific rather than clerical: the dataset has no exact local DFT migration geometry. EDA can characterize the 27 available descriptors, but it cannot infer endpoint coordination or bottleneck physics from unavailable structures.
