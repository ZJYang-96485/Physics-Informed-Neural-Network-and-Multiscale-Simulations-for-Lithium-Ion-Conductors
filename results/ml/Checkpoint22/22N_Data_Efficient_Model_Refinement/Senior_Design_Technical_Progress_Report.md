# Senior design technical progress report — Checkpoint 22N

## Research question and development

The long-term goal is practical cathode selection informed by transport, phase stability, synthesis evidence and multiscale modeling. Earlier checkpoints established a small cathode DFT-path XGBoost baseline, exposed framework/source dependence, engineered verified endpoint geometry, and expanded the computational transport archive. Checkpoint 21 introduced frozen bulk-MPT graph representations; 22L/22M consolidated multi-material provenance, trained XGBoost/GP/AIGINN and separated incompatible data contracts. This checkpoint revises these models rather than assuming the neural result is final.

The main 1,681-profile population contains broad Li solids, **not 1,681 independently verified cathodes**. Materials Project voltage/capacity/stability records remain discovery context; they are not transport labels. Literature NEB, BVSE ranges, MD diffusivity and experimental conductivity remain distinct quantities.

## Target contract and underlying mathematics

For sampled energies, $y_{range}=\max_i E_i-\min_i E_i$ (eV). The sampled forward height is $\max_i E_i-E_0$ and reverse height is $\max_i E_i-E_N$; neither guarantees a converged saddle $E^\ddagger$. Internal minima, path relaxation and force convergence matter. Zero existing records are newly certified as strict directional NEB training targets. No conductivity label is manufactured from an energy range.

XGBoost uses $\hat y(x)=\sum_m f_m(x)$: each decision tree repeatedly splits a variable into regions and assigns a learned value to each leaf. Shallow-tree complexity, estimator count, learning rate, child weight, L1/L2 regularization, row/column subsampling and internal early stopping are controlled before the outer evaluation.

The GP uses a training-scaled input and normalized target, $\mu_*=\bar y+s_y k_*^T K^{-1}\tilde y$, $\sigma_*^2=s_y^2(k_{**}-k_*^T K^{-1}k_*)$, including the stated white-noise observation convention. RBF, Matérn-3/2, ARD Matérn and an additive RBF+Matérn covariance are compared. ARD is bounded but has many length scales for this sample size; it is not automatically superior. The additive candidate is a sum of kernels over the same descriptor space, not independently validated physics-factor decomposition. Every inner, outer, learning, acquisition and calibration GP posterior and scaler is retained. Optimization has 18 L-BFGS iterations; recorded warnings remain visible, and convergence is not assumed.

AIGINN here means a newly trained neural readout over frozen bulk ALIGNN embeddings, $z=[(g_i+g_f)/2,|g_f-g_i|,(h_i+h_f)/2,|h_f-h_i|]$, followed by training-only scaling/PCA and a softplus head with physical descriptors. Mean/absolute-difference endpoint fusion enforces representation reversal invariance; softplus imposes nonnegative ranges. These constraints do not enforce detailed balance or a transport PDE. A fully trained PINN is not claimed. ReduceLROnPlateau is used only inside epoch selection; the final refit uses constant learning rate 0.002 for the selected epoch count. No independent benefit of a final-fit learning-rate schedule is established. Weighted regressions/readouts use $w_i=N/(G n_{g(i)})$; the GP has an ordinary Gaussian likelihood and the median/mean are training-record constants.

## Independent information and validation

There are 867 literal MP parent IDs, 826 coordinate-equivalence groups, 594 connected host-composition units, 651 full-composition groups, one source and one recorded protocol class. All 1,681 specified index/image edges are unique after reversal canonicalization, while 1,576 wrapped endpoint-index pairs omit winding. There are no duplicate 27-descriptor vectors at eight-decimal rounding. This does not establish global geometric/symmetry independence. Structural-family annotations are absent, so no family-held-out performance is fabricated.

The largest holdout group has 12 paths. Descriptive unbalanced one-way ICCs are 0.200 by coordinate group and 0.234 by host component. Group-size balance/Kish diagnostics are not an exact information-equivalent sample size. See [hierarchy/dependence](Effective_Sample_Size_and_Dependence.md) and [path registry](path_identity_registry.csv).

The original three outer folds and two inner folds are reused for coordinate and host schemes. All model/feature/early-stop transforms stay within training partitions. An additional randomized host-group assignment tests split sensitivity. No row-random split is the headline result. All three neural weight seeds are retained. Two internal grouped folds select hyperparameters, with a separate internal grouped split for neural epochs and XGBoost estimator count. Learning-curve tuning is repeated within each acquired budget. No test-label-based feature selection is performed.

## Matched-population model results

| model        |   group_MAE_eV |   bootstrap_low_eV |   bootstrap_high_eV |
|:-------------|---------------:|-------------------:|--------------------:|
| Average      |         0.2418 |             0.2233 |              0.2621 |
| InnerStack   |         0.2436 |             0.2246 |              0.2645 |
| AIGINN       |         0.2469 |             0.2285 |              0.2669 |
| GP           |         0.2492 |             0.2299 |              0.2700 |
| RandomForest |         0.2541 |             0.2351 |              0.2747 |
| ElasticNet   |         0.2611 |             0.2424 |              0.2805 |
| PhysicalMLP  |         0.2616 |             0.2430 |              0.2831 |
| XGBoost      |         0.2627 |             0.2433 |              0.2840 |
| KernelRidge  |         0.2635 |             0.2420 |              0.2872 |
| Ridge        |         0.2638 |             0.2448 |              0.2838 |
| Median       |         0.5079 |             0.4676 |              0.5504 |
| Mean         |         0.5552 |             0.5224 |              0.5893 |

MAE is averaged first within each held-out host group, then across 594 groups; neural predictions are averaged across seeds first. [Fold metrics](fold_metrics.csv), [seed metrics](seed_metrics.csv) and [paired comparisons](paired_group_bootstrap.csv) accompany these results. Bootstrap intervals resample held-out groups 2,000 times conditional on fitted folds. They do not include source shift, all training uncertainty or multiplicity-adjusted model selection.

The old 0.2441 neural result reproduces by inference from saved states. The new neural architecture search does not improve it: the revised score is 0.2469. AIGINN minus GP is −0.0023 eV, interval [−0.0121,+0.0078]; superiority is unresolved. The average is a fixed equal-weight ensemble; constrained stacking weights use selected inner OOF predictions only. Its apparent host gain over AIGINN includes zero in the paired interval. A Random Forest reaches 0.2541, showing that simpler descriptor-only models are competitive. The GP is the recommended practical reference because its comparable accuracy needs no new graph encoding and retains a queryable posterior. The exploratory ensemble is not a proven final winner.

![Identical-split comparison](figures/CP22N_03_matched_model_comparison.png)

## Physical information and feature limitations

| block               |   group_MAE_eV |
|:--------------------|---------------:|
| BVSE                |         0.2627 |
| full                |         0.2825 |
| pathway             |         0.2876 |
| structure_pathway   |         0.2878 |
| chemistry_structure |         0.4847 |
| chemistry           |         0.5139 |
| structure           |         0.5197 |

The small registry partitions chemistry, stable-site structure and proposed-path geometry before fitting. Geometry includes deterministic midpoint descriptors, not target DFT saddle information. All features require an exact structure and/or specified path; scalar composition alone is insufficient for arbitrary MP candidates. Mobile-ion identity is constant Li and cannot teach Na effects.

Adding observed exact-paired BVSE reduces host-group MAE by 0.0198 eV (XGBoost), 0.0182 (GP), and 0.0213 (AIGINN), with paired intervals excluding zero in this source. TreeSHAP on outer-training records describes conditional associations; correlated local volume/coordination and clearance/hop features do not provide independent causal design knobs. Missing physics includes charge/SOC-resolved states, magnetism/+U protocol compatibility, relaxed directional endpoints, validated event connectivity, prefactors, defect populations and experimental phase stability.

## Learning curves, selection and augmentation

|   fraction |   AIGINN |     GP |   XGBoost |
|-----------:|---------:|-------:|----------:|
|     0.2000 |   0.2862 | 0.2650 |    0.2812 |
|     0.4000 |   0.2664 | 0.2468 |    0.2832 |
|     0.6000 |   0.2499 | 0.2421 |    0.2568 |
|     0.8000 |   0.2476 | 0.2342 |    0.2630 |
|     1.0000 |   0.2441 | 0.2304 |    0.2554 |

These are mean coordinate-group MAEs for BVSE-assisted models, using three group-selection seeds and the same three held-out folds. Neural error decreases from about 0.286 at 20% to 0.244 at 100%, while GP decreases from 0.265 to 0.230. This supports acquiring additional groups within this source; it is not proof of learning-curve behavior under a new publication or Na chemistry. Fraction-100 repeats share the same data and are not independent replications. Plot bands are variability, not independent-repeat confidence intervals.

At 40% of outer-training **host components**, retrospective selection gives:

| strategy              |   AIGINN |     GP |   XGBoost |
|:----------------------|---------:|-------:|----------:|
| cluster               |   0.2942 | 0.2757 |    0.3087 |
| disagreement          |   0.2848 | 0.2744 |    0.2890 |
| farthest              |   0.2797 | 0.2720 |    0.2978 |
| random                |   0.2912 | 0.2755 |    0.2946 |
| uncertainty           |   0.2779 | 0.2727 |    0.2912 |
| uncertainty_diversity |   0.2800 | 0.2730 |    0.2932 |

Each acquisition experiment uses a common random 20% start and equal group budgets, with labels exposed only after batch selection. Initial-acquired scalers define group-mean distances; clustering uses unlabeled pool covariates only. GP uncertainty, uncertainty×distance, farthest-point coverage, cluster balancing, random sampling and cross-model disagreement are compared. Farthest and uncertainty strategies often improve neural performance at intermediate budgets; differences are small and model/budget dependent, not a universal selection winner. Different groups contain different numbers of paths, so equal-group budgets are not equal DFT cost. GP kernels are refitted under a fixed recipe each round; there is no outer-driven tuning. No prospective new labels were acquired.

Three-seed neural spread is severely underdispersed as a nominal interval, so it does not justify treating seed spread as calibrated acquisition utility. Expected improvement is omitted: optimizing a minimum energy is a different objective from reducing generalization error across pathways. No synthetic energy labels are introduced. Endpoint reversal already leaves the range representation unchanged; duplicating it is not new training information. Augmentation remains in the same original group and no label-level sample expansion is claimed.

![Retrospective acquisition](figures/CP22N_07_retrospective_acquisition.png)

## Transfer learning

| block   | encoder           |   absolute_error_eV |
|:--------|:------------------|--------------------:|
| BVSE    | Frozen_bulk_MPT   |              0.2469 |
| BVSE    | Frozen_random_MPT |              0.2553 |
| full    | Frozen_bulk_MPT   |              0.2678 |
| full    | Frozen_random_MPT |              0.2696 |

This is a genuine matched frozen-bulk versus frozen-random encoder comparison, not random noise substituted for a graph model. The BVSE-assisted difference is −0.0083 eV, group interval [−0.0162,−0.0004], conditional on this comparison; without BVSE the interval crosses zero. Matched framework-budget readouts at 20/60/100% give modest bulk-pretrained advantages, rather than a dramatic reduction in label requirements. The scratch physical MLP uses different inputs and is not a scratch GNN control.

A separate 8-training-group/4-test-group, two-seed feasibility pilot executes scratch, frozen bulk, last-ALIGNN-layer and full-backbone training for exactly 32 updates. Batch-normalization statistics stay frozen; learned states and actual changed tensors are saved. Selection favors small cells without using targets. The pilot is not convergence-qualified and must not rank architectures or claim improved generalization. Full matched-budget backbone learning curves remain future work, justified only after a measured compute budget. The main full-data AIGINN keeps its backbone frozen.

The 2026 paper is a methodological reference for a different directional DFT-NEB task. Its 559/60 prevalent-family split and record bootstrap do not furnish a minimum performance baseline for this profile task. Article Fig. 3 and SI Table S5 were visually reviewed; our plots are original. Pretraining may expose MP structures, and complete pretraining-ID overlap is unresolved. No barrier-supervised pretrained weights enter training. See [full investigation](Transfer_Learning_Investigation.md).

![Frozen representation and budgets](figures/CP22N_06_frozen_transfer_control.png)

## External qualification

GitHub content exactly reproduces all existing 619 records. Zenodo has 621 records: 76 are content-exact and 543 retain the same endpoint geometry and target while other metadata differ; two additional paths are MgMo3P3O13 (1.20 and 0.08 eV). All 619 shared target values and exact endpoint dictionaries agree. A content audit finds 543 altered bibliography strings and 12 altered space-group strings. Numeric IDs change widely, so ID-only joins would corrupt records. The snapshot and overlap classifications are preserved rather than silently harmonized.

Metadata often reports unspecified NEB force convergence and does not supply a consistent forward/reverse energy convention. No record is certified independent solely because its formula or ID is new. The older 154-record collection stays quarantined; this release does not recover its exact structure/path provenance. Original anomalous NAMP structures are not repaired or added.

**Track 1:** NO_GO_INDEPENDENT_PROFILE_RANGE_VALIDATION. **Track 2:** NO_GO_RECORD_LEVEL_DIRECTION_AND_CONVERGENCE_UNVERIFIED. No quantitative external parity plot or separate NEB-trained benchmark is defensible yet. A separately labeled reported-barrier auxiliary task could be developed after original-paper qualification, using a source-held-out protocol; it is not trained here.

## Uncertainty, portfolio and multiscale limits

At nominal 95%, host GP Gaussian intervals cover 93.8% of paths and 92.4% averaged within groups. The separately fitted 90% group-conformal model covers 92.1% of entire held-out groups, at mean width 1.75 eV. The latter uses a finite-sample order statistic of calibration-group maximum standardized residuals. Group exchangeability is an assumption; source/chemistry shift is not covered. Raw three-seed neural SD covers only 23.1% of paths under its nominal 95% diagnostic and is not a confidence interval. Novelty diagnostics use training-only scaling and a same-group-excluded training-distance q95.

Only LMSO (four named training paths, three coordinate groups) and LFPOF (one path, one group) among the 15-material shortlist support new exact-input queries. LMSO has four additional existing unrelaxed known-parent geometry proposals; LNP is a separate control. These proposals are neither independently relaxed minima nor unseen materials. There is no supported within-material versus pooled model comparison, family holdout, or Li-to-Na transfer with these counts. Unsupported rows remain visible in [portfolio coverage](fifteen_material_coverage.csv).

NMC532 pore/CBD calculations, NMC811 particle context and LMSO atomic descriptors cannot be merged by family similarity. Prior local-RVE qualification failures and zero exact atomistic–particle–electrode tuples remain unchanged. Rates require directional energies/free energies and prefactors; conductivity additionally needs carriers and correlations; electrode behavior needs matched phase/specimen, geometry, interfaces and boundary conditions. No DFT, NEB, MD, KMC, phase field, QE or other physical calculation occurs.

## Practical next step

Retain the versioned GP and frozen-MPT neural model with explicit path/target contracts. Prioritize original-paper-qualified, exact-structure Li/Na cathode paths from genuinely new phase/host/source groups, including charge state, endpoint relaxation, directional energies, force convergence, magnetic/+U settings, defect configuration and synthesis/stability evidence. Keep a locked independent source before further tuning. For the presentation, emphasize predictive information and limits rather than a claimed optimized synthesizable material. Any future QE benchmark still requires the separate protocol/environment qualifications and explicit physical-calculation approval.

All new work resides under 22N. Earlier artifacts and the pre-existing senior-design report remain unchanged. Actual execution duration, fit counts, test results, figure sources and hashes accompany the review notebook. Stop for review; no Git commit or push.

## References

1. Devi, Butler & Sai Gautam (2026), [transfer learning for ionic migration barriers](https://doi.org/10.1038/s41524-026-01972-8). [Author-hosted article](https://sai-mat-group.github.io/pdfs/papers/devi-npjcm-2026.pdf), [SI](https://sai-mat-group.github.io/pdfs/papers/devi-npjcm-2026-si.pdf), [code/weights](https://github.com/sai-mat-group/predicting-migration-barriers).
2. Devi et al. (2025), [literature-derived barrier dataset](https://doi.org/10.1038/s41597-025-06196-x). [GitHub](https://github.com/sai-mat-group/migration-barrier-dataset), [Zenodo](https://doi.org/10.5281/zenodo.17240095). CC BY 4.0 data.
3. Devi, Butler & Sai Gautam (2024), [bulk multi-property pretraining](https://doi.org/10.1038/s41524-024-01486-1).
4. Li et al. (2023), [dataset redundancy and acquisition](https://doi.org/10.1038/s41467-023-42992-y). Motivates separate size, diversity and distribution-shift questions; its bulk-property results are not migration-task evidence.
5. [MatFold (2025)](https://doi.org/10.1039/D4DD00250D). Motivates progressively stricter chemical holdouts; our own manifests remain the authoritative split definitions.
6. Angelopoulos & Bates, [conformal prediction tutorial](https://arxiv.org/abs/2107.07511). Group-max scores here require exchangeable groups; chemical/source shift can violate this assumption.

Primary dataset provenance and exact source-member hashes are preserved in Checkpoints 21/22L/22M and referenced by the 22N dataset/embedding hashes. No newly collected external label was added to training. See [source inventory](external_source_inventory.json), [overlap audit](external_overlap_audit.csv), and [transfer investigation](Transfer_Learning_Investigation.md).
