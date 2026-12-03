# Checkpoint 22D — Paired BVSE–DFT residual learning

## Physical hypothesis

The independent low-fidelity calculation can encode path information absent from compact structural features, but its systematic discrepancy from DFT must be learned. Following established[Δ-learning](https://doi.org/10.1021/acs.jctc.5b00099), test

$$\Delta E_i=E^{DFT}_i-E^{BVSE}_i,\qquad\widehat E^{DFT}_i=E^{BVSE}_i+f_\theta(\mathbf X_i,E^{BVSE}_i).$$

Every inner/outer fit forms its own residual target from training rows only. Direct and residual comparisons use exactly corresponding independent preconditioners, identical held-out records, and matched tree/forest parameters. No 122 k scalar substitution, formula-level path matching,NEB geometry or global residual calibration is allowed.

| task | model_id | Group MAE (eV) | Pooled MAE (eV) | RMSE (eV) | R² |
|---|---|---|---|---|---|
| B | GP | 0.2434 | 0.2354 | 0.3767 | 0.7725 |
| B | RF | 0.2558 | 0.2524 | 0.3968 | 0.7476 |
| B | XGB_sym_depth3 | 0.2609 | 0.2617 | 0.4005 | 0.7429 |
| B | XGB_sym_pseudo | 0.2678 | 0.2758 | 0.4482 | 0.6779 |
| C | GP | 0.2264 | 0.2211 | 0.3532 | 0.7999 |
| C | Linear_BVSE | 0.3139 | 0.3160 | 0.4619 | 0.6580 |
| C | RF | 0.2326 | 0.2310 | 0.3724 | 0.7776 |
| C | Raw_BVSE | 0.6348 | 0.6038 | 1.1339 | -1.0614 |
| C | Residual_RF | 0.2377 | 0.2329 | 0.3848 | 0.7626 |
| C | Residual_XGB_depth3 | 0.2622 | 0.2563 | 0.4179 | 0.7200 |
| C | Residual_XGB_pseudo | 0.2905 | 0.2947 | 0.5860 | 0.4495 |
| C | XGB_sym_depth3 | 0.2416 | 0.2406 | 0.3751 | 0.7745 |
| C | XGB_sym_pseudo | 0.2483 | 0.2536 | 0.4219 | 0.7146 |

## Does correction help unseen structures?

| model_A | model_B | delta_group_MAE_eV | lower95_eV | upper95_eV | A_better_each_seed | improvement_gate |
|---|---|---|---|---|---|---|
| Residual_XGB_depth3 | XGB_sym_depth3 | 0.0205 | 0.0091 | 0.0329 | False | False |
| Residual_XGB_pseudo | XGB_sym_pseudo | 0.0422 | 0.0203 | 0.0672 | False | False |
| Residual_RF | RF | 0.0052 | -0.0042 | 0.0144 | False | False |

Negative deltas favor residual correction. The interval resamples the 826 represented structure-group error differences, after averaging seeds; it does not resample training/retrain models or assert independent experimental specimens. Passing a residual-versus-direct comparison does not establish superiority over every GP/RF comparator.

Training loss is group weighted, with weight proportional to 1/path-count in each training group. PseudoHuber uses the retained 0.25 eV slope; depth 3 uses the retained squared-error recipe. Linear BVSE calibration is fitted only on training data. Outputs remain original DFT profile ranges, not automatically directional activation barriers, free-energy barriers or conductivity labels.

The original raw paired BVSE predictions and all unfavorable corrections remain available. This checkpoint adapts the established residual-learning idea to verified same-structure/same-edge supervision and strict grouped validation; it does not claim Δ-learning itself as a new method.

`BVSE_residual_training_diagnostics.csv` records each outer training partition's DFT/BVSE/residual spread and discrepancy correlation. `BVSE_heldout_error_by_input_range.csv` separates errors by the independently available BVSE range. These diagnose why subtracting a noisy low-fidelity value can make the correction harder to learn; they are correlations and target-parameterization effects, not proof of a new physical mechanism. The direct model can downweight BVSE, whereas residual prediction must cancel its errors before adding it back.
