# Checkpoint 13B - EDA Report Figure Guide v2

## Purpose and design

These revised figures preserve every scientific value, bin definition, observation, connected group, and interpretation from Checkpoint 13B while improving layout at the 6.75-inch report width. UIUC Navy (`#13294B`) and Orange (`#FF5F05`) are retained. No model, new test, or data transformation was introduced.

## Figure 1. Migration-barrier distribution

**Files:** `Figure_01_Migration_Barrier_Distribution.png`, `Figure_01_Migration_Barrier_Distribution.pdf`, `Figure_01_Migration_Barrier_Distribution.svg`

**Report-ready caption:** Distribution of DFT migration barriers for all 71 cathode migration paths. (a) Histogram of the original observations with a rug showing every path; dashed and dotted lines mark the median (0.479 eV) and mean (0.572 eV), respectively. (b) Empirical cumulative distribution of the same 71 values. Barriers span 0.110-2.308 eV and the positive skewness (1.977) reflects a long high-barrier tail. No Gaussian or multimodal distribution is assumed.

**Panels:** (a) count histogram with observation rug, mean, and median; (b) empirical cumulative distribution.  
**Statistics:** n=71; mean=0.572 eV; median=0.479 eV; SD=0.383 eV; range=0.110-2.308 eV; skewness=1.977.  
**Interpretation:** The DFT migration-barrier target is strongly right-skewed, with the mean above the median and a long high-barrier tail.  
**Caveat:** The histogram and ECDF describe one finite dataset; no Gaussian or multimodal distribution is assumed.  
**Recommended location:** Results - Dataset overview and target distribution.  
**Output hashes:** PNG `ed4c8c2ca5416d0b8b56fd709ce1f2a8028b831b5d9198639badcdb290219a2d`; PDF `41b4f6208204797db2fa23c6950591e2668d4bc99ebca5d673980061f10d12c3`; SVG `81f3cf7f806adfddc2c634284d04b2243486872ad9609f1dbed85c0179e79b9e`.

## Figure 2. Geometric descriptors versus migration barrier

**Files:** `Figure_02_Geometric_Descriptors_vs_Migration_Barrier.png`, `Figure_02_Geometric_Descriptors_vs_Migration_Barrier.pdf`, `Figure_02_Geometric_Descriptors_vs_Migration_Barrier.svg`

**Report-ready caption:** Relationships between selected geometric or nominal transport descriptors and the DFT migration barrier for all 71 paths. (a) Hop length, (b) hop length normalized by the bulk cell-length scale, and (c) nominal occupied mobile-ion density. Li paths are blue circles and Na paths are orange triangles; black outlines identify A-C01, the dominant connected group (32 paths). Each panel reports the pooled and within-group-centered Spearman coefficients. All associations are weak and descriptive; no line represents a trained model, and these bulk descriptors do not directly measure local migration bottlenecks.

**Panels:** (a) hop length; (b) hop-to-cell-scale ratio; (c) nominal mobile-ion density.  
**Statistics:** pooled Spearman rho: hop length=0.240, normalized hop=0.235, ion density=0.229; within-group rho: 0.357, 0.320, 0.151.  
**Interpretation:** The three prespecified bulk/path descriptors have weak and non-universal associations with DFT migration barriers.  
**Caveat:** A-C01 is outlined because it contains 45.1% of paths; the descriptors are bulk or endpoint-distance proxies, not local bottleneck measurements.  
**Recommended location:** Results - Descriptor-barrier relationships.  
**Output hashes:** PNG `ff66ea531cf43848ec2a626d50c5c70b5b89c403f761d2becd6de6105c9ab6a8`; PDF `e5395f1222e2d3e09d56b3ee5c5ed39c15cb4126220d4d9d38fffa98deea25da`; SVG `547c515aaea46f1f62442c2ecad5908f4e71ad7d1afab8cbf3a72ed309fe665d`.

## Figure 3. Descriptor correlation and redundancy

**Files:** `Figure_03_Descriptor_Correlation_and_Redundancy.png`, `Figure_03_Descriptor_Correlation_and_Redundancy.pdf`, `Figure_03_Descriptor_Correlation_and_Redundancy.svg`

**Report-ready caption:** Spearman rank-correlation heatmap for ten selected path, concentration, and bulk-cell descriptors across all 71 paths. Orange outlines mark three important definition-linked relationships: mobile-ion density versus the mean-spacing proxy (rho=-1.000), cell volume versus cell-length scale (rho=1.000), and cell volume versus host atom count (rho=0.989). The diverging scale is centered at zero. Strong rank correlation indicates overlapping information or shared construction but does not establish complete physical or predictive redundancy.

**Panels:** single lower-triangular Spearman heatmap for ten selected definition-linked descriptors.  
**Statistics:** Spearman rho: density-spacing=-1.000; cell volume-cell scale=1.000; cell volume-host count=0.989.  
**Interpretation:** Several descriptors are algebraically or definitionally related, so a larger feature count does not imply more independent physical information.  
**Caveat:** High rank correlation indicates overlap but does not by itself prove equal predictive or mechanistic value.  
**Recommended location:** Results - Descriptor redundancy and feature representation.  
**Output hashes:** PNG `aebb34e02117e934aaecfc7afe04c4d8b249fb71e8f1333405a5a4faf08d9ea2`; PDF `7f183310344d8d82aa88d4873d08a3c8d6530fc8eac096852312acf040885501`; SVG `e023f25a83113332776937600c38b19d1463bf64ae780df9b37d14f9b1b802a3`.

## Figure 4. Migration barriers across connected groups

**Files:** `Figure_04_Groupwise_Migration_Barriers.png`, `Figure_04_Groupwise_Migration_Barriers.pdf`, `Figure_04_Groupwise_Migration_Barriers.svg`

**Report-ready caption:** DFT migration barriers across the 11 original connected framework/paper groups. Every path is shown; thick horizontal bars mark group medians and vertical bars show interquartile ranges. Sample sizes are printed below each group. A-C01 is highlighted in orange because its 32 paths represent 45.1% of the dataset, whereas six groups contain fewer than four paths. Small-group distributions and correlations should therefore be interpreted cautiously.

**Panels:** individual path observations with group median and interquartile range.  
**Statistics:** 11 groups; A-C01 n=32 (45.1%); two largest groups=59.2%; six groups have n<4.  
**Interpretation:** The connected chemical/source groups are highly imbalanced, and several are too small for stable group-specific estimates.  
**Caveat:** Groups combine framework and paper connectivity; narrow ranges in small groups do not establish intrinsically narrow material-family behavior.  
**Recommended location:** Results - Group structure and validation design.  
**Output hashes:** PNG `20b2622ea434349f8cfcac649be5e693ccb858a77fa54fd2684e08dc5cc05c39`; PDF `4d9aa0e0d84947771d893719ef141b9559288d52c32cdf85282f214f1bf7492e`; SVG `1e5af010fb5a0edca3a6ee0f90b0d4d12181410a6405a8e383ef4909c305b957`.

## Figure 5. Group-composition sensitivity

**Files:** `Figure_05_Group_Sensitivity.png`, `Figure_05_Group_Sensitivity.pdf`, `Figure_05_Group_Sensitivity.svg`

**Report-ready caption:** Sensitivity of descriptor-barrier associations to connected-group composition. (a) Maximum absolute change in any feature-target Spearman coefficient after omitting each group; this metric is an association sensitivity measure, not prediction error. A-C01 produces the largest change (0.384, affecting host vanadium fraction). (b) Pooled Spearman coefficients for four prespecified descriptors (points) and their minimum-maximum values across the 11 leave-one-group-out recalculations (horizontal bars). These bars are sensitivity ranges, not confidence intervals; A-C01 is the most influential omission for all four displayed descriptors.

**Panels:** (a) maximum association change after omitting each group; (b) pooled selected associations and leave-one-group-out ranges.  
**Statistics:** A-C01 maximum absolute Spearman change=0.384 for host V fraction; selected descriptor LOGO sensitivity ranges shown.  
**Interpretation:** Pooled associations depend on which chemical/source groups are represented, with A-C01 exerting the largest overall influence.  
**Caveat:** The min-max bars are sensitivity ranges across 11 omissions, not confidence intervals or prediction errors.  
**Recommended location:** Results - Robustness and group-aware interpretation.  
**Output hashes:** PNG `5f5564bef1e9a2e558eba0e1a8862c924c2daf333e88950a1c30d488c873da52`; PDF `0641d6f0e4d61924ad4efc99d0dbd7331a36feae62196c7e1bdb90fd8a0708e6`; SVG `6c27035535341af8abae57d094205a5617d39a0134b2341a075a5cb7dbb7902f`.

## Figure 6. Li versus Na migration barriers and group coverage

**Files:** `Figure_06_Li_Na_Migration_Barrier_Comparison.png`, `Figure_06_Li_Na_Migration_Barrier_Comparison.pdf`, `Figure_06_Li_Na_Migration_Barrier_Comparison.svg`

**Report-ready caption:** Observed Li and Na migration barriers and their connected-group coverage. (a) All Li (n=38) and Na (n=33) paths with medians and interquartile ranges; observed medians are 0.435 and 0.590 eV, respectively. The unadjusted Mann-Whitney p-value is 0.0787 and Cliff's delta (Li versus Na) is -0.244. (b) Numbers of Li and Na paths in each of the 11 connected groups. Because ion identity is unevenly distributed across framework/paper groups, the observed difference is confounded and does not establish an intrinsic universal Li/Na barrier difference.

**Panels:** (a) ion-stratified observations with median and interquartile range; (b) Li/Na path counts by connected group.  
**Statistics:** Li n=38, median=0.435 eV; Na n=33, median=0.590 eV; Mann-Whitney p=0.0787; Cliff delta=-0.244.  
**Interpretation:** Na has a higher observed median in this dataset, but framework/group coverage differs substantially between ions.  
**Caveat:** The unadjusted comparison is confounded by group and chemistry and does not establish an intrinsic universal Li/Na difference.  
**Recommended location:** Results or Supplementary Information - Mobile-ion comparison.  
**Output hashes:** PNG `19719cf397e9c82c0772ed52416dafe8c9d3e353a0a9a88874b518f25fc35e34`; PDF `2a7b0afb1e05fc2aecac38b0189236e0cf6a4f615de9f1e0396bbccf4a9f14c5`; SVG `23203438f722fb06a9f04e59282d542015ba84b8f2f66f4537c9ee1b3bcb84da`.

## Descriptor label key for Figure 3

`Nion` = nominal mobile-ion count; `xion` = mobile-ion atomic fraction; `Vcell` = cell volume; `Nhost` = host-atom count; `Lcell` = cube-root cell-length scale; `Hop/Lcell` = normalized hop; `Spacing` = density-derived mean-spacing proxy.

## Reproducibility

```bash
python results/ml/checkpoint13_report_figures_v2.py
```

Display-jitter seed: `40413`. Python `3.12.7`, pandas `2.2.2`, NumPy `1.26.4`, Matplotlib `3.9.2`, seaborn `0.13.2`.

## Frozen-source hashes

- `results/ml/Day10_DFT_Data_Consolidation_and_Readiness.md`: `fd1e13d1ca5dae05ec6a23c6c8ff7cd823e968a1924e97cab0ed31c0f02928b2`
- `results/ml/Day11_Comprehensive_DFT_Cathode_EDA.md`: `ddb44b4624e7f4d25dc9bcecbca1face997c52f58d5f368cd219f74fe187627c`
- `results/ml/Day11_EDA_Report_Figure_Guide.md`: `bc8c745b72a9c698540fbb4ba0db66164bce49bd9e1053eb253237d5c723d6ae`
- `results/ml/checkpoint12_data_consolidation.py`: `513de522e26d0e237fd585893efcab367dbb0c60947d6fc024acbef756083394`
- `results/ml/checkpoint13_comprehensive_eda.py`: `6ad6124538a9cb53a594d7fc47c70d623aa69515dc28ac53687dc595ef871352`
- `results/ml/checkpoint13_report_figures.py`: `f6571d64a2ea174f991dbb95b9e14d0ec7bf7cd3e4f332c182df893422f69dfe`
- `results/ml/dft_cathode_data_quality_audit_v1.csv`: `609e4ea73476e378c0ed4bcac7dc3b0e8321dd913099f12ac0ea6fb0349f5a18`
- `results/ml/dft_cathode_feature_registry_v1.csv`: `3300f37c6cde352f337ceeb2072eb48436ff95807dab7a53cfb1b4e9116715a0`
- `results/ml/dft_cathode_group_manifest_v1.csv`: `f844b01c7172f38a073a62918c2e43218890613f778b6b387440eee077d4753e`
- `results/ml/dft_cathode_modeling_dataset_v1.csv`: `b8d18afc5f93fef63e3a8c4d74e1f42146390421c6c46c4d1e58d1a74ff936cc`
- `results/ml/dft_cathode_path_manifest_v1.csv`: `ed616f93f0677e50834fe54e7311ed337e65f56eadf76b159cee5d4f1120ff71`
- `results/ml/dft_cathode_structure_recovery_status_v1.csv`: `b5e8a3ccb88c58c6eca00be72eead72ee4fd9ab1e0c955d9954e1b7e58beccfb`
- `results/ml/eda_feature_correlations.csv`: `b1a9276b5741b65b89b8634177ccae92940a487b69dd8826e958368e4bc58196`
- `results/ml/eda_feature_statistics.csv`: `d38b9cc3c78ef33e73b17bbcf8c5461d5b3637f6bfb0d1cdd784598e95f13311`
- `results/ml/eda_feature_target_associations.csv`: `b34bf31876a63414cb939cdef42dba6e549b32dcedcaa6c5b75c34ee30f9e1eb`
- `results/ml/eda_group_feature_summary.csv`: `73858a6d669921d35c4b522475645e41c18e77c4049594c64c02d7563964f7a5`
- `results/ml/eda_group_feature_target_associations.csv`: `9f896c8347b8f2bd8a91c373b44f530eeb138c6591d6f2b29871ed0957233f2e`
- `results/ml/eda_group_statistics.csv`: `329755ef67039abe012ce5c5398725eaf936a8636d6d0656f54b4e95ab82a8be`
- `results/ml/eda_outlier_sensitivity.csv`: `883651ac650314865b5fe6a46de4529c9145d3cb3809c6d2b772dced9149cf5b`
- `results/ml/eda_physical_hypotheses.csv`: `06d9c30f815861ad0c5fb18b3a6345bb3cb9586bb210a7e9bdc14e3151e48bb3`
- `results/ml/eda_target_statistics.csv`: `6769f3d288eb5891e4ad2c632afd8c12f815edc836ad7fc09f76b6082a13779c`
- `results/ml/figure_manifest.csv`: `8d41b9456b860b4084f7f13cd5894d895a47c14618474ffc1bf135a64ab9ee6f`
- `results/ml/figures/checkpoint13/01_target_distribution.png`: `3c77ed0afcda7179b214974eac16b06e7c69b98451531774badd3d918a094502`
- `results/ml/figures/checkpoint13/02_mobile_ion_comparison.png`: `fb45ee0fd46391b0be4e14cfcc40347482bb0f892d81e024db692bb6c1106677`
- `results/ml/figures/checkpoint13/03_group_target_distributions.png`: `23ba8b11d4e3ea1282b442f3606bd08d69e089b2b39a3407a3a8601a7419451b`
- `results/ml/figures/checkpoint13/04_all_feature_distributions.png`: `0cd111194353698fa25efe3a45f24d03e64c9573931026e6d7f708d81e07a638`
- `results/ml/figures/checkpoint13/05_clustered_feature_correlation_heatmaps.png`: `abe21b7bbf32c9bc770024cb013479522b9a2f2666c69242b7b906a5bbd1d7e0`
- `results/ml/figures/checkpoint13/06_all_feature_target_scatterplots.png`: `e51e48db3d58f93bee4672482f465b1c8557e98e1e0ef190d4cebda37f8925cd`
- `results/ml/figures/checkpoint13/07_selected_feature_pair_relationships.png`: `7513363df0ae721baf465c6dbbb8617327785f2a7546789cbef184367a0f55eb`
- `results/ml/figures/checkpoint13/08_group_feature_distributions.png`: `a6375b7e8ba448a2c9de18d9bd024aaccca8752aa804e7a8421d044ef9d31627`
- `results/ml/figures/checkpoint13/09_pooled_within_between_associations.png`: `2aca417af4659540611591d9f204e7ac870dc051df63dd1f99b2943d06446714`
- `results/ml/figures/checkpoint13/10_outlier_and_group_sensitivity.png`: `166cf18b0bfca434409cd35be36d4264c515ab7d837aa011d9d8a6aa343b298f`
- `results/ml/figures/checkpoint13/11_selected_interactions.png`: `3f00f886575e1f1e6eddf36e950830fa9e871f382f798a1781f64a7822fe5b5a`
- `results/ml/figures/checkpoint13/12_group_feature_space_coverage.png`: `ce7913d8805f2526c2c9e771365339259398214e0b4adf3c18e9c59592a28d28`
- `results/ml/figures/checkpoint13_report/Figure_01_Migration_Barrier_Distribution.pdf`: `78aec63ee2ef711ccd2c25227e637cce07e4e0011f996b38984516cc7fb3707f`
- `results/ml/figures/checkpoint13_report/Figure_01_Migration_Barrier_Distribution.png`: `78d6c0a8486b855b1fbea0cc0f067a65ee60c3e1dff581207ef78cf99490c4ad`
- `results/ml/figures/checkpoint13_report/Figure_01_Migration_Barrier_Distribution.svg`: `a954c235838acce27b3cc040686bcdac26dbcdb0f479070375248f0986c328d5`
- `results/ml/figures/checkpoint13_report/Figure_02_Geometric_Descriptors_vs_Migration_Barrier.pdf`: `cfc5d88086cef3dd60ca5c53b4e16e021ab75ad892b963367c4859700115c849`
- `results/ml/figures/checkpoint13_report/Figure_02_Geometric_Descriptors_vs_Migration_Barrier.png`: `4222df2302075a015ca5005670a04152afbd51b7be5bde65558ea6245c767f86`
- `results/ml/figures/checkpoint13_report/Figure_02_Geometric_Descriptors_vs_Migration_Barrier.svg`: `04a9ae2bfe670114f648ab46b23333ef25b6d88a245f1d14a8ac8582fa4d808b`
- `results/ml/figures/checkpoint13_report/Figure_03_Descriptor_Correlation_and_Redundancy.pdf`: `8a82bec6b66484396ffd23529e782e0f526d3ec4cb1b7c855f3627770ae1a89b`
- `results/ml/figures/checkpoint13_report/Figure_03_Descriptor_Correlation_and_Redundancy.png`: `53bc7812a64853cb6a23a451d824505c492091d03c442720a24cc4bdc480e0da`
- `results/ml/figures/checkpoint13_report/Figure_03_Descriptor_Correlation_and_Redundancy.svg`: `95d234dddee81ce0a36e82c3d475d9e49818f65243849543a5f7292e6ef884b1`
- `results/ml/figures/checkpoint13_report/Figure_04_Groupwise_Migration_Barriers.pdf`: `5a647c52c5f2b9eacef3f626185cbf6331a17f9d3bf8c77db518a814e3a789d7`
- `results/ml/figures/checkpoint13_report/Figure_04_Groupwise_Migration_Barriers.png`: `e1cd85e39aaf8a3e7a375b93d39005ef1961673844c2f809bbbc77af5d485926`
- `results/ml/figures/checkpoint13_report/Figure_04_Groupwise_Migration_Barriers.svg`: `460858df77b9f2941d1ab375a6bcbb8a71753c5ed45404fb047c7a196d90d471`
- `results/ml/figures/checkpoint13_report/Figure_05_Group_Sensitivity.pdf`: `c619c921e15d453550470f0a66cf647d0b2454736eb1da92904f4ed595cdc05a`
- `results/ml/figures/checkpoint13_report/Figure_05_Group_Sensitivity.png`: `6ab110e602949b4dc4508c2303cb8ecf8d3fddd09382867738741a41dbcba7ad`
- `results/ml/figures/checkpoint13_report/Figure_05_Group_Sensitivity.svg`: `d397eb88af80f5909d98de79f83933bbb90b160ca67f9cf78a5d90fb06d9ac91`
- `results/ml/figures/checkpoint13_report/Figure_06_Li_Na_Migration_Barrier_Comparison.pdf`: `263a2504d051403387d3bdd0896f52f2b038d3d0d4552fa37204bc7d0d667031`
- `results/ml/figures/checkpoint13_report/Figure_06_Li_Na_Migration_Barrier_Comparison.png`: `e58b2429b6b5113450fbc170706db480079d95ac72f28c03e40151962a6fc8a1`
- `results/ml/figures/checkpoint13_report/Figure_06_Li_Na_Migration_Barrier_Comparison.svg`: `ae398d3d7746d07c54980abd8b503915da4c1983cd314f9668c8d086b6d1a13b`

The original Checkpoint 13B outputs remain unchanged.
