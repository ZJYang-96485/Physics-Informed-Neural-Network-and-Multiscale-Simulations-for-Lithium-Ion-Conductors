"""Executed review of completed CP22M work; no repeat training in the notebook."""
import argparse,re
import nbformat as nbf
from common import *
environment()
def book():
    md=nbf.v4.new_markdown_cell;code=nbf.v4.new_code_cell
    cells=[md(r'''# Checkpoint 22M — Multi-material model development
<span style="color:#13294B">**UIUC senior design · December 4, 2026**</span>

**Decision:** new models learn the qualified same-source DFT profile-range task. Strict directional-barrier training and independent external validation remain NO-GO.

This notebook documents every new workstream: source reconstruction; target interchangeability; versioned admission/exclusion; locked nested splits; mean/median/Ridge/historical GP baselines; new XGBoost/optimized GP/three-seed neural training; physics and paired-fidelity ablations; learning curves; retained GP posteriors; candidate inference; uncertainty/overlap; primary-paper figure research; original 15-figure library; and microstructure/engineering limits. Earlier datasets, weights, notebooks and results remain unchanged.

The study executed ML training. No DFT, NEB, MD, phonon, KMC, phase-field or other physical simulation, installation, Git commit or push occurs. This review reads executed outputs rather than retraining inside notebook cells.'''),
    code('''from pathlib import Path
import json
import pandas as pd
from IPython.display import display, Image, Markdown
P=Path.cwd()
def csv(name): return pd.read_csv(P/name)
def js(name): return json.loads((P/name).read_text())
figures=csv('figure_manifest.csv').set_index('figure_id')
def figure(number):
    r=figures.loc[number]
    display(Image(filename=str(P/r.PNG),width=1100))
    display(Markdown((P/r.caption).read_text()))
display(js('data_readiness.json'))
assert js('data_readiness.json')['strict_DFT_directional_records']==0'''),
    md(r'''## 1. Typed data and qualified populations
Strict Dataset A is empty: the available provenance does not establish a common directional transition-state target. Separate Dataset P retains all 1,681 source-verified nonspin-PBE sampled-profile ranges and original exact paired BVSE preconditioners. There are 826 coordinate groups and 594 host components, all Li from one compatible source.

$y_{profile}=\max_i E_i-\min_i E_i$ is generally different from $E^\ddagger-E_{initial}$ or $E^\ddagger-E_{final}$. Of the stored profiles, 262 have internal minima. Five/seven-image counts, original labels, source hashes and all exclusions remain explicit. BVSE, MD, experimental transport and previous ML outputs never become interchangeable labels.'''),
    code('''display(csv('authoritative_source_counts.csv'))
display(js('authoritative_recount.json')['verification_scope'])
display(csv('source_reconstruction.csv'))
display(csv('target_compatibility_matrix.csv'))
display(csv('data_admission_and_exclusion_manifest.csv').groupby(['source','strict_DFT_admitted','profile_benchmark_admitted']).size().rename('records').reset_index())
assert len(csv('data/Dataset_P_Qualified_Profile_Ranges_v1.csv'))==1681
assert len(csv('data/Dataset_A_Strict_Directional_DFT_v1.csv'))==0
figure(3)'''),
    md(r'''## 2. Locked validation before training
Three outer folds and two inner folds are locked for both framework and conservative host-chemistry grouping. Host components union shared coordinate aliases and normalized non-Li composition. No row-level random split is the headline result. All transformations and tuning fit within training partitions; epoch stopping uses an additional internal training-group holdout.

Verified family, publication and Li/Na transfer remain NO-GO. A frozen published graph encoder can have pretraining overlap even when the supervised readout's test group is withheld. The locked literature context contains zero exact independent path targets.'''),
    code('''display(js('validation_feasibility.json'))
sp=csv('locked_outer_splits.csv')
display(sp.groupby(['scheme','outer_fold','role']).agg(paths=('source_record_id','size'),groups=('validation_group','nunique')))
display(csv('locked_external_evidence.csv')[['reference_id','quantity','locked_before_model_fit','usable_exact_external_DFT_labels']])
assert not csv('locked_external_evidence.csv').usable_exact_external_DFT_labels.any()'''),
    md(r'''## 3. New models and underlying mathematics
XGBoost sums regularized shallow trees, $\hat y=\sum_m f_m(x)$, where each tree splits input variables into regions with learned leaf values. Two conservative configurations are chosen inside inner grouped validation.

The optimized GP uses a stationary Matérn 3/2 or RBF kernel plus learned white noise. Its normalized predictive mean is $\mu_*=k_*^T\alpha$ and variance uses $k_{**}-k_*^T K^{-1}k_*$, with the saved normalization/noise convention. Training-only scaling and full fitted posterior state are persisted for direct no-fit inference.

AIGINN here is a newly trained readout over **frozen published ALIGNN embeddings**: $h=f_{\theta_0}(\mathcal S)$, $z=P_{train}S_{train}h$, $\hat y=\operatorname{softplus}(g_\phi([z,x_{physics}]))$. The direct head enforces nonnegative profile ranges. It does not enforce a kinetic PDE, detailed balance, carrier density or a new PINN. Residual heads are unconstrained. The weighted loss gives each training group comparable total weight; all three neural seeds are retained.'''),
    code('''display(js('analysis_summary.json'))
protocol=js('training_protocol_v1.json')
display({k:protocol[k] for k in ['seeds','XGBoost','GP','AIGINN','AIGINN_details']})
replay=csv('all_persistence_replay.csv')
display(replay.groupby('model').agg(exports=('passed','size'),max_reload_error_eV=('max_prediction_change_eV','max')))
assert replay.passed.all()'''),
    md(r'''## 4. Same-population performance
All models use the same 1,681 outer-test records under each split scheme. Mean/median references are identical across the three tasks. Residual-intercept-plus-BVSE controls are labeled separately. A historical fixed-kernel GP is refitted on these new partitions; old 22D scores are preserved rather than combined into a leaderboard.

Auxiliary-BVSE AIGINN gives the lowest point estimates among the three current main models, but its paired difference from GP is unresolved. Positive gains versus a median do not establish external or effective-electrode performance.'''),
    code('''metrics=csv('model_metrics.csv')
display(metrics[metrics.model.isin(['Median','XGBoost','GP','AIGINN'])][['scheme','task','model','paths','groups','group_macro_MAE_eV','MAE_eV','RMSE_eV','R2']])
display(csv('paired_bootstrap_vs_median.csv').query("model in ['XGBoost','GP','AIGINN']"))
figure(4)
figure(7)'''),
    md(r'''## 5. Physical representation and paired-fidelity tests
Adding local physical scalars improves the frozen-graph neural readout substantially over its fixed graph-only ablation. This supports useful representation, not causation. Native TreeSHAP and interaction additivity are checked.

Observed original paired BVSE improves all three main model classes under both schemes. Delta learning predicts $y_{DFT}-y_{BVSE}$ and adds observed BVSE back. The two-stage tree predicts BVSE from structure, using training-only cross-fitted low-fidelity outputs to construct high-fidelity residual labels. Neither more elaborate strategy provides a consistent advantage over the direct auxiliary approach.'''),
    code('''display(csv('multi_fidelity_paired_comparisons.csv'))
display(csv('SHAP_integrity_checks.csv'))
display(csv('learning_curves.csv'))
figure(8)
figure(11)'''),
    md(r'''## 6. Uncertainty, extrapolation and physical limits
The GP supplies conditional Gaussian observation SD including learned noise. Nominal interval coverage is assessed, not recalibrated with test labels. At nominal 95%, group-average host coverage is about 92–93%; average interval widths are roughly 1.3–1.5 eV. These broad intervals limit confidence in fine material rankings.

Neural seed spread is not a calibrated confidence interval. Scalar-envelope support is not physical reliability. Negative extrapolations in unconstrained models/delta tasks are retained and flagged; direct softplus neural predictions remain nonnegative. Group bootstrap intervals describe same-source test variation, with training/source dependence limits.'''),
    code('''display(csv('GP_nominal_interval_calibration.csv').query('nominal_coverage == 0.95'))
display(csv('GP_error_uncertainty_association.csv'))
display(metrics[metrics.negative_predictions.gt(0)][['scheme','task','model','negative_predictions']])
display(csv('outer_applicability.csv.gz').groupby(['scheme','task','model','applicability']).size().rename('paths').reset_index())
figure(10)'''),
    md(r'''## 7. Candidate-level predictions
136 successful new outputs cover seven original paths and four existing LMSO proposals. LMSO and Li2FePO4F are shortlisted; LiNiPO4 is a reserve control. Source-path deployment predictions have training overlap. The proposals have new geometry from a known parent/material, unrelaxed endpoints and no verified transition state.

The earlier 22L legacy-A endpoint queries do not automatically satisfy this new model's proposed-edge and BVSE contracts. Thirteen shortlisted systems remain unsupported by the new profile models. No formula-only predictions or new paths are fabricated. The 0→18 basis remains the verified 4.463 Å edge with zero extra supercell image.'''),
    code('''display(js('candidate_inference_summary.json'))
display(csv('candidate_model_availability.csv'))
display(csv('candidate_prediction_summary.csv').query('prospective'))
assert not csv('candidate_predictions_per_seed.csv').independent_external_validation.any()
figure(13)'''),
    md(r'''## 8. Primary literature and visualization research
All 66 inherited references are triaged, including the 32 new 22L papers. Seven battery papers receive deeper full-text/indexed-Methods/caption review, with four private public reading copies. Four primary figure/table pages are visually inspected. Direct publisher/SI access failures remain documented; all 66 full articles/SI are **not** claimed as read.

The inventory connects literature questions to actual data. Published NMC811 defect percentages are independently replotted as descriptive aggregates; exact reported percentages and sample counts are retained, without renormalization. New LNMO directional cNEB values are explicitly post-lock, incompatible context, never training or external test labels. All 15 project figures are original layouts; no published graphic is copied or traced.'''),
    code('''display(js('literature_research_status.json'))
display(csv('literature_figure_inventory.csv')[['reference_id','figure_or_table','scientific_question','analog_data_available','original_figure_plan']])
display(csv('new_LNMO_directional_barriers_context_only.csv'))
display(csv('new_literature_microstructure_observations.csv').groupby('specimen').agg(n=('reported_n_particles','first'),reported_percent_sum=('reported_percent','sum')))
assert not csv('new_LNMO_directional_barriers_context_only.csv').admitted_to_training.any()
figure(14)'''),
    md(r'''## 9. Multiscale design implications
Low local energy alone does not determine synthesis, stability, conductivity or fast charging. Carrier populations, directional rates/connectivity, correlated dynamics, oriented particle mobility, free energy, interfaces and reactions must be qualified separately. Literature shows that cracking and exposed area can confound apparent diffusion.

Keep LMSO as a geometry pilot, LFP/LMP as mature directional/chemistry controls, LNMO as a gate/defect reference, and NMC811 as a particle/microstructure anchor. The existing 66/69 pore-case result, CBD sensitivity and later RVE **NO-GO** remain unchanged. No microstructure coefficient is transferred from NMC532 to NMC811.'''),
    code('''display(csv('multiscale_input_contract.csv'))
figure(15)
print('No physical simulation, Na transfer demonstration or independent external accuracy claim is made.')'''),
    md(r'''## 10. Review package and next decision
The [executive report](Checkpoint22M_Executive_Report.md) answers all 23 required questions. The [seven-figure storyboard](figures/08_Presentation_Selection/README.md) and [vector presentation packet](Checkpoint22M_Presentation_Figures.pdf) provide reusable progress-report assets. Other links: [model cards](model_cards/), [compatibility](Data_Interchangeability.md), [external/LiNa limits](External_Verification_and_LiNa.md), [roadmap](Future_Research_Roadmap.md), [execution time](execution_summary.json), [hardware](hardware_resources.json), [tests](verification_tests.json), [source manifest](source_provenance_manifest.csv), [artifact manifest](artifact_provenance_manifest.csv), [figure QA](figure_review.json).

The next priority is independent matched physical/structural evidence and a specimen-linked particle study, rather than a larger head alone. **Checkpoint 22M stops for review.**'''),
    code('''display(csv('figures/08_Presentation_Selection/presentation_storyboard.csv')[['order','figure_id','title','purpose']])
assert len(csv('figure_manifest.csv'))==15
assert js('candidate_inference_summary.json')['physical_simulations']==0
print('Executed review complete. New ML models are versioned; historical artifacts remain read-only.')''')]
    return nbf.v4.new_notebook(cells=cells,metadata={'kernelspec':{'name':'python3','display_name':'Python 3 (CP22M review)','language':'python'},
        'language_info':{'name':'python','version':sys.version.split()[0]},'checkpoint':'22M','study_training_authorized':True,'notebook_repeats_training':False,'physical_simulations':0})
def work():
    from jupyter_client import KernelManager
    from nbclient import NotebookClient
    os.chdir(OUT);(OUT/'runtime').mkdir(exist_ok=True)
    km=KernelManager(kernel_name='python3',transport='ipc',cache_ports=False,ip='runtime/k',connection_file=str(OUT/'runtime/kernel.json'))
    km.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}']
    notebook=book();started=now();tick=time.monotonic()
    try:
        NotebookClient(notebook,timeout=120,resources={'metadata':{'path':str(OUT)}},km=km).execute(env=os.environ.copy())
        nbf.write(notebook,OUT/'Checkpoint22M_Review.ipynb')
        dump('notebook_execution.json',dict(started_UTC=started,finished_UTC=now(),actual_seconds=time.monotonic()-tick,executed=True,
            code_cells=sum(c.cell_type=='code' for c in notebook.cells),errors=0,transport='IPC',notebook_model_fits=0,notebook_physical_simulations=0))
    finally:
        if km.has_kernel:km.shutdown_kernel(now=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--execute',action='store_true');args=a.parse_args()
    if not args.execute:raise SystemExit('Use --execute to generate the executed review.')
    text='\n'.join(c.source for c in book().cells);tables=set(re.findall(r"csv\('([^']+)'\)",text));objects=set(re.findall(r"js\('([^']+)'\)",text))
    inputs=[OUT/n for n in sorted(tables|objects)]+[Path(__file__),OUT/'common.py']
    inputs+=sorted(p for p in (OUT/'figures').rglob('*') if p.is_file())
    stage('12_executed_review_notebook',inputs,['Checkpoint22M_Review.ipynb','notebook_execution.json'],work)
