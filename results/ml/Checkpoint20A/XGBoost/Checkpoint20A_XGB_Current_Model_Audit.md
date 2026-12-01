# Checkpoint 20A-XGB — current-model audit

**Scope confirmed by the user:** prepare the next controlled training checkpoint. No new estimator is fitted, no hyperparameters are selected from new outer predictions, and no improvement is claimed. Existing CP19 scores are reproduced from saved predictions; new experiment rows are explicitly `planned_not_trained` with missing scores.

## Preserved state

Frozen 1,319 project inputs as received. Git HEAD: `bc65b6f23f08c9b842cfb8d549cc2da421b8c15a`. The only difference from the original CP19 bundle is the user-cleared output/execution state in `XGBoost_Appendix.ipynb`; cell types and source text are unchanged relative to HEAD. That current notebook is preserved, not regenerated. All prior CP19 files and current hashes are protected by the new manifest. No commit/push.

## Exact model contract and replay

CP19 final model: 12 ordered features, 61 confirmed-cathode paths, 28 Li / 33 Na, ten original connected groups. Native JSON SHA-256 is `d2bebd5e9b29ff170b021e5f3f054299e38635657f7e36e99e0334810e40a645`. The 80-tree, depth-1 squared-error model uses learning rate0.05, min-child-weight5, lambda20, alpha0.1, subsample/colsample0.8, gamma0, seed404, one CPU thread, histogram splitting. The initial and endpoint features predict individual reported DFT barriers for already enumerated paths, not conductivity.

Replayed all61 serialized native predictions through the strict interface exactly; replayed all three saved outer models against their OOF CSVs; independently recomputed all72 aggregate population/model/validation results. Existing three-fold nested selection, group-preserving lineage, training-only medians and CP19 stability outputs were inspected. This is a serialization/prediction audit, not a rerun of all 1,551 historical fits; exact fitting repetition is deferred with new training. The final all-B estimator must never be scored as if its training rows were held out.

| feature_order | feature_name | units |
| --- | --- | --- |
| 1 | feat_mobile_ion_Na | dimensionless |
| 2 | robust_hop_length_A | angstrom |
| 3 | feat_mobile_ion_density_1e22_cm3 | 1e22 cm^-3 |
| 4 | feat_volume_per_atom_A3 | angstrom^3/atom |
| 5 | cp19_host_Z_mean | dimensionless |
| 6 | cp19_host_Z_std | dimensionless |
| 7 | feat_host_fraction_O | fraction |
| 8 | feat_host_fraction_F | fraction |
| 9 | feat_host_fraction_P | fraction |
| 10 | cp19_initial_radial_distortion | dimensionless |
| 11 | cp19_initial_anion_q4 | dimensionless |
| 12 | cp19_initial_point_voronoi_A3 | angstrom^3 |

## Existing performance

| model_id | validation | mae_eV | group_balanced_mae_eV | rmse_eV | r2 |
| --- | --- | --- | --- | --- | --- |
| CP19_historical_M0 | LOGO | 0.2929 | 0.2670 | 0.4149 | -0.0981 |
| CP19_historical_M9 | LOGO | 0.2946 | 0.2705 | 0.3998 | -0.0197 |
| CP19_historical_Ridge_M2 | LOGO | 0.3224 | 0.3093 | 0.4714 | -0.4175 |
| CP19_historical_XGB_nested_selection | LOGO | 0.2949 | 0.2699 | 0.4036 | -0.0391 |
| CP19_historical_M0 | threefold | 0.2858 | 0.2607 | 0.4147 | -0.0970 |
| CP19_historical_M9 | threefold | 0.2820 | 0.2539 | 0.3915 | 0.0225 |
| CP19_historical_Ridge_M2 | threefold | 0.3234 | 0.2938 | 0.4706 | -0.4123 |
| CP19_historical_XGB_nested_selection | threefold | 0.2849 | 0.2595 | 0.3970 | -0.0054 |

`CP19_historical_M9` is fixed-P0 M9 with train-only compact filtering. `CP19_historical_XGB_nested_selection` is a procedure whose selected representation/parameters vary by fold. Neither is a direct OOF estimate for the final all-B M9/P1 fit. Future X0 refits the frozen12-feature/configuration contract only on each training fold.

## Importance and interface

Existing feature stability shows varying selected representations across the three folds. Gain/SHAP are descriptive and correlated features cannot be assigned unique causal effects. Interface/schema/units, incomplete/extrapolative/incompatible handling, nearest-record diagnostics and no-imputation behavior remain unchanged. Domain distances are warnings and CP19 has no calibrated individual prediction interval.

## Installed compatibility

XGBoost3.4.1 and sklearn1.9.0 are installed. Zero-update native configuration validation accepts squared, absolute and pseudo-Huber objectives. Linear booster is available but deprecated; its warning is recorded. GP constructor/import is available. New fitting and convergence were not tested here. Official stable documentation currently identifies XGBoost3.4.2 / sklearn1.9.1, so local checks take precedence for API availability.

The published neural-network study by [Devi et al. (2026)](https://doi.org/10.1038/s41524-026-01972-8) demonstrates feasibility and supplies a literature reference baseline. Its reported test MAE of 0.261 eV uses 619 mixed-chemistry paths and a different split; it is not a minimum error guaranteed on our cathode holdouts. A matched project benchmark requires the same eligible records, target definitions and connected-group splits. No neural model or IonPath-ALIGNN is implemented or assumed superior here.
