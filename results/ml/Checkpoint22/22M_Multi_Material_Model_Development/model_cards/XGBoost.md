# CP22M XGBoost

**Target:** nonspin-PBE sampled-profile max-minus-min energy range (eV). Not directional NEB, diffusivity, conductivity, synthesis probability or electrode rate capability.

Two conservative depth-2/3 boosted-tree configurations, selected only by inner group MAE. Equal-group training weights; 27 physical inputs, optional original paired BVSE. Native TreeSHAP additivity is checked.

Training population: 1,681 exact source paths, 826 coordinate groups, 594 conservative host components, Li-only, one publication. No new external DFT label, NAMP record or CP22L prediction is used as ground truth. Whole qualified computational population is used, not only the fifteen-system portfolio.

Outer comparison: three grouped folds, two inner folds, framework and host-chemistry schemes. Model/protocol versions and exact training IDs are in each `jobs/*/models/*/model.json`. All-data deployment refits are distinct from OOF models. Use `models.predict_saved(folder, feature_frame, frozen_embeddings, return_std=True)` for inference; this restores state without fitting. Missing inputs are errors, not imputed zeros.

Uncertainty: GP supplies conditional Gaussian observation SD. Neural three-seed spread is a sensitivity diagnostic. Trees do not provide a calibrated interval. No uncertainty is externally calibrated. Frozen-encoder pretraining overlap remains unresolved for neural models.

Known limits: heterogeneous cathode role, source/snapshot and electronic-protocol dependence; no Na/family/publication validation; unrelaxed LMSO proposal limitations; unresolved stable-site/TS qualification; unsupported new structures without exact input descriptors. Training success is separate from external physical reliability.
