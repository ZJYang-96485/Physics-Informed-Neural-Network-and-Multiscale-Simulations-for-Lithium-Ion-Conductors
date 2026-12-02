# Cross-fitting and leakage audit

The only neural weights are the checksum-pinned bulk-property checkpoint. No migration-fine-tuned model is loaded; no barrier-supervised backbone updates occur. Global feature extraction is target-independent, but pretraining crystal overlap cannot be ruled out.

For each outer training partition, new StandardScaler/PCA transforms are fitted only to that partition. For each ensemble inner fold, transforms and both predictors are refitted using only its inner training records. Outer targets never select recipe, alpha, seed, dimension count or feature block. Physical controls replay identically across the XGBoost and hybrid evaluations. `transform_lineage.csv` and `ensemble_crossfit_lineage.csv` are checked against the frozen split manifest.

The ordered sensitivity filters records with geometry-only rules, then uses the same eligible records for endpoint/path controls. It is not compared to61-path scores. No actual target intermediate configuration, force, energy, saddle label, paper ID or framework ID is an input.

Serialized neural readout uses explicit float64 scaler/PCA math and JSON coefficients; XGB models use native JSON. Round-trip checks pass. Future supervised encoder adaptation requires fully nested cross-fitting; globally fine-tuning before creating folds would invalidate this audit.
