# Checkpoint 22A — Dataset inventory

## Repository and preservation

Baseline HEAD: `f8e71fb3889a1b376f72875d576dffd2fa6ff8f3` (Checkpoint21). The tree was clean before this checkpoint. All 433 files in the CP21 artifact manifest passed their existing checksums. The preservation baseline also hashes tracked files and physical raw/processed data, including ignored local data.

`data/raw/` holds original MP/OBELiX/conductivity exports, source archives, five selected UMA trajectories and cathode electrochemical Parquets. `data/processed/` contains reusable label inventories, structure matches and quality/evidence tables. `results/eda/` and `results/ml/` preserve historical checkpoints, scripts, predictions and reports. `src/transport/` contains the reusable CP17–18 physical and numerical infrastructure. Existing notebooks remain untouched; this checkpoint has its own audit notebook.

The read-only census parsed 538 CSV files: 65 under `data/`, 473 under `results/`. The sole parse error is the historical empty `Checkpoint20B/XGBoost/format_history_v1/fit_warnings.csv`; it is an empty warning log. Full paths, row/column counts, column lists, sizes and hashes are in `repository_csv_inventory.csv`. Model predictions, fold outputs and copied snapshots are not counted as additional observations. `existing_parquet_inventory.csv` covers six raw Parquets, including two historical electrolyte/control exports; neither is newly verified cathode transport data.

## Main scientific populations

| Local file or group | Count | Information / scope |
|---|---:|---|
| `Checkpoint21/Data/LiTraj_Path_Manifest.csv` | 1,681 × 39 | Li-only DFT profiles, paired original BVSE profiles, geometry provenance and group IDs |
| `Checkpoint21/Data/LiTraj_Structure_Manifest.csv` | 867 × 15 | Exact archived parent references; 826 coordinate blocking groups |
| `Checkpoint21/Data/BVSE_Known_Parent_Supercell_Audit_v1.csv` | 14,525 × 20 | Species/coordinates/integer-cell/centroid checks; no complete optimized paths |
| `data/processed/litraj_bvel13k_index.csv` | 12,807 × 6 | Crystal-level 1D/2D/3D percolation thresholds, separate from hop targets |
| `Checkpoint20A/XGBoost/sources/devi2025_original_619.json` | 619 records | Original multi-ion literature DFT collection with initial/final coordinates and references |
| `data/processed/cathode_migration_barrier_leads.csv` | 284 × 23 | 175 Li/109 Na historical leads; 71 title-cathode,54 electrolyte,159 unresolved |
| `Checkpoint21/Data/Cathode_Physics_Features_v1.csv` | 61 paths | Current gated cathode cohort: 28 Li/33 Na; preserve original targets/provenance |
| `data/processed/experimental_conductivity_quality_audit.csv` | 906 × 44 | 449 OBELiX training,169 Caltech,288 Laskowski provisional records |
| `data/processed/obelix_conductivity_clean.csv` | 562 × 37 | Cleaned all-split view; not additional to original599/training449 |
| `data/processed/obelix_structure_manifest.csv` | 599 × 55 | CIF provenance, occupancy, metadata and split checks |
| `data/processed/mp_li_na_insertion_electrode_summary.csv` | 3,190 × 19 | 2,774 Li/416 Na computed electrode documents; voltage/capacity/stability |
| `data/processed/cathode_mp_design_pool_eda.csv` | 979 × 41 | Computed cathode design pool; phase/role proof varies |
| `data/processed/cathode_synthesis_recipe_evidence.csv` | 406 × 20 | Formula/paper leads with heating/precursors/atmosphere text; no verified route labels |
| `data/raw/computational_transport/UMA_NEB_energy.csv` | 22,365 × 2 | 3,195 UMA paths, seven energies each; five representative local trajectories only |
| `data/raw/experimental_cathode_transport/*parquet` | 2,953,381 time rows + 5,184 EIS rows | One NMC831205 composition/campaign; repeated samples in time are not independent materials |
| `results/ml/checkpoint18_complete_network_registry.csv` | 7,636 rows | Geometry/network coverage records across choices, not accepted rate observations |

Paths beginning `Checkpoint21/` or `Checkpoint20A/` above are relative to `results/ml/`. Physical counts supersede old README statements about files that were later acquired. The 122,421-row BVSE archive/11,290 literal parent IDs is auxiliary, with only the 14,525 known-parent source inputs geometrically harmonized; 10,423 literal IDs outside the DFT parent set remain unharmonized. The publication's 876-versus-distribution867 material discrepancy remains unresolved.

## Relational implementation

| Table | Rows |
|---|---:|
| source_registry | 21 |
| materials_phases | 2399 |
| processing_conditions | 7 |
| record_contexts | 7020 |
| electrode_samples | 13 |
| particle_samples | 0 |
| grain_records | 0 |
| atomistic_structures | 2105 |
| migration_paths | 3981 |
| kinetic_networks | 7 |
| transport_labels | 8249 |
| microstructure_features | 49 |
| imaging_records | 10 |
| crosswalk_registry | 1747 |

`materials_phases` rows are source-qualified phase assertions, not certified unique materials across sources. The 3,981 path records comprise 619 literature records plus 1,681 DFT and 1,681 paired BVSE records. The 8,249 label rows comprise distinct quantities/fidelities for these paths plus the 906 experimental controls; multiple labels on one path are not independent samples. Atomic arrays remain in original archives/JSON and are referenced without copying them into the database.

`source_inventory.csv`, `dataset_coverage_matrix.csv`, `external_file_inventory.csv`, `BIL_scan_inventory.csv`, `NLR_image_file_manifest.csv` and `tables/` supply machine-readable detail. The normalized BIL registry selects eight useful scans across six catalogue sample IDs; the complete 128-scan/74-sample original catalogue remains available. This is selective metadata integration, not ingestion of 128 scientific image volumes.

Original references include [LiTraj](https://doi.org/10.1038/s41524-025-01571-z), [Devi et al.](https://doi.org/10.1038/s41597-025-06196-x), [OBELiX](https://doi.org/10.1039/D5DD00441A), [CaltechDATA](https://doi.org/10.22002/23mvv-6gk43), [Laskowski supplement](https://authors.library.caltech.edu/records/64j4e-7fx68), [synthesis recipes](https://doi.org/10.1038/s41597-019-0224-1) and [UMA data](https://doi.org/10.6084/m9.figshare.32221506). Each original literature reference remains attached to its source record. Historical source licenses are inherited, not re-certified or replaced by a repository-wide license here.
