# Reproduction plan

1. Freeze source/target/feature and split manifests after geometry gates, before prediction outcomes.
2. Reproduce official LiTraj record/split assignments; retain a separately labeled train+validation fivefold tuning comparison when feasible. Exact published grids are unavailable, so bound and disclose our replacements.
3. Use coordinate-equivalence-held-out outer folds as the primary generalization test. Refit imputation, scaling, selection and every supervised low-fidelity/readout stage on training structures only.
4. Compare raw BVSE,linear calibration,RF,XGBRF,boosting and residual correction on the same verified pairs. Preserve the original energy-range target and all high barriers.
5. Test small frozen/readout/virtual-token/partial-backbone pilots before scale. No full122k supervised run without a passed speed,memory,representation and leakage pilot.
6. Diagnose fold/seed/block/top-feature stability without treating importance as a mechanism. Ensemble weights use inner OOF predictions only. Report negative and no-go outcomes honestly.
