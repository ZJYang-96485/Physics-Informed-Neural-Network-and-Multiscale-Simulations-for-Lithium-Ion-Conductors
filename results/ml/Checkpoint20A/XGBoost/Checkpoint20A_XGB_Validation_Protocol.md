# Checkpoint 20A-XGB — prospective validation protocol

**Scope confirmed by the user:** prepare the next controlled training checkpoint. No new estimator is fitted, no hyperparameters are selected from new outer predictions, and no improvement is claimed. Existing CP19 scores are reproduced from saved predictions; new experiment rows are explicitly `planned_not_trained` with missing scores.

## Prespecified experiments

| recipe_id | feature_block | weighting | hypothesis |
| --- | --- | --- | --- |
| X0_CP19_fixed | CP19_12 | unweighted | Exact frozen CP19 input/parameter contract, refitted only within each future training fold. |
| X1_group_weighted | CP19_12 | equal_group | Isolate path-count dominance under equal-group training loss. |
| X2_endpoint_depth2 | Endpoint_compact | equal_group | Permit limited local geometry interactions. |
| X3_endpoint_depth3 | Endpoint_compact | equal_group | Depth sensitivity with stronger leaf/weight constraints. |
| X4_unweighted_depth2 | CP19_12 | unweighted | Conservative depth sensitivity on the frozen representation. |
| X5_absolute | Endpoint_compact | equal_group | Training objective aligned with absolute-error evaluation. |
| X6_robust | Endpoint_compact | equal_group | Prespecified 0.25 eV robust-loss transition; Hessian leaf constraint is not a row count. |
| X7_interactions | Endpoint_compact | equal_group | Disjoint chemistry versus geometry interaction blocks; no monotonic law assumed. |
| X8_linear | CP19_12 | equal_group | Deprecated but locally available; sensitivity only, no silent replacement. |
| X9_crossfit_residual | CP19_12 | equal_group | Cross-fitted Ridge base residuals, all stages inside current training groups. |

Exactly ten recipes are proposed; there is no Cartesian parameter grid. All80/120/160-tree, learning-rate0.05/0.03/0.02 combinations and depth1/2/3/leaf constraints are fixed before new fitting. The linear booster uses deterministic coordinate descent and training-only scaling; it is deprecated in the installed version and is a sensitivity comparison. The pseudo-Huber transition is fixed at0.25eV; its Hessian-based min-child-weight is not a literal sample count.

Nine feature blocks are compared under one fixed depth2, equal-group,120-tree recipe. Initial/final/delta triplets are algebraically redundant, so model blocks use initial+delta, with full definitions retained in the registry. Outer ablation results never select a new recipe. The compact endpoint candidate is specified now, rather than chosen after inspecting future outer errors.

## Resampling and selection

Preserve original threefold/LOGO for the cathode-only task. Use full-source components for broad tasks and the explicit component purge for cathode transfer. Every outer training set gets three inner connected-group folds. Training-only medians fill numerical feature gaps; all-empty/constant columns are removed except constants retained by frozen CP19. Ridge/GP/linear scaling is fitted on training data. No missingness flags, source/framework IDs, XC/source labels or post-target quantities enter predictors.

Choose by inner equal-group MAE, with0.01eV practical-equivalence band followed by fewer features, simpler recipe, depth/tree count, pooled MAE and stable ID. The band is not an uncertainty interval. The residual recipe fits a Ridge base by inner group cross-fitting, learns residuals only from those OOF base predictions, then fits a full-training base; both stages remain inside the current training fold. No outer residual is used in model construction.

Report pooled MAE/RMSE/R², equal-group MAE, per-fold/per-framework residuals, Li/Na summaries, high-barrier strata, negative raw outputs and dominant-group sensitivity. Keep outliers. Score-only C01 exclusion is labeled distinctly from any future training-ablation run. No clipping of negative predictions or external-test selection is allowed. Separate results by source/task and target definition.

## Baselines and uncertainty

Median uses current training targets only. Ridge alpha10 and a fixed Matérn3/2 GP use the same eligible rows/splits; GP optimizer/restarts are disabled. The GP's conditional standard deviation includes its specified white-noise term in normalized-target units and is converted by sklearn to target units. It is assumption-dependent, not guaranteed calibration on unseen chemistries. XGBoost uncertainty is reported as spread across at most12 training-group-deletion fits of the selected recipe; no outer targets enter this procedure. It is model instability, not a validated prediction interval. CP19 retains predictive_uncertainty=None.

All previous outer results are developmental. Confirmatory claims require new independent frameworks held untouched during model design, after source/role/protocol verification. A threefold improvement with a LOGO failure cannot promote XGBoost2.0. No all-B final model is refitted or replaced in this checkpoint. The current protocol contains a version2 prose-only registry clarification; immutable v1 registry/protocol copies remain available. All feature values, units, equations, recipes and validation rules are identical across these metadata versions.

## Execution contract

The training script defaults to a no-fit dry run, checks protocol-pinned input hashes, and requires explicit --run and a new --output directory for future fitting. It refuses overwriting prior runs. Broad feature generation is a separate explicit script, retaining all619 records and eligibility reasons. The154 new-source records never enter automatically. The new learner has unit-tested preprocessing, purge and selection guards; numerical fitting/convergence of the new recipes is intentionally unrun. API configuration checks alone are not performance validation.

Source guidance: [XGBoost parameters](https://xgboost.readthedocs.io/en/stable/parameter.html), [interaction constraints](https://xgboost.readthedocs.io/en/stable/tutorials/feature_interaction_constraint.html), [sklearn GP](https://scikit-learn.org/stable/modules/gaussian_process.html), and the preserved CP19 Roberts2017/VarmaSimon2006/CawleyTalbot2010 methodological evidence.
