# Scientific figure captions

**Figure 1. CP22N_01_data_hierarchy**

1,681 Li-only profiles are nested in operational structure/host holdout groups from one source. Counts at different levels must not be added. Maximum group size is 12; no exact effective sample size is asserted.

**Figure 2. CP22N_02_group_learning_curves**

Budget-local inner selection at 20/40/60/80/100% of outer-training coordinate groups; three group-selection seeds and three fixed outer folds. Shading is SD across dependent fold/selection runs, not an independent-sample confidence interval. All use BVSE inputs.

**Figure 3. CP22N_03_matched_model_comparison**

Nested held-out-host comparison, averaging three neural seeds before evaluation. Bars are 95% held-out-group bootstrap intervals conditional on fitted splits. Small score differences are not proof of a winner.

**Figure 4. CP22N_04_held_out_parity**

Each of 1,681 records appears once as an outer test record per model. Target is sampled max-minus-min energy range, not a directional NEB barrier. Outliers remain visible.

**Figure 5. CP22N_05_physics_ablation**

Seven predeclared feature blocks use the same target records, outer host groups and four XGBoost tuning candidates. Endpoint/midpoint geometry is pre-target geometric information, not a target saddle. Ablation is predictive association, not causation.

**Figure 6. CP22N_06_frozen_transfer_control**

Real same-architecture random versus published bulk encoder caches; identical two-config readout search, train-only PCA, groups and three seeds. Both encoders are frozen. This comparison does not establish fully trained scratch-GNN superiority or full-backbone data efficiency.

**Figure 7. CP22N_07_retrospective_acquisition**

Equal host-component budgets, common initial 20%, three selection seeds and three fixed host test folds. Each round fits acquired labels only. Strategy differences reflect group-budget selection, not prospective label acquisition or equal DFT cost.

**Figure 8. CP22N_08_uncertainty_calibration**

Gaussian GP coverage is conditional and not externally calibrated. Separate proper-training/calibration/test groups produce group-maximum normalized conformal scores. Three neural seeds are only a spread diagnostic. Group exchangeability remains an assumption.

**Figure 9. CP22N_09_novelty_and_error**

Host-test descriptor distances use each outer GP training scaler. Training q95 excludes neighbors from the same host component. Quintile summaries are descriptive path averages; domain distance is not an accuracy guarantee.

**Figure 10. CP22N_10_material_diagnostics**

Only exact existing named profile records are shown, including the LNP control outside the 15-material portfolio. Very small material-group counts prohibit material-specific model or universal cathode claims.

**Figure 11. CP22N_11_portfolio_coverage**

Zeros remain explicit. Formula-level literature and legacy predictions are not inputs for the new profile model. All Na portfolio materials lack Li-to-Na validation; structural-family annotations are absent in the primary training table.

**Figure 12. CP22N_12_external_overlap**

Content-exact matches exclude version-local IDs and compiler metadata; near duplicates have matching rounded initial/final structure fingerprints but changed record content. Two unresolved Mg paths are not an independent Li/Na profile-range test. No external parity plot is fabricated.

**Figure 13. CP22N_13_applicability_and_proposals**

PCA is a whole-training descriptive projection, not model preprocessing or external validation. Four existing proposals are unrelaxed known-parent geometries. Predictions use structure-only deployment models; no missing BVSE is imputed, no conductivity or directional barrier is claimed.

**Figure 14. CP22N_14_training_feature_associations**

Training-only TreeSHAP contributions, averaged over three outer fits. Error bars are fold SD. These are conditional predictive associations in a correlated feature space, not mechanistic effects or proof that a parameter can be independently engineered.

**Figure 15. CP22N_15_multiscale_evidence_gates**

Conceptual handoff specification. A sampled-profile range is insufficient for Arrhenius rates or conductivity. NMC532 pore/CBD/RVE results remain separate from Li2MnSiO4 and NMC811; zero matched atomic-to-electrode training tuples are asserted.