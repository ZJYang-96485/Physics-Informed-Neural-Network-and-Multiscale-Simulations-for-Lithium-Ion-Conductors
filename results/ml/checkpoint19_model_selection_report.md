# Checkpoint 19 — model-selection decision

The training-only full-B rule selects **M9 / P1_stump**, with 12 retained inputs, 80 trees, depth 1, learning rate 0.05, minimum child weight 5, lambda 20, alpha 0.1, row/column subsampling 0.8, gamma 0, seed 404, one CPU thread and histogram splitting. The estimator is retained as an exploratory, executable artifact because it has compact, audited physical inputs and conservative complexity. It is **not** a validated improvement over the median, and is not selected merely because one outer score is smallest.

Fixed-P0 M9 gives three-fold MAE 0.28197 eV against median 0.28583 eV (1.35% lower), but LOGO 0.29460 against 0.29286 eV. The nested selection procedure gives three-fold 0.28486 and LOGO 0.29489 eV; LOGO group-balanced MAE is 0.26986 against 0.26701 eV. Small three-fold gains are not stable across validation schemes. All primary R² values of the nested procedure are negative. The 5,000-resample paired group-bootstrap LOGO equal-group difference is +0.00285 eV, with conditional nominal 95% range −0.05084 to +0.05269 eV. This resamples saved predictions without refitting and does not provide calibrated uncertainty or guaranteed coverage.

The proper development decision is to freeze this exploratory baseline and wait for independently verified cathode frameworks and path-resolved structural information before increasing complexity. Do not deploy it as a confident materials-selection model. Feature gain, SHAP and held-out permutations are diagnostic outputs, not another feature-selection loop.

| validation_protocol | model_id | mae_eV | rmse_eV | r2 | group_balanced_mae_eV | mae_improvement_vs_median_pct |
| --- | --- | --- | --- | --- | --- | --- |
| LOGO | M0 | 0.2929 | 0.4149 | -0.0981 | 0.2670 | 0.0000 |
| LOGO | M2 | 0.2983 | 0.4232 | -0.1423 | 0.2968 | -1.8705 |
| LOGO | M7 | 0.3144 | 0.4290 | -0.1738 | 0.2844 | -7.3713 |
| LOGO | M8 | 0.3008 | 0.3980 | -0.0102 | 0.2815 | -2.7150 |
| LOGO | M9 | 0.2946 | 0.3998 | -0.0197 | 0.2705 | -0.5948 |
| LOGO | Ridge_M2 | 0.3224 | 0.4714 | -0.4175 | 0.3093 | -10.0808 |
| LOGO | XGB_nested_selection | 0.2949 | 0.4036 | -0.0391 | 0.2699 | -0.6940 |
| threefold | M0 | 0.2858 | 0.4147 | -0.0970 | 0.2607 | 0.0000 |
| threefold | M2 | 0.2935 | 0.4184 | -0.1168 | 0.2763 | -2.6874 |
| threefold | M7 | 0.3103 | 0.4306 | -0.1827 | 0.2949 | -8.5597 |
| threefold | M8 | 0.2906 | 0.3926 | 0.0168 | 0.2719 | -1.6576 |
| threefold | M9 | 0.2820 | 0.3915 | 0.0225 | 0.2539 | 1.3492 |
| threefold | Ridge_M2 | 0.3234 | 0.4706 | -0.4123 | 0.2938 | -13.1291 |
| threefold | XGB_nested_selection | 0.2849 | 0.3970 | -0.0054 | 0.2595 | 0.3372 |

Connected groups link paths sharing a framework or source paper. Original three-fold assignments are preserved; LOGO holds out each entire connected unit. No random row split is used. Candidate M2/M8/M9 and four prespecified configurations are selected by three-fold **inner** grouped validation in each outer training set. M9 removes constant features and $|r|\ge0.98$ correlations using only that training set.

Selection minimizes equal-group inner MAE, with a prespecified 0.01 eV practical band that favors fewer inputs, shallower trees and fewer trees. It is not a confidence interval. Full-data final selection repeats this rule on B. Nested outer scores evaluate the selection procedure, whose choices vary by fold; they do not directly validate the final full-B estimator. Earlier project decisions already inspected this same small cohort, so this is not an untouched external test (VarmaSimon2006; CawleyTalbot2010; Roberts2017).

$\mathrm{MAE}=n^{-1}\sum_i|y_i-\hat y_i|$, $\mathrm{RMSE}=\sqrt{n^{-1}\sum_i(y_i-\hat y_i)^2}$, and $\mathrm{gMAE}=G^{-1}\sum_g n_g^{-1}\sum_{i\in g}|y_i-\hat y_i|$. Group-balanced MAE prevents a large group from determining the result solely through its path count. $R^2$ compares squared error with variation around the held-out target mean; it is undefined for singleton folds.

The dataset contains only ten primary connected units; C01 contains 32/61 paths. Li/Na identity and chemistry are confounded. DFT functional, occupancy and original path protocol variation remain source uncertainties. Endpoint cell differences and equally shortest periodic images limit directional interpretation. Geometric proxies omit transition-state relaxation, electronic effects and a complete vacancy network. The model has not demonstrated reliable superiority over the median on unseen groups and must not rank arbitrary Materials Project formulas for synthesis. Materials Project supplies candidate context elsewhere in the preserved project; the present labels and linked endpoints come from the literature-derived DFT source. Stability, synthesizability, conductivity, macroscopic mobility and electrode performance require separate evidence.

Full training-only trials: [sensitivity CSV](checkpoint19_hyperparameter_sensitivity.csv). Split lineage: [manifest](checkpoint19_outer_selection_manifest.csv). No additional configurations were introduced after inspecting outer predictions.
