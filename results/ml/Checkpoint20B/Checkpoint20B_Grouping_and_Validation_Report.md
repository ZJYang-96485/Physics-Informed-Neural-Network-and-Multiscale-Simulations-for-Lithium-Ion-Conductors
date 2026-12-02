# Grouping and validation

The typed edge registry separates exact source identity, source path identity, exact initial/final geometry, full-coordinate structural correspondence, host-coordinate correspondence, papers, host/full compositions and historical group membership. Sparse spanning edges represent classes rather than listing every pair. Composition edges are similarity evidence only and never establish a path identity.

Exact endpoint fingerprints sort species/coordinates, wrap periodic images and round lattice/fractional coordinates to eight decimals. They do not themselves normalize arbitrary origin/rotation. Full/host `StructureMatcher` comparisons use ltol0.05, stol0.10, angle3°, primitive normalization, no volume scaling or supercell attempts. Host matching removes the explicit mobile species. These are coordinate-evidenced blocking groups under fixed tolerances, not certified ICSD phase identities. The connected closure of tolerance matches does not prove every pair is an identical framework. Unknown mobile species remain unavailable. No cross-record exact NEB-path duplicate was established.

| Protocol | B61 groups | Outer evaluations | Interpretation |
|---|---:|---|---|
| A historical |10 | Original3fold+10LOGO | Reproduces original train/test membership; identity purge removes0 historical training rows |
| B paper |12 |3fold+12LOGO | Entire source papers excluded; different question from host-framework generalization |
| C coordinate framework |23 |3fold+23LOGO | Host-coordinate correspondence holdout; papers may be shared |
| D conservative |4 |4LOGO only | Old composition/paper-transitive blocks; not four crystallographic frameworks |

All58 splits protect source/path identity, exact endpoint and full-structure correspondence. B additionally protects papers, C protects host groups. D has only three training blocks per outer fold and is a severe sensitivity, not a robust new benchmark. The old GLOBAL-004 includes384 records across43 papers and47/61 B paths; that transitive dependency component is never renamed a framework.

Three inner grouped folds select recipes using equal-group MAE and the frozen0.01eV simplicity rule. Preprocessing, weights, filtering, PCA, residual cross-fitting and ensemble selection use the allowed training partition only. Protocol-specific grouping is respected inside selection. `fit_lineage.csv`, transform lineage and inner-ensemble lineage are numerically audited against every permitted outer training set. No identifier, paper or evidence flag enters a feature matrix.

The future broad-transfer purge function excludes held-out records/path IDs, endpoint/full-structure matches, paper matches forB and host matches forC. Composition-only and old-global exclusion are separately labeled sensitivities. Remaining Li/Na pool counts range208–247 for typed primary purges,189–247 for composition sensitivity and55–244 for conservative sensitivity across all listed splits. These counts are source records, not independent frameworks. No broad-transfer model is claimed.

Sources: implementation and generated registries in `Validation/`; exact historical memberships/old global components from preserved19/20A artifacts. Separate observed-data results remain developmental because multiple comparisons share this small literature sample.
