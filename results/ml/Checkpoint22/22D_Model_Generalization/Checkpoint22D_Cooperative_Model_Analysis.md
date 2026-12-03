# Checkpoint 22D — XGBoost/AIGINN cooperation

## No forced ensemble

Both branches remain independently executable. In each outer-training partition, three-fold group OOF predictions select the XGBoost member, the neural member and neural weight α∈{0,0.25,0.5,0.75,1}. A 0.005 eV tie preference favors the smaller neural contribution, including zero. No outer target selects a weight; no neural head is trained on uncrossfitted XGBoost residuals.

| task | ensemble_neural_weight | outer_fold_seed_selections |
|---|---|---|
| B | 0.0000 | 11 |
| B | 0.2500 | 4 |
| C | 0.0000 | 2 |
| C | 0.2500 | 13 |

| task | model_id | Group MAE (eV) | Pooled MAE (eV) | RMSE (eV) | R² |
|---|---|---|---|---|---|
| B | AIGINN_selected | 0.3047 | 0.3162 | 0.5121 | 0.5796 |
| B | GP | 0.2434 | 0.2354 | 0.3767 | 0.7725 |
| B | Inner_selected_ensemble | 0.2636 | 0.2689 | 0.4329 | 0.6995 |
| B | RF | 0.2558 | 0.2524 | 0.3968 | 0.7476 |
| B | XGB_selected | 0.2653 | 0.2705 | 0.4343 | 0.6976 |
| C | AIGINN_selected | 0.2493 | 0.2530 | 0.3910 | 0.7549 |
| C | GP | 0.2264 | 0.2211 | 0.3532 | 0.7999 |
| C | Inner_selected_ensemble | 0.2407 | 0.2435 | 0.3959 | 0.7487 |
| C | RF | 0.2326 | 0.2310 | 0.3724 | 0.7776 |
| C | Residual_RF | 0.2377 | 0.2329 | 0.3848 | 0.7626 |
| C | XGB_selected | 0.2458 | 0.2485 | 0.4066 | 0.7349 |

## Is cooperation justified?

| task | model_B | delta_group_MAE_eV | lower95_eV | upper95_eV | A_better_each_seed | improvement_gate |
|---|---|---|---|---|---|---|
| B | XGB_selected | -0.0017 | -0.0037 | 0.0002 | True | False |
| B | AIGINN_selected | -0.0410 | -0.0545 | -0.0268 | True | True |
| B | GP | 0.0202 | 0.0063 | 0.0347 | False | False |
| B | RF | 0.0078 | -0.0007 | 0.0156 | False | False |
| C | XGB_selected | -0.0052 | -0.0076 | -0.0027 | True | True |
| C | AIGINN_selected | -0.0086 | -0.0165 | -0.0009 | True | True |
| C | GP | 0.0142 | 0.0025 | 0.0259 | False | False |
| C | RF | 0.0081 | 0.0011 | 0.0150 | False | False |
| C | Residual_RF | 0.0029 | -0.0083 | 0.0140 | False | False |

A gain over the weaker member is insufficient:the ensemble must also beat the strongest applicable GP/RF comparator and both selected individuals reproducibly. Paired group-bootstrap intervals and all three seeds are retained; any failed gate prevents a superiority claim. Architecture/weights are not changed after viewing these tests.

Signed/absolute error correlations, model disagreement and neural-smaller-error fractions are retained by outer fold/seed in`error_complementarity.csv`. Group-specific errors identify which structures favor either branch. Correlation or disagreement alone does not establish calibrated uncertainty or useful cooperation. The complete weight/selection lineage is replayed by automated tests.
