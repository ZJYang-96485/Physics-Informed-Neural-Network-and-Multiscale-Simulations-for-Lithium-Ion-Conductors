"""Integrated senior-design review;all model fitting remains in saved scripts."""
import sys,json,textwrap
sys.dont_write_bytecode=True
import nbformat as nbf
from preflight import OUT

def main():
    nb=nbf.v4.new_notebook();cells=[]
    def md(s):cells.append(nbf.v4.new_markdown_cell(textwrap.dedent(s).strip()))
    def code(s):cells.append(nbf.v4.new_code_cell(textwrap.dedent(s).strip()))
    md('''
    # Checkpoint 22D · Generalization of atomic migration predictions
    **Senior design review · UIUC navy/orange · December 2, 2026**

    Can the existing physics-informed XGBoost and frozen-ALIGNN readouts predict previously unseen structures more reliably? This review compares matched held-out predictions, fidelity correction, bounded neural refinement and cooperation. It executes no training or physical simulation.

    **Main finding:** path conditioning improves the matched regularized neural readout, while GP remains strongest on the primary tasks (equal-group MAE ≈0.243/0.226 eV for B/C). Residual XGBoost correction does not help, and no selected XGBoost/neural/cooperative procedure earns superiority promotion over all strong comparators.

    **Target:** original DFT profile-energy range, in eV. This is not automatically a directional activation barrier, ionic mobility, experimental conductivity or cathode performance.
    ''')
    code('''
    from pathlib import Path
    import json, sys
    import numpy as np
    import pandas as pd
    from IPython.display import display, Markdown, Image
    HERE = Path.cwd()
    if not (HERE / 'scientific_summary.json').exists():
        HERE = HERE / 'results/ml/Checkpoint22/22D_Model_Generalization'
    sys.path.insert(0, str(HERE))
    from preflight import verify, sha
    baseline = verify()
    summary = json.loads((HERE / 'scientific_summary.json').read_text())
    state = json.loads((HERE / 'run_state.json').read_text())
    metrics = pd.read_csv(HERE / 'model_metrics_summary.csv')
    bootstrap = pd.read_csv(HERE / 'paired_group_bootstrap_comparisons.csv')
    promotion = pd.read_csv(HERE / 'model_promotion_assessment.csv')
    def figure(stem):
        display(Image(filename=str(HERE / 'figures' / (stem + '.png'))))
        display(Markdown((HERE / 'figures' / (stem + '_caption.md')).read_text()))
    display(pd.Series({'completed_jobs': len(state['completed_jobs']),
        'estimator_optimizer_fit_calls_including_interrupted_work': state['estimator_fit_calls'],
        'charged_worker_seconds': state['charged_worker_wall_seconds'],
        'worker_budget_seconds': 7200, 'incomplete_jobs': state['not_completed_jobs'],
        'protected_previous_files': len(baseline['files'])}))
    display(promotion)
    ''')
    md('''
    ## Baseline integrity and separate tasks
    Saved XGBoost, neural and cooperative predictions were checked against their original targets and metrics with zero baseline refits. The original published ALIGNN weight checksum and saved embedding/feature registries remain unchanged.

    Task A retains 61 literature paths, 28 Li/33 Na, 23 verified frameworks, 12 papers and only **four conservative dependency components**. Its original reported Em convention is preserved; no new cathode tuning is justified. Tasks B/C retain all 1,681 LiTraj PBE paths and 826 coordinate-equivalence groups. C uses the exact independent paired BVSE preconditioner; separate BVSE122k values are excluded. D remains retrospective; E (mobility) remains future work.
    ''')
    code('''
    baseline_audit = json.loads((HERE / 'baseline_reproduction.json').read_text())
    assert baseline_audit['successful'] and baseline_audit['model_fits'] == 0
    display(pd.read_csv(HERE / 'task_target_registry.csv'))
    historical = pd.read_csv(HERE / 'historical_baseline_metrics.csv')
    a = historical[(historical.task == 'A') & (historical.validation == 'D_conservative_LOGO')
        & historical.model_id.isin(['Median','GP','RF','XGB','Gated_Physics'])]
    display(a[['branch','model_id','n_paths','n_groups','mae_eV','group_balanced_mae_eV','r2']])
    ''')
    md(r'''
    ## Frozen validation and underlying math
    Five target-blind outer folds block the original coordinate-equivalence groups. Three inner grouped folds select recipes/readouts and ensemble weights; neural epoch selection has a further group holdout inside each fit. Scaling, imputation, constant-feature removal, graph/node PCA and calibration remain training only.

    $$E_{\rm range}=\max_m E_m-\min_m E_m,\qquad
      {\rm MAE}_{\rm group}=\frac1G\sum_{g=1}^{G}\frac1{n_g}\sum_{i\in g}|\widehat E_i-E_i|.$$

    Group-balanced MAE gives each represented structure group equal weight. The three seeds measure algorithmic sensitivity on the same folds. New folds are a controlled resampling of previously studied data, not an untouched external test.

    “Unseen” refers to migration-head training groups. Possible structural overlap with the original bulk encoder's pretraining corpus is not independently quantified; it is not claimed absent.
    ''')
    code('''
    protocol = json.loads((HERE / 'experimental_protocol_v1.json').read_text())
    for name, digest in protocol['frozen_file_hashes'].items():
        assert sha(HERE / name) == digest
    assignments = pd.read_csv(HERE / 'validation_assignments.csv')
    assert len(assignments) == 1681 and assignments.fit_group.nunique() == 826
    assert (assignments.groupby('fit_group').outer_fold.nunique() == 1).all()
    display(assignments.groupby('outer_fold').agg(paths=('source_record_id','size'),
        coordinate_groups=('fit_group','nunique')))
    display(pd.read_csv(HERE / 'generalization_split_manifest.csv')[
        ['split_id','train_paths','test_paths','train_groups','test_groups','purged_paths']])
    ''')
    md(r'''
    ## XGBoost refinement and comparators
    Retain the original B PseudoHuber and C depth-3 recipes as matched controls on the new folds. The bounded refinement uses the existing compact physics features, five endpoint-symmetry aliases, direct/residual variants and controlled core/remove-block ablations. GP, RF, median and raw paired BVSE retain their actual model identities.

    A boosted regression tree is a sequence of learned yes/no feature splits whose leaves supply numerical corrections. XGBoost adds regularized trees successively; this is a predictor over independently available structural/chemical inputs, not a kinetic simulation.

    $$\widehat E=b+\sum_{t=1}^{T}\eta f_t(\mathbf X),\qquad
      \rho_\delta(r)=\delta^2\!\left(\sqrt{1+(r/\delta)^2}-1\right).$$

    The retained depth-2 PseudoHuber recipe uses $\delta=0.25$ eV; the depth-3 recipe uses squared error. Both use the existing tree regularization. Each tree $f_t$ is constant within a learned leaf region; it is not a physical migration pathway.
    ''')
    code('''
    figure('CP22D_01_model_comparison')
    names = ['XGB_original_recipe','XGB_sym_pseudo','XGB_sym_depth3','XGB_selected',
        'XGB_Core_ablation','XGB_NoVoronoi_ablation','XGB_NoTopology_ablation']
    display(metrics[metrics.model_id.isin(names)][['task','model_id',
        'group_balanced_mae_eV_mean','mae_eV_mean','high_ge2_MAE_eV_mean']].round(4))
    ''')
    md(r'''
    ## BVSE–DFT residual learning
    The primary new fidelity hypothesis learns the discrepancy on exactly corresponding structure/path pairs:

    $$\Delta E_i=E^{\rm DFT}_i-E^{\rm BVSE}_i,\qquad
      \widehat E^{\rm DFT}_i=E^{\rm BVSE}_i+f_\theta(\mathbf X_i,E^{\rm BVSE}_i).$$

    Each fit forms its residual targets from its own training rows. Linear BVSE calibration is also training only. Matching a direct and residual recipe isolates the target-parameterization change; it does not establish physical causation. No DFT NEB image is an input.
    ''')
    code('''
    residual = bootstrap[(bootstrap.task == 'C') & bootstrap.model_A.isin([
        'Residual_XGB_depth3','Residual_XGB_pseudo','Residual_RF'])]
    display(residual[['model_A','model_B','delta_group_MAE_eV','lower95_eV',
        'upper95_eV','A_better_each_seed','improvement_gate']].round(4))
    figure('CP22D_02_BVSE_residual_learning')
    ''')
    md(r'''
    ## Existing neural foundation and bounded path conditioning
    The published 4.37M-parameter ALIGNN backbone remains frozen. N1 uses
    $[\bar g,|g_f-g_i|,\bar h,|h_f-h_i|]$; N2 adds the existing real-node midpoint neighborhood, mobile-ion-conditioned virtual attention, distance RBFs and explicit edge length. Graph/node PCA is fitted only within the current training partition.

    The input audit found 96 wrapped endpoint pairs with multiple periodic translations. PathMLP retains the regularized MLP and adds just three existing inputs: specified-edge length, minimum-image length and segment covalent clearance. Five arithmetic aliases remove endpoint-order dependence from physical features. Exchanging endpoints and reversing the translation must preserve the range prediction; the actual candidate interface and saved fold predictions test this.

    These are physics-informed representations and symmetry, not a hard-constrained PINN or validated rate model. Earlier negative transfer and partial-fine-tuning results are preserved; no further transfer pilot or backbone training was launched.

    With scaled graph PCs $z$ and physical inputs $p$, the existing gate is
    $$s=\sigma(W_s[z,p]+b_s),\quad h=s\odot\tanh(W_z z+b_z)+(1-s)\odot\tanh(W_p p+b_p).$$
    Attention uses $\alpha_j=\mathrm{softmax}_j(q(z)^\top k([h_j,\mathrm{RBF}(d_j)])/4)$ over verified real host nodes. Neural loss is a weighted squared error with $w_i\propto1/n_{g(i)}$, plus the retained regularization; all weights and transforms are training only.
    ''')
    code('''
    display(pd.read_csv(HERE / 'endpoint_symmetry_feature_audit.csv'))
    display(pd.Series(json.loads((HERE / 'representation_diagnosis_summary.json').read_text())))
    reversal = pd.read_csv(HERE / 'endpoint_reversal_checks.csv')
    assert reversal.passed.all() and reversal.max_absolute_prediction_change_eV.max() <= 2e-5
    display(bootstrap[(bootstrap.model_A == 'Path_MLP') &
        (bootstrap.model_B == 'Regularized_MLP')][['task','delta_group_MAE_eV',
        'lower95_eV','upper95_eV','A_better_each_seed']].round(4))
    figure('CP22D_05_neural_representation')
    ''')
    md('''
    ## Held-out prediction and difficult groups
    All high barriers, negative predictions and unfavorable candidates remain retained. Bias uses prediction minus target; negative high-barrier bias indicates underprediction. Mean MAE can hide severe errors in a few unseen structures.
    ''')
    code('''
    figure('CP22D_03_heldout_predictions')
    chosen = metrics[metrics.model_id.isin(['XGB_selected','AIGINN_selected','GP','RF','Residual_RF'])]
    display(chosen[['task','model_id','group_balanced_mae_eV_mean','rmse_eV_mean',
        'mean_bias_eV_mean','max_group_mae_eV_mean','high_ge2_MAE_eV_mean']].round(4))
    groups = pd.read_csv(HERE / 'per_group_errors.csv.gz')
    hard = groups[groups.model_id.isin(['XGB_selected','AIGINN_selected'])].groupby(
        ['task','model_id','evaluation_group'],as_index=False).agg(MAE_eV=('MAE_eV','mean'),
        n_paths=('n_paths','first')).sort_values('MAE_eV',ascending=False).head(10)
    display(hard)
    ''')
    md('''
    ## Family holdout and high-barrier extrapolation
    Family/environment stress tests purge every coordinate group touching the held-out rows. Literal host-element sets, crystal systems and endpoint-coordination strata are documented; they are not invented framework-topology labels. The target ≥2 eV experiment is a deliberately target-defined extrapolation stress, not representative CV.

    LiTraj cannot support external cross-paper, protocol or Na-transfer validation. The literature cathode cohort remains a separate small exploratory task.

    On the one prescribed Task C high-barrier stress, PathMLP has ≈0.96 eV equal-group MAE versus ≈1.37 eV for GP. This is a useful conditional advantage, not three-seed or external confirmation of overall neural superiority.
    ''')
    code('''
    display(pd.read_csv(HERE / 'generalization_support_registry.csv'))
    figure('CP22D_04_generalization_stress')
    ''')
    md('''
    ## Cooperation and calibrated uncertainty
    Ensemble weights use inner-group OOF predictions only and may assign zero neural contribution. A useful ensemble must beat the strongest individual comparators, not just its weaker component.

    Paired bootstrap intervals resample represented structure-group error differences after averaging seeds. They do not represent independent experimental specimens or refitted training uncertainty. The separate GP split-conformal sensitivity excludes calibration labels from fitting and uses each calibration group's maximum absolute residual. Its nominal 90% whole-group coverage still depends on exchangeable groups; external chemistry exchangeability is unverified. Conditional GP SD, seed spread and disagreement are distinct quantities.
    ''')
    code('''
    display(bootstrap[bootstrap.model_A == 'Inner_selected_ensemble'][['task','model_B',
        'delta_group_MAE_eV','lower95_eV','upper95_eV','improvement_gate']].round(4))
    display(pd.read_csv(HERE / 'uncertainty_calibration_summary.csv'))
    figure('CP22D_06_cooperation_and_uncertainty')
    ''')
    md('''
    ## Verification, resource recovery and complete change record
    New work: current-HEAD preservation baseline and manifest checks; zero-fit baseline/interface replay; frozen nested/seed/calibration/stress assignments; five symmetry aliases; matched BVSE residual learning; existing neural readouts plus one bounded path-conditioning input change; group/family/high-barrier and bootstrap diagnostics; honest calibration; inner-selected cooperation; separate all-data inference refits; strict target-blind candidate interfaces; tests; six figures; nine reports; linkage specification and final manifests.

    A controller timestamp collision was corrected after the first job safely completed. A memory guard stopped one partial C job; its outputs and compute charges remain preserved. Remaining seeds use isolated processes, held-out-only reversal copies and exact-partition shared graph PCA. No candidates, targets or statistical assignments changed during resource recovery. Earlier checkpoints and negative results remain untouched.
    ''')
    code('''
    tests = json.loads((HERE / 'test_results.json').read_text())
    smoke = json.loads((HERE / 'inference_smoke_results.json').read_text())
    assert tests['successful'] and smoke['successful']
    display(pd.Series(tests))
    display(pd.DataFrame(smoke['predictions']))
    resource = pd.read_csv(HERE / 'resource_and_fit_log.csv')
    display(resource.groupby('status').agg(attempts=('job_id','size'),
        charged_seconds=('charged_wall_seconds','sum'),fit_calls=('estimator_fit_calls','sum'),
        maximum_RSS_bytes=('peak_RSS_bytes','max')))
    assert state['charged_worker_wall_seconds'] <= 7200 and state['estimator_fit_calls'] <= 3500
    assert (resource[resource.completed].maximum_memory_fraction <= .5).all()
    verify()
    ''')
    md('''
    ## Senior-design decision and future multiscale linkage
    Use measured group/family failures to prioritize independent phase-verified cathode structures and paths. Do not promote a configuration from the best outer score or treat all-data training predictions as OOF evidence. Strong GP/RF comparators remain valuable even when a neural representation improves over N1 controls.

    Composition → atomic structure → migration kinetics → particle transport → electrode transport still requires exact specimen/phase/SOC/T/protocol correspondence, accepted state/saddle free energies and prefactors, a sufficiently complete kinetic network, particle/grain geometry, saturation/electrolyte inputs and physical transport validation. Stability and synthesis require their own experimental/phase evidence.

    NLR NMC532 local pore factors remain a separate workstream after 22C's RVE failure. No NMC532, NMC811 or Li2MnSiO4 data are joined by family similarity. Zero experimental conductivity labels or fabricated microstructure tuples are generated. **Stop for review;no commit or push.**

    [Executive report](Checkpoint22D_Executive_Report.md) · [Decision](Checkpoint22D_Go_NoGo_Decision.md) · [Offline reproduction and interfaces](README.md).

    References: [LiTraj](https://doi.org/10.1038/s41524-025-01571-z), [Δ-learning](https://doi.org/10.1021/acs.jctc.5b00099), [ALIGNN](https://doi.org/10.1038/s41524-021-00650-1), [split conformal](https://doi.org/10.1080/01621459.2017.1307116). These motivate bounded adaptations;published scores are not imported as our results.
    ''')
    nb.cells=cells;nb.metadata=dict(kernelspec=dict(display_name='Python (project .venv)',language='python',name='cp22d'),language_info=dict(name='python'))
    nbf.validate(nb);nbf.write(nb,OUT/'Checkpoint22D_Model_Generalization.ipynb');print('Built',len(cells),'review cells')
if __name__=='__main__':main()
