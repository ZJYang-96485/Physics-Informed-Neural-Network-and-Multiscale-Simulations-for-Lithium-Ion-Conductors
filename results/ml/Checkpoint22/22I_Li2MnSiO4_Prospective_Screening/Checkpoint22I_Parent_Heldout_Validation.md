# Checkpoint 22I — Saved fold-2 lineage and two-path OOF evidence

The actual starting HEAD is `5dd535798a9b429f09443a3477205154c358e88d`, with a clean working tree. A fresh [preservation baseline](preservation_baseline.json) covers prior tracked and inherited source artifacts, including ignored CP22H UPFs. No old checkpoint main is executed.

|   seed |   training_records |   training_groups | XGB_recipe     | AIGINN_selected_kind   | parent_excluded   | saved_transform_statistics_verified   |
|-------:|-------------------:|------------------:|:---------------|:-----------------------|:------------------|:--------------------------------------|
|  22041 |               1325 |               661 | XGB_sym_depth3 | Path_MLP               | True              | True                                  |
|  22042 |               1325 |               661 | XGB_sym_depth3 | Path_MLP               | True              | True                                  |
|  22043 |               1325 |               661 | XGB_sym_depth3 | Path_MLP               | True              | True                                  |

All three jobs use 1,325 training records in 661 original parent-equivalence groups and exclude `parent_equivalence_6e1cd91494b2`. Its two records belong to outer fold 2. Saved XGBoost training IDs, all neural fitting/PCA/epoch-selection IDs, classical partitions, inner-OOF selection records and exported group lists were checked. Saved medians, graph-scaler means, physical means and float32-appropriate PCA orthogonality were independently verified without fitting transforms. Three saved XGBoost and neural adapter outputs were replayed on the two archived records using cached features/embeddings; see [reproduction](saved_OOF_prediction_reproduction.csv).

| source_record_id              | model_id        |   actual_eV |   mean_prediction_eV |   seed_SD_eV |   minimum_eV |   maximum_eV |   mean_absolute_error_eV |   signed_bias_eV |   absolute_error_of_mean_eV |
|:------------------------------|:----------------|------------:|---------------------:|-------------:|-------------:|-------------:|-------------------------:|-----------------:|----------------------------:|
| LiTrajDFT:mp-559240_3_5_0_0_0 | AIGINN_selected |      0.4973 |               0.5288 |       0.0190 |       0.5098 |       0.5479 |                   0.0315 |           0.0315 |                      0.0315 |
| LiTrajDFT:mp-559240_3_5_0_0_0 | GP              |      0.4973 |               0.5444 |       0.0000 |       0.5444 |       0.5444 |                   0.0471 |           0.0471 |                      0.0471 |
| LiTrajDFT:mp-559240_3_5_0_0_0 | XGB_selected    |      0.4973 |               0.5167 |       0.0153 |       0.5004 |       0.5309 |                   0.0195 |           0.0195 |                      0.0195 |
| LiTrajDFT:mp-559240_4_6_0_0_0 | AIGINN_selected |      0.7505 |               0.6130 |       0.0134 |       0.6052 |       0.6284 |                   0.1375 |          -0.1375 |                      0.1375 |
| LiTrajDFT:mp-559240_4_6_0_0_0 | GP              |      0.7505 |               0.5837 |       0.0000 |       0.5837 |       0.5837 |                   0.1669 |          -0.1669 |                      0.1669 |
| LiTrajDFT:mp-559240_4_6_0_0_0 | XGB_selected    |      0.7505 |               0.5083 |       0.0227 |       0.4848 |       0.5301 |                   0.2422 |          -0.2422 |                      0.2422 |

The archived targets are verified directly against CP22F's [reference verification](../22F_Provenance_and_Cathode_Qualification/pilot_existing_reference_verification.csv). Per-seed errors and signed biases remain in [raw OOF rows](known_path_OOF_per_seed.csv). MAE here is the mean of the three seed absolute errors for a particular path; absolute error of the seed mean is reported separately. GP results are retained as an existing comparator, not a new fit or candidate model.

Neither archived label calibrates, selects or corrects a candidate prediction. The lower-range path is predicted fairly closely, while all models underestimate the higher-range path. These records cannot establish external validation or broad generalization. Parent exclusion applies to migration-target fitting: possible parent-crystal exposure in the original bulk ALIGNN pretraining corpus is not ruled out. All-data inference refits are explicitly excluded.
