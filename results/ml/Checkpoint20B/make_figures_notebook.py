"""UIUC-colored scientific figures and concise review notebook; no fitting."""
from pathlib import Path
import sys,json,textwrap,os
os.environ.setdefault('MPLCONFIGDIR',str(Path(__file__).resolve().parent/'.mpl_cache'))
os.environ.setdefault('XDG_CACHE_HOME',str(Path(__file__).resolve().parent/'.cache'))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import nbformat as nb
OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT))
from preflight import verify,log

NAVY='#13294B';ORANGE='#E84A27';GRAY='#6B6B6B'
def main():
    verify();folder=OUT/'figures';folder.mkdir(exist_ok=True)
    notebook=OUT/'Checkpoint20B_Integrated_Analysis.ipynb'
    if notebook.exists():raise FileExistsError('Preserve executed notebook; use a new version')
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.labelsize':11,'axes.titlesize':12,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':NAVY,'text.color':NAVY,'axes.labelcolor':NAVY,'xtick.color':NAVY,'ytick.color':NAVY,'svg.fonttype':'none','savefig.facecolor':'white'})
    comparisons=pd.read_csv(OUT/'Model_Comparison_v1.csv');p=combined_predictions();p=p[(p.protocol=='A_historical')&(p.validation=='LOGO')]
    models=['Median','Nested_selected','Physical_X2','MPT_frozen_probe','Embedding_XGB','Hybrid_XGB','Ensemble_inner_alpha'];labels=['Training median','Nested XGBoost','Physical X2','Frozen MPT probe','Embedding XGBoost','Physics + embeddings','Inner-weight ensemble']
    protocols=[('A_historical','(a) Historical · 10 groups'),('B_source_paper','(b) Source paper · 12 groups'),('C_framework','(c) Host correspondence · 23 groups'),('D_conservative','(d) Conservative · 4 blocks')]
    fig,axes=plt.subplots(2,2,figsize=(12,8.7),layout='constrained')
    for ax,(protocol,title) in zip(axes.flat,protocols):
        part=comparisons[(comparisons.protocol==protocol)&(comparisons.validation=='LOGO')].set_index('model_id').loc[models]
        y=np.arange(len(models));ax.scatter(part.mae_eV,y-.10,c=NAVY,s=43,label='Pooled MAE',zorder=3);ax.scatter(part.group_balanced_mae_eV,y+.10,facecolors='none',edgecolors=ORANGE,marker='s',s=43,label='Equal-group MAE',zorder=3)
        ax.set_yticks(y,labels);ax.invert_yaxis();ax.set(xlim=(.19,.39),xlabel='Absolute error (eV)',title=title);ax.grid(axis='x',alpha=.18);ax.set_axisbelow(True)
    axes[0,0].legend(loc='lower right',frameon=False,fontsize=9)
    save(fig,folder/'01_grouped_model_comparison')
    fig,axes=plt.subplots(2,2,figsize=(10.5,9.5),layout='constrained');shown=['Nested_selected','MPT_frozen_probe','Hybrid_XGB','Ensemble_inner_alpha'];titles=['(a) Nested XGBoost','(b) Frozen MPT + Ridge probe','(c) Physics + frozen embeddings','(d) Training-only ensemble']
    bounds=(-.3,2.5)
    for ax,model,title in zip(axes.flat,shown,titles):
        part=p[p.model_id==model]
        for ion,color,marker in [('Li',NAVY,'o'),('Na',ORANGE,'^')]:
            partion=part[part.mobile_ion==ion];ax.scatter(partion.actual_barrier_eV,partion.prediction_eV,color=color,marker=marker,s=34,alpha=.8,linewidths=.3,edgecolors='white',label=ion)
        ax.plot(bounds,bounds,color=GRAY,ls='--',lw=1);ax.set(xlim=bounds,ylim=bounds,xlabel='Reported DFT barrier (eV)',ylabel='Held-out prediction (eV)',title=title,aspect='equal');ax.grid(alpha=.15)
    axes[0,0].legend(frameon=False,title='Mobile ion',loc='upper left');save(fig,folder/'02_historical_oof_predictions')
    ab=pd.read_csv(OUT/'XGBoost/feature_ablation.csv');blocks=['CP19_12','Coordination','Radial','Angular','Voronoi','Cation','Path_proxy','Host_chemistry','Endpoint_compact'];labels2=['Initial-site core12','+ Coordination','+ Radial geometry','+ Angular change','+ Site Voronoi change','+ Cation distances','+ Direction / line proxy','+ Host chemistry','+ Compact endpoints']
    fig,axes=plt.subplots(1,2,figsize=(11,5.8),layout='constrained',sharey=True)
    for ax,protocol,title in zip(axes,['A_historical','C_framework'],['(a) Historical LOGO','(b) Host-correspondence LOGO']):
        part=ab[(ab.protocol==protocol)&(ab.validation=='LOGO')].set_index('model_id').loc[['Ablation_'+s for s in blocks]];ref=part.loc['Ablation_CP19_12','mae_eV'];change=part.mae_eV-ref
        ax.axvline(0,color=GRAY,lw=1,ls='--');ax.scatter(change,np.arange(9),c=[NAVY if d<=0 else ORANGE for d in change],s=48,zorder=3);ax.set_yticks(np.arange(9),labels2);ax.set(xlabel='MAE change from core12 (eV)',title=title);ax.grid(axis='x',alpha=.18)
    axes[0].invert_yaxis();save(fig,folder/'03_fixed_recipe_feature_blocks')
    captions={
      '01_grouped_model_comparison':'Same61 cathode paths in each protocol. Filled circles: pooled MAE; open squares: equally weighted held-out-group MAE. These are different summaries, not confidence intervals. Host correspondence uses declared coordinate tolerances; conservative blocks are not verified frameworks.',
      '02_historical_oof_predictions':'Historical LOGO predictions for all61 retained paths. Dashed identity line; Li/Na markers show clustered literature records. Raw negative predictions remain visible. Frozen MPT probe is not a full supervised published-migration-model reproduction.',
      '03_fixed_recipe_feature_blocks':'All blocks use the same fixed X2 model and outer folds; negative MAE changes favor an addition. Comparisons are descriptive, correlated and not used to tune outer selection. No causal feature interpretation.'}
    (folder/'captions.json').write_text(json.dumps(captions,indent=2)+'\n')
    cells=[]
    def md(s):cells.append(nb.v4.new_markdown_cell(textwrap.dedent(s).strip()))
    def code(s):cells.append(nb.v4.new_code_cell(textwrap.dedent(s).strip()))
    md('''# Checkpoint20B · Integrated migration-barrier analysis

**Senior design review.** We implemented independent physics-informed XGBoost and a frozen published neural encoder, then tested whether they complement each other. **Neither the nested XGBoost nor the hybrid has earned promotion.** The target is an individual reported DFT migration barrier for an identified path, in eV; this is not conductivity or a materials-selection guarantee.

This notebook documents all new work and reads verified saved outputs. Earlier notebooks, data, weights and Checkpoints19/20A remain untouched. Detailed audit files are linked below; rerunning this notebook does not train a model.''')
    code('''from pathlib import Path
import sys, json
import pandas as pd
from IPython.display import display, Image, Markdown
HERE = Path.cwd()
if not (HERE / 'frozen_inputs_v1.json').exists():
    HERE = HERE / 'results/ml/Checkpoint20B'
assert (HERE / 'frozen_inputs_v1.json').exists(), 'Run from repository root or Checkpoint20B'
sys.path.insert(0, str(HERE))
from preflight import verify
frozen = verify()
print(f"Historical preservation verified: {len(frozen['files'])} inputs. No commit or push.")
print('Documented prior discrepancy:', frozen['prior_manifest_discrepancies'])''')
    md('''## 1. Complete change record

| Area | Implemented this checkpoint | Where to review |
|---|---|---|
| Data |619-row source review;467 strict-core descriptor rows;247 Li/Na auxiliary candidates;154 quarantined references |[Data readiness](Checkpoint20B_Data_Readiness_Report.md), `Data/02_*` |
| Dependence | Typed relationship registry and independent paper/coordinate/old grouping systems;58 split manifests |[Validation](Checkpoint20B_Grouping_and_Validation_Report.md), `Validation/` |
| XGBoost | Ten inherited + six bounded recipes; nine ablations; median/Ridge/GP; nested selection; native standalone export |[Experiment report](XGBoost/experiment_report.md), `train_xgboost.py` |
| Neural | Isolated Python3.11 CPU environment, actual published bulk-MPT weights, global/mover-local embeddings |[Architecture audit](IonPath_ALIGNN/published_model_audit.md), `IonPath_ALIGNN/encoder.py` |
| Path geometry | Certified triclinic MIC; same-cell/unique-image/collision gates;44 eligible synthetic paths |`prepare_embeddings.py`, `IonPath_ALIGNN/pathway_audit.csv` |
| Cooperation | Train-only PCA; frozen probe; feature fusion; inner-OOF ensemble; matched44-path sensitivity |[Cooperation](Hybrid/cooperative_prediction_analysis.md), `train_hybrid.py` |
| Corrections | Wrapped coordinates fixed periodic-image invariance; float64 preprocessing fixed JSON replay | Failed-version evidence in `IonPath_ALIGNN/` and `Hybrid/serialization_failure_v1/` |
| Delivery | Independent inference routes, scientific tests, UIUC PNG/SVG figures, hashes, scoped gitignore |`predict.py`, `Tests/`, [execution log](Checkpoint20B_Execution_Log.md) |

No target labels were changed. No newer154 record was pooled. No target-NEB intermediate was a predictor. No supervised neural fine-tuning or transport simulation was executed.''')
    md('''## 2. Data and validation contract

The primary population remains61 established cathode paths (28Li,33Na), with10 historical groups,12 paper groups and23 coordinate-evidenced host correspondence groups. Four old conservative components are a separate dependency sensitivity. Composition similarity does not establish a structural/path identity.

Original endpoints are independently reconstructed, record-linked source configurations; exact equivalence to original target-NEB endpoints remains unverified. All151 generic strict-gate failures involve different cells and remain review candidates. Eight established cathode records have verified mover indices from the previous path audit but receive no common-cell interpolation. All154 newer DFT paths remain quarantined pending target/protocol/role review.''')
    code('''data = pd.read_csv(HERE / 'Validation/cathode_modeling_table.csv')
splits = pd.read_csv(HERE / 'Validation/split_manifest.csv')
display(data.groupby('mobile_ion').size().rename('paths').to_frame())
display(splits.groupby('protocol').agg(outer_splits=('split_id','size'), minimum_training_groups=('n_train_groups','min')))
assert len(data) == 61 and data.source_record_id.is_unique''')
    md(r'''## 3. Underlying model and geometry

A **regression tree** asks threshold questions about the material descriptors and assigns a constant prediction to each final leaf. XGBoost combines shallow trees:

$$\widehat E(x)=b+\sum_{t=1}^{T}\eta f_t(x),\qquad
\mathcal L=\sum_i w_i L(E_i,\widehat E_i)+\sum_t\left[\gamma T_t+\frac{\lambda}{2}\|v_t\|_2^2+\alpha\|v_t\|_1\right].$$

Equal-group weights are $w_i=N/(G n_g)$ within each training partition. No arbitrary monotonic physics constraint is imposed. Physics-informed inputs describe coordination, anion distances, cage distortion, angular order, packing and endpoint geometry; they do not make this a PINN.

Certified periodic displacement minimizes $\|(\Delta f+n)A\|$ over integer images $n$. Fractional rounding alone is not exact for a general triclinic cell. Point Voronoi volume is not ionic free volume; nominal ion density is not vacancy concentration; straight-line clearance is not a transition-state bottleneck.''')
    md(r'''## 4. Actual pretrained neural model

The published ALIGNN backbone uses atomic bonds and bond angles. Its frozen node output is $H_s\in\mathbb R^{N_s\times256}$; global $g_s=\mathrm{mean}(H_s)$ and migrating-site $\ell_s=H_s[m]$ give

$$z=[(g_0+g_1)/2,\ g_1-g_0,\ (\ell_0+\ell_1)/2,\ \ell_1-\ell_0]\in\mathbb R^{1024}.$$

Every training fold fits its own scaler/PCA (at most8 components). The independent neural probe uses Ridge penalty10 on these frozen features; it is not full published barrier fine-tuning. Fusion adds the physical19 inputs. The ensemble $\widehat E=(1-a)\widehat E_{X2}+a\widehat E_{probe}$ chooses $a$ from inner-training OOF predictions only.

All319 bulk tensor entries load strictly. Both raw and tensor-only weights are checksum-pinned. Exact property-head order/scalers and bulk-pretraining crystal overlap remain unresolved; raw property heads are not used as barriers. MODEL-4 already has generic attention, so we do not claim that as our contribution.''')
    code('''smoke = json.loads((HERE / 'IonPath_ALIGNN/inference_smoke_test.json').read_text())
paths = pd.read_csv(HERE / 'IonPath_ALIGNN/pathway_audit.csv')
print('Encoder smoke tests:', smoke['status'], '| device:', smoke['device'])
print('Endpoint paths:', len(paths), '| ordered synthetic-path eligible:', int(paths.ordered_path_eligible.sum()))
display(paths.reason.fillna('Interpolation gates passed').value_counts().rename('paths').to_frame())''')
    md('''## 5. Matched validation results

Historical LOGO nested XGBoost MAE0.2934eV is essentially the median's0.2929eV, with worse equal-group error. The matched physical X2 control gives0.2897eV versus fusion0.2916eV. The frozen neural probe gives0.3145eV. Final training-only ensemble selection chooses neural weight0. These developmental results do not support a promoted generalization model.''')
    code('''comparison = pd.read_csv(HERE / 'Model_Comparison_v1.csv')
display(comparison[(comparison.protocol == 'A_historical') & (comparison.validation == 'LOGO')][['model_id','n_paths','n_groups','mae_eV','group_balanced_mae_eV','rmse_eV','r2']].round(4))
display(Image(filename=str(HERE / 'figures/01_grouped_model_comparison.png'), width=1000))''')
    code('''display(Image(filename=str(HERE / 'figures/02_historical_oof_predictions.png'), width=900))
display(Image(filename=str(HERE / 'figures/03_fixed_recipe_feature_blocks.png'), width=1000))''')
    md('''## 6. Diagnosis and practical decision

The dominant historical group contains32/61 paths and six of seven barriers≥1eV. High barriers remain strongly underpredicted. More endpoint features do not consistently solve unseen-group errors. GP uncertainty, deletion spread and model disagreement are uncalibrated diagnostics; disagreement has no demonstrated positive error association here. The separate44-path experiment cannot be compared directly with61-path scores.

**GO:**bulk pretrained inference and reproducible evaluation software. **CONDITIONAL:**further tabular/neural/cooperative development. **NO-GO:**promotion, conductivity claims or prospective experimental materials ranking. Prioritize independently reviewed cathode frameworks, harmonized directional DFT targets and validated path-local information before supervised backbone fine-tuning.

The future chain is barrier→TST rates→validated migration network→kMC→appropriate diffusivity/mobility/conductivity. Prefactors, carriers, connectivity, correlations, stability and synthesis evidence are additional requirements. No new simulation was run. See [simulation handoff](Hybrid/simulation_feedback_protocol.md), [acquisition protocol](Hybrid/active_learning_protocol.md) and [all limitations](Checkpoint20B_Scientific_Limitations.md).''')
    code('''tests = json.loads((HERE / 'Tests/test_results.json').read_text())
assert tests['status'] == 'passed'
print(f"Scientific/software checks: {tests['passed']} passed, {tests['failed']} failed.")
print('Historic files preserved:', len(verify()['files']))
display(Markdown((HERE / 'Checkpoint20B_Go_NoGo_Decision.md').read_text()))''')
    md('''## References and reproducibility

- [Original migration data and endpoint workflow](https://www.nature.com/articles/s41597-025-06196-x).
- [ALIGNN foundation](https://doi.org/10.1038/s41524-021-00650-1), [multi-property pretraining](https://arxiv.org/abs/2406.13142), and [migration-model study](https://doi.org/10.1038/s41524-026-01972-8).
- [Published migration code](https://github.com/sai-mat-group/predicting-migration-barriers), [bulk MPT code/weights](https://github.com/sai-mat-group/transfer-learning-material-properties), and [FP-DeErr data provenance](https://github.com/mogroupumd/FP-DeErr/blob/main/Ion_migration_NEB/data/README.md).

Exact source blobs, licenses, environment locks, failed-version evidence, protocol hashes and per-fit lineage are retained. [README](README.md) lists reproducible scripts and independent `predict.py` routes. [Final artifact manifest](Checkpoint20B_Artifact_Manifest.json) covers this notebook and supporting artifacts. The old cleared-notebook discrepancy is documented and unchanged. No commit or push.''')
    book=nb.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'CP20B review (main project Python)','language':'python','name':'python3'},'language_info':{'name':'python','version':sys.version.split()[0]},'checkpoint':'20B','training_runs_from_notebook':False})
    nb.write(book,notebook);log('review_figures_and_notebook_created',command=' '.join(sys.argv),figures=3,notebook_cells=len(cells));verify();print('Wrote3 PNG/SVG figures and',len(cells),'review cells')

def combined_predictions():
    x=pd.read_csv(OUT/'XGBoost/fold_predictions.csv');x=x[x.seed==404];h=pd.read_csv(OUT/'Hybrid/fold_predictions.csv');h=h[h.population=='B61_endpoint'];return pd.concat([x,h],ignore_index=True)
def save(fig,path):
    fig.savefig(path.with_suffix('.png'),dpi=300);fig.savefig(path.with_suffix('.svg'));plt.close(fig)

if __name__=='__main__':main()
