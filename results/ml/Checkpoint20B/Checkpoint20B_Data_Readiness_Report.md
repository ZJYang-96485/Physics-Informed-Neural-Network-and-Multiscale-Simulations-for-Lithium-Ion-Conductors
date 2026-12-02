# Data readiness

| Population | Count | Status |
|---|---:|---|
| Established primary cathode B |61 paths,28Li/33Na | Retained unchanged;10 historical groups |
| Original literature source |619 records | All retained;468 strict one-periodic-position candidates and151 unresolved |
| Strict core descriptors |467 records | One strict Mg record lacks a recognized anion proxy; not declared a bad structure |
| Li/Na strict-core auxiliary pool |247 records | Feature-compatible auxiliary review pool, not247 verified cathode frameworks |
| FP-DeErr DFT references |154 paths,109Li/45Na,1,078 images | All quarantined; no new training labels |
| Combined source ledger |773 records | Before harmonization/deduplication, not773 independent training samples |

The data live in `Data/02_*`; original source files remain in Checkpoint20A. Target labels and source-record namespaces are preserved. `02_Original619_Record_Audit.csv` records identities, mover interpretation, XC, targets, geometry and provenance. `02_Curated_Database_v3.csv` is a source-separated ledger. It does not silently equate fidelity levels, conductivity and barriers.

The619 XC labels comprise545GGA,45GGA+U,19SCAN and10LDA. Detailed per-record calculation metadata is absent locally.76 source entries use the literal `SELF` marker instead of recoverable BibTeX; their paper relationships remain unresolved. The final grouping registry leaves those paper-group IDs blank with an explicit evidence status, rather than treating missing references as one known paper. This metadata correction changes none of the61 cathode memberships, split IDs, training records or model outputs; the earlier grouping CSV is preserved as v1.

## Endpoint availability and unresolved geometry

The original619 workflow independently reconstructs configurations using reported path information. Those record-linked inputs support a known-path, pre-target development experiment, but equivalence to original source-NEB endpoints and detailed per-record DFT protocols is not verified. See the [original data paper, Methods Workflow](https://www.nature.com/articles/s41597-025-06196-x). No target intermediate or peak index is a predictor. New deployment candidates must supply independent endpoints and an identified mover.

All151 generic strict-gate failures have different endpoint cells. The audit labels62 dominant-hop candidates,17 multiple-large-displacement cases and72 unresolved cases using fractional differences interpreted in the initial cell. These categories cannot uniquely identify relaxation versus strain or collective motion. They remain review candidates. Eight established B records already have mover indices from the earlier path-specific recovery audit; they support separate endpoint descriptors/embeddings, but not common-cell interpolation. The broad strict generator does not silently admit them. See `02_Geometry_Interpretation_Addendum.md`.

## New154 audit

There are152 direct source-to-DFT orientations and two unresolved orientations. All154 seven-image sequences retain atom ordering. Forward max(E)−E₀ and reverse max(E)−E₆ are preserved separately in `02_FPDeErr154_Review.csv`; continuity displacements are diagnostic, not proof of converged NEB. Source inputs are unrelaxed and are distinguished from finalized DFT reference images. Detailed DFT settings, cathode roles, independent relaxed endpoints and equivalence to the older reported Em convention remain unverified. Potential endpoint correspondences from20A are not verified path duplicates. No automatic label conversion or pooling is justified.

Sources: [FP-DeErr author data documentation](https://github.com/mogroupumd/FP-DeErr/blob/main/Ion_migration_NEB/data/README.md), [associated work](https://arxiv.org/abs/2609.05714), [data DOI](https://doi.org/10.6084/m9.figshare.33332610). These previously acquired files were inspected locally, not reacquired.

## Feature audit

`02_Feature_Registry_v3.csv` preserves the35-feature definitions, units, input requirements and leakage categories with clarified provenance. Group distributions and≥0.95 absolute Spearman redundancy pairs are saved separately. Initial/final/delta triplets are algebraically dependent; model blocks use initial plus delta. Cell-changing endpoint differences may include strain. Numerical differences below1e−10 are canonicalized to zero in tabular descriptors.

Point Voronoi volume partitions atomic points; it is not ion-accessible free volume. Occupied-ion number density is not vacancy/carrier density. Endpoint shortest displacement is not the true relaxed path. Straight-line clearance is not a transition-state bottleneck. The13 missing direction/clearance values among61 paths are handled by training-only imputation for recipes that need them; the19-feature compact set is complete. New-candidate inference rejects missing required features instead of silently imputing them.

Broad transfer has not been fitted. `Validation/broad_transfer_purge_audit.csv` audits174 primary/composition/conservative scenarios across58 splits. Typed gates are implemented and tested; original-source protocol/role harmonization and an immutable transfer experiment remain necessary. Binary Li/Na encoding cannot represent Mg/Ca/etc. as if they were Li.
