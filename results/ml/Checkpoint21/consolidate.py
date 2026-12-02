"""Consolidate actual completed experiments into reviewable CP21 deliverables."""
from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
import sys,json
import numpy as np
import pandas as pd
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];sys.path[:0]=[str(OUT),str(OUT/'XGBoost')]
from preflight import verify,sha,log
from learning import metrics
from report_format import readable

def table(frame,columns=None):
    d=frame[columns].copy() if columns else frame.copy()
    for c in d:
        if pd.api.types.is_float_dtype(d[c]):d[c]=d[c].map(lambda x:f'{x:.4f}' if pd.notna(x) else '—')
    return '| '+' | '.join(map(str,d.columns))+' |\n|'+'|'.join(['---']*len(d.columns))+'|\n'+'\n'.join('| '+' | '.join(str(v).replace('|','/') for v in row)+' |' for row in d.itertuples(index=False,name=None))

def write(path,text):
    p=OUT/path;p.parent.mkdir(exist_ok=True,parents=True);p.write_text((readable(text) if str(path).endswith('.md') else text).strip()+'\n')

def main():
    frozen=verify();paths=pd.read_csv(OUT/'Data/LiTraj_Path_Manifest.csv');source=json.loads((OUT/'Data/data_verification_v1.json').read_text());cell=json.loads((OUT/'Data/BVSE_Supercell_Audit_Manifest_v1.json').read_text());counts=pd.read_csv(OUT/'Data/Cathode_Physics_Features_v1.csv').mobile_ion.value_counts();comparisons=[];predictions=[]
    for task in 'ABC':
        folder=OUT/'XGBoost'/('Task'+task);d=pd.read_csv(folder/'fold_predictions.csv')
        if task=='C':
            # Exact B/C population and split equality permits baseline reuse.
            controls=pd.read_csv(OUT/'XGBoost/TaskB/fold_predictions.csv');controls=controls[controls.model_id.isin(['Median','BalancedMedian']) & (controls.validation!='composition_family_sensitivity')].copy();controls['task']='C';controls['selected_recipe']='saved_TaskB_same_population_median_control';controls['source_control_task']='B'
            check=paths.set_index('source_record_id').em_dft.loc[controls.source_record_id].to_numpy();assert np.allclose(check,controls.actual_eV,atol=1e-12,rtol=0)
            controls[['validation','split_id','model_id','source_record_id','source_control_task']].to_csv(OUT/'XGBoost/Matched_Control_Reuse_Registry.csv',index=False);d=pd.concat([d,controls],ignore_index=True)
            corrected=pd.read_csv(folder/'top_feature_removal_corrected_v2.csv');lookup=corrected.set_index(['validation','split_id','source_record_id']).prediction_eV
            mask=d.model_id=='Leave_training_top_feature_out'
            for idx in d.index[mask]:
                key=tuple(d.loc[idx,['validation','split_id','source_record_id']]);d.loc[idx,'prediction_eV']=lookup.loc[key];d.loc[idx,'residual_eV']=d.loc[idx,'actual_eV']-lookup.loc[key];d.loc[idx,'absolute_error_eV']=abs(d.loc[idx,'residual_eV'])
        predictions.append(d)
        for (v,m,seed),p in d.groupby(['validation','model_id','seed']):comparisons.append(dict(task=task,validation=v,model_id=m,seed=int(seed),**metrics(p.actual_eV,p.prediction_eV,p.evaluation_group,p.material_id if task!='A' else None)))
    compare=pd.DataFrame(comparisons);pred=pd.concat(predictions,ignore_index=True);compare.to_csv(OUT/'XGBoost/all_task_comparison_v2.csv',index=False);pred.to_csv(OUT/'XGBoost/fold_predictions.csv',index=False)
    for task,name in [('A','endpoint_comparison.csv'),('B','litraj_DFT_comparison.csv'),('C','multifidelity_comparison.csv')]:compare[compare.task==task].to_csv(OUT/'XGBoost'/name,index=False)
    compare[compare.model_id.str.startswith('Block_')].to_csv(OUT/'XGBoost/feature_ablation.csv',index=False)
    for name in ['feature_importance_stability.csv','structure_metrics.csv','high_barrier_analysis.csv']:
        pd.concat([pd.read_csv(OUT/'XGBoost'/('Task'+t)/name) for t in 'ABC'],ignore_index=True).to_csv(OUT/'XGBoost'/name,index=False)
    neural=pd.concat([pd.read_csv(OUT/'IonPath_ALIGNN'/('Task'+t)/'neural_model_comparison.csv') for t in 'ABC'],ignore_index=True);neural.to_csv(OUT/'IonPath_ALIGNN/neural_model_comparison.csv',index=False);neural[neural.model_id.isin(['Frozen_Ridge','Global_Ridge','Local_Ridge','Midpoint_Ridge','Virtual_Attention'])].to_csv(OUT/'IonPath_ALIGNN/local_global_ablation.csv',index=False)
    hybrid=pd.concat([pd.read_csv(OUT/'Hybrid'/('Task'+t)/'hybrid_model_comparison.csv') for t in 'ABC'],ignore_index=True);hybrid.to_csv(OUT/'Hybrid/hybrid_model_comparison.csv',index=False)
    pd.concat([pd.read_csv(OUT/'Hybrid'/('Task'+t)/'ensemble_selection.csv').assign(task=t) for t in 'ABC'],ignore_index=True).to_csv(OUT/'Hybrid/ensemble_selection.csv',index=False)
    split_table=pd.read_csv(OUT/'Data/Validation_Split_Manifest_v1.csv');split_lookup={(r.task_population,r.validation,r.split_id):r for r in split_table.itertuples()}
    for family,frame in [('XGBoost',pred),('IonPath_ALIGNN',pd.concat([pd.read_csv(OUT/'IonPath_ALIGNN'/('Task'+t)/'fold_predictions.csv') for t in 'ABC'],ignore_index=True)),('Hybrid',pd.concat([pd.read_csv(OUT/'Hybrid'/('Task'+t)/'fold_predictions.csv') for t in 'ABC'],ignore_index=True))]:
        rows=[]
        for (task,v,sid,model),part in frame.groupby(['task','validation','split_id','model_id']):
            s=split_lookup[('A_cathode61' if task=='A' else 'LiTraj1681',v,sid)];rows.append(dict(task=task,validation=v,split_id=sid,model_id=model,n_train=len(s.train_ids.split(';')),n_test=len(s.test_ids.split(';')),group_field=s.group_field,**metrics(part.actual_eV,part.prediction_eV,part.evaluation_group)))
        pd.DataFrame(rows).to_csv(OUT/family/'fold_metrics.csv',index=False)
    def primary(frame):return frame[((frame.task=='A')&(frame.validation=='A_historical_LOGO'))|((frame.task!='A')&(frame.validation=='structure_equivalence_5fold'))]
    main=primary(compare);nmain=primary(neural);hmain=primary(hybrid);cols=['task','model_id','n_paths','n_groups','mae_eV','group_balanced_mae_eV','rmse_eV','r2']
    headline=main[main.model_id.isin(['Median','GP','RF','XGB','XGBRF','Raw_BVSE','Direct_RF_matched','Direct_XGB_matched','Nested_selected'])]
    write('Checkpoint21_Model_Comparison.md',f'''# Controlled model comparison

Task A:61 cathode paths (largest historical group32/61=52.5%), historical10 connected groups as the primary historical control; source-paper12, verified coordinate-framework23 and four conservative dependency components remain separate sensitivities. Task B/C:1681 Li-only PBE paths,826 coordinate-evidenced blocking groups and867 literal material IDs. The official220-path test is a separately labelled reproduction with16 coordinate components crossing the original split. These populations and target definitions are not pooled.

{table(headline,cols)}

C median and group-balanced median controls reuse saved B predictions only after exact paired source-target and split equality;the reuse registry is explicit and no fit is invented.

Family rows select bounded configurations inside each outer training population. `Nested_selected` also selects the family inside training; it is not the best-looking family chosen retrospectively. GP is fixed-kernel, not extensively optimized. All negative raw predictions and high barriers are retained. All inference artifacts are all-data refits and must never be scored as OOF predictions.

## Structural feature comparisons

{table(main[main.model_id.str.startswith('Block_')],['task','model_id','mae_eV','group_balanced_mae_eV'])}

Each block row adds that family to the preserved12 core inputs using the same fixed shallow XGB. This is a controlled representation ablation, not independent performance after selecting the lowest outer row. On B, core12→Voronoi→combined changes MAE from0.3306→0.2984→0.2785eV. Topology alone does not establish a useful transport channel; local Rips descriptors encode finite-shell connectivity only.

## Neural readouts

{table(nmain,cols)}

Every scaler/PCA is fitted only in the current training partition. MLP epochs use an inner training-group holdout and a fresh all-outer-training refit. Random_Frozen_Ridge uses a random **frozen** graph encoder; it is not a fully trained network from scratch. N1 uses endpoint embeddings; N2 also conditions on explicit edge length and a learned nonchemical midpoint query over real host-node embeddings. No elemental embedding is invented for X.

## Corrected geometry sensitivity

{table(pd.read_csv(OUT/'XGBoost/RadiusV2/model_comparison.csv').query("validation == 'structure_equivalence_5fold'"),['task','model_id','mae_eV','group_balanced_mae_eV'])}

v1 covalent clearance was restricted to the raw-distance candidate sphere. A separate globally certified radius-adjusted search changes four DFT paths (maximum0.054432Å), none of the48 cathode paths with an admitted segment. The original independent proxy remains documented, all original outputs remain intact, and radius-v2 fixed-control sensitivities do not reselect models using outer outcomes.

The separate TaskD peak-geometry comparison is retrospective; see `XGBoost/TaskD/model_comparison.csv`. It requires the completed target DFT calculation and cannot improve a deployable pre-NEB feature matrix.
''')
    weights=main[main.model_id.str.startswith('Weight_')];high=pd.read_csv(OUT/'XGBoost/high_barrier_analysis.csv');high=primary(high);high=high[high.model_id.isin(['GP','RF','XGB','Raw_BVSE','Direct_RF_matched'])]
    write('XGBoost/error_analysis.md',f'''# Error and importance diagnosis

Cathode XGB historical LOGO MAE0.2802eV improves over median0.2929eV, but source-paper LOGO0.3035eV is worse than median0.2929eV; coordinate-framework LOGO0.2957eV is near/worse than median0.2935eV. Cross-family inner selection is unstable on61 paths (historical0.3823eV). These findings prevent a cathode design-model promotion.

On1681 LiTraj paths, endpoint GP0.2406eV is competitive with BVSE-assisted RF0.2381eV. Do not describe a0.0025eV difference between these different families as decisive superiority. The prespecified,parameter-matched RF improves0.2492→0.2315eV with verified BVSE;parameter-matched XGB improves0.2785→0.2560eV. Separately,inner-selected XGB family strategies give0.2854eV without and0.2615eV with BVSE;their selected configurations differ. Raw BVSE0.6038eV and negative R² demonstrate a substantial scale/protocol mismatch; a correction model must be judged against a strong endpoint baseline as well.

## Prespecified weighting sensitivity

{table(weights,['task','model_id','mae_eV','group_balanced_mae_eV','max_group_mae_eV'])}

## High-barrier strata (no deletion)

{table(high,['task','model_id','target_at_least_eV','n_paths','mae_eV','bias_eV'])}

Conditional-GP diagnostics on B give92.15% path coverage and91.42% group-balanced coverage for mean±1.96SD,with mean full width1.212eV. This is an observed source-domain check,not calibrated95% coverage on new chemistry;see `GP_Uncertainty_Diagnostics.csv`.

Sparse independent high-energy environments, heterogeneity in cathode source protocols, and missing vacancy relaxation/collective pathways limit extrapolation. Tree predictions also tend to interpolate rather than extrapolate smoothly beyond the training range. These are plausible limitations, not proven physical causes of each error.

Importance files preserve training-only and held-out TreeSHAP, three seeds, rank Spearman correlations, top5 frequencies, block permutations, actual leave-block-out fits and training-selected top-feature removal. Block permutations can create chemically unreal combinations; importance is not causal evidence. The C top-removal diagnostic originally re-added optional BVSE: `top_feature_removal_corrected_v2.csv` and the consolidated predictions correct that diagnostic only.

Partition registry v1 deduplicated identical row IDs despite different grouping policies. v2 reconstructs the context-specific grouping and verifies every recorded weight minimum/maximum. Actual fits and headline predictions did not change. Use `fit_lineage_v2.csv` with `training_partitions_v2.json` for classical provenance.
''')
    coverage=pd.read_csv(OUT/'Data/Feature_Coverage.csv');v3=json.loads((OUT/'IonPath_ALIGNN/BVSE_pretraining_manifest_v3.json').read_text())
    readiness=f'''# Data readiness and provenance

|Population|Records|Independent-unit evidence|Training status|
|---|---:|---|---|
|Original literature|619|heterogeneous sources;not all cathodes|preserved source registry|
|Confirmed provisional cathode population|61|28Li,33Na;10 historical groups,12 papers,23 coordinate frameworks|Task A only|
|New FP-DeErr|154|role/protocol/endpoint gates incomplete|quarantined;zero training admission|
|LiTraj DFT|1681|867 material IDs;826 species-aware coordinate blocking groups|B/C verified;not automatically cathodes|
|Paired BVSE preconditioners|1681|exact parent,edge,ordered atoms and profile range verified|C only|
|nebBVSE122k|122421|11290 literal IDs;14525 known-parent frames verified across867 IDs/826 groups|LF only;not additional DFT labels|
|BVEL13k|12807|network/percolation targets|not individual-barrier labels|

All1681 primary pairs pass species/order,common cell/PBC,parent-site mappings,explicit periodic edge displacement and independent source-energy-range checks. Only the source `_init` endpoints are used for B input; these independently reproduce the parent/edge geometry after one whole-configuration translation. Target-relaxed endpoints,peak images,energies and forces are excluded from A/B features.42 specified edges are longer than shortest MIC: their original vectors are retained.

**Target:** LiTraj `em_dft = max(all archived DFT energies) - min(all archived DFT energies)`.262 profiles have an internal minimum, so this is not universally a directional activation barrier. Forward/reverse diagnostics are retained separately, never silently substituted. All labels are unchanged. Units are eV per migration event.

The complete BVSE index contains11,290 literal material IDs,including10,423 outside the current DFT-parent population. Their coordinates/roles are not yet harmonized with this workflow. The verified14,525 known-parent frames add lower-fidelity paths rather than independent DFT chemistries.

**Separate low-fidelity labels:** The paired preconditioner and122k optimized BVSE index share1681 edge IDs but no values agree at1e-8. Median absolute difference is0.006523eV; maximum6.103613eV. C uses the original verified paired preconditioner, never the separate122k label. The122k XYZ files contain parent+virtual centroid frames, not complete optimized energy profiles. The larger supercell audit proves the parent geometry and midpoint source input using exact integer cells,unique translation cosets,and a common origin; it does not prove identical optimized BVSE/DFT paths.

**Structure count:** the publication reports876 structures; the distribution has867 material IDs. Our coordinate blocking does not resolve this nine-count discrepancy. Do not infer nine missing structures or treat867 and876 as equivalent quantities. Structure fingerprints,composition,lattice,symmetry,path counts and duplicate classes are in the crosswalk.

**Group concentration:** the dominant historical cathode group contains32 of61 paths (52.5%). Group/path counts and train-versus-held-out target summaries are saved separately. Extra paths in this group do not create new independent frameworks.

**Feature availability:**220 generated physical quantities plus the BVSE scalar have the supplemental221-row v3 registry;119 are in the frozen model blocks. LiTraj core geometry coverage is complete, while13 cathode paths lack a justified common-cell/unambiguous midpoint and remain in training with fold-local missingness handling. Endpoint descriptors require an independently prepared defect configuration and identified mover; they are not all equilibrium-crystal-only. Chemistry/radii are elemental proxies,not invented oxidation/ionic-radius assignments. No UMA trajectory is merged into DFT labels.

**Transfer overlap:**58 host-composition candidate comparisons were checked by species-preserving coordinates. `Devi2025:77`/`mp-25410` is one host-coordinate overlap candidate; full vacancy and edge identity remain unverified. No LiTraj-barrier-supervised backbone has been transferred into A. Any future transfer must conservatively purge its whole coordinate-equivalence group per outer fold.

**DFT protocol:** PBE,nonspin ISPIN1,520eV,Gamma,EDIFF1e-5,ISMEAR0/SIGMA0.1,source FIRE/CI-NEB settings. Exact PAW releases and individual optimizer/convergence logs are unavailable. A highest-energy image is not a rigorously converged saddle. See the per-setting evidence registry.

**Sources:** [LiTraj paper](https://doi.org/10.1038/s41524-025-01571-z), [pinned repository](https://github.com/AIRI-Institute/LiTraj/tree/c3ca5c2afbc13ffc823306f546dcee24486ade2a), [nebBVSE122k archive](https://bs3u.obs.ru-moscow-1.hc.sbercloud.ru/litraj/nebBVSE122k.zip). Raw-source URLs,SHA256,member hashes,pinned-code blobs and acquisition outcomes are retained. Original619/61 and154 records preserve their CP20A/20B citations,not new invented provenance.
'''
    write('Data/Data_Readiness_Report.md',readiness);write('Checkpoint21_Data_Readiness_Report.md',readiness)
    pilots=pd.read_csv(OUT/'IonPath_ALIGNN/TransferPilot/RunV3/transfer_pilot_comparison.csv');partial=pd.read_csv(OUT/'IonPath_ALIGNN/PartialFineTune/pilot_comparison.csv');ordered=pd.read_csv(OUT/'IonPath_ALIGNN/OrderedPilot/model_comparison.csv');ordered=ordered[ordered.validation=='A_historical_LOGO']
    architecture=f'''# IonPath-ALIGNN1 architecture and actual scope

The published bulk MPT encoder has4ALIGNN blocks,4gated GCN blocks,256-dimensional atom/crystal representations and approximately4.37million parameters. Strict state loading and the original tensor SHA are preserved. The seven bulk property heads have unverified property ordering/scaling and are never interpreted as barriers.

Real crystal graph bonds encode distances; line-graph bonds encode angles. N1 is `z=[(gi+gf)/2,delta_g,(hi+hf)/2,delta_h]`. A preserves CP20B signed deltas; B/C use absolute deltas for endpoint-reversal invariance of the range target. This N1 view cannot distinguish every periodic winding sharing wrapped endpoints. N2 adds specified edge length and a separate learned virtual query over real node embeddings with distance RBFs; no dummy species enters the pretrained vocabulary. Fixed Gaussian midpoint pooling and trainable attention are separate comparisons.

Fold-local PCA retains8components for A and32 for B/C, capped by training size. Ridge alpha10,linear,16/32-hidden MLP,dropout0.1/L2 regularized MLP,Softplus nonnegative MLP,and gated physics fusion follow the frozen protocol. All MLP epoch selection is inner-group-only; all-data interfaces use the fixed regularized head,not an architecture chosen from outer tests. Physical representation and optional positivity do not make this a hard-constrained PINN.

## Ordered synthetic paths

{table(ordered,['model_id','n_paths','mae_eV','group_balanced_mae_eV','r2'])}

The44-path five-snapshot GRU sensitivity uses CP20B collision/geometry-admitted synthetic interpolation. It is not a real NEB trajectory,has matched endpoint/flatten controls,and does not imply coverage of all61 paths.

## BVSE supervised readout-transfer pilot

{table(pilots,['model_id','n_paths','n_groups','mae_eV','group_balanced_mae_eV','r2'])}

The expanded pilot uses1024 verified BVSE122k inputs from95 training coordinate groups,195 DFT train paths,58 validation paths and56 test paths across24 groups. No validation/test structure receives BVSE supervision. The preliminary95-record/7-group pilot is preserved separately; expanding to the prespecified1024 cap follows a coordinate-only supercell proof,with the same test reused as a paired coverage sensitivity rather than independent confirmation. Frozen bulk versus frozen random controls differ in initialization,not trainable backbone scope. Only the readout is pretrained here; full GNN BVSE pretraining was not executed. Negative R² and unstable/negative predictions do not support scaling to the full122k on this CPU system.

## Partial backbone feasibility

{table(partial,['model_id','n_paths','n_groups','mae_eV','group_balanced_mae_eV','r2'])}

The actual24-step last-ALIGNN-layer pilot keeps all backbone batch-normalization running statistics fixed,inherits a matched100-step head warmup,and uses lower backbone LR1e-5 versus head1e-3. It changes actual last-layer tensors while preserving the published weight file. This is a full-parent-edge pilot,not the endpoint benchmark. Its small pooled improvement and strongly negative R² are not evidence for production promotion. Full-backbone unfreezing and trained-from-scratch GNN comparisons are NO-GO pending representative data and accelerator resources.
'''
    write('IonPath_ALIGNN/architecture_design.md',architecture)
    write('IonPath_ALIGNN/error_analysis.md',f'''# Neural error assessment

{table(nmain,cols)}

There is no architecture winner imposed in advance. Cathode plain/regularized MLPs underperform the median historical baseline; gated fusion is close but does not establish cross-paper generalization. Inspect all source/framework/conservative protocols in the comparison file. Main B/C results are separate from the negative small parent-view transfer/fine-tuning pilots. Negative raw predictions are flagged rather than clipped; positivity is separately tested. Neural midpoint attention uses real neighbors and training-only node PCA; its finite node bank is a representation choice,not a chemical coordination number. No conductivity or synthesis outcome is predicted.
''')
    htext=f'''# Cooperative model analysis

{table(hmain,cols)}

Each row uses identical outer records. Graph PCA is refitted inside every training partition. The ensemble neural member is frozen ALIGNN+Ridge(alpha10),distinct from the standalone regularized MLP inference artifact. Alpha in{{0,.25,.5,.75,1}}is selected from inner3fold group OOF predictions only,with0.005eV tie preference for smaller neural weight. Zero neural weight remains a valid outcome. Descriptive outer rankings do not modify weights or family choices.

Signed/absolute error correlations and the fraction of records where each model is better are saved per population. Disagreement is an acquisition signal,not a calibrated uncertainty interval. XGB local feature findings motivated the prespecified local/midpoint hypotheses; no network was trained on uncrossfitted XGB residuals or outer errors.

Prospective missing-edge acquisition and retrospective DFT revalidation are separate CSVs. Existing-label BVSE/DFT discrepancies can prioritize recalculation but cannot be presented as prospective candidate performance. Phase-verified cathode parents receive first review priority,with missing symmetry-orbit coverage and feasible geometry used next. Low predicted barrier does not establish cathode voltage,stability,synthesizability or useful electrode performance.
'''
    write('Hybrid/cooperative_analysis.md',htext);write('Checkpoint21_Cooperative_Analysis.md',htext)
    write('Hybrid/active_learning_protocol.md','''# Simulation acquisition protocol

`prospective_geometric_acquisition_rank.csv` enumerates missing <=4Å symmetry orbits in seven existing pilot parents,using their original coordinates and explicit periodic vectors. It ranks phase-verified cathode evidence first,then smaller orbit-closure sets and certified host-only straight clearance. Clearance excludes all other Li: it cannot certify vacancy energetics or Li blocking. Defect-cell size,relaxed stable endpoints,BVSE input,charge/SOC and synthesis stability remain unverified and are explicitly blank/false. No barrier is invented for those candidates.

`retrospective_DFT_revalidation_rank.csv` ranks already-computed paths by equal-percentile aggregate of model disagreement,conditional GP standard deviation,observed BVSE/DFT discrepancy,and distance to the outer-training feature population. This uses known DFT labels and is explicitly a revalidation list. A25-path shortlist permits one path per coordinate group. These are auditable heuristics,not calibrated acquisition-optimality claims.

For the next genuinely prospective round:verify phase/defect/SOC→prepare independent endpoints and explicit images→run low-cost BVSE with its own provenance→calculate eligible model inputs→rank disagreement/novelty subject to phase and geometric feasibility→review independently diverse frameworks→perform selected NEB calculations→freeze the new round before model retraining. Do not select only the five lowest known database barriers.
''')
    write('Hybrid/simulation_feedback_protocol.md',r'''# Task E handoff: mobility requires a kinetic network

No new DFT,MD,kMC or phase-field simulation was run in CP21. For consistent stable basins and one saddle,

\[E_{a,i\to j}=E^\ddagger_{ij}-E_i,\quad E_{a,j\to i}=E^\ddagger_{ij}-E_j,\quad k_{ij}=\nu_{ij}\exp[-\Delta G^\ddagger_{ij}/(k_BT)].\]

Network site energies,forward/reverse rates,vacancy or interstitial concentration,attempt frequencies,charge state/SOC,temperature and correlated motion are required. The source range label cannot replace a directional rate barrier when an internal basin lies below both endpoints. A connected geometric graph is not proof that all kinetically relevant edges exist.

Validated rates can feed kMC and be checked against MD;tracer and collective charge diffusion must remain distinct. A Nernst–Einstein estimate requires justified charge-carrier density and correlation assumptions,not just `exp(-predicted_barrier/kBT)`. Phase-field modeling additionally needs free energies,mobilities,interfaces and mesoscale boundary conditions. None of those coefficients were inferred from these regressions.

Acquisition should first close missing independent symmetry orbits and verify endpoint/saddle convergence,then establish a consistent rate network before an effective transport or conductivity claim. Materials selection also requires phase stability,voltage/capacity,electronic transport,cycling and synthesis evidence beyond this model.
''')
    limit='''# Scientific limitations

1. Task A is only61 heterogeneous cathode paths;source-paper and framework sensitivities do not justify a design-qualified predictor. Historical10 groups,12 papers,23 coordinate frameworks and four dependency components describe different independence assumptions.
2. LiTraj is a Li-only,nonspin PBE cohort of ionic materials,not a verified cathode or Na database.1681 paths are not1681 independent structures.876 paper structures versus867 distributed IDs remains unresolved.
3. The original target is an energy-profile range.262 internal minima and unavailable per-run convergence logs prevent universal directional activation/saddle claims. A highest-energy image is not automatically a transition state.
4. Paired BVSE preconditioners and the122k optimized label source differ. Keep fidelity labels separate;never use percolation barriers as individual-hop labels. The complete source XYZs are parent+centroid representations,not archived optimized paths.
5.13 cathode midpoint/segment geometries are unavailable. Fold-local imputation retains these records but does not create missing geometry. Point Voronoi volume and straight-line clearance are proxies;ionic radii/charges were not fabricated. Radius-v2 correction changes four DFT values and is reported separately.
6. Paper-era ions source inspection found target-query and operator-precedence deviations,while our three-point midpoint convention also differs from its nnp/geometric-median probes. Exact source version used in the paper and full hyperparameter grids were not recovered. This is a literature-guided adaptation,not exact published benchmark reproduction.
7. The official split has coordinate-equivalent overlap;strict826-group folds are the headline. Composition-family grouping is a sensitivity,not crystallographic identity. Bulk-pretraining overlap may exist as unsupervised representation exposure;no overlapping barrier-supervised checkpoint was imported.
8. N1 cannot encode every distinct periodic winding from identical wrapped endpoints. N2 adds edge/virtual-query information. Frozen random encoders are not fully trained-from-scratch networks. Small full-parent transfer/partial pilots are not interchangeable with the1681-path endpoint benchmark.
9. All neural/feature comparisons share outer data and involve multiple prespecified diagnostics. Lowest descriptive outer MAE is not an unbiased post-selection estimate. The expanded BVSE pilot reuses its test for a paired data-coverage sensitivity.
10. GP conditional standard deviation,seed spread,and model disagreement are not calibrated intervals on novel chemistries. Feature importance/permutation/rank stability does not establish causation.
11. No new material was synthesized or simulated. No conductivity,diffusivity,prefactor,cycle-life,synthesis-feasibility or practical optimal-cathode label is created. Parent phase evidence does not validate a defective structure or experimental synthesis window.
12. This execution began early on December2;the requested December3–10 period and35–45productive hours have not elapsed. Actual wall times and overlapping process durations are logged;they are not presented as human productive hours.
'''
    write('Checkpoint21_Scientific_Limitations.md',limit)
    manifest=dict(status='exploratory_not_promoted',families={t:json.loads((OUT/'XGBoost'/('Task'+t)/'selected_model_manifest.json').read_text()) for t in 'ABC'},preservation='no previous artifacts modified;no commit/push',radius_v2='fixed sensitivity retained,not silently substituted into v1 model schemas',selection='inner training groups;separate XGBoost retained even if GP/RF better')
    write('XGBoost/selected_model_manifest.json',json.dumps(manifest,indent=2));write('IonPath_ALIGNN/training_manifest.json',json.dumps(dict(status='executed_exploratory',tasks={t:json.loads((OUT/'IonPath_ALIGNN'/('Task'+t)/'training_manifest.json').read_text()) for t in 'ABC'},transfer_pilot='BVSE_pretraining_manifest_v3.json',partial_pilot='PartialFineTune/manifest.json',backbone_in_main_readouts='frozen',no_full122k_or_full_backbone_training=True),indent=2));write('Hybrid/embedding_manifest.json',json.dumps(dict(source='verified frozen bulk MPT,unchanged original weights',CP21_embeddings_sha256=sha(OUT/'IonPath_ALIGNN/frozen_migration_embeddings_v1.npz'),A_source_sha256=sha(ROOT/'results/ml/Checkpoint20B/Hybrid/frozen_endpoint_path_embeddings_v1.npz'),PCA_global_fit=False,embedding_supervision='bulk properties only;not DFT or BVSE barrier labels',interpretation='main hybrid doesnotusepilotfine-tunedbackbone'),indent=2))
    decisions='''# Go / No-Go decisions

**GO:**retain independent XGBoost3 and frozen-ALIGNN+neural-readout interfaces as exploratory research models;use the verified1681-path PBE cohort and exact paired preconditioner;retain classical GP/RF controls;use certified structural features and structure-held-out validation;review phase-vetted missing symmetry orbits for the next simulation round.

**NO-GO:**design-qualified cathode or conductivity prediction;full-backbone unfreezing on61 cathode paths;automatic full122k GNN pretraining on this CPU system;claiming successful transfer from the small parent-view pilot;merging the154 quarantined records or formula-matched UMA trajectories;using peak geometry in a pre-NEB predictor;promoting a model because of a single outer minimum.

**Conditional next stage:**use the14525 source-verified known-parent BVSE inputs to build a properly purged,larger migration-supervised representation pilot on accelerator hardware;keep an untouched external structure test and improve defect/local edge representation first. Reconcile876/867 with the source authors or release history. Independently verify magnetic/convergence settings and synthesize/phase/voltage evidence before material-selection claims. Resolve conservative cathode host overlap before any supervised cross-cohort transfer.

The controlled model families remain permanent. GP/RF can be strongest comparators without replacing XGBoost or forcing a neural/hybrid win. Detailed observed neural/hybrid outcomes and the21 research-question answers are in the executive report.
'''
    write('Checkpoint21_Go_NoGo_Decision.md',decisions)
    # Timing is actual elapsed wall-clock; parallel process durations are not added as productive hours.
    now=datetime.now(timezone.utc);begin=datetime.fromisoformat(frozen['first_observed_activity_UTC']);hours=(now-begin).total_seconds()/3600;events=[json.loads(s) for s in (OUT/'execution_events.jsonl').read_text().splitlines()];timing=dict(first_activity_UTC=begin.isoformat(),report_generated_UTC=now.isoformat(),local_date=now.astimezone(ZoneInfo('America/Chicago')).isoformat(),actual_elapsed_wall_hours=hours,requested_productive_hours='35–45;not_claimed_completed',parallel_process_times_are_not_additive_productive_time=True)
    write('execution_timing_v1.json',json.dumps(timing,indent=2));eventtable=pd.DataFrame([dict(UTC=e['UTC'],event=e['event'],seconds=e.get('seconds','')) for e in events]);write('Checkpoint21_Execution_Log.md',f'''# Actual execution log

Started{begin.isoformat()}UTC;this report generated{now.isoformat()}UTC ({now.astimezone(ZoneInfo('America/Chicago')).strftime('%Y-%m-%d %H:%M %Z')}). Elapsed wall time{hours:.3f}hours. This is an early execution of the requested December3–10 program,not35–45productive hours and not work claimed on future dates. CPU jobs overlap,so their individual timings must not be summed into productive effort. No GPU/CUDA/MPS backend was available in the installed Torch environments;no package installation consumed this checkpoint.

{table(eventtable)}

Detailed commands/configurations,seeds,feature schemas,target definitions,train memberships,software/preflight and source/output hashes are in versioned manifests and scripts. Published/current repository source inspection was read-only. All new authored work is under this directory. CP19's pre-existing cleared notebook-output discrepancy was recorded at entry;current bytes were preserved. CP20A/20B manifests and all1572 frozen inputs remain unchanged.
''')
    write('README.md','''# Checkpoint21 — controlled migration-barrier research

Start with [the integrated notebook](Checkpoint21_Integrated_Analysis.ipynb) and [the executive report](Checkpoint21_Executive_Report.md). Results are exploratory;the project does not yet predict conductivity or select experimentally qualified cathodes.

- `Literature/`:six primary studies,pinned source-code audit,method/feature/validation comparisons and adaptations.
- `Data/`:1681 verified DFT paths and paired BVSE preconditioners,867parent crosswalks,feature definitions,geometry certificates,14525known-parent BVSE input checks.
- `XGBoost/`:independent classical models,original and corrected diagnostics,native JSON XGBoost models,group-aware predictions and provenance.
- `IonPath_ALIGNN/`:frozen bulk representations,trainable readouts,virtual attention,synthetic ordered sensitivity,actual bounded BVSE-transfer/partial-layer pilots,and independent neural inference.
- `Hybrid/`:fold-local embedding fusion,inner-selected ensembles,and separate prospective acquisition/retrospective revalidation lists.
- `Tests/`:geometry,leakage,weight/metric replay,interfaces,notebook and preservation results.

The fresh-kernel notebook reads actual saved outcomes rather than rerunning expensive training. Read the individual scripts for exact commands. Main scripts run with `.venv/bin/python` from repository root;graph encoding and the partial-layer pilot use the read-only CP20B `IonPath_ALIGNN/.venv/bin/python`. The exact original DFT archive is preserved under `Data/sources/nebDFT2k.zip` with a verified alias to its former temporary path;only the BVSE122k archive was newly acquired. Both source ZIPs are ignored by Git while their SHA256 values,URLs,processed CSVs,source registries and scientific supplements remain reviewable. No commit or push was made.

Independent interfaces:

```sh
.venv/bin/python results/ml/Checkpoint21/XGBoost/predictor_interface.py --task A --request results/ml/Checkpoint21/Tests/inference_request_A.json
.venv/bin/python results/ml/Checkpoint21/IonPath_ALIGNN/predictor_interface.py --task A --request results/ml/Checkpoint21/Tests/inference_request_A.json
```

Both require independently available ordered endpoints and an explicit mover. B/C also require a specified periodic edge;C requires a separately calculated corresponding BVSE range with explicit eV units. They reject target energies/forces/path images. Outputs are developmental estimates in eV,not calibrated uncertainty or material recommendations.

Frozen original protocols and v1results are preserved. Prefer classical `fit_lineage_v2.csv`/`training_partitions_v2.json`,corrected C top-removal v2,and the separately documented radius-v2 sensitivity. Failed initial integrity checks remain available with their corrections;they are not hidden.
''')
    ablation_file=OUT/'IonPath_ALIGNN/GraphInputAblation/model_comparison.csv'
    if ablation_file.exists():
        extra="\n## Post-hoc graph-input control\n\n"+table(pd.read_csv(ablation_file),['task','model_id','mae_eV','group_balanced_mae_eV','r2'])+"\n\nZeroing all graph-PC inputs while retaining the same gated head and physical branch changes B MAE from0.3191 to0.3292eV and C from0.2561 to0.2616eV. These modest differences diagnose incremental representation value;the hypothesis was generated after main results and reuses outer tests. It is not an independent confirmation or a model-selection result. The frozen main artifacts remain unchanged.\n"
        write('IonPath_ALIGNN/error_analysis.md',(OUT/'IonPath_ALIGNN/error_analysis.md').read_text()+extra)
    log('results_consolidated',actual_elapsed_wall_hours=hours,no_commit_push=True);print('Consolidated',len(compare),'classical,',len(neural),'neural,',len(hybrid),'cooperative metric rows')

if __name__=='__main__':main()
