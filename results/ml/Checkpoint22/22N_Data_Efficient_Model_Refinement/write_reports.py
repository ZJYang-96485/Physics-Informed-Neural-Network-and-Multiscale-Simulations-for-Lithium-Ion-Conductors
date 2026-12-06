"""Evidence-bound executive/technical reports and supplementary interpretation."""
import numpy as np,pandas as pd
from common import *
def csv(n):return pd.read_csv(OUT/n)
def write(n,s):(OUT/n).write_text(s.strip()+'\n')
def run():
    m=csv('model_metrics.csv');pairs=csv('paired_group_bootstrap.csv');cur=csv('learning_curve_scores.csv');ac=csv('acquisition_scores.csv');h=js(OUT/'data_hierarchy.json');ext=js(OUT/'external_feasibility.json');cal=csv('uncertainty_calibration.csv');t=csv('transfer_scores.csv');scores=m.query("scheme=='host_chemistry' and block=='BVSE'").sort_values('group_MAE_eV');table=scores[['model','group_MAE_eV','bootstrap_low_eV','bootstrap_high_eV']].to_markdown(index=False,floatfmt='.4f');cp=cal[cal.method=='Separate GP group conformal'].iloc[0]
    refs='''1. Devi, Butler & Sai Gautam (2026), [transfer learning for ionic migration barriers](https://doi.org/10.1038/s41524-026-01972-8). [Author-hosted article](https://sai-mat-group.github.io/pdfs/papers/devi-npjcm-2026.pdf), [SI](https://sai-mat-group.github.io/pdfs/papers/devi-npjcm-2026-si.pdf), [code/weights](https://github.com/sai-mat-group/predicting-migration-barriers).
2. Devi et al. (2025), [literature-derived barrier dataset](https://doi.org/10.1038/s41597-025-06196-x). [GitHub](https://github.com/sai-mat-group/migration-barrier-dataset), [Zenodo](https://doi.org/10.5281/zenodo.17240095). CC BY 4.0 data.
3. Devi, Butler & Sai Gautam (2024), [bulk multi-property pretraining](https://doi.org/10.1038/s41524-024-01486-1).
4. Li et al. (2023), [dataset redundancy and acquisition](https://doi.org/10.1038/s41467-023-42992-y). Motivates separate size, diversity and distribution-shift questions; its bulk-property results are not migration-task evidence.
5. [MatFold (2025)](https://doi.org/10.1039/D4DD00250D). Motivates progressively stricter chemical holdouts; our own manifests remain the authoritative split definitions.
6. Angelopoulos & Bates, [conformal prediction tutorial](https://arxiv.org/abs/2107.07511). Group-max scores here require exchangeable groups; chemical/source shift can violate this assumption.

Primary dataset provenance and exact source-member hashes are preserved in Checkpoints 21/22L/22M and referenced by the 22N dataset/embedding hashes. No newly collected external label was added to training. See [source inventory](external_source_inventory.json), [overlap audit](external_overlap_audit.csv), and [transfer investigation](Transfer_Learning_Investigation.md).
'''
    executive=f'''# Checkpoint 22N — Executive progress report

UIUC senior design · December 5, 2026 (America/Chicago). Completed ML refinement; physical simulation and independent external validation remain unqualified.

We estimate the sampled energy variation along specified Li-ion pathways to help prioritize later transport studies. We do not yet predict experimental ionic conductivity, practical rate capability, synthesis success or a directional NEB barrier.

- **Reproducible result:** saved 22M AIGINN host-group MAE is 0.2441 eV versus 0.5079 eV for the median, on identical records and groups.
- **Refinement:** new BVSE-assisted AIGINN 0.2469, GP 0.2492, XGBoost 0.2627 and the fixed three-model average 0.2418 eV. The average's difference from 22M AIGINN is −0.0023 eV, with paired group-bootstrap interval [−0.0089, +0.0043]; a robust improvement is not established. AIGINN versus GP is also inconclusive.
- **Useful information:** BVSE assistance reduces held-out host errors for all three main models. More training groups improve average learning curves. The frozen pretrained representation has a modest BVSE-assisted advantage over a matched frozen random representation; evidence is weaker without BVSE.
- **External audit:** GitHub has the existing 619 records. Zenodo has 621; 619 share exact endpoint structures and targets with the old archive, while two additional Mg paths remain unqualified. IDs shift across releases; 12 space-group strings also change. Neither release provides independent compatible profile-range validation.
- **Design readiness:** 1,681 profiles span 826 coordinate groups and 594 host components, all Li and one source. Only LMSO and LFPOF among the 15 shortlisted materials have exact-path inputs for new predictions. No structural-family or Li-to-Na validation is supported.

**Recommendation:** retain the GP as a practical uncertainty-bearing reference and frozen-MPT AIGINN as the neural comparator; keep the average as an exploratory ensemble. Do not promote a new universal cathode design model. Acquire independent, phase- and path-matched Li/Na cathode evidence before claiming material optimization.

![Matched held-out comparison](figures/CP22N_03_matched_model_comparison.png)

![Learning curves](figures/CP22N_02_group_learning_curves.png)

![Physics feature blocks](figures/CP22N_05_physics_ablation.png)

The separate group-conformal GP reaches {cp.simultaneous_group_coverage:.1%} entire-group coverage at nominal 90%, with a mean interval width of {cp.mean_width_eV:.2f} eV. This is too broad to justify fine material rankings, and it is not independent-source calibration. Three neural seeds alone cover only 23.1% of paths under a nominal 95% Gaussian-spread diagnostic.

Deliverables: [executed notebook](Checkpoint22N_Review.ipynb), [technical progress report](Senior_Design_Technical_Progress_Report.md), [seven-figure vector packet](Checkpoint22N_Presentation_Figures.pdf), [captions](Figure_Captions.md), [tests](verification_tests.json), [execution record](execution_summary.json). All earlier artifacts are preserved; no commit or push.

## References

{refs}
'''
    write('Executive_Report.md',executive);write('Executive_Summary.md',executive.split('![Matched')[0])
    feature=m.query("scheme=='host_chemistry' and model=='XGBoost'")[['block','group_MAE_eV']].sort_values('group_MAE_eV');learn=cur.groupby(['fraction','model']).group_MAE_eV.mean().unstack();sel=ac.query('fraction==0.4').groupby(['strategy','model']).group_MAE_eV.mean().unstack();new=csv('external_overlap_audit.csv').query("source=='Zenodo' and classification=='UNRESOLVED'")
    technical=rf'''# Senior design technical progress report — Checkpoint 22N

## Research question and development

The long-term goal is practical cathode selection informed by transport, phase stability, synthesis evidence and multiscale modeling. Earlier checkpoints established a small cathode DFT-path XGBoost baseline, exposed framework/source dependence, engineered verified endpoint geometry, and expanded the computational transport archive. Checkpoint 21 introduced frozen bulk-MPT graph representations; 22L/22M consolidated multi-material provenance, trained XGBoost/GP/AIGINN and separated incompatible data contracts. This checkpoint revises these models rather than assuming the neural result is final.

The main 1,681-profile population contains broad Li solids, **not 1,681 independently verified cathodes**. Materials Project voltage/capacity/stability records remain discovery context; they are not transport labels. Literature NEB, BVSE ranges, MD diffusivity and experimental conductivity remain distinct quantities.

## Target contract and underlying mathematics

For sampled energies, $y_{{range}}=\max_i E_i-\min_i E_i$ (eV). The sampled forward height is $\max_i E_i-E_0$ and reverse height is $\max_i E_i-E_N$; neither guarantees a converged saddle $E^\ddagger$. Internal minima, path relaxation and force convergence matter. Zero existing records are newly certified as strict directional NEB training targets. No conductivity label is manufactured from an energy range.

XGBoost uses $\hat y(x)=\sum_m f_m(x)$: each decision tree repeatedly splits a variable into regions and assigns a learned value to each leaf. Shallow-tree complexity, estimator count, learning rate, child weight, L1/L2 regularization, row/column subsampling and internal early stopping are controlled before the outer evaluation.

The GP uses a training-scaled input and normalized target, $\mu_*=\bar y+s_y k_*^T K^{{-1}}\tilde y$, $\sigma_*^2=s_y^2(k_{{**}}-k_*^T K^{{-1}}k_*)$, including the stated white-noise observation convention. RBF, Matérn-3/2, ARD Matérn and an additive RBF+Matérn covariance are compared. ARD is bounded but has many length scales for this sample size; it is not automatically superior. The additive candidate is a sum of kernels over the same descriptor space, not independently validated physics-factor decomposition. Every inner, outer, learning, acquisition and calibration GP posterior and scaler is retained. Optimization has 18 L-BFGS iterations; recorded warnings remain visible, and convergence is not assumed.

AIGINN here means a newly trained neural readout over frozen bulk ALIGNN embeddings, $z=[(g_i+g_f)/2,|g_f-g_i|,(h_i+h_f)/2,|h_f-h_i|]$, followed by training-only scaling/PCA and a softplus head with physical descriptors. Mean/absolute-difference endpoint fusion enforces representation reversal invariance; softplus imposes nonnegative ranges. These constraints do not enforce detailed balance or a transport PDE. A fully trained PINN is not claimed. ReduceLROnPlateau is used only inside epoch selection; the final refit uses constant learning rate 0.002 for the selected epoch count. No independent benefit of a final-fit learning-rate schedule is established. Weighted regressions/readouts use $w_i=N/(G n_{{g(i)}})$; the GP has an ordinary Gaussian likelihood and the median/mean are training-record constants.

## Independent information and validation

There are {h['literal_parent_materials']} literal MP parent IDs, {h['coordinate_groups']} coordinate-equivalence groups, {h['host_composition_components']} connected host-composition units, {h['full_compositions']} full-composition groups, one source and one recorded protocol class. All 1,681 specified index/image edges are unique after reversal canonicalization, while 1,576 wrapped endpoint-index pairs omit winding. There are no duplicate 27-descriptor vectors at eight-decimal rounding. This does not establish global geometric/symmetry independence. Structural-family annotations are absent, so no family-held-out performance is fabricated.

The largest holdout group has 12 paths. Descriptive unbalanced one-way ICCs are 0.200 by coordinate group and 0.234 by host component. Group-size balance/Kish diagnostics are not an exact information-equivalent sample size. See [hierarchy/dependence](Effective_Sample_Size_and_Dependence.md) and [path registry](path_identity_registry.csv).

The original three outer folds and two inner folds are reused for coordinate and host schemes. All model/feature/early-stop transforms stay within training partitions. An additional randomized host-group assignment tests split sensitivity. No row-random split is the headline result. All three neural weight seeds are retained. Two internal grouped folds select hyperparameters, with a separate internal grouped split for neural epochs and XGBoost estimator count. Learning-curve tuning is repeated within each acquired budget. No test-label-based feature selection is performed.

## Matched-population model results

{table}

MAE is averaged first within each held-out host group, then across 594 groups; neural predictions are averaged across seeds first. [Fold metrics](fold_metrics.csv), [seed metrics](seed_metrics.csv) and [paired comparisons](paired_group_bootstrap.csv) accompany these results. Bootstrap intervals resample held-out groups 2,000 times conditional on fitted folds. They do not include source shift, all training uncertainty or multiplicity-adjusted model selection.

The old 0.2441 neural result reproduces by inference from saved states. The new neural architecture search does not improve it: the revised score is 0.2469. AIGINN minus GP is −0.0023 eV, interval [−0.0121,+0.0078]; superiority is unresolved. The average is a fixed equal-weight ensemble; constrained stacking weights use selected inner OOF predictions only. Its apparent host gain over AIGINN includes zero in the paired interval. A Random Forest reaches 0.2541, showing that simpler descriptor-only models are competitive. The GP is the recommended practical reference because its comparable accuracy needs no new graph encoding and retains a queryable posterior. The exploratory ensemble is not a proven final winner.

![Identical-split comparison](figures/CP22N_03_matched_model_comparison.png)

## Physical information and feature limitations

{feature.to_markdown(index=False,floatfmt='.4f')}

The small registry partitions chemistry, stable-site structure and proposed-path geometry before fitting. Geometry includes deterministic midpoint descriptors, not target DFT saddle information. All features require an exact structure and/or specified path; scalar composition alone is insufficient for arbitrary MP candidates. Mobile-ion identity is constant Li and cannot teach Na effects.

Adding observed exact-paired BVSE reduces host-group MAE by 0.0198 eV (XGBoost), 0.0182 (GP), and 0.0213 (AIGINN), with paired intervals excluding zero in this source. TreeSHAP on outer-training records describes conditional associations; correlated local volume/coordination and clearance/hop features do not provide independent causal design knobs. Missing physics includes charge/SOC-resolved states, magnetism/+U protocol compatibility, relaxed directional endpoints, validated event connectivity, prefactors, defect populations and experimental phase stability.

## Learning curves, selection and augmentation

{learn.to_markdown(floatfmt='.4f')}

These are mean coordinate-group MAEs for BVSE-assisted models, using three group-selection seeds and the same three held-out folds. Neural error decreases from about 0.286 at 20% to 0.244 at 100%, while GP decreases from 0.265 to 0.230. This supports acquiring additional groups within this source; it is not proof of learning-curve behavior under a new publication or Na chemistry. Fraction-100 repeats share the same data and are not independent replications. Plot bands are variability, not independent-repeat confidence intervals.

At 40% of outer-training **host components**, retrospective selection gives:

{sel.to_markdown(floatfmt='.4f')}

Each acquisition experiment uses a common random 20% start and equal group budgets, with labels exposed only after batch selection. Initial-acquired scalers define group-mean distances; clustering uses unlabeled pool covariates only. GP uncertainty, uncertainty×distance, farthest-point coverage, cluster balancing, random sampling and cross-model disagreement are compared. Farthest and uncertainty strategies often improve neural performance at intermediate budgets; differences are small and model/budget dependent, not a universal selection winner. Different groups contain different numbers of paths, so equal-group budgets are not equal DFT cost. GP kernels are refitted under a fixed recipe each round; there is no outer-driven tuning. No prospective new labels were acquired.

Three-seed neural spread is severely underdispersed as a nominal interval, so it does not justify treating seed spread as calibrated acquisition utility. Expected improvement is omitted: optimizing a minimum energy is a different objective from reducing generalization error across pathways. No synthetic energy labels are introduced. Endpoint reversal already leaves the range representation unchanged; duplicating it is not new training information. Augmentation remains in the same original group and no label-level sample expansion is claimed.

![Retrospective acquisition](figures/CP22N_07_retrospective_acquisition.png)

## Transfer learning

{t.to_markdown(index=False,floatfmt='.4f')}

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

{refs}
'''
    # A raw backslash in a non-raw f-string can become a tab; restore the one math token.
    technical=technical.replace('\t'+'ilde',r'\tilde')
    write('Senior_Design_Technical_Progress_Report.md',technical)
    write('Feature_Ablation_and_Scientific_Interpretation.md','# Feature representation and interpretation\n\n'+feature.to_markdown(index=False,floatfmt='.4f')+'\n\n'+technical.split('## Physical information and feature limitations')[1].split('## Learning curves')[0]+'\n\nFeature identity and code are frozen before testing. IDs, reference text, review flags and target-path transition structures are excluded. Local constraints are geometrical invariance and nonnegative neural output; this is not a transport PDE model.\n')
    write('Uncertainty_and_Applicability.md','# Uncertainty and applicability\n\n'+cal.to_markdown(index=False,floatfmt='.4f')+'\n\n'+technical.split('## Uncertainty, portfolio and multiscale limits')[1].split('## Practical next step')[0])
    write('Data_Efficiency_and_Selection.md','# Group-budget experiments\n\n'+technical.split('## Learning curves, selection and augmentation')[1].split('## Transfer learning')[0])
    write('References.md','# References and source contracts\n\n'+refs)
    write('README.md','''# Checkpoint 22N review package

Start with [executed review notebook](Checkpoint22N_Review.ipynb), [executive report](Executive_Report.md) and [technical progress report](Senior_Design_Technical_Progress_Report.md). [Presentation PDF](Checkpoint22N_Presentation_Figures.pdf) selects seven of the 15 original figures; all captions and source hashes are in [figure manifest](figure_manifest.csv).

This is a Li-only, single-source sampled-profile-range benchmark, not a conductivity or directional-NEB model. History is preserved. No commit/push, installation or physical simulation was performed.

## Reproduction

Use the existing root `.venv/bin/python` with `PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1`. Run `prepare.py` (verifies an existing lock without rewriting), `train.py --part main`, `train.py --part ablation`, `train.py --part alternative`, `train.py --part deployment`, `transfer_readouts.py`, `transfer_learning_curve.py`, `data_efficiency.py --part learning`, `data_efficiency.py --part acquisition`, `uncertainty_and_candidates.py`, `external_audit.py`, `audit_release_delta.py`, `analyze.py`, `make_figures.py`, `write_reports.py`, `verify.py`, and `build_review.py`. The backbone pilot uses the existing `results/ml/Checkpoint20B/IonPath_ALIGNN/.venv/bin/python transfer_backbone_pilot.py`. Scripts use resumable stages; input/output hashes detect changes. Source payloads are already archived; `fetch_sources.py` is optional network retrieval, never necessary for ordinary review.

Model files are newly versioned under jobs/, learning/, acquisition/, calibration/, transfer/ and transfer_learning/. Every fitted GP posterior, including inner trials, is retained with a scaler, targets/IDs, kernel metadata and dataset hash. Pickle/joblib loading is for these locally generated trusted artifacts only. The separate backbone pilot records actual changed weights and its unconverged scope. It does not replace the frozen main encoder. Large local model files remain available as supplemental evidence; no files are pushed automatically. Runtime caches alone are ignored.

## Review and reproducibility scope

The notebook reads executed results and does not repeat fitting. Configuration locks, fold manifests, acquired-group histories, all per-seed OOF predictions, GP posterior states and model metadata permit detailed review. Bootstrap intervals are conditional on fixed fitted folds. Budget fractions at 100% reuse the same sample and are not independent runs. Stage wall times can overlap and must not be added as productive effort. See execution_summary.json for actual elapsed wall time and training-operation counts. The final manifest excludes itself and volatile verification/runtime files to avoid circular hashes.
''')
if __name__=='__main__':run()
