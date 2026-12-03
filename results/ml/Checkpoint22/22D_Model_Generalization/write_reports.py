"""Nine evidence-based reports;outer results never feed model selection."""
import sys,json,re
sys.dont_write_bytecode=True
import numpy as np,pandas as pd
from preflight import OUT,CP21,dump

def table(d):
    def f(v):
        if isinstance(v,(float,np.floating)):return 'unavailable' if not np.isfinite(v) else f'{v:.4f}'
        return str(v).replace('|','/').replace('\n',' ')
    return '| '+' | '.join(d.columns)+' |\n|'+'|'.join('---' for _ in d.columns)+'|\n'+'\n'.join('| '+' | '.join(f(v) for v in row)+' |' for row in d.itertuples(index=False,name=None))
def prose(text):
    lines=[]
    protected=r'(`[^`]*`|\]\([^)]*\)|https?://[^\s)]+|\$\$.*?\$\$|\b(?:[A-Z][a-z]?\d*){2,}\b|\b(?:N[12]|CP\d+[A-Z]?|\d+k|\d+(?:\.\d+)?e[-+]?\d+)\b)'
    for line in text.strip().splitlines():
        if line.startswith('|') or line.startswith('$$'):lines.append(line);continue
        parts=re.split(protected,line)
        for i in range(0,len(parts),2):
            s=parts[i];s=re.sub(r'(?<=[A-Za-z])(?=\d)',' ',s);s=re.sub(r'(?<=\d)(?=[A-Za-zµÅ])',' ',s)
            s=re.sub(r';(?=\S)','; ',s);s=re.sub(r',(?=[^\s\d])',', ',s);s=re.sub(r'(?<!\d),(?=\d)',', ',s)
            s=re.sub(r'(?<=[a-z%])\.(?=[A-Z])','. ',s);parts[i]=s
            parts[i]=re.sub(r'\b22\s+([ABCD])\b',r'22\1',parts[i]).replace('L 2','L₂').replace('1 e−4','10⁻⁴')
            parts[i]=re.sub(r'\bTask([ABCDE])\b',r'Task \1',parts[i])
        lines.append(''.join(parts))
    return '\n'.join(lines)+'\n'
def write(name,text):(OUT/('Checkpoint22D_'+name+'.md')).write_text(prose(text))

def main():
    summary=json.loads((OUT/'scientific_summary.json').read_text());state=summary['resource_state'];m=pd.read_csv(OUT/'model_metrics_summary.csv');boot=pd.read_csv(OUT/'paired_group_bootstrap_comparisons.csv');promotion=pd.read_csv(OUT/'model_promotion_assessment.csv');selection=pd.read_csv(OUT/'model_selection_manifest.csv');resource=pd.read_csv(OUT/'resource_and_fit_log.csv');diag=json.loads((OUT/'representation_diagnosis_summary.json').read_text());unc=pd.read_csv(OUT/'uncertainty_calibration_summary.csv');stress=pd.read_csv(OUT/'generalization_stress_metrics.csv');split=pd.read_csv(OUT/'generalization_split_manifest.csv');sym=pd.read_csv(OUT/'endpoint_symmetry_feature_audit.csv');baseline=json.loads((OUT/'baseline_reproduction.json').read_text());protocol=json.loads((OUT/'experimental_protocol_v1.json').read_text())
    display_names={'group_balanced_mae_eV_mean':'Group MAE (eV)','mae_eV_mean':'Pooled MAE (eV)','rmse_eV_mean':'RMSE (eV)','r2_mean':'R²','group_balanced_mae_eV_seed_SD':'Seed SD of group MAE','mean_bias_eV_mean':'Bias,pred−target (eV)','max_group_mae_eV_mean':'Maximum-group MAE (eV)','high_ge2_MAE_eV_mean':'Target≥2eV MAE (eV)'}
    def model_table(names):return table(m[m.model_id.isin(names)][['task','model_id','group_balanced_mae_eV_mean','mae_eV_mean','rmse_eV_mean','r2_mean']].rename(columns=display_names))
    best=[]
    for task in ['B','C']:
        for family,names in [('XGBoost fixed controls/refinements',['XGB_original_recipe','XGB_sym_pseudo','XGB_sym_depth3','Residual_XGB_depth3','Residual_XGB_pseudo','XGB_Core_ablation','XGB_NoVoronoi_ablation','XGB_NoTopology_ablation']),('AIGINN fixed readouts',protocol['neural_kinds']),('Classical comparators',['GP','RF','Residual_RF','Median','Linear_BVSE','Raw_BVSE'])]:
            q=m[(m.task==task)&m.model_id.isin(names)].sort_values('group_balanced_mae_eV_mean').iloc[0]
            best.append(dict(task=task,family=family,observed_fixed_model=q.model_id,group_MAE_eV=q.group_balanced_mae_eV_mean,pooled_MAE_eV=q.mae_eV_mean,input_status='legacy orientation-dependent control' if q.model_id=='XGB_original_recipe' else 'symmetry-safe pre-target'))
    best=pd.DataFrame(best);best.to_csv(OUT/'observed_family_leaders.csv',index=False)
    verdict='No candidate satisfies all pre-registered superiority criteria against the strongest applicable classical comparators.' if not promotion.promote_as_reproducibly_better.any() else 'At least one task/procedure passes the pre-registered source-domain superiority gate;the exact task/family decisions are listed below.'
    resources=f"{state['estimator_fit_calls']} estimator/optimizer fits,including interrupted work;{state['charged_worker_wall_seconds']:.1f}/7,200 charged worker seconds. Sampled worker CPU totals {resource.CPU_seconds.sum():.1f}s. Peak RSS across all attempts is {resource.peak_RSS_bytes.max()/2**30:.2f}GiB;one guarded attempt is retained separately."
    write('Executive_Report',f'''
# Checkpoint 22D — Executive report

**The framework now evaluates unseen-structure prediction with nested group validation,paired fidelity correction,three-seed sensitivity and explicit prediction-stage checks.** {verdict} No result qualifies a material for cathode design or conductivity prediction.

## Controlled comparison

TaskB uses independent parent/edge inputs;TaskC additionally uses the exact corresponding BVSE preconditioner. Both retain all1,681 original DFT profile-range targets and826 coordinate blocking groups. Every candidate uses identical frozen five-fold outer assignments and three-fold inner selection. Existing61-path Li/Na cathode results are reused under their four conservative dependency components,without new tuning.

{model_table(['Median','GP','RF','Residual_RF','XGB_original_recipe','XGB_selected','AIGINN_selected','Inner_selected_ensemble'])}

Numbers are means of seed-specific scores,not scores selected from outer tests. The observed strongest fixed models below are descriptive comparisons;all-data inference recipes were selected independently by training-only grouped validation.

{table(best)}

## What changed and why

- Tested direct versus residual XGBoost/RF on exactly paired BVSE–DFT paths. Residual targets are formed separately in each fitting partition.
- Reused the unchanged published frozen ALIGNN encoder. Five existing readouts include one bounded path-conditioned MLP;no new graph architecture or backbone training was introduced.
- Added exactly five arithmetic endpoint-symmetry aliases. The input audit found96 wrapped-endpoint pairs with multiple periodic offsets;{diag['N1_indistinguishable_pairs']}have numerically indistinguishable N1 representations at L2≤1e−4.
- Added group-purged family/environment and high-barrier stress tests,paired group-bootstrap comparisons,and a separate properly split GP calibration sensitivity.

## Practical decision

The bounded path-conditioned neural readout improves over its matched regularized N1 control on both tasks,but still does not surpass the strongest classical comparator. Residual XGBoost correction does not add value here,and cooperation does not justify promotion. This is a measured representation/generalization result,not a reason to force a new architecture.

Use the group/chemistry diagnostics to decide which independent structures and paths require new verified reference calculations. A low predicted profile range alone does not establish rates,stability,synthesis feasibility or electrode performance. Preserve GP/RF as comparators and allow zero neural contribution in cooperation. The NLR microstructure workstream remains separate after its failed RVE qualification;no microstructure labels or features were attached to LiTraj.

Execution:{resources} Numerical resource recovery preserved the failed attempt and charges;model candidates/splits did not change. Tests,executed notebook,source/output hashes and exact elapsed project time are in the final execution summary. All CP17–22C files are preserved. **No commit or push;stop for review.**
''')
    historical=pd.read_csv(OUT/'historical_baseline_metrics.csv');a=historical[(historical.task=='A')&(historical.validation=='D_conservative_LOGO')&historical.model_id.isin(['Median','GP','RF','XGB','Gated_Physics','Frozen_Ridge','Regularized_MLP'])]
    write('Baseline_Reproduction',f'''
# Checkpoint 22D — Baseline reproduction and task integrity

## Zero-fit replay

{baseline['historical_metric_rows']} saved metric rows and{baseline['checks']} baseline integrity/interface checks were reproduced with **zero baseline refits**. Saved fold predictions match original target values. The original69 split assignments preserve their record/group membership;the historically published row split remains explicitly distinguished from strict structure blocking.

Existing XGBoost native JSON weights and standalone neural readout weights were loaded and used for finite prediction smoke checks. Published bulk ALIGNN tensor SHA256 is`{baseline['source_encoder_sha256']}`. The original319-tensor strict-load evidence and frozen endpoint/bank encodings are hash verified;the two-hour CP21 extraction was not repeated. Feature registry SHA256 is`{baseline['feature_registry_sha256']}`.

The canonical prior manifests and frozen baselines pass9,168 checks. One previously documented CP19 Appendix-output-clearing discrepancy remains recorded in the inherited audit;its current bytes are protected and it is not a new22D modification. Historical HEAD assertions were not reused.

## Exact task contracts

{table(pd.read_csv(OUT/'task_target_registry.csv'))}

The source CP21`task_contracts_v1.json` remains byte-preserved in its original location and is hash-registered in the protocol. `task_contracts_original_v1.json` is a formatting-normalized semantic copy;parsed JSON equality is tested,so its different byte hash does not imply a changed task. TaskA's contract says original reported literature Em;it is **not silently redefined** as a universal directional or profile-range quantity. TasksB/C retain max(all DFT image energies)−min(all DFT image energies),in eV. The corresponding BVSE scalar is an independent input,not a replacement DFT label,and does not come from BVSE122k.

## Cathode evidence remains limited

{table(a[['branch','model_id','n_paths','n_groups','mae_eV','group_balanced_mae_eV','r2']])}

These are existing strict four-component predictions for61 paths,28Li/33Na,23 verified framework groups and12 source papers. They preserve unfavorable results and do not support cathode-model promotion. Ten historical connected groups,23 framework groups and four conservative components are different dependency definitions;the smaller effective population is not inflated by counting paths.

New fits rerun the CP21 selected B PseudoHuber and C depth-3 recipes only on the **new frozen outer folds**,where a matched comparison is required. This does not repeat already verified historical baseline experiments. Historical/new outer scores are not treated as paired identical-split estimates. [CP21 results](../../Checkpoint21/Checkpoint21_Model_Comparison.md)remain unchanged.
''')
    ranks=pd.read_csv(OUT/'feature_importance_stability.csv');ranks['training_rank']=ranks.groupby(['task','outer_fold','seed']).training_mean_abs_SHAP_eV.rank(ascending=False,method='min');ranks['in_top5']=ranks.training_rank<=5
    rank=ranks.groupby(['task','explanation_target','feature_name']).agg(mean_SHAP_eV=('training_mean_abs_SHAP_eV','mean'),SD_SHAP_eV=('training_mean_abs_SHAP_eV','std'),top5_frequency=('in_top5','mean'),available_fits=('seed','size')).reset_index().sort_values(['task','explanation_target','mean_SHAP_eV'],ascending=[True,True,False]);rank.to_csv(OUT/'feature_rank_stability_summary.csv',index=False);top=rank.groupby(['task','explanation_target']).head(4)
    write('XGBoost_Refinement',f'''
# Checkpoint 22D — XGBoost refinement

## Existing implementation,controlled changes

All trees use the original CP21`learning.Fitted` implementation and native XGBoost estimator. B retains the PseudoHuber control and C retains depth3. The candidate set is bounded:existing depth2 PseudoHuber and depth3 squared-error recipes,on symmetric existing structural inputs,plus the matching TaskC residual variants. No outer score changes the candidate list,feature definitions or hyperparameters.

{model_table(['XGB_original_recipe','XGB_sym_pseudo','XGB_sym_depth3','Residual_XGB_depth3','Residual_XGB_pseudo','XGB_selected','GP','RF','Residual_RF'])}

Inner three-fold group OOF equal-group MAE selects each outer-training recipe;within0.005eV,simpler/direct/shallow options are preferred. Training-only median imputation,constant/all-missing exclusions and scaling remain inside every fit. Raw negative predictions and large errors remain in the tables.

## Representation and ablations

The existing27-feature compact physics block contains coordination,site/midpoint Voronoi geometry,segment clearance,neighbor chemistry,edge length and local persistence. Five arithmetic aliases enforce endpoint-order symmetry using independently available endpoint counterparts. No target NEB geometry,IDs,source labels or NLR values are predictive inputs.

{model_table(['XGB_Core_ablation','XGB_NoVoronoi_ablation','XGB_NoTopology_ablation','XGB_sym_pseudo','XGB_sym_depth3'])}

These fixed ablations are diagnostic;their outer rankings do not trigger feature reselection. `training_feature_redundancy.csv` reports |r|≥0.9 only within outer-training features. `missing_feature_sensitivity.csv` evaluates median substitution of deliberately missing held-out feature blocks as a diagnostic;the prospective interface instead rejects missing required inputs. Coverage is retained by group.

## Feature stability

{table(top)}

Importance uses training TreeSHAP in each selected fold/seed. For residual models,it explains the correction head;the independent BVSE baseline must be added separately. Correlated features can exchange importance,so these ranks are not physical causation. Primary and ablation results remain separate from all-data inference refits.

Direct-range and residual-correction explanations are summarized separately;their SHAP magnitudes are not pooled across different response definitions. Top-five frequencies describe the actually available selected fits,not an attribution of unique causal influence.
''')
    residual=boot[(boot.task=='C')&boot.model_A.isin(['Residual_XGB_depth3','Residual_XGB_pseudo','Residual_RF'])]
    write('BVSE_Residual_Learning',rf'''
# Checkpoint 22D — Paired BVSE–DFT residual learning

## Physical hypothesis

The independent low-fidelity calculation can encode path information absent from compact structural features,but its systematic discrepancy from DFT must be learned. Following established[Δ-learning](https://doi.org/10.1021/acs.jctc.5b00099),test

$$\Delta E_i=E^{{DFT}}_i-E^{{BVSE}}_i,\qquad\widehat E^{{DFT}}_i=E^{{BVSE}}_i+f_\theta(\mathbf X_i,E^{{BVSE}}_i).$$

Every inner/outer fit forms its own residual target from training rows only. Direct and residual comparisons use exactly corresponding independent preconditioners,identical held-out records,and matched tree/forest parameters. No122k scalar substitution,formula-level path matching,NEB geometry or global residual calibration is allowed.

{model_table(['Raw_BVSE','Linear_BVSE','XGB_sym_depth3','XGB_sym_pseudo','Residual_XGB_depth3','Residual_XGB_pseudo','RF','Residual_RF','GP'])}

## Does correction help unseen structures?

{table(residual[['model_A','model_B','delta_group_MAE_eV','lower95_eV','upper95_eV','A_better_each_seed','improvement_gate']])}

Negative deltas favor residual correction. The interval resamples the826 represented structure-group error differences,after averaging seeds;it does not resample training/retrain models or assert independent experimental specimens. Passing a residual-versus-direct comparison does not establish superiority over every GP/RF comparator.

Training loss is group weighted,with weight proportional to1/path-count in each training group. PseudoHuber uses the retained0.25eV slope;depth3 uses the retained squared-error recipe. Linear BVSE calibration is fitted only on training data. Outputs remain original DFT profile ranges,not automatically directional activation barriers,free-energy barriers or conductivity labels.

The original raw paired BVSE predictions and all unfavorable corrections remain available. This checkpoint adapts the established residual-learning idea to verified same-structure/same-edge supervision and strict grouped validation;it does not claim Δ-learning itself as a new method.

`BVSE_residual_training_diagnostics.csv` records each outer training partition's DFT/BVSE/residual spread and discrepancy correlation. `BVSE_heldout_error_by_input_range.csv` separates errors by the independently available BVSE range. These diagnose why subtracting a noisy low-fidelity value can make the correction harder to learn;they are correlations and target-parameterization effects,not proof of a new physical mechanism. The direct model can downweight BVSE,whereas residual prediction must cancel its errors before adding it back.
''')
    neural=boot[(boot.model_A=='Path_MLP')&(boot.model_B=='Regularized_MLP')]
    write('AIGINN_Representation_Refinement',f'''
# Checkpoint 22D — IonPath-ALIGNN/AIGINN representation refinement

## Frozen foundation

Reuse the published bulk ALIGNN encoder,original weight checksum,CP21 atom/crystal/line-graph construction and exact saved endpoint embeddings. The encoder has4.37million parameters and remains frozen. Its bulk property heads are never treated as barrier predictions. [ALIGNN's distance/angle representation](https://doi.org/10.1038/s41524-021-00650-1)is an adapted foundation,not a newly trained graph architecture here.

N1 is[(g_i+g_f)/2,|g_f−g_i|,(h_i+h_f)/2,|h_f−h_i|]. N2 retains the mobile-ion-conditioned nonchemical query over real host-node embeddings around the specified geometric midpoint,with explicit edge length and the original distance RBFs. Fixed midpoint-pooled embeddings and earlier midpoint controls remain preserved in CP21. A midpoint query is not a target transition state.

All graph/node scaling and PCA are fitted only on current training records. Exact-partition graph transforms are shared read-only across heads to avoid repeated SVD memory allocations;their numerical equivalence to the original transform is tested. The architecture remains the original Ridge,regularized MLP,virtual attention and gated physics head. Epoch selection uses a further training-group holdout inside each fitted partition,then a fresh refit.

The gated head uses three symmetric endpoint means in its inherited12-feature physics block;this is an intentional input refinement. Its original CP21 results remain a historical control,not an exact same-input matched rerun on the new folds. N1 and virtual-attention inputs otherwise retain their original definitions. The retained attention RBF is exp[−(d−c)²/2] with eight centers from0to8Å and σ=1Å;the separately preserved fixed midpoint-pooling weights use σ=3Å.

{model_table(protocol['neural_kinds']+['AIGINN_selected'])}

## Evidence for bounded path conditioning

There are{diag['wrapped_pairs_with_multiple_offsets']} wrapped endpoint pairs with multiple source-verified periodic offsets,covering{diag['paths_in_multiple_offset_pairs']} paths. At L2≤1e−4,{diag['N1_indistinguishable_pairs']}pairs have indistinguishable N1 inputs;{diag['N1_indistinguishable_with_edge_length_range_gt0p1A']}also span more than0.1Å in specified-edge length. N1 can therefore alias distinct migration environments.

PathMLP retains the regularized MLP architecture and adds only existing specified-edge length,MIC length and certified segment covalent-clearance inputs. It does not invent a new neural network. Its registration followed the coordinate-only offset audit,before outer-score inspection.

Because three scalar inputs are added together,the improvement does not isolate periodic-winding resolution as its sole cause. It demonstrates useful bounded path/geometry conditioning against the matched regularized N1 readout. The best observed fixed neural readout and the independently inner-selected inference readout may differ;outer rankings never replace training-only selection.

{table(neural[['task','delta_group_MAE_eV','lower95_eV','upper95_eV','A_better_each_seed','improvement_gate']])}

## Endpoint reversal and physics scope

The profile-range target is direction independent. N1 uses means/absolute differences,attention is invariant to exchanging the endpoint node banks,and the five physical aliases use endpoint means/absolute coordination changes. Saved fold/seed prediction checks and actual independent-endpoint reversal with reversed periodic translation verify this behavior. TaskA's reported target convention remains separate.

The readouts are physics informed through structural inputs and symmetry,not hard kinetic/PDE PINNs. No full-backbone training,122k pretraining or new transfer pilot was launched:the earlier negative transfer/fine-tuning results supply no concrete corrected methodological hypothesis justifying one. Raw outputs,including negatives,remain preserved.
''')
    difficult=pd.read_csv(OUT/'per_group_errors.csv.gz');difficult=difficult[difficult.model_id.isin(['XGB_selected','AIGINN_selected'])].groupby(['task','model_id','evaluation_group'],as_index=False).agg(MAE_eV=('MAE_eV','mean'),n_paths=('n_paths','first'),target_max_eV=('target_max_eV','first')).sort_values('MAE_eV',ascending=False)
    features=pd.read_csv(CP21/'Data/LiTraj_Physics_Features_v1.csv',usecols=['source_record_id','material_id','structure_group'])
    parents=pd.read_csv(CP21/'Data/LiTraj_Structure_Manifest.csv').set_index('material_id');features['formula']=features.material_id.map(parents.formula)
    context=features.groupby('structure_group').agg(material_IDs=('material_id',lambda a:';'.join(sorted(set(a)))),formulas=('formula',lambda a:';'.join(sorted(set(a)))),source_record_ids=('source_record_id',lambda a:';'.join(sorted(set(a))))).reset_index().rename(columns={'structure_group':'evaluation_group'})
    difficult=difficult.merge(context,on='evaluation_group',validate='many_to_one');difficult.to_csv(OUT/'difficult_structure_groups.csv',index=False)
    difficult=difficult[['task','model_id','evaluation_group','formulas','MAE_eV','n_paths','target_max_eV']].head(12)
    write('Generalization_Analysis',f'''
# Checkpoint 22D — Generalization and uncertainty

## Validation and evidence level

Five outer folds preserve all826 original coordinate-equivalence groups. A target-blind hash assignment and all three-fold inner memberships were frozen before fitting. Three stochastic seeds share exactly the same records/folds. Recipe/readout/ensemble selection and all transforms use training partitions only. This is a new source-domain resampling experiment on previously studied data,**not an untouched external test**.

“Unseen structure” means held out from migration-head training under the coordinate blocking contract. Overlap between LiTraj structures and the published bulk encoder's original pretraining corpus is not independently quantified here. No migration-target backbone updates occur,but the experiment cannot claim complete absence of prior structural exposure in bulk pretraining.

{table(pd.read_csv(OUT/'generalization_support_registry.csv'))}

{table(split[['split_id','train_paths','test_paths','train_groups','test_groups','purged_paths']])}

All target-defined high-barrier stress labels≥2eV are held out and all touching coordinate groups are purged;training labels are<2eV. It is deliberately difficult extrapolation,not a representative CV score. Actual target distributions and high-barrier subgroup errors remain visible. Host-element sets,crystal systems and coordination bins are literal analysis strata,not invented framework-topology identities.

## Hard structures and bias

{table(difficult)}

`family_error_analysis.csv` retains every family and seed;`generalization_stress_metrics.csv` retains every fixed-model split. Large maximum-group errors,high-barrier bias and rare environments are more relevant to candidate screening risk than a small pooled-MAE change. These groups identify verification priorities,not automatically unfavorable or unsynthesizable materials.

{table(stress[(stress.split_id=='high_barrier_ge2eV')&stress.model_id.isin(['GP','Gated_Physics','Path_MLP','XGB_sym_depth3','XGB_sym_pseudo'])][['task','model_id','n_paths','n_groups','group_balanced_mae_eV','mean_bias_eV']])}

In the prescribed single-seed TaskC high-barrier stress,PathMLP has roughly0.96eV equal-group MAE versus1.37eV for GP. This conditional advantage is useful evidence for difficult environments,but the target-defined shift and one seed do not establish reliable overall superiority or experimental extrapolation.

## Calibration

{table(pd.read_csv(OUT/'seed_sensitivity.csv').query("model_id in ['XGB_selected','AIGINN_selected','GP','RF','Inner_selected_ensemble']")[['task','model_id','seeds','mean_prediction_seed_SD_eV','maximum_prediction_seed_SD_eV']])}

The table above quantifies algorithmic seed sensitivity on identical held-out records. It is not a confidence interval and does not change the selected models.

{table(unc[['task','method','nominal_coverage','row_coverage','whole_group_coverage','mean_width_eV']])}

The fixed GP mean±1.96conditionalSD control has a row-level nominal95% reference. A separate GP is fitted on proper-training groups only;calibration groups set the90% finite-sample order statistic of group-maximum absolute residuals. No calibration label enters fitting or recipe selection for that model. Identical seed-isolated fixed-GP interval copies are counted once in the combined table;all original job copies remain preserved.

The[split-conformal principle](https://doi.org/10.1080/01621459.2017.1307116)requires exchangeability. Using one score per entire structure group respects within-group dependence,but exchangeability under new chemistry/source/protocol is not established. Neither these intervals nor paired group bootstraps imply independent experimental-specimen uncertainty. Seed spread and model disagreement remain explicitly uncalibrated.

The calibrated intervals average roughly1.46–1.48eV in width. This limits confident discrimination of small candidate differences even when the best point predictor has a much smaller mean absolute error. Interval coverage alone does not make material rankings design qualified.
''')
    coop=boot[boot.model_A=='Inner_selected_ensemble']
    choices=selection[selection.selected_XGB].groupby(['task','ensemble_neural_weight']).size().rename('outer_fold_seed_selections').reset_index()
    write('Cooperative_Model_Analysis',f'''
# Checkpoint 22D — XGBoost/AIGINN cooperation

## No forced ensemble

Both branches remain independently executable. In each outer-training partition,three-fold group OOF predictions select the XGBoost member,the neural member and neural weight α∈{{0,0.25,0.5,0.75,1}}. A0.005eV tie preference favors the smaller neural contribution,including zero. No outer target selects a weight;no neural head is trained on uncrossfitted XGBoost residuals.

{table(choices)}

{model_table(['XGB_selected','AIGINN_selected','Inner_selected_ensemble','GP','RF','Residual_RF'])}

## Is cooperation justified?

{table(coop[['task','model_B','delta_group_MAE_eV','lower95_eV','upper95_eV','A_better_each_seed','improvement_gate']])}

A gain over the weaker member is insufficient:the ensemble must also beat the strongest applicable GP/RF comparator and both selected individuals reproducibly. Paired group-bootstrap intervals and all three seeds are retained;any failed gate prevents a superiority claim. Architecture/weights are not changed after viewing these tests.

Signed/absolute error correlations,model disagreement and neural-smaller-error fractions are retained by outer fold/seed in`error_complementarity.csv`. Group-specific errors identify which structures favor either branch. Correlation or disagreement alone does not establish calibrated uncertainty or useful cooperation. The complete weight/selection lineage is replayed by automated tests.
''')
    link=dict(status='future linkage specification only;zero accepted complete atomic-particle-electrode tuples',prohibited_join='NLR NMC532 pore factors must never be assigned to LiTraj,NMC811 or Li2MnSiO4 by family/formula similarity',mandatory_identity_keys=['exact specimen/parent identity','phase and crystal-structure correspondence','composition and Li/Na occupancy/SOC','defect/vacancy/charge and magnetic state','temperature and pressure','source/protocol/fidelity and quantity contract'],atomic_to_kinetics=['direction-specific activation free energies','stable-state free energies','attempt frequencies and transition-state mode verification','complete connected event network,occupancies and correlation model'],kinetics_to_particle=['matched phase/SOC/T','collective versus tracer quantity defined','particle dimensions and morphology','numeric grain orientations/boundaries and registration','surface/interface kinetics and uncertainty'],particle_to_electrode=['matched specimen/processing lineage','phase-resolved 3D particle/CBD/pore geometry','validated saturation/electrolyte properties','representative through-thickness/specimen coverage','independent transport/electrochemical validation'],design_and_synthesis=['phase stability under actual T/chemical potential/SOC','verified synthesis recipe,atmosphere and processing','phase purity and practical electrochemical validation'],current_microstructure_evidence='22A registry,22B physical contracts and22C local FVM/RVE failure retained separately;no fusion or new labels',model_fusion_permitted_now=False)
    dump(OUT/'multiscale_linkage_specification.json',link)
    write('Microstructure_Integration_Readiness',f'''
# Checkpoint 22D — Microstructure integration readiness

**No verified complete atomic-to-electrode training tuple exists.** The22A hierarchy,22B scale-specific contracts and22C spatial/reconstruction results remain independent preserved evidence. This checkpoint does not treat the failed NMC532 RVE response as a LiTraj feature or label,and does not abandon microstructure as a future workstream.

## Required future linkage

Composition→atomic structure→migration kinetics→particle transport→electrode transport needs exact phase/specimen correspondence at matched SOC,temperature and protocol. Formula/family similarity is insufficient. Atomic local coordination/clearance features are **atomic-scale structural descriptors**,not particle-scale microstructure.

`multiscale_linkage_specification.json` records the mandatory keys and admission gates. Atomic rates require k_ij=ν_ij exp[−(G‡_ij−G_i)/(kBT)],with accepted state/saddle free energies,prefactors and a sufficiently complete event network. The current profile-range scalar supplies none of those missing terms automatically.

Particle transport further needs collective/tracer quantity definitions,grain orientations and boundaries,particle geometry and interfaces. Electrode transport needs registered particle/CBD/pore domains,saturation,electrolyte properties,through-thickness coverage and physical validation. Conductivity must not be inferred from tracer diffusion by silently assuming absent correlation/thermodynamic factors.

## Current physical constraints

NLR22C produced132 numerically accepted finite-domain pore responses,but failed size/spatial/CBD representativeness. The100.296µm image remains smaller than the160µm nominal coating. Eight separately solved octants are one specimen and are not a whole-electrode coefficient or eight independent training examples. The barrier models are not a route around this limitation.

NMC532,NMC811 and Li2MnSiO4 remain unmatched source materials. No invented grain,particle or electrode labels are generated. Preserve the NLR registry and local sensitivity results for targeted future tomography,CBD/saturation characterization and matched transport measurements.

## Practical senior-design acquisition priorities

First expand independently verified phase/SOC/defect/path coverage for difficult Li/Na cathode families using consistent reference methods. Separately seek exact specimen-linked morphology,orientation and electrochemical data. Stability and synthesizability require actual phase/chemical-potential evidence and verified synthesis conditions;neither low predicted range nor a Materials Project formula proves experimental feasibility.
''')
    write('Go_NoGo_Decision',f'''
# Checkpoint 22D — Decision and next checkpoint handoff

**GO for a reusable,more diagnostic atomic prediction framework;NO-GO for unqualified cathode design,ionic mobility or conductivity claims.** {verdict}

{table(promotion)}

## Required final findings

{table(best)}

The table identifies the strongest **observed fixed** XGBoost,AIGINN and classical configurations on the frozen tests;it does not select an exported model by outer performance. The exported research interfaces use separate all-data training-only group selection. Residual learning conclusions are pair-specific in[the fidelity report](Checkpoint22D_BVSE_Residual_Learning.md). The bounded neural representation comparison is in[the AIGINN report](Checkpoint22D_AIGINN_Representation_Refinement.md);ensemble justification is in[the cooperation report](Checkpoint22D_Cooperative_Model_Analysis.md).

The TaskC legacy depth3 control is slightly better than its symmetry-safe counterpart in this descriptive comparison,but its orientation-dependent inputs are not promoted as a new invariant predictor. All-data inner selection exports B symmetric PseudoHuber,C symmetric depth3 and PathMLP readouts for both tasks. These choices remain independent of the outer-best fixed rows;the inference artifacts are exploratory refits,not performance-qualified winners.

Primary metrics include pooled/equal-group MAE,RMSE,R²,bias,maximum-group MAE,high-barrier errors and three-seed stability. Difficult groups and meaningful/unavailable family holdouts are documented rather than hidden. Calibration is conditional on represented groups;no external cross-paper or experimental cathode generalization is established.

## Next practical step

Review the hardest source-verified structure groups and improve independent chemistry/path coverage before increasing architectural complexity. Preserve the strongest GP/RF comparator and the independent XGBoost/neural interfaces. If a neural representation gain is useful but still trails classical controls,keep it as a measured research improvement rather than force an ensemble or unfreeze the whole backbone.

Prioritize independent phase-verified Li/Na cathode data at specified SOC/defect state,then directional kinetic/prefactor/network evidence. Matched synthesis/stability and specimen-linked microstructure/transport evidence are separate requirements before material-design claims or multiscale fusion. No new data collection or physical simulation was performed here.

## Execution and preservation

{resources} Completed jobs:{len(state['completed_jobs'])}/{state['planned_jobs']}. Incomplete jobs:{state['not_completed_jobs']}. One memory-guarded partial C attempt and its predictions/charges remain in`failed_attempts`;it is not silently treated as completed OOF evidence. The controller timestamp issue was corrected without repeating the completed B job. Resource-only process/PCA changes preserve the frozen statistical design.

Automated tests,reproducible scripts,all candidate predictions,executed integrated notebook,six UIUC figures,inference interfaces and manifests accompany the reports. No CP17–22C file was modified;no DFT/NEB,MD,KMC,PFM,full-backbone training or122k pretraining occurred. No commit or push. **Stop for review before the next checkpoint.**
''')
    print('Wrote nine checkpoint reports and the explicit multiscale linkage contract')
if __name__=='__main__':main()
