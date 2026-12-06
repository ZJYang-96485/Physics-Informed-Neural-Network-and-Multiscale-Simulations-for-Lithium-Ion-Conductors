# Data guide

The current model uses [Dataset_P_Qualified_Profile_Ranges_v1.csv](../results/ml/Checkpoint22/22N_Data_Efficient_Model_Refinement/data/Dataset_P_Qualified_Profile_Ranges_v1.csv).

It contains 1,681 Li sampled-profile energy ranges inherited from the qualified LiTraj population. Corresponding [feature blocks](../results/ml/Checkpoint22/22N_Data_Efficient_Model_Refinement/refinement_feature_blocks.json), [feature provenance](../results/ml/Checkpoint22/22N_Data_Efficient_Model_Refinement/feature_availability_and_leakage.csv), [group registry](../results/ml/Checkpoint22/22N_Data_Efficient_Model_Refinement/group_registry.csv) and [references](../results/ml/Checkpoint22/22N_Data_Efficient_Model_Refinement/References.md) define its use.

- raw/: original downloaded sources, selected structures and source metadata.
- processed/: earlier cathode/Materials Project intake tables, source audits and provisional experimental inventories.

Older tables remain available for provenance and future qualification. They are not automatically part of current training. MP voltage/capacity/stability, BVSE ranges, reported NEB barriers, diffusivity and measured conductivity are different quantities.

The [external overlap audit](../results/ml/Checkpoint22/22N_Data_Efficient_Model_Refinement/External_Validation_Feasibility.md) documents why the literature releases do not currently supply an independent compatible profile-range validation set. Do not combine tables by formula alone.
