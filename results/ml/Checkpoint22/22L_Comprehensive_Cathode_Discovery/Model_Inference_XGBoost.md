# XGBoost inference audit

Native XGBoost boosters and their original feature/preprocessing JSONs are loaded read-only. The [model registry](frozen_model_registry.csv), [artifact hashes](frozen_model_artifacts.csv), [training memberships](frozen_model_training_membership.csv.gz) and [executed lineage](inference_model_artifact_lineage.csv) identify every selected model. All original weights and validation assignments are preserved.

Task A uses12 source-compatible scalar features on 14 new queries; its61-record training has the NAMP quality caveat. D B/C use the saved selected recipes and frozen features, including exact paired BVSE only when C requires it. No new fit, tuning, native feature importance or calibration occurs. Candidate values and failures are retained. The historical non-promotion finding is unchanged; narrow-cohort replay results do not overturn the earlier median/GP comparisons.
