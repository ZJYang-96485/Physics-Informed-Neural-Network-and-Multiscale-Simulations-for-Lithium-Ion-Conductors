"""Concise review notebook: actual saved results,underlying math,all changes."""
from pathlib import Path
import sys,json
import nbformat as nbf
OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT))
from preflight import verify,log
from report_format import readable

def main():
    verify();cells=[]
    def md(text):cells.append(nbf.v4.new_markdown_cell(readable(text.strip())))
    def code(text):cells.append(nbf.v4.new_code_cell(text.strip()))
    md('''# Checkpoint21 · Ionic migration prediction
<span style="color:#13294B">**Senior design · UIUC · Literature-guided XGBoost3 and IonPath-ALIGNN1**</span>

We predict the energy cost associated with a specified ion-migration path. This checkpoint verifies data correspondence,tests physical descriptors and compares independent classical,neural and cooperative models;it does not yet identify synthesis-qualified cathodes or predict conductivity.

**Scope:**61 literature cathode paths remain separate from1,681 LiTraj PBE paths.14,525 additional BVSE source frames now have verified known-parent geometry,providing lower-fidelity training opportunities rather than new DFT labels. Every result below comes from executed work;the requested35–45productive hours and future December3–10 dates are not claimed completed.
''')
    code('''from pathlib import Path
import json,sys
import numpy as np
import pandas as pd
from IPython.display import display,Image,Markdown
OUT=Path.cwd()
if not (OUT/'Data/LiTraj_Path_Manifest.csv').exists():
    OUT=OUT/'results/ml/Checkpoint21'
assert (OUT/'Data/LiTraj_Path_Manifest.csv').exists()
sys.path.insert(0,str(OUT))
from preflight import verify
frozen=verify()
paths=pd.read_csv(OUT/'Data/LiTraj_Path_Manifest.csv')
assert len(paths)==1681 and paths.paired_training_eligible.all()
inventory=pd.DataFrame([
    ['A · provisional cathode DFT',61,'28Li / 33Na','10historical / 12paper / 23coordinate groups'],
    ['B/C · LiTraj PBE',1681,'Li','867IDs / 826coordinate blocking groups'],
    ['C · exact paired BVSE preconditioner',1681,'Li','same original paths;separate low fidelity'],
    ['BVSE verified known-parent source inputs',14525,'Li','867IDs / 826groups;not DFT labels'],
    ['FP-DeErr quarantine',154,'not harmonized','zero training admission']],
    columns=['population','records','mobile ion','independence / status'])
display(inventory)
print('All prior frozen inputs preserved. 876 published structures vs867 distributed IDs remains unresolved.')
''')
    md(r'''## Prediction contracts and underlying physics

For one consistent saddle and two stable basins,
\[
E_{a,i\rightarrow j}=E^\ddagger-E_i,\qquad E_{a,j\rightarrow i}=E^\ddagger-E_j.
\]
The unchanged LiTraj target is instead the archived **whole-profile energy range**:
\[
y_{B,C}=\max_k E_k-\min_k E_k.
\]
262profiles contain an internal minimum;this target is therefore not universally a directional activation barrier. TaskA keeps its original source-reported barriers;TaskD uses actual highest-energy-image geometry retrospectively. TaskE transport needs consistent basins,saddles,prefactors,carrier concentrations and a connected kinetic network before rates or conductivity can be calculated.

A **regression tree** asks a sequence of questions about descriptors,such as whether the local point volume is below a threshold,and assigns a constant prediction to each terminal leaf. XGBoost combines small trees:
\[
\hat y(\mathbf x)=b+\sum_{t=1}^{M}\eta f_t(\mathbf x),\quad
\mathcal L=\sum_i w_i\ell(y_i,\hat y_i)+\sum_t[\gamma T_t+\tfrac12\lambda\|\mathbf a_t\|^2].
\]
Here\(T_t\)is the number of leaves and\(\mathbf a_t\)their values. Verified BVSE assistance is tested directly and through residual correction,\(\hat y_{DFT}=y_{BVSE}+f(\mathbf x,y_{BVSE})\). These are statistical models with physically motivated inputs,not hard-constrained PINNs.
''')
    code('''classic=pd.read_csv(OUT/'XGBoost/all_task_comparison_v2.csv')
def primary(frame):
    return frame[((frame.task=='A')&(frame.validation=='A_historical_LOGO'))|
                 ((frame.task!='A')&(frame.validation=='structure_equivalence_5fold'))].copy()
headline=primary(classic)
chosen=((headline.task=='A')&headline.model_id.isin(['Median','XGB']))|((headline.task=='B')&headline.model_id.isin(['Median','GP']))|((headline.task=='C')&headline.model_id.isin(['Raw_BVSE','RF','XGB','Weight_RF_equal_group','Direct_RF_matched']))
display(headline.loc[chosen,['task','model_id','n_paths','n_groups','mae_eV','group_balanced_mae_eV','r2']].round(4))
display(Image(filename=str(OUT/'figures/CP21_01_classical_comparison.png')))
''')
    md(r'''## Physical representation and validation

Inputs include independently available endpoint composition,nominal mobile-ion density,hop geometry,local anion/cation coordination and neighbor chemistry. New descriptors use initial,final and geometric-midpoint point Voronoi cells,complete periodic neighbor searches,straight-segment clearance,and bounded local H0/H1 persistence summaries. A midpoint is not a transition state;point volume is not ionic free volume;local topology is not proof of a conducting channel.

\[
V_q=\operatorname{Vol}\{\mathbf x:\mathbf r_k\!\cdot\!\mathbf x\le |\mathbf r_k|^2/2\},\qquad
\bar p_{\Omega}=\frac{\sum_k\Omega_kp_k}{\sum_k\Omega_k}.
\]
Solid-angle-normalized means differ from the source convention\(\operatorname{mean}[(\Omega/\Omega_{max})p]\);both are documented. No ionic radii or oxidation states are fabricated. The221-row[feature registry](Data/Feature_Registry_v3.csv)distinguishes equilibrium-only information,independent defect endpoints,low-fidelity calculations and post-target inputs.

Primary LiTraj validation holds out all paths in each of826coordinate-equivalence blocks. All preprocessing,weights and selection use current training groups only;\(w_i=N/(G n_{g(i)})\). The separately reproduced source split has16coordinate groups crossing partitions and is not the headline unseen-structure result. Source-paper,coordinate-framework and conservative cathode sensitivities remain separate.
''')
    code('''display(Image(filename=str(OUT/'figures/CP21_02_multifidelity_groups.png')))
display(Image(filename=str(OUT/'figures/CP21_03_feature_blocks.png')))
print('Parameter-matched RF: 0.2492→0.2315eV; parameter-matched XGB: 0.2785→0.2560eV with paired BVSE.')
print('The endpoint Gaussian Process is competitive;the lowest displayed outer score is not a promotion rule.')
''')
    md(r'''## IonPath-ALIGNN1: migration-specific neural readouts

The unchanged bulk MPT encoder maps the real atom graph and bond-angle line graph into a crystal vector\(g\)and mobile-site vector\(h\). Endpoint readouts use
\[
z=[(g_i+g_f)/2,\Delta g,(h_i+h_f)/2,\Delta h],\qquad
\hat y=W_2\phi(W_1 z+b_1)+b_2.
\]
A preserves historical signed differences;B/C use absolute differences for the source-range target. PCA is fitted separately inside each training partition (8components for A,32 for B/C). Small MLP,regularized MLP,optional nonnegative Softplus,gated physical fusion and Ridge/linear controls are compared.

N2uses a separate **nonchemical virtual midpoint query** over real node embeddings,
\(\alpha_k=\operatorname{softmax}_k(q(z)^T k(h_k,\mathrm{RBF}(d_k)))\),plus explicit source-edge length. It does not insert a fake chemical species into the pretrained encoder. N1alone cannot distinguish every periodic winding with identical wrapped endpoints. MLP epochs are selected using inner training groups,never the outer test set.
''')
    code('''neural=pd.read_csv(OUT/'IonPath_ALIGNN/neural_model_comparison.csv')
display(Image(filename=str(OUT/'figures/CP21_04_neural_readouts.png')))
small=primary(neural)
display(small[small.model_id.isin(['Frozen_Ridge','Regularized_MLP','Gated_Physics','Virtual_Attention'])][['task','model_id','mae_eV','group_balanced_mae_eV','r2']].round(4))
''')
    md('''## Cooperative models and actual transfer pilots

Embedding-to-XGBoost fusion uses fold-specific graph PCA. Ensemble weights are selected from inner grouped predictions on a fixed grid including zero neural weight;the ensemble neural member is ALIGNN+Ridge,distinct from the standalone regularized-MLP interface.

Executed additional studies include a44-path synthetic five-snapshot GRU sensitivity,a95-record BVSE pilot followed by a1,024-record source-verified coverage sensitivity,and a24-step last-ALIGNN-layer pilot with frozen batch-normalization statistics. The transfer study has195DFT training,58validation and56test paths in24test groups;it uses a parent-edge view rather than the main vacancy-endpoint view. Its readout-transfer and partial-fine-tuning errors do not justify full122k backbone pretraining or a cathode design-model promotion. The random control is a frozen random encoder,not a trained-from-scratch GNN. A separately labelled post-hoc graph-input ablation keeps the same gated head and zeroes graph PCs;it diagnoses incremental representation value without changing the main models or selecting on outer scores.
''')
    code('''display(Image(filename=str(OUT/'figures/CP21_05_cooperative.png')))
pilot=pd.read_csv(OUT/'IonPath_ALIGNN/TransferPilot/RunV3/transfer_pilot_comparison.csv')
display(pilot[['model_id','n_paths','n_groups','mae_eV','group_balanced_mae_eV','r2']].round(4))
display(pd.read_csv(OUT/'IonPath_ALIGNN/GraphInputAblation/model_comparison.csv')[['task','mae_eV','group_balanced_mae_eV']].round(4))
''')
    md('''## Practical next simulations

The prospective acquisition list closes missing symmetry-distinct geometric edges in existing pilot parents,prioritizing verified cathode phase evidence and manageable network-completion work. It leaves barrier predictions blank until defect-cell,independent endpoint and BVSE requirements pass. A separate retrospective list uses already-known DFT discrepancies for recalculation priority;it is not prospective discovery. No DFT,MD,kMC or phase-field simulation was executed.
''')
    code('''acquisition=pd.read_csv(OUT/'Hybrid/prospective_geometric_acquisition_rank.csv')
display(acquisition.head(5)[['rank','material_id','parent_formula','edge_length_A','parent_phase_cathode_verified','missing_orbits_within4A','ML_barrier_prediction_eV']])
print('Blank predictions are intentional:phase evidence doesnot certify defect stability,synthesis feasibility or a new NEB result.')
''')
    md('''## Scientific changes and integrity corrections

1. Preserved every previous checkpoint,model,source CSV and pretrained tensor;all new work is underCheckpoint21.No commit/push.
2. Verified all1,681DFT/BVSE pairs using atom ordering,source parent sites,explicit edge vectors and both archived energy ranges.Removed only a verified whole-configuration origin shift;preserved the earlier uncentered audit.
3. Kept paired preconditioner and122kBVSE labels separate.Explicit integer-cell and unique-coset proofs subsequently recovered14,525known-parent source frames;no DFT labels were created.
4. Added certified periodic point/edge geometry,neighbor chemistry and finite-shell topology.Preserved13cathode paths with unavailable midpoint geometry rather than inventing coordinates.
5. Found four radius-adjusted clearance changes(max0.054432Å)through independent wider-search checks;retained v1proxies and separate radius-v2matrices/fixed-control results.
6. Corrected a Ctop-feature-removal diagnostic that had inadvertently retained the optional BVSE scalar.Headline fitted predictions were unaffected;corrected v2diagnostics are used in the consolidated results.
7. Corrected partition-registry deduplication so identical record IDs under different grouping policies keep distinct provenance.Independently verified all original recorded weights;no model predictions changed.
8. Recorded the876/867count discrepancy,one conservative cross-cohort host-overlap candidate,N1periodic-winding limitation,unavailable per-run DFT convergence logs,and literature-access/source-version limits.
9. Retained negative model/transfer outcomes,unclipped negative predictions,all high-barrier records and all154quarantined records.No conductivity or synthesizability label was inferred.

See[the21research-question answers](Checkpoint21_Executive_Report.md),[model comparison](Checkpoint21_Model_Comparison.md),[limitations](Checkpoint21_Scientific_Limitations.md),and[actual execution timing](Checkpoint21_Execution_Log.md).
''')
    code('''tests=json.loads((OUT/'Tests/test_results.json').read_text())
assert tests['status']=='passed',tests
verify()
display(pd.DataFrame(tests['suites'])[['suite','status']])
print('Actual wall-clock duration:',json.loads((OUT/'execution_timing_v1.json').read_text())['actual_elapsed_wall_hours'],'hours at report generation.')
print('This is not a claim of35–45productive hours or work on future calendar dates.')
''')
    md('''## References and reproducibility

- [Dembitskiy et al.(2025),LiTraj](https://doi.org/10.1038/s41524-025-01571-z):primary dataset/benchmark strategy;source methods and pinned code inspected.Exact paper grids were unavailable;our protocol is a bounded adaptation.
- [Dai et al.(2026)](https://doi.org/10.1021/acs.jpclett.6c01620):local geometry/topology motivation;published transition-state information stays in separate retrospectiveTaskD.
- [Xu et al.(2023)](https://doi.org/10.1038/s41524-023-01000-z):small-data model comparisons and transfer-learning context.
- [Takefuji(2026)](https://doi.org/10.1016/j.commatsci.2026.114609):importance-stability motivation;we do not treat ranking stability as causality.
- [Ma et al.(2024)](https://doi.org/10.1016/j.jpowsour.2024.234492)and[composition-informed electrolyte study(2026)](https://doi.org/10.1039/D6NR01499B):chemistry-informed hypotheses;conductivity findings are not imported as migration-barrier laws.

Detailed access scope,citations,pinned source-code deviations and adaptation decisions are in[Literature/](Literature/Literature_Review.md).The notebook reproduces result inspection in a fresh kernel;it does not silently rerun training.Full commands,immutable protocols,group memberships,seeds,source/output hashes and independent inference examples are in[README.md](README.md)and the adjacent scripts/manifests.
''')
    notebook=nbf.v4.new_notebook(cells=cells,metadata=dict(kernelspec=dict(name='python3',display_name='Python3',language='python'),language_info=dict(name='python',version='3.12.7'),checkpoint='21',results_only_fresh_kernel=True,brand_colors=dict(UIUC_blue='#13294B',UIUC_orange='#E84A27')));nbf.validate(notebook);nbf.write(notebook,OUT/'Checkpoint21_Integrated_Analysis.ipynb');log('integrated_notebook_authored',cells=len(cells));print('Notebook cells',len(cells))
if __name__=='__main__':main()
