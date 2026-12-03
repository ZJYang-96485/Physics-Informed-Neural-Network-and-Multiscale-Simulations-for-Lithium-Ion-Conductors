# Checkpoint 22D — Executive report

**The framework now evaluates unseen-structure prediction with nested group validation, paired fidelity correction, three-seed sensitivity and explicit prediction-stage checks.** No candidate satisfies all pre-registered superiority criteria against the strongest applicable classical comparators. No result qualifies a material for cathode design or conductivity prediction.

## Controlled comparison

Task B uses independent parent/edge inputs; Task C additionally uses the exact corresponding BVSE preconditioner. Both retain all 1,681 original DFT profile-range targets and 826 coordinate blocking groups. Every candidate uses identical frozen five-fold outer assignments and three-fold inner selection. Existing 61-path Li/Na cathode results are reused under their four conservative dependency components, without new tuning.

| task | model_id | Group MAE (eV) | Pooled MAE (eV) | RMSE (eV) | R² |
|---|---|---|---|---|---|
| B | AIGINN_selected | 0.3047 | 0.3162 | 0.5121 | 0.5796 |
| B | GP | 0.2434 | 0.2354 | 0.3767 | 0.7725 |
| B | Inner_selected_ensemble | 0.2636 | 0.2689 | 0.4329 | 0.6995 |
| B | Median | 0.4863 | 0.4981 | 0.8347 | -0.1170 |
| B | RF | 0.2558 | 0.2524 | 0.3968 | 0.7476 |
| B | XGB_original_recipe | 0.2681 | 0.2760 | 0.4486 | 0.6774 |
| B | XGB_selected | 0.2653 | 0.2705 | 0.4343 | 0.6976 |
| C | AIGINN_selected | 0.2493 | 0.2530 | 0.3910 | 0.7549 |
| C | GP | 0.2264 | 0.2211 | 0.3532 | 0.7999 |
| C | Inner_selected_ensemble | 0.2407 | 0.2435 | 0.3959 | 0.7487 |
| C | Median | 0.4863 | 0.4981 | 0.8347 | -0.1170 |
| C | RF | 0.2326 | 0.2310 | 0.3724 | 0.7776 |
| C | Residual_RF | 0.2377 | 0.2329 | 0.3848 | 0.7626 |
| C | XGB_original_recipe | 0.2412 | 0.2402 | 0.3756 | 0.7738 |
| C | XGB_selected | 0.2458 | 0.2485 | 0.4066 | 0.7349 |

Numbers are means of seed-specific scores, not scores selected from outer tests. The observed strongest fixed models below are descriptive comparisons; all-data inference recipes were selected independently by training-only grouped validation.

| task | family | observed_fixed_model | group_MAE_eV | pooled_MAE_eV | input_status |
|---|---|---|---|---|---|
| B | XGBoost fixed controls/refinements | XGB_sym_depth3 | 0.2609 | 0.2617 | symmetry-safe pre-target |
| B | AIGINN fixed readouts | Gated_Physics | 0.2996 | 0.3133 | symmetry-safe pre-target |
| B | Classical comparators | GP | 0.2434 | 0.2354 | symmetry-safe pre-target |
| C | XGBoost fixed controls/refinements | XGB_original_recipe | 0.2412 | 0.2402 | legacy orientation-dependent control |
| C | AIGINN fixed readouts | Gated_Physics | 0.2476 | 0.2516 | symmetry-safe pre-target |
| C | Classical comparators | GP | 0.2264 | 0.2211 | symmetry-safe pre-target |

## What changed and why

- Tested direct versus residual XGBoost/RF on exactly paired BVSE–DFT paths. Residual targets are formed separately in each fitting partition.
- Reused the unchanged published frozen ALIGNN encoder. Five existing readouts include one bounded path-conditioned MLP; no new graph architecture or backbone training was introduced.
- Added exactly five arithmetic endpoint-symmetry aliases. The input audit found 96 wrapped-endpoint pairs with multiple periodic offsets; 7 have numerically indistinguishable N1 representations at L₂≤10⁻⁴.
- Added group-purged family/environment and high-barrier stress tests, paired group-bootstrap comparisons, and a separate properly split GP calibration sensitivity.

## Practical decision

The bounded path-conditioned neural readout improves over its matched regularized N1 control on both tasks, but still does not surpass the strongest classical comparator. Residual XGBoost correction does not add value here, and cooperation does not justify promotion. This is a measured representation/generalization result, not a reason to force a new architecture.

Use the group/chemistry diagnostics to decide which independent structures and paths require new verified reference calculations. A low predicted profile range alone does not establish rates, stability, synthesis feasibility or electrode performance. Preserve GP/RF as comparators and allow zero neural contribution in cooperation. The NLR microstructure workstream remains separate after its failed RVE qualification; no microstructure labels or features were attached to LiTraj.

Execution:2659 estimator/optimizer fits, including interrupted work; 1266.9/7,200 charged worker seconds. Sampled worker CPU totals 1272.6 s. Peak RSS across all attempts is 1.59 GiB; one guarded attempt is retained separately. Numerical resource recovery preserved the failed attempt and charges; model candidates/splits did not change. Tests, executed notebook, source/output hashes and exact elapsed project time are in the final execution summary. All CP17–22C files are preserved. **No commit or push; stop for review.**
