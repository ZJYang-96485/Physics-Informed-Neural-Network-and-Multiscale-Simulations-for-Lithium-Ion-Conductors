# Checkpoint 22D — Baseline reproduction and task integrity

## Zero-fit replay

591 saved metric rows and 15 baseline integrity/interface checks were reproduced with **zero baseline refits**. Saved fold predictions match original target values. The original 69 split assignments preserve their record/group membership; the historically published row split remains explicitly distinguished from strict structure blocking.

Existing XGBoost native JSON weights and standalone neural readout weights were loaded and used for finite prediction smoke checks. Published bulk ALIGNN tensor SHA256 is`9b9649407df3d11f8a671946fd63da8231c494814516576b2823b985190048a9`. The original 319-tensor strict-load evidence and frozen endpoint/bank encodings are hash verified; the two-hour CP21 extraction was not repeated. Feature registry SHA256 is`89dc29930a0deab6ea8edbf61e9d8e0902c94350315c1af8ab06671d596a0fe7`.

The canonical prior manifests and frozen baselines pass 9,168 checks. One previously documented CP19 Appendix-output-clearing discrepancy remains recorded in the inherited audit; its current bytes are protected and it is not a new 22D modification. Historical HEAD assertions were not reused.

## Exact task contracts

| task | paths | ions | primary_groups | target | action |
|---|---|---|---|---|---|
| A | 61.0000 | 28Li;33Na | 4.0000 | original reported literature DFT Em;do not silently reinterpret its directional/range convention | reuse verified CP21 D_conservative_LOGO predictions;no new tuning |
| B | 1681.0000 | Li only | 826.0000 | original PBE max(image energies)-min(image energies),eV | nested5outer/3inner group validation |
| C | 1681.0000 | Li only | 826.0000 | same original PBE profile range as B,eV | exact paired preconditioner only;direct vs residual prediction |
| D | unavailable | separate retrospective | unavailable | original post-target diagnostic only | preserved;no prospective admission |
| E | 0.0000 | future | 0.0000 | mobility/conductivity require accepted kinetics and transport | not trained |

The source CP21`task_contracts_v1.json` remains byte-preserved in its original location and is hash-registered in the protocol. `task_contracts_original_v1.json` is a formatting-normalized semantic copy; parsed JSON equality is tested, so its different byte hash does not imply a changed task. Task A's contract says original reported literature Em; it is **not silently redefined** as a universal directional or profile-range quantity. TasksB/C retain max(all DFT image energies)−min(all DFT image energies), in eV. The corresponding BVSE scalar is an independent input, not a replacement DFT label, and does not come from BVSE 122 k.

## Cathode evidence remains limited

| branch | model_id | n_paths | n_groups | mae_eV | group_balanced_mae_eV | r2 |
|---|---|---|---|---|---|---|
| XGBoost | GP | 61 | 4 | 0.2769 | 0.2766 | -0.0304 |
| XGBoost | Median | 61 | 4 | 0.2901 | 0.2933 | -0.0852 |
| XGBoost | RF | 61 | 4 | 0.3024 | 0.3415 | -0.1182 |
| XGBoost | XGB | 61 | 4 | 0.3041 | 0.3339 | -0.1420 |
| IonPath_ALIGNN | Frozen_Ridge | 61 | 4 | 0.3094 | 0.2881 | 0.0051 |
| IonPath_ALIGNN | Gated_Physics | 61 | 4 | 0.2992 | 0.2421 | -0.1737 |
| IonPath_ALIGNN | Regularized_MLP | 61 | 4 | 0.3631 | 0.3432 | -0.7776 |

These are existing strict four-component predictions for 61 paths, 28 Li/33 Na, 23 verified framework groups and 12 source papers. They preserve unfavorable results and do not support cathode-model promotion. Ten historical connected groups, 23 framework groups and four conservative components are different dependency definitions; the smaller effective population is not inflated by counting paths.

New fits rerun the CP21 selected B PseudoHuber and C depth-3 recipes only on the **new frozen outer folds**, where a matched comparison is required. This does not repeat already verified historical baseline experiments. Historical/new outer scores are not treated as paired identical-split estimates. [CP21 results](../../Checkpoint21/Checkpoint21_Model_Comparison.md)remain unchanged.
