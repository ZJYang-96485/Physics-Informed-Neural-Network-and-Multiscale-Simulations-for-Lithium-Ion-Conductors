"""Executed result review; no fitting is repeated in notebook cells."""
import nbformat as nb
from common import *
environment()
def book():
    md=nb.v4.new_markdown_cell;code=nb.v4.new_code_cell
    cells=[md("""# Checkpoint 22N — Data-efficient ML refinement
**UIUC senior design · December 5, 2026 · Mac environment**

This executed notebook documents every new workstream: 22M reconstruction; hierarchy/dependence; target/split locks; revised classical, XGBoost, GP and neural models; ensembles; physical feature ablations; group-budget curves; retrospective acquisition; frozen transfer controls; actual scratch/partial/full backbone feasibility fits; external provenance; uncertainty; portfolio inference; figures and progress reports.

**Decision:** useful same-source Li sampled-profile prediction; neural advantage over GP is unresolved. Independent compatible validation, directional NEB qualification and Li-to-Na transfer remain NO-GO. Earlier artifacts are preserved. No physical simulation, installation, commit or push occurs. This review reads saved results without fitting."""),
    code("""from pathlib import Path
import json,pandas as pd
from IPython.display import display,Image,Markdown
P=Path.cwd()
def csv(n):return pd.read_csv(P/n)
def js(n):return json.loads((P/n).read_text())
manifest=csv('figure_manifest.csv').set_index('number')
def figure(n):
    v=manifest.loc[n]
    display(Image(filename=str(P/'figures'/f'{v.stem}.png'),width=1100))
    display(Markdown(v.caption))
assert len(csv('data/Dataset_P_Qualified_Profile_Ranges_v1.csv'))==1681
display(js('data_hierarchy.json'))""")]
    sections=[
    (r"""## 1. Reconstruction, hierarchy and target
The 0.244 eV neural result uses three-seed averaged predictions and mean held-out-host MAE. The target $y=\max_i E_i-\min_i E_i$ differs from $E^\ddagger-E_i$ or $E^\ddagger-E_f$; sampled maxima need not be saddles. Operational group counts are not an exact effective sample size. The broad Li-solids population is not 1,681 independently verified cathodes. Structural-family annotations are absent.""",
    """display(csv('22M_reproduced_scores.csv'))
display(csv('22M_saved_model_replay.csv').groupby('model').max_difference_eV.max())
display(csv('dependence_diagnostics.csv'))
figure(1)"""),
    ("""## 2. Validation and physical inputs
Original three outer/two inner folds remain locked. A randomized host-group assignment adds split sensitivity. All scalers, PCA, epoch stopping and tuning stay inside training partitions. Composition, stable-site structure and path geometry are predefined; deterministic midpoint features are not target transition-state inputs. Na identity is constant zero; no missing Na/BVSE is invented.""",
    """display(js('protocol.json'))
display(js('refinement_feature_blocks.json'))
display(csv('locked_outer_splits.csv').groupby(['scheme','outer_fold','role']).agg(records=('source_record_id','size'),groups=('validation_group','nunique')))
figure(5)"""),
    (r"""## 3. Algorithms and mathematical constraints
XGBoost sums regularized trees, $\hat y=\sum_m f_m(x)$; a tree splits variables into regions with learned leaf values. GP uses $\mu_*=k_*^T K^{-1}y$ and $\sigma_*^2=k_{**}-k_*^T K^{-1}k_*$, with saved train normalization/noise conventions. RBF, Matérn, ARD and additive stationary covariances are tested; every inner/outer/acquisition posterior is persisted.

AIGINN trains a readout over frozen ALIGNN features: $\hat y=\mathrm{softplus}(g_\phi([P_{train}z,x]))$. Endpoint means/absolute differences enforce reversal invariance; softplus enforces nonnegative ranges. These are not transport-PDE constraints or a new PINN. Width, depth, dropout, weight decay and grouped early stopping are revised, with three weight seeds. The scheduler acts only during internal epoch selection; final refits use constant learning rate 0.002. A full final-fit scheduler benefit is not established. Mean, median, Ridge, ElasticNet, RF and KRR are compared.""",
    """display(js('campaign_configuration_lock.json')['configurations'])
display(csv('model_metrics.csv').query("scheme=='host_chemistry' and block=='BVSE'").sort_values('group_MAE_eV'))
display(csv('seed_metrics.csv').query("scheme=='host_chemistry' and block=='BVSE' and model=='AIGINN'"))
figure(3)
figure(4)"""),
    ("""## 4. Paired inference and physical associations
The revised average's small gain over 22M AIGINN includes zero in its group-bootstrap interval. AIGINN versus GP is unresolved. BVSE benefits all three principal model classes within this source. Ensemble weights use inner OOF only. TreeSHAP uses training records; correlated contributions are not independent causal design knobs.""",
    """display(csv('paired_group_bootstrap.csv'))
figure(14)"""),
    ("""## 5. Data efficiency, selection and augmentation
Budget-local tuning is repeated at 20/40/60/80/100% coordinate-group budgets over three selection seeds and three fixed outer folds. Acquisition uses host-component budgets: common random initial 20%, then random, cluster, farthest, GP uncertainty, uncertainty×diversity or cross-model disagreement. A batch is selected before revealing its labels. Equal group budgets have unequal path/DFT cost. No prospective labels were acquired.

Reversing endpoints leaves the current range representation invariant; duplicating it creates no independent information. No synthetic barriers or label-level augmentation are introduced. Fraction-100 repeats share the same data and are not independent replications.""",
    """display(csv('learning_curve_scores.csv').groupby(['fraction','model']).group_MAE_eV.mean().unstack())
display(csv('acquisition_scores.csv').query('fraction==0.4').groupby(['strategy','model']).group_MAE_eV.mean().unstack())
figure(2)
figure(7)"""),
    ("""## 6. Transfer and backbone feasibility
Real same-architecture frozen random and bulk encoder caches receive identical readout tuning, groups and seeds. Framework-budget controls test data efficiency. A physical-only MLP has different inputs and is not a scratch GNN.

A separate 8-training/4-test-group small-cell pilot actually trains scratch, frozen, last-layer and full backbones for 32 updates with two seeds. BN statistics remain frozen. This is an unconverged feasibility test, not an architecture ranking. The main full-population encoder stays frozen.

The 2026 transfer paper uses directional NEB labels, a 559/60 prevalent-group split and overlapping literature records. Its article, SI, code/license and actual figures/tables were inspected. No barrier-supervised checkpoint is imported into the profile task.""",
    """display(csv('transfer_scores.csv'))
b=js('transfer_backbone_manifest.json')
display({k:v for k,v in b.items() if k!='fits'})
display(pd.DataFrame([{'mode':v['mode'],'seed':v['seed'],'steps':v['steps'],'updated_tensors':len(v['updated_state_tensors']),'seconds':v['seconds']} for v in b['fits']]))
figure(6)"""),
    ("""## 7. External source integrity
GitHub repeats the existing 619 records. Zenodo has 621, including two additional Mg paths; the shared endpoint structures and targets agree, but many IDs, references and some space-group strings differ. IDs alone are unsafe joins. Compiler metadata is not independent force/direction verification. Earlier 154-record quarantine and anomalous NAMP structures remain unchanged.

**NO_GO_INDEPENDENT_PROFILE_RANGE_VALIDATION.** A strict directional NEB benchmark remains untrained pending record-level direction, path and convergence qualification. No incompatible external parity plot is created.""",
    """display(js('external_feasibility.json'))
display(js('Zenodo_release_delta.json'))
display(csv('external_overlap_audit.csv').query("classification=='UNRESOLVED'")[['source_jid','system','target_eV','NEB_convergence_text']])
figure(12)"""),
    (r"""## 8. Uncertainty and novelty
Separate proper-training/calibration/test host groups use $s_g=\max_{i\in g}|y_i-\mu_i|/\sigma_i$ and order statistic $\lceil(m+1)0.9\rceil$ for group conformal intervals. Exchangeable groups remain an assumption. Three neural seeds are an underdispersed spread diagnostic, not confidence intervals. Novelty uses train-only scaling and same-host-excluded training q95 distances.""",
    """display(csv('uncertainty_calibration.csv'))
figure(8)
figure(9)"""),
    ("""## 9. Portfolio and multiscale design limits
Only LMSO and LFPOF among the 15 shortlisted systems have compatible exact path inputs. LNP is a separate control. Existing LMSO proposals are unrelaxed known-parent geometries, not independently discovered materials. Sparse groups, unknown structural families and zero Na prohibit universal/material-specific transfer claims.

Rates require directional free energies and prefactors; conductivity additionally needs carriers and correlations. NMC532 pore/CBD/RVE context cannot be assigned to LMSO or NMC811. Specimen, phase, SOC, temperature, synthesis and stability correspondence remain necessary. No optimized synthesis-qualified material is claimed.""",
    """display(csv('fifteen_material_coverage.csv'))
display(csv('candidate_predictions_per_seed.csv').query('prospective_geometry').groupby(['path_id','model']).prediction_eV.agg(['mean','std']))
figure(11)
figure(13)
figure(15)"""),
    ("""## 10. Review package
Read the [executive report](Executive_Report.md), [technical report](Senior_Design_Technical_Progress_Report.md), [references](References.md), [seven-figure packet](Checkpoint22N_Presentation_Figures.pdf), [captions](Figure_Captions.md), [transfer investigation](Transfer_Learning_Investigation.md), [external feasibility](External_Validation_Feasibility.md), and [README](README.md).

All fitted GP states, preprocessing, neural weights, input hashes, acquired-group histories and per-seed predictions remain reviewable. Retain GP as a practical posterior-bearing reference and frozen-MPT neural predictions as a comparator. Seek independent exact-path Li/Na cathode evidence before a new model promotion. **Stop for review.**""",
    """v=js('verification_tests.json')
display(v)
assert v['passed']
assert len(csv('figure_manifest.csv'))==15
assert js('protocol.json')['physical_simulations']==0
display(js('preservation_verification.json'))
print('Review completed without fitting or physical calculations in notebook cells.')""")]
    for text,source in sections:cells.extend([md(text),code(source)])
    return nb.v4.new_notebook(cells=cells,metadata=dict(kernelspec=dict(name='python3',display_name='Python 3 (22N review)',language='python'),language_info=dict(name='python',version=sys.version.split()[0]),checkpoint='22N',training_repeated_in_notebook=False))
def main():
    from jupyter_client import KernelManager
    from nbclient import NotebookClient
    os.chdir(OUT);(OUT/'runtime').mkdir(exist_ok=True)
    km=KernelManager(kernel_name='python3',transport='ipc',cache_ports=False,ip='runtime/k',connection_file=str(OUT/'runtime/kernel.json'))
    km.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}'];n=book();tick=time.monotonic()
    try:
        NotebookClient(n,km=km,timeout=180,resources={'metadata':{'path':str(OUT)}}).execute();nb.write(n,OUT/'Checkpoint22N_Review.ipynb')
    finally:
        if km.has_kernel:km.shutdown_kernel(now=True)
    errors=[v for c in n.cells if c.cell_type=='code' for v in c.outputs if v.output_type=='error'];assert not errors
    dump('notebook_execution.json',dict(completed_UTC=now(),seconds=time.monotonic()-tick,code_cells=sum(c.cell_type=='code' for c in n.cells),errors=0,training_repeated=False,transport='local IPC'))
if __name__=='__main__':main()
