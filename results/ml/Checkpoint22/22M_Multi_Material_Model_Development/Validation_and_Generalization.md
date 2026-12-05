# Locked validation and generalization limits

The split and external-context files were hashed before final training. Framework splits keep coordinate aliases, repeated paths and shared source endpoints in one group. Host-chemistry splits union these groups with identical normalized non-Li composition, giving 594 disjoint components. Three outer folds and two inner folds use deterministic GroupKFold. Scalers, graph PCA, kernel optimization and feature/model selection fit inside training partitions. Neural epoch selection uses a separate 15% group holdout within the current fit partition, followed by refitting that partition for the selected epoch count.

The primary 826-group split measures readout-level within-source framework transfer. The 594-component split is a conservative chemistry test; it is not a certificate of experimentally independent phases or full structural-family generalization. Both cover all 1,681 records. Family labels are incomplete and are not invented from formula or space group. Publication holdout and Li/Na transfer are NO-GO: one compatible source and zero Na target records.

The frozen bulk ALIGNN encoder may have seen parent structures in its original pretraining. This unresolved overlap is distinct from supervised migration-target holdout. Neural heads and PCA are trained without outer labels, but a readout-level held-out group is not guaranteed complete cold-structure independence.

Reported intervals resample validation-group errors 1,000 times. They summarize same-source evaluation variation and do not capture every source, split or training uncertainty. Three neural seeds do not triple the sample count. The external context is locked but contains zero exact independent path targets. Post-lock literature extraction remains descriptive and is never used to tune or verify numerical energy accuracy.

Learning curves refit subsets using configurations selected from the full outer-training population. They show fixed-configuration data-subset sensitivity, not a fully nested estimate of performance attainable with only that smaller labeling budget.

See [feasibility](validation_feasibility.json), [outer assignments](locked_outer_splits.csv), [inner assignments](locked_inner_splits.csv), [fit lineage](all_fit_lineage.json) and [paired bootstrap comparisons](paired_bootstrap_vs_median.csv).
