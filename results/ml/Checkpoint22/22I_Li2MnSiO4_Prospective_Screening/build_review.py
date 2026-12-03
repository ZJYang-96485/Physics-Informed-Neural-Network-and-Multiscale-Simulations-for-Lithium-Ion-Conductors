"""Ten concise reports, UIUC figures, and a read-only executed review notebook."""
import sys,os,json,argparse
import numpy as np,pandas as pd
from cp22i_common import *
environment()
sys.path.insert(0,str(ROOT))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import nbformat as nbf
NAVY='#13294B';ORANGE='#E84A27';GREY='#707372'
LABELS={'CP22I_P08':'0 → 8','CP22I_P16':'0 → 16','CP22I_P18':'0 → 18','CP22I_P25':'0 → 25'}
ORDER=list(LABELS)
def csv(name):return pd.read_csv(OUT/name)
def mdtable(frame):return frame.to_markdown(index=False,floatfmt='.4f')
def report(name,title,text):(OUT/f'Checkpoint22I_{name}.md').write_text('# Checkpoint 22I — '+title+'\n\n'+text.strip()+'\n')
def savefig(fig,name,caption):
    (OUT/'figures').mkdir(exist_ok=True)
    bounds=None if name=='CP22I_02_candidate_endpoint_geometries' else 'tight'
    for ext in ['png','svg']:fig.savefig(OUT/'figures'/f'{name}.{ext}',dpi=300,bbox_inches=bounds,facecolor='white')
    plt.close(fig);(OUT/'figures'/f'{name}_caption.md').write_text(caption+'\n')

def figures():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':NAVY,'axes.labelcolor':NAVY,
      'axes.titlecolor':NAVY,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
    known=csv('known_path_OOF_per_seed.csv');fig,axes=plt.subplots(1,2,figsize=(10,4.1),layout='constrained')
    for ax,rid,title in zip(axes,KNOWN,['Li 3 → 5: one held-out parent','Li 4 → 6: same held-out parent']):
        subset=known[known.source_record_id.eq(rid)];actual=subset.actual_eV.iloc[0]
        for i,(model,color) in enumerate([('XGB_selected',NAVY),('AIGINN_selected',ORANGE),('GP',GREY)]):
            values=subset[subset.model_id.eq(model)].prediction_eV
            ax.scatter(np.repeat(i,len(values))+np.linspace(-.07,.07,len(values)),values,c=color,s=38,zorder=3)
            ax.plot([i-.18,i+.18],[values.mean()]*2,c=color,lw=2.5)
        ax.axhline(actual,c='black',ls='--',lw=1.2,label=f'Archived DFT range: {actual:.3f} eV')
        ax.set(xticks=[0,1,2],xticklabels=['XGBoost','AIGINN','GP'],ylabel='DFT profile range (eV)',title=title,ylim=(.40,.81))
        ax.legend(frameon=False,fontsize=9,loc='upper left');ax.grid(axis='y',alpha=.15)
    savefig(fig,'CP22I_01_known_parent_OOF',
      'Saved Task B outer-fold-2 predictions only. Dots show three seeds; horizontal colored marks show their means; dashed lines are the archived DFT sampled-profile ranges verified against CP22F. The GP is an existing comparator. Two paths in one parent do not establish broad generalization. Their labels do not calibrate the candidates. Source: known_path_OOF_per_seed.csv and known_path_OOF_summary.csv.')
    # Draw source-only local atomic geometry, not a surrogate transition state.
    from pymatgen.core import Structure
    from src.transport.checkpoint18_geometry import certified_batch_image_search
    full=Structure.from_dict(js(G/'structures/mp559240_pristine128_unrelaxed.json'))
    manifest=csv('endpoint_manifest.csv').set_index('candidate_id')
    cross=csv('periodic_edge_crosswalk.csv').set_index('candidate_id')
    # 3-D labels need explicit margins; constrained_layout cannot reliably
    # account for their rotated extents across adjacent rows.
    fig=plt.figure(figsize=(11.5,10.0))
    fig.subplots_adjust(left=.05,right=.92,bottom=.12,top=.94,wspace=.30,hspace=.38)
    for panel,cid in enumerate(ORDER,1):
        ax=fig.add_subplot(2,2,panel,projection='3d');target=int(manifest.loc[cid,'vacancy_final_site'])
        shift=np.array(json.loads(cross.loc[cid,'canonical_supercell_image']))
        start=full.cart_coords[0];end=full.cart_coords[target]+shift@full.lattice.matrix;mid=(start+end)/2
        vectors,_,proof=certified_batch_image_search(full.lattice.matrix,(full.cart_coords-mid)@np.linalg.inv(full.lattice.matrix));assert proof['certified_complete']
        norm=np.linalg.norm(vectors,axis=1);symbols=np.array([s.specie.symbol for s in full])
        for element,color,size in [('O',ORANGE,28),('Mn',NAVY,46),('Si',GREY,35),('Li','#a7a9ac',18)]:
            selected=(symbols==element)&(norm<3.5);selected[[0,target]]=False
            points=vectors[selected];ax.scatter(*points.T,c=color,s=size,alpha=.65,depthshade=False,label=element)
        x,y=start-mid,end-mid
        ax.plot(*np.array([x,y]).T,c=NAVY,ls='--',lw=1)
        ax.scatter(*x,s=100,facecolors='white',edgecolors=NAVY,lw=2,depthshade=False)
        ax.scatter(*y,s=100,facecolors='white',edgecolors=ORANGE,lw=2,depthshade=False)
        ax.quiver(*y,*(x-y),color=NAVY,arrow_length_ratio=.12,linewidth=1.6)
        ax.text(*x,'  vac. IS',fontsize=9);ax.text(*y,'  vac. FS',fontsize=9)
        ax.set(xlabel='Cartesian x (Å)',ylabel='Cartesian y (Å)',zlabel='Cartesian z (Å)',
            title=f'{chr(64+panel)}   {LABELS[cid]}   |edge| = {manifest.loc[cid,"edge_length_A"]:.3f} Å')
        ax.set(xlim=(-3.6,3.6),ylim=(-3.6,3.6),zlim=(-3.6,3.6),xticks=[-3,0,3],yticks=[-3,0,3],zticks=[-3,0,3])
        for axis in [ax.xaxis,ax.yaxis,ax.zaxis]:axis.label.set_size(9)
        ax.set_box_aspect([1,1,1]);ax.view_init(elev=22,azim=-58)
        ax.tick_params(labelsize=8,pad=0)
        if panel==1:ax.legend(loc='upper left',fontsize=8,frameon=False,ncols=2)
    savefig(fig,'CP22I_02_candidate_endpoint_geometries',
      'Local unrelaxed MP-derived parent geometry within 3.5 Å of each edge midpoint, using certified periodic images. Open markers denote alternative initial/final vacancy sites; the arrow shows the opposite one-Li displacement. The dashed segment only identifies the edge: it is not an IDPP path, DFT pathway or transition-state structure. Both endpoint configurations contain 127 atoms and 31 Li; no simultaneous two-vacancy state is implied by the overlay. For 0→18, parent image (1,0,0) is already embedded in supercell site 18, so the verified supercell image is (0,0,0). Source: endpoint requests, CP22G parent cell, and periodic_edge_crosswalk.csv.')
    d=csv('feature_domain_comparison.csv')
    choices=['feat_mobile_ion_density_1e22_cm3','feat_volume_per_atom_A3','cp19_host_Z_mean','sym_site_voronoi_A3',
       'segment_covalent_clearance_A','edge_length_A','sym_face_effective_CN','sym_anion_Q4','e21_midpoint_H1_persistence_max_A']
    names=['Li number density','Volume / atom','Host mean Z','Endpoint Voronoi mean','Segment covalent clearance','Specified edge length',
        'Endpoint effective CN','Endpoint anion Q4','Midpoint H1 persistence']
    values=d.pivot(index='feature',columns='candidate_id',values='robust_deviation').loc[choices,ORDER]
    fig,axes=plt.subplots(1,2,figsize=(11.5,5.7),gridspec_kw={'width_ratios':[1.15,1]},layout='constrained')
    cmap=LinearSegmentedColormap.from_list('Illinois',[ORANGE,'#ffffff',NAVY])
    im=axes[0].imshow(values.to_numpy(),cmap=cmap,vmin=-2,vmax=2,aspect='auto')
    axes[0].set_xticks(np.arange(4),[LABELS[c] for c in ORDER]);axes[0].set_yticks(np.arange(len(names)),names,fontsize=9)
    axes[0].set_title('A   Training-scaled physical descriptors')
    for i in range(len(names)):
        for j in range(4):
            value=0. if abs(values.iloc[i,j])<.005 else values.iloc[i,j]
            axes[0].text(j,i,f'{value:.2f}',ha='center',va='center',fontsize=9,color='black')
    fig.colorbar(im,ax=axes[0],label='(candidate − training median) / IQR*',shrink=.7)
    xgb=csv('XGB_multivariate_domain.csv').groupby('candidate_id').ratio_to_q95.max().reindex(ORDER)
    neural=csv('AIGINN_latent_domain_comparison.csv');neural=neural[neural.space.eq('saved_readout_penultimate')].groupby('candidate_id').ratio_to_q95.max().reindex(ORDER)
    x=np.arange(4);axes[1].barh(x-.17,xgb,height=.3,color=NAVY,label='XGBoost inputs')
    axes[1].barh(x+.17,neural,height=.3,color=ORANGE,label='AIGINN latent (max seed)')
    axes[1].axvline(1,c=GREY,ls='--',label='Training q95')
    axes[1].set_yticks(x,[LABELS[c] for c in ORDER]);axes[1].invert_yaxis()
    axes[1].set(xlabel='Nearest-training distance / resampled q95',xlim=(0,1.12),title='B   Training-domain distance')
    axes[1].legend(frameon=False,fontsize=8,loc='upper right')
    savefig(fig,'CP22I_03_input_and_latent_domains',
      'Left: nine interpretable examples from all 27 audited required physical features; *SD fallback applies when the training IQR is zero, and constants are checked separately. Right: nearest-training distances scaled by a training-only group-resampling q95 threshold; each query group is excluded from its reference set. AIGINN shows the maximum penultimate-space ratio across three seeds. All candidates are within these numerical envelopes, but the envelopes do not qualify unrelaxed defect basins or predict accuracy. Source: feature_domain_comparison.csv, XGB_multivariate_domain.csv, AIGINN_latent_domain_comparison.csv and domain_policy_v1.json.')
    s=csv('prospective_prediction_summary.csv');raw=csv('prospective_predictions_per_seed.csv')
    fig,ax=plt.subplots(figsize=(9.6,4.7),layout='constrained');x=np.arange(4)
    for family,color,offset in [('XGBoost',NAVY,-.12),('AIGINN',ORANGE,.12)]:
        g=s[s.family.eq(family)].set_index('candidate_id').loc[ORDER]
        ax.errorbar(x+offset,g.mean_prediction_eV,yerr=g.seed_SD_eV,fmt='o',capsize=4,color=color,label=family,lw=1.5)
        for i,cid in enumerate(ORDER):
            v=raw[raw.family.eq(family)&raw.candidate_id.eq(cid)].prediction_eV
            ax.scatter(np.repeat(i+offset,len(v))+np.linspace(-.035,.035,len(v)),v,s=17,c=color,alpha=.5)
    ax.set(xticks=x,xticklabels=[LABELS[c] for c in ORDER],ylabel='Predicted DFT profile range (eV)',
        title='Parent-held-out prospective screening — unrelaxed endpoints',ylim=(0,1.45))
    ax.legend(frameon=False);ax.grid(axis='y',alpha=.15)
    savefig(fig,'CP22I_04_prospective_predictions',
      'Task B predictions from the three original fold-2 models, with the complete parent group excluded from migration-target fitting. Large points show three-seed means; error bars show sample seed standard deviations (ddof=1), and small points show individual seeds. These are stability diagnostics, not confidence intervals. All outputs are conditional on unrelaxed MP-derived endpoints. A profile range is not automatically a forward/reverse barrier, rate, diffusivity or mobility. Source: prospective_predictions_per_seed.csv and prospective_prediction_summary.csv.')
    n=csv('network_acquisition_value.csv');fig,axes=plt.subplots(1,2,figsize=(10.5,4.4),layout='constrained')
    for ax,scope,title,color,baseline_rank in [(axes[0],'exact_archived_only','A   Four exact archived directed events',NAVY,0),
        (axes[1],'archived_orbits_geometry_only','B   96 ideal archived-orbit geometric events',ORANGE,2)]:
        g=n[n.reference_scope.eq(scope)].set_index('candidate_id').loc[ORDER]
        ax.bar(np.arange(4),g.after_winding_rank,color=color,width=.6)
        ax.axhline(baseline_rank,c=GREY,ls='--',label=f'Baseline rank = {baseline_rank}')
        ax.set(xticks=np.arange(4),xticklabels=[LABELS[c] for c in ORDER],ylabel='Maximum periodic component winding rank',
            title=title,ylim=(0,3.45),yticks=[0,1,2,3]);ax.legend(frameon=False,fontsize=9,loc='upper left')
    savefig(fig,'CP22I_05_geometric_acquisition_value',
      'Geometric sensitivity when each missing symmetry-expanded orbit is added to two different baselines. The literal exact-reference baseline has rank 0; expanding the two archived geometric orbits gives rank 2. Only 0→25 raises the latter to rank 3 and joins its two components. No geometric expansion transfers barriers, rates, magnetism, polaron states or phonons. Acquisition priorities therefore depend on which orbit-equivalence hypothesis will later be validated. This is not a complete kinetic network or mobility result. Source: network_acquisition_value.csv and DFT_acquisition_priority_queue.csv.')

def reports():
    s=csv('prospective_prediction_summary.csv');oof=csv('known_path_OOF_summary.csv');queue=csv('DFT_acquisition_priority_queue.csv')
    compact=s[['candidate_id','family','mean_prediction_eV','seed_SD_eV','minimum_eV','maximum_eV']]
    lineage=csv('fold_model_lineage_verification.csv');cross=csv('periodic_edge_crosswalk.csv')
    disagreement=csv('model_disagreement.csv');domain=csv('XGB_multivariate_domain.csv')
    report('Executive_Report','Four source-only paths screened with parent-held-out models',f'''
**CONDITIONAL — all four paths can be represented and numerically screened; none is qualified as a physical activation barrier or mobility prediction.** The original fold-2 XGBoost and AIGINN models were reused without training. All 27 required physical inputs are complete, and all registered nearest-neighbor domain comparisons fall inside their training-only q95 envelopes. The endpoints remain unrelaxed MP-derived vacancy proposals, which is a material provenance difference from the source DFT-workflow endpoints.

{mdtable(compact)}

The short 0→8 path has the lowest predicted range in both models. The three longer paths show about 0.23–0.24 eV cross-model disagreement. Three seeds do not provide calibrated uncertainty. On the two existing parent-held-out paths, XGBoost's mean predictions err by about 0.019 and 0.242 eV, and AIGINN's by 0.032 and 0.138 eV. That uneven candidate-specific record limits confidence in precise ordering; two paths from one parent cannot establish broad generalization.

The 0→18 mapping was explicitly clarified by the user: parent edge 0→4 with image (1,0,0) maps to supercell edge 0→18 with image (0,0,0), length 4.463038 Å. An additional supercell translation would give 13.147476 Å and is excluded. Both conventions and the clarification are preserved in the [crosswalk](periodic_edge_crosswalk.csv) and [resolution](path_image_resolution.json).

Prediction order is **0→8, 0→25, 0→18, 0→16**, with the two 4.463 Å paths effectively near-tied. DFT information value differs: the frozen exact-reference policy places 0→18/0→16 first as a shared topology tier, then 0→25, then 0→8. Under ideal archived-orbit expansion, 0→25 instead ranks first because it closes the third geometric winding direction. This assumption-sensitive queue is not an accepted kinetic network.

Read the [executed review notebook](Checkpoint22I_Review.ipynb), [domain audit](Checkpoint22I_Model_Domain_Applicability.md), [acquisition assessment](Checkpoint22I_DFT_Acquisition_Priorities.md), [verification](verification_tests.json) and [execution record](execution_summary.json). CP17–22H and HEAD are preserved; no fit, download, installation, physical simulation, commit or push occurs. QE/WSL qualification and separate authorization still precede any physical benchmark. Stop for review.
''')
    report('Parent_Heldout_Validation','Saved fold-2 lineage and two-path OOF evidence',f'''
The actual starting HEAD is `5dd535798a9b429f09443a3477205154c358e88d`, with a clean working tree. A fresh [preservation baseline](preservation_baseline.json) covers prior tracked and inherited source artifacts, including ignored CP22H UPFs. No old checkpoint main is executed.

{mdtable(lineage[['seed','training_records','training_groups','XGB_recipe','AIGINN_selected_kind','parent_excluded','saved_transform_statistics_verified']])}

All three jobs use 1,325 training records in 661 original parent-equivalence groups and exclude `parent_equivalence_6e1cd91494b2`. Its two records belong to outer fold 2. Saved XGBoost training IDs, all neural fitting/PCA/epoch-selection IDs, classical partitions, inner-OOF selection records and exported group lists were checked. Saved medians, graph-scaler means, physical means and float32-appropriate PCA orthogonality were independently verified without fitting transforms. Three saved XGBoost and neural adapter outputs were replayed on the two archived records using cached features/embeddings; see [reproduction](saved_OOF_prediction_reproduction.csv).

{mdtable(oof)}

The archived targets are verified directly against CP22F's [reference verification](../22F_Provenance_and_Cathode_Qualification/pilot_existing_reference_verification.csv). Per-seed errors and signed biases remain in [raw OOF rows](known_path_OOF_per_seed.csv). MAE here is the mean of the three seed absolute errors for a particular path; absolute error of the seed mean is reported separately. GP results are retained as an existing comparator, not a new fit or candidate model.

Neither archived label calibrates, selects or corrects a candidate prediction. The lower-range path is predicted fairly closely, while all models underestimate the higher-range path. These records cannot establish external validation or broad generalization. Parent exclusion applies to migration-target fitting: possible parent-crystal exposure in the original bulk ALIGNN pretraining corpus is not ruled out. All-data inference refits are explicitly excluded.
''')
    report('Path_Input_Qualification','Exact periodic edges and independent endpoint proposals',f'''
All four canonical requests reuse CP18's parent-derived endpoint proposals, its IDPP-only unchanged endpoints, and CP22G's exact 128-site supercell identity mapping. Only first/last XYZ blocks are parsed; intermediate IDPP/linear images never enter a feature or graph. No target DFT path, saddle, force or energy enters an input.

{mdtable(cross[['candidate_id','CP18_parent_target','CP18_parent_image','target_supercell_site','canonical_supercell_image','canonical_edge_length_A','mapping_qualified']])}

For 0→18 the explicit user clarification resolves mixed basis notation; the literal 13.147 Å double-translation is preserved as an excluded comparison, not silently replaced. The exact mappings for the other three paths are unchanged. These are vacancy directions 0→target. To preserve CP18 atom identities/order, its endpoints are exchanged, so the single moving Li travels in the opposite direction. The [atom registry](endpoint_atom_identity_registry.csv) records each identity and occupied endpoint site.

Each pair has one common cell, identical species order, 127 atoms, composition Li31Mn16Si16O64, exactly 31 Li atoms, one moving Li, no coincident atoms and a certified periodic displacement. The [endpoint manifest](endpoint_manifest.csv) preserves hashes and source references; [requests](endpoint_requests/) are source-only configurations. An independently available geometric endpoint is not an independently relaxed stable minimum.

The four finite-source-cell symmetry orbits were regenerated using the original full-species 0.01 Å symmetry convention, checked against all 320 explicit 4.5 Å graph events, and found disjoint from the archived/reverse/symmetry-expanded known orbits. The complete Task B population has only the two specified mp-559240 records, both excluded from every fold-2 fit. Orbit counts are geometric, with 32/64/64/64 directed events; no rate or spectrum equivalence is accepted. See [overlap audit](parent_path_overlap_audit.csv) and [expanded edges](candidate_symmetry_expanded_edges.csv).
''')
    report('Model_Domain_Applicability','Training-only feature and latent support',f'''
The [domain policy](domain_policy_v1.json) was frozen before prospective predictions. Training-only min/max, nine quantiles, medians, IQRs, missingness and standardized deviations are reported for every required feature in [the feature comparison](feature_domain_comparison.csv). All four have zero missing required values and zero feature-range exceedances. Training Pearson/Spearman correlations with |r|≥0.9 are retained in [the correlation diagnostic](training_feature_correlations.csv); no features or weights are changed.

Nearest-neighbor distances use Euclidean RMS after fold-training median/IQR scaling, with SD fallback for zero IQR and a separate constant-feature check. Thirty deterministic group resamples use 80% of training groups as references and the disjoint remainder as queries. Distances receive equal query-group and repeat weight; q95/q99 thresholds never use the held-out parent or its targets. Scaling stays fixed from all outer-training inputs, so this is a support diagnostic rather than a cross-validation accuracy score. Exact per-repeat diagnostics are [retained](training_group_domain_resampling.csv).

{mdtable(domain[['candidate_id','seed','distance','training_group_q95','ratio_to_q95','domain_status']])}

The [AIGINN comparison](AIGINN_latent_domain_comparison.csv) separately audits 256-dimensional global means/differences, moving-ion local means/differences, saved fold-specific graph-PC plus physical representations, and saved readout penultimate activations. [Coordinate distributions](AIGINN_embedding_coordinate_domain.csv) preserve training quantiles and each candidate's 1,024 embedding values; [block summaries](AIGINN_embedding_distribution_summary.csv) quantify global/local support. No new latent model is fitted. All multivariate comparisons lie within the registered numerical q95 envelope. Different seeds share the original frozen backbone/PCA and have different saved readout activations; their changes are recorded rather than called independent structural evidence. [Pairwise representation differences](candidate_representation_separability.csv) show why near-identical global endpoints do not alone identify the periodic path.

[Structural comparisons](structural_domain_comparison.csv) quantify atom count, cell volume, mobile-ion concentration, volume per atom and endpoint coordination from 2,650 actual training endpoint records. All eight candidate endpoints are unrelaxed parent-derived configurations; the training inputs are source DFT-workflow endpoints. Independent defect-basin/force/magnetic acceptance is not established for all training records and is not inferred. Zero matched endpoint-preparation protocols or accepted candidate basins are available. No hypothetical relaxation displacement or energy correction is manufactured. See [provenance comparison](endpoint_provenance_comparison.json).

Therefore every model/candidate is **conditional screening only**, even with complete features and numerical support. The envelopes do not exclude finer chemical/protocol shifts or guarantee error bounds. Required-input or structural failures would be no-go; none is hidden by imputation. No relaxation mismatch is cured by a successful software call.
''')
    for family in ['XGBoost','AIGINN']:
        explanation=('The selected original depth-3 tree models use 26 saved symmetric/compositional/geometric inputs, including nominal Li density, volume per atom, host statistics/fractions, local coordination, Voronoi, segment clearance and persistent-topology proxies. The exact adapter and saved feature names are retained; no new feature, imputation or tuning is introduced.' if family=='XGBoost' else
         'AIGINN here is the existing IonPath-ALIGNN frozen bulk encoder with its fold-selected Path_MLP readout: 32 saved graph PCs plus edge length, minimum-image length and segment covalent clearance. The saved head has not been retrained, and the original ALIGNN backbone is frozen. CP22D encode_request, physical_frame and predict_features are reused. The byte-identical encoder helper is relocated only so its runtime caches stay inside CP22I; no previous code or model is edited.')
        report(f'{family}_Predictions',f'{family} Task B prospective screening',f'''
{explanation}

{mdtable(compact[compact.family.eq(family)])}

These are direct original-DFT sampled-profile energy-range predictions in eV, from seeds 22041/22042/22043 of outer fold 2. Exact weights and source IDs are in [lineage verification](fold_model_lineage_verification.csv); all [per-seed predictions](prospective_predictions_per_seed.csv) are retained. Sample SD uses ddof=1. Negative values would remain unmodified and be flagged as model failures; none occurred. There is no post-hoc correction from the two known targets.

All four remain **conditional** because unrelaxed proposed defect endpoints differ from source DFT-workflow input provenance. The low-range ordering is exploratory; differences between 0→16 and 0→18 are much smaller than their seed spreads and known candidate-specific errors. No Task C or estimated/mismatched BVSE preconditioner is used. These outputs are not directional barriers, synthetic DFT labels, rates, diffusivities or mobility estimates. The model remains a research aid for acquisition, not a synthesis or stability certificate.
''')
    report('Model_Disagreement','Agreement, seed stability and known-path limitations',f'''
{mdtable(disagreement)}

The short path shows about 0.015 eV disagreement, while the longer paths show about 0.23–0.24 eV. This identifies a useful DFT-discrimination question between the existing representations, not a calibrated error estimate. All raw seed-paired differences remain in [the per-seed table](model_disagreement_per_seed.csv).

Seed ranges are compared with each model family's training-only selected-model inner-OOF median absolute error: about 0.185 eV for XGBoost and 0.199 eV for AIGINN. None crosses this prespecified heuristic flag. This does not demonstrate precision: only three stochastic fits share data, transforms and a frozen backbone. [Seed stability](prediction_seed_stability.csv) is not a confidence interval. The final [eligibility table](prediction_eligibility_registry.csv) retains provenance limits for every candidate.

The known 4→6 target is underestimated by approximately 0.242 eV in the XGBoost mean and 0.138 eV in the AIGINN mean, despite small seed spreads. Agreement on 0→8 therefore does not certify accuracy. [Distances to the two known input environments](candidate_to_known_environment_similarity.csv) use only cached physical/graph inputs, never their labels for threshold selection or correction. Broad transferability and relaxed-endpoint sensitivity remain unresolved.
''')
    report('DFT_Acquisition_Priorities','Prediction order and network information value are separate',f'''
Both models' ascending prediction order is 0→8, 0→25, 0→18, 0→16. The two 4.463 Å paths are effectively near-tied. This ordering describes predicted profile range only: low values do not establish accessible kinetics, and high values do not make a pathway unimportant.

{mdtable(queue[['candidate_id','DFT_acquisition_rank','rank_if_archived_orbits_expanded_geometrically','winding_rank_gain','orbit_coverage_winding_gain','added_orbit_directed_events','absolute_model_disagreement_eV']])}

The primary queue follows the frozen policy: add each entire missing geometric orbit to the four literal exact archived directed events, prioritize winding-rank gain, component reduction and multiplicity, then use disagreement as a heuristic tie-break. Under that convention, 0→18/0→16 share the highest network tier; their unique numerical order rests on only about 0.001 eV difference in disagreement and should not be treated as scientifically resolved. The 0→25 path follows; 0→8 has no winding-rank gain. Every pair still needs independent endpoints and the same electronic qualification.

**The first choice depends materially on the network hypothesis.** If the two archived *geometric* orbits are expanded to 96 ideal events, their baseline has rank 2 and two components. Only 0→25 links those components and adds the third winding direction, so it becomes the leading missing network-closure question. This alternative rank is explicitly supplied, not substituted after observing a low prediction. Full orbit expansion for a new candidate in the primary queue is itself only an ideal-geometry hypothesis; retaining literal known events makes that queue intentionally conservative about existing coverage, not a proof of optimal acquisition utility.

For senior-design planning: use the shared 0→16/0→18 tier to investigate the exact-reference graph and model disagreement; use 0→25 first if the intended next question is closure beyond the ideal planar archived-orbit graph. Do not call either ranking an optimized kinetic network. The choice cannot be resolved by the present scalar predictions. Pair/magnetic/polaron symmetry splitting and event completeness must be assessed after accepted relaxation.

All four have 127 atoms and the same conditional 781-electron count under the CP22H proposed PP set. Actual relative timing, VRAM fit and convergence are unknown; no feasible-runtime ranking is invented. The actual next physical prerequisite remains CP22H environment/build review and a separately approved bounded 32-atom benchmark, followed by independent 127-atom vacancy endpoints. No calculation is launched here.
''')
    report('Ionic_Mobility_Implications','What screening contributes to the multiscale workflow',r'''
The present target is the sampled-profile range,

$$E_{\mathrm{range}}=\max_i E_i-\min_i E_i.$$

Directional barriers instead require a common accepted saddle and independently stable endpoints:

$$E_a^{i\to j}=E^\ddagger-E_i,\qquad E_a^{j\to i}=E^\ddagger-E_j.$$

A profile range does not supply either direction, endpoint free-energy difference or prefactor. Do not exponentiate these outputs into rates or convert them to diffusion, conductivity or mobility.

The retained physical hierarchy is: predicted profile-range screening → approved DFT electronic protocol → independent stable defect endpoints → directional NEB → forward/reverse activation barriers → compatible phonon-derived prefactors → detailed balance → sufficiently complete migration network → KMC → collective charge diffusion and mobility. CP22I supports only the first step. Four missing geometric orbits do not establish a complete kinetic network or a finite-temperature magnetic/polaron ensemble.

No matched Li2MnSiO4 particle/electrode microstructure is verified. Future particle linkage needs exact phase, composition/SOC, vacancy/charge/magnetic state, temperature and specimen correspondence; measured particle dimensions/morphology; registered grain orientations and boundaries; phase fractions; surface/interface kinetics; and independent transport validation. Electrode linkage further needs matched 3D active-material/CBD/pore geometry, saturation/electrolyte properties, representative through-thickness sampling and validation of effective transport. Atomic coordination is distinct from grain structure. NLR NMC532 or unmatched NMC811 images are not assigned to this candidate.

Synthesis feasibility, finite-SOC phase stability, environmental stability and practical electrochemical performance remain separate evidence requirements. Neither high/low profile range nor nominal vacancy fraction certifies synthesizability. All simulation stages remain pending qualification and explicit authorization.
''')
    report('Go_NoGo_Decision','Conditional screening; physical execution remains no-go',r'''
| Question | Decision |
|---|---|
| Four exact pathway mappings resolved? | Yes; user-approved parent/supercell convention documented for 0→18. |
| Same ordered 127-atom single-vacancy inputs? | Yes; source-only unrelaxed endpoints and opposite Li/vacancy displacements verified. |
| Parent-held-out model lineage? | Yes for migration-target fitting; bulk-pretraining structural exposure not excluded. |
| Required features and frozen graph encoding? | Complete for all four; no imputation or replacement. |
| Numerical training-domain support? | All registered distances inside training-only q95 envelopes; not an accuracy guarantee. |
| Exploratory predictions? | Conditional only: 24 original fold-model outputs, no clipping, no negative outputs. |
| Meaningful help for acquisition? | Relative range hypotheses and model disagreement are useful; network topology and its assumptions control information value. |
| Broad/external predictive validation? | No. Two archived paths in one known parent are insufficient. |
| Directional barriers, rates or mobility? | No-go from these scalar outputs. |
| Physical electronic/NEB/phonon execution? | No-go here. CP22H WSL/build evidence and subsequent explicit approval remain pending. |

The first missing DFT choice is assumption-sensitive: 0→18/0→16 form the top tier under literal exact-reference coverage; 0→25 leads under ideal archived-orbit closure. The notebook and queue preserve both cases. The two longer 4.463 Å candidates cannot be meaningfully separated by tiny mean/disagreement differences.

All earlier checkpoints and Git HEAD remain unchanged. No models were trained, backbone unfrozen, hyperparameters searched, BVSE borrowed, synthetic labels generated, unmatched microstructure merged, packages installed, or physical calculations/commits/pushes performed. [Execution](execution_summary.json), [tests](verification_tests.json), [preservation](preservation_verification.json) and [artifact hashes](artifact_provenance_manifest.csv) record the verification scope and incomplete physical evidence. Stop for review.
''')

def notebook():
    md=nbf.v4.new_markdown_cell;code=nbf.v4.new_code_cell
    cells=[md('''# Checkpoint 22I — Li₂MnSiO₄ prospective migration-path screening
**CONDITIONAL.** Reuse the three existing outer-fold-2 models, hold out the complete mp-559240 migration-target parent group, and screen four source-only unrelaxed vacancy paths. No training or physical simulation.

This notebook documents all changes: preservation and model lineage; two-path OOF reconstruction; the explicitly clarified periodic-image convention; four ordered endpoint pairs; exact/reverse/symmetry overlap checks; original physical features and frozen ALIGNN encoding; training-only physical/latent envelopes; predictions and replay; seed/model disagreement; assumption-sensitive DFT priorities; provenance, runtime and scientific limits. CP17–22H remain unchanged.'''),
    code('''from pathlib import Path
import json
import pandas as pd
from IPython.display import display, Image, Markdown
P=Path.cwd()
def csv(n): return pd.read_csv(P/n)
def js(n): return json.loads((P/n).read_text())
def figure(n):
    display(Image(filename=str(P/'figures'/(n+'.png'))))
    display(Markdown((P/'figures'/(n+'_caption.md')).read_text()))
display(csv('fold_model_lineage_verification.csv')[['seed','training_records','training_groups','XGB_recipe','AIGINN_selected_kind','parent_excluded']])
assert csv('fold_model_lineage_verification.csv').parent_excluded.all()'''),
    md('''## Existing two-path assessment, not calibration
Only two paths in one parent are available. Saved OOF predictions are read directly; candidate labels do not exist. The known high-range path is underestimated even when seed spreads are small. Bulk ALIGNN pretraining may have encountered the parent crystal; migration-target fitting excludes its entire original parent group.'''),
    code('''display(csv('known_path_OOF_summary.csv'))
display(csv('saved_OOF_prediction_reproduction.csv'))
figure('CP22I_01_known_parent_OOF')'''),
    md('''## Exact source-only geometry
The user confirmed that parent-cell 0→4 image (1,0,0) means supercell 0→18 image (0,0,0), length 4.463 Å. Adding another supercell image gives 13.147 Å and is excluded. CP18 first/last endpoints are reversed to express vacancy 0→target, while the one Li moves oppositely. No intermediate IDPP/DFT path or target energy enters an input. All endpoints are unrelaxed geometric proposals, not accepted defect minima.'''),
    code('''display(csv('periodic_edge_crosswalk.csv')[['candidate_id','CP18_parent_target','CP18_parent_image','target_supercell_site','canonical_supercell_image','canonical_edge_length_A','literal_brief_edge_length_A','mapping_qualified']])
display(csv('endpoint_manifest.csv')[['candidate_id','atoms','Li_atoms','only_one_atom_moves','minimum_endpoint_separation_A','DFT_relaxed','directed_event_multiplicity']])
display(csv('parent_path_overlap_audit.csv'))
assert csv('endpoint_manifest.csv').mapping_qualified.all()
figure('CP22I_02_candidate_endpoint_geometries')'''),
    md('''## Input and AIGINN representation applicability
All 27 required physical inputs are complete. Quantiles, IQR deviations, correlations and structural provenance are audited without feature selection. Disjoint training-group resampling defines nearest-neighbor support thresholds. Global/local endpoint means/differences, saved graph-PC/physics vectors and saved readout activations are separate spaces. Numerical support does not repair the endpoint-preparation mismatch or establish error bounds.'''),
    code('''display(csv('feature_completeness.csv')[['candidate_id','required_features','missing_count']])
latent=csv('AIGINN_latent_domain_comparison.csv')
display(latent.groupby(['candidate_id','space']).agg(max_ratio_q95=('ratio_to_q95','max'),status=('domain_status','first')).reset_index())
display(js('endpoint_provenance_comparison.json'))
figure('CP22I_03_input_and_latent_domains')'''),
    md(r'''## Direct Task B predictions
$$E_{\mathrm{range}}=\max_i E_i-\min_i E_i.$$
This is not automatically a directional forward/reverse barrier. Three-seed SD and model disagreement are heuristic stability diagnostics, not confidence intervals. No Task C/BVSE substitution, post-hoc target correction or new model is used.'''),
    code('''display(csv('prospective_prediction_summary.csv')[['candidate_id','family','mean_prediction_eV','seed_SD_eV','minimum_eV','maximum_eV','prediction_rank_within_family']])
display(csv('model_disagreement.csv'))
display(csv('prediction_seed_stability.csv'))
display(csv('prediction_eligibility_registry.csv'))
figure('CP22I_04_prospective_predictions')'''),
    md('''## Acquisition is not low-energy selection
Prediction order agrees between the two models, but the 0→16/0→18 distinction is much smaller than seed spread and known errors. The frozen exact-reference acquisition policy places these two in the same top topology tier. Tiny disagreement differences only break the numerical tie. Under ideal archived-orbit coverage, 0→25 instead closes the third winding direction and joins components. Both ranking assumptions are exposed; neither transfers physical rates or proves complete kinetics.'''),
    code('''display(csv('DFT_acquisition_priority_queue.csv')[['candidate_id','DFT_acquisition_rank','rank_if_archived_orbits_expanded_geometrically','winding_rank_gain','orbit_coverage_winding_gain','absolute_model_disagreement_eV','acquisition_interpretation']])
figure('CP22I_05_geometric_acquisition_value')'''),
    md('''## Physical hierarchy and remaining evidence
Screened profile range → approved electronic protocol → independent stable endpoints → directional NEB → forward/reverse activation barriers → phonon prefactors → detailed balance → complete event network → KMC → collective charge diffusion/mobility. This checkpoint supports the first step only.

No matched Li₂MnSiO₄ particle/electrode microstructure is verified. Future extension requires phase/SOC/T/specimen correspondence, particle geometry, grain orientations/boundaries, interfaces, registered active/CBD/pore phases and independent transport validation. Atomic coordination is not particle grain structure. No NMC532/NMC811 image transfer, synthesis certification or mobility inference occurs.

The original frozen graph encoder and exact readout/tree weights are preserved. First feature extraction succeeded, but sandbox denial of child-process enumeration prevented that attempt's memory monitor; the corrected repeat records runner RSS and separate maximum child RSS, without claiming total memory capacity. Preparation also resolved saved-median dictionary and float32 audit conventions; source/model values were unchanged. Read the final reports, manifests and tests for scope and actual work time. Stop for review; WSL/QE qualification and explicit later approval are still required.'''),
    code('''display(js('inference_execution.json'))
display(js('feature_extraction_execution.json'))
display(js('domain_audit_summary.json'))
assert js('screening_scientific_summary.json')['status']=='CONDITIONAL'
assert not js('screening_scientific_summary.json')['physical_execution_authorized']
assert csv('saved_OOF_prediction_reproduction.csv').passed.all()
print('Review complete: no model fitting or physical simulation.')''')]
    nb=nbf.v4.new_notebook(cells=cells,metadata={'kernelspec':{'name':'python3','display_name':'Python 3 (review only)','language':'python'},
        'language_info':{'name':'python','version':sys.version.split()[0]},'checkpoint':'22I','model_training':False,'physical_simulation':False})
    nbf.write(nb,OUT/'Checkpoint22I_Review.ipynb')

def execute():
    from nbclient import NotebookClient
    from jupyter_client import KernelManager
    (OUT/'runtime').mkdir(exist_ok=True);os.chdir(OUT)
    km=KernelManager(kernel_name='python3',transport='ipc',cache_ports=False,ip='runtime/k',connection_file=str(OUT/'runtime/kernel.json'))
    km.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}']
    nb=nbf.read(OUT/'Checkpoint22I_Review.ipynb',as_version=4);start=now()
    try:
        NotebookClient(nb,timeout=120,resources={'metadata':{'path':str(OUT)}},km=km).execute(env=dict(os.environ,OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1'))
        nbf.write(nb,OUT/'Checkpoint22I_Review.ipynb')
        dump('notebook_execution.json',dict(started_UTC=start,finished_UTC=now(),executed=True,
            code_cells=sum(c.cell_type=='code' for c in nb.cells),errors=0,transport='IPC',model_fits=0,physical_calculations=0))
    finally:
        if km.has_kernel:km.shutdown_kernel(now=True)
def main():
    p=argparse.ArgumentParser();p.add_argument('--execute',action='store_true');args=p.parse_args()
    if args.execute:execute()
    else:figures();reports();notebook()
if __name__=='__main__':main()
