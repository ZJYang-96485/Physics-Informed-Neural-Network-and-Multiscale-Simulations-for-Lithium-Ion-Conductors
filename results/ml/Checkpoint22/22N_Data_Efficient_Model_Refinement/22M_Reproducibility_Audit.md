# Checkpoint 22M reproducibility

| scheme         | model   |   records |   groups |   group_MAE_eV |
|:---------------|:--------|----------:|---------:|---------------:|
| framework      | Median  |      1681 |      826 |       0.486058 |
| framework      | XGBoost |      1681 |      826 |       0.241391 |
| framework      | GP      |      1681 |      826 |       0.230395 |
| framework      | AIGINN  |      1681 |      826 |       0.227559 |
| host_chemistry | Median  |      1681 |      594 |       0.507852 |
| host_chemistry | XGBoost |      1681 |      594 |       0.264498 |
| host_chemistry | GP      |      1681 |      594 |       0.25067  |
| host_chemistry | AIGINN  |      1681 |      594 |       0.244105 |

All saved outer predictions were replayed for the four principal BVSE-assisted models, including all three neural seeds. Records, splits, group weights and target match. Neural predictions are averaged across seeds before group MAE. The comparison is identical-population but not independent-source validation. Historical GP/NN hyperparameters and preprocessing remain recorded in 22M model.json files. No historical model was refitted.
