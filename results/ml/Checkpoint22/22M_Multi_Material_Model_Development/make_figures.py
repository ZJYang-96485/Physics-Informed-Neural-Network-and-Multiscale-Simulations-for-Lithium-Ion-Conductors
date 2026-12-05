"""Original UIUC research figures: 300-DPI PNG, vector PDF/SVG, source captions."""
import textwrap
import numpy as np,pandas as pd
from common import *
environment()
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,FancyArrowPatch
from matplotlib.colors import ListedColormap,LinearSegmentedColormap
from scipy.stats import spearmanr
NAVY='#13294B';ORANGE='#E84A27';GREY='#707372';BLUE='#5B8DB8';PALE='#e4e7eb'
COLORS={'XGBoost':NAVY,'GP':BLUE,'AIGINN':ORANGE,'Median':GREY,'Ridge':'#9d7664','Historical_fixed_GP':'#665b91'}
UIUC_MAP=LinearSegmentedColormap.from_list('UIUC_density',['#f1f3f6','#a5b5c8',NAVY])
TITLES={'P_structural':'Structural inputs','P_BVSE_aux':'Original BVSE added','P_delta':'Paired BVSE correction'}
def csv(n):return pd.read_csv(OUT/n)
def short_feature(s):
    names={'sym_site_voronoi_A3':'Endpoint Voronoi mean','segment_covalent_clearance_A':'Segment covalent clearance','edge_length_A':'Specified hop length',
        'robust_hop_length_A':'Minimum-image distance','voro_min3_A3':'Minimum geometric Voronoi volume','voro_max3_A3':'Maximum geometric Voronoi volume',
        'BVSE_input_eV':'Original paired BVSE range','cp19_host_Z_mean':'Host mean atomic number','feat_mobile_ion_density_1e22_cm3':'Nominal Li density',
        'e21_midpoint_H1_persistence_max_A':'Geometric-midpoint H1 persistence','sym_face_effective_CN':'Endpoint effective coordination'}
    return names.get(s,s.replace('e21_midpoint_','Midpoint ').replace('cp19_','').replace('feat_','').replace('_',' '))
def work():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'text.color':NAVY,
        'axes.labelcolor':NAVY,'axes.titlecolor':NAVY,'legend.frameon':False,'svg.fonttype':'none','pdf.fonttype':42,'axes.titlesize':13})
    plans=csv('figure_planning_matrix_initial.csv');manifest=[];provenance=[]
    def save(fig,number,caption,interpretation,sources,model='none',concept=False):
        row=plans[plans.figure_id.astype(int).eq(number)].iloc[0];folder=OUT/'figures'/row.folder;folder.mkdir(parents=True,exist_ok=True)
        stem=f'CP22M_{number:02d}';files=[]
        for fmt in ['png','pdf','svg']:
            path=folder/(stem+'.'+fmt);fig.savefig(path,dpi=300,facecolor='white',bbox_inches='tight');files.append(str(path.relative_to(OUT)))
        plt.close(fig)
        cap=folder/(stem+'_caption.md');cap.write_text(f'**{row.title}.** {caption}\n\n{interpretation}\n\nSources: '+', '.join(sources)+f'. Model version: {model}.\n')
        manifest.append(dict(figure_id=number,title=row.title,folder=row.folder,PNG=files[0],PDF=files[1],SVG=files[2],caption=str(cap.relative_to(OUT)),
            generation_script='make_figures.py',data_sources=';'.join(sources),literature_basis=row.literature_basis,model_version=model,
            conceptual_schematic=concept,status='generated; final export and visual checks recorded in figure_review.json',DPI=300))
        for source in sources:
            path=Path(source);path=ROOT/path if source.startswith('results/') else OUT/path
            if path.is_file():provenance.append(dict(figure_id=number,source_file=str(path.relative_to(ROOT)),sha256=sha(path)))
    # 01 Portfolio: all fifteen remain visible; source records do not imply query readiness.
    s=pd.read_csv(L/'fifteen_material_shortlist.csv').set_index('candidate_id');av=csv('candidate_model_availability.csv').set_index('candidate_id');ids=s.index.tolist()
    values=np.c_[s.source_name_DFT_paths,s.LiTraj_DFT_paths,s.exact_original_DFT_BVSE_pairs,av.loc[ids].new_model_predicted_paths,s.local_imaging_catalogue_scans]
    fig,ax=plt.subplots(figsize=(12,7.8),layout='constrained');ax.pcolormesh(np.arange(6)-.5,np.arange(16)-.5,np.log1p(values),cmap=UIUC_MAP,shading='flat',rasterized=False);ax.set_ylim(14.5,-.5)
    ax.set(yticks=range(15),yticklabels=s.formula,xticks=range(5),xticklabels=['Reported Em\nsource records','Local DFT\nprofile paths','Exact original\nBVSE pairs','New-model\npath queries','Imaging\ncatalogue scans'])
    ax.xaxis.tick_top();ax.tick_params(length=0,pad=8)
    for i in range(15):
        for j in range(5):ax.text(j,i,str(int(values[i,j])),ha='center',va='center',color='white' if values[i,j]>12 else NAVY)
    ax.set_title('Fifteen research systems: evidence coverage and qualified inputs',pad=52,loc='left',fontweight='bold')
    ax.set_xlabel('11 Li / 4 Na systems · zero new independently matched external DFT test paths',labelpad=12)
    save(fig,1,'Counts use different observation units and must not be added. The new profile models support LMSO and Li2FePO4F, plus an explicitly separate LiNiPO4 control. Other source Em predictions from 22L remain historical diagnostics.',
        'A broad research portfolio is retained while numerical query support remains narrow. Catalogue metadata are not segmented volumes.',
        [str((L/'fifteen_material_shortlist.csv').relative_to(ROOT)),'candidate_model_availability.csv'])
    # 02 Uses are typed, not a numerical similarity matrix.
    labels=['Source-reported Em (284)','DFT sampled profile (1681)','External unresolved DFT (154)','Original paired BVSE (1681)','Optimized BVSE (122421)','BVEL crystals (12807)','MD / experimental transport','Previous ML outputs (143)']
    permitted=np.array([[0,0,0,0,1],[0,1,0,0,1],[0,0,0,0,1],[0,0,1,1,1],[0,0,0,1,1],[0,0,0,1,1],[0,0,0,1,1],[0,0,0,0,1]])
    fig,ax=plt.subplots(figsize=(12,6.5),layout='constrained');ax.pcolormesh(np.arange(6)-.5,np.arange(9)-.5,permitted,cmap=ListedColormap([PALE,NAVY]),vmin=0,vmax=1,shading='flat',rasterized=False);ax.set_ylim(7.5,-.5)
    ax.set(yticks=range(8),yticklabels=labels,xticks=range(5),xticklabels=['Strict directional\nDFT label','Profile-range\nbenchmark label','Paired auxiliary\ninput','Separate typed\ntask / inventory','Qualified\ncontext only']);ax.xaxis.tick_top();ax.tick_params(length=0,pad=8)
    for i in range(8):
        for j in range(5):ax.text(j,i,'Permitted' if permitted[i,j] else '—',ha='center',va='center',color='white' if permitted[i,j] else GREY)
    ax.set_title('Scientific compatibility determines permitted use',loc='left',pad=52,fontweight='bold')
    save(fig,2,'No current record passes the strict directional-barrier qualification. Same-source profile ranges are modeled as a separate target. BVSE, MD, experimental transport and prior ML predictions remain distinguishable.',
        'An auxiliary input or reserved context is not interchangeable DFT ground truth. Separate-task status does not assert that enough labels exist to train that task.', ['target_compatibility_matrix.csv','data_readiness.json'])
    # 03 All exact original pairs retained, including high values.
    pairs=csv('data/Dataset_C_Exact_Paired_BVSE_DFT_v1.csv');delta=pairs.BVSE_input_eV-pairs.target_eV
    fig,axes=plt.subplots(1,2,figsize=(12.8,6.4),layout='constrained')
    axes[0].scatter(pairs.BVSE_input_eV,pairs.target_eV,s=14,alpha=.35,c=NAVY,edgecolors='none');top=max(pairs.BVSE_input_eV.max(),pairs.target_eV.max())*1.03
    axes[0].plot([0,top],[0,top],ls='--',c=GREY,lw=1);axes[0].set(xlabel='Original paired BVSE range (eV)',ylabel='DFT sampled-profile range (eV)',title='A   Exact pairs, distinct targets')
    axes[0].set(xlim=(0,pairs.BVSE_input_eV.max()*1.03),ylim=(0,pairs.target_eV.max()*1.03))
    axes[0].text(.04,.95,f'n = 1681 paths / 826 coordinate groups\nPearson r = {pairs.BVSE_input_eV.corr(pairs.target_eV):.2f}',transform=axes[0].transAxes,va='top',fontsize=10)
    axes[1].hist(delta,bins=45,color=ORANGE,alpha=.85);axes[1].axvline(0,c=GREY,ls='--',lw=1);axes[1].axvline(delta.mean(),c=NAVY,label=f'Mean bias = {delta.mean():.2f} eV')
    axes[1].set(xlabel='BVSE minus DFT profile range (eV)',ylabel='Migration paths',title='B   Bias and dispersion');axes[1].legend()
    save(fig,3,'All 1,681 original matched preconditioner/DFT paths are shown. Energy references remain method-specific; no optimized BVSE formula lead is substituted and no outlier is removed.',
        'Paired variation justifies controlled auxiliary and delta experiments, not arbitrary bias correction or pooling of labels.', ['data/Dataset_C_Exact_Paired_BVSE_DFT_v1.csv','paired_fidelity_diagnostics.json'])
    metrics=csv('model_metrics.csv');pred=csv('outer_predictions_seed_mean.csv.gz');families=['Median','Ridge','Historical_fixed_GP','XGBoost','GP','AIGINN']
    # 04 Group bootstrap reflects same-source evaluation, not publication transfer.
    fig,axes=plt.subplots(1,3,figsize=(14.4,6),layout='constrained',sharex=True)
    for ax,task in zip(axes,['P_structural','P_BVSE_aux','P_delta']):
        q=metrics[(metrics.scheme=='framework')&(metrics.task==task)].set_index('model');present=[m for m in families if m in q.index]
        for i,m in enumerate(present):
            r=q.loc[m];ax.errorbar(r.group_macro_MAE_eV,i,xerr=[[max(0,r.group_macro_MAE_eV-r.group_MAE_bootstrap_low_eV)],[max(0,r.group_MAE_bootstrap_high_eV-r.group_macro_MAE_eV)]],fmt='o',color=COLORS[m],capsize=3)
        ax.set(yticks=range(len(present)),yticklabels=[m.replace('Historical_fixed_GP','Historical GP (fixed)') for m in present],xlabel='Group-average MAE (eV)',title=TITLES[task]);ax.invert_yaxis();ax.grid(axis='x',alpha=.18)
    fig.suptitle('Nested framework validation · 1681 paths / 826 groups · 3 outer folds',fontsize=15,fontweight='bold')
    save(fig,4,'Models use the same outer records. Points use three-seed mean neural predictions and single deterministic classical fits; bars are 95% bootstrap ranges over validation-group errors.',
        'Within-source improvements over simple baselines do not establish unseen-publication, cross-ion or strict directional-barrier accuracy. The historical fixed GP is refitted on these new splits.', ['model_metrics.csv','paired_bootstrap_vs_median.csv'],model='CP22M_v1')
    # 05 Same axes and full target range for a fair visual comparison.
    fig,axes=plt.subplots(2,3,figsize=(13.7,8.2),layout='constrained',sharex=True,sharey=True)
    q=pred[pred.scheme.eq('framework')];parity=q[q.model.isin(['XGBoost','GP','AIGINN']) & q.task.isin(['P_structural','P_BVSE_aux'])]
    top=max(parity.actual_eV.max(),parity.prediction_eV.max())*1.03;bottom=min(-.1,parity.prediction_eV.min()-.03)
    for row,task in enumerate(['P_structural','P_BVSE_aux']):
        for col,model in enumerate(['XGBoost','GP','AIGINN']):
            ax=axes[row,col];a=q[(q.task==task)&(q.model==model)];ax.hexbin(a.actual_eV,a.prediction_eV,gridsize=40,mincnt=1,cmap=UIUC_MAP,bins='log',linewidths=0)
            ax.plot([0,top],[0,top],c=ORANGE,ls='--',lw=1);ax.set(xlim=(0,top),ylim=(bottom,top),xlabel='Archived DFT range (eV)',ylabel='OOF prediction (eV)',title=model+' · '+TITLES[task])
    save(fig,5,'Each panel contains the same 1,681 outer-test paths. Hexagon shading shows log count; the dashed line is equality. No external points or artificially generated profiles are included.',
        'High-range errors and prediction compression remain visible. These are profile-range predictions, not experimental conductivity.', ['outer_predictions_seed_mean.csv.gz'],model='CP22M_v1')
    # 06 Signed residuals; fliers retained.
    fig,axes=plt.subplots(1,2,figsize=(12.8,6.4),layout='constrained',sharey=True)
    for ax,task in zip(axes,['P_structural','P_BVSE_aux']):
        ms=['Median','XGBoost','GP','AIGINN'];arrays=[q[(q.task==task)&(q.model==m)].error_eV for m in ms]
        box=ax.boxplot(arrays,tick_labels=ms,patch_artist=True,showfliers=True,flierprops={'marker':'.','markersize':2,'alpha':.3},medianprops={'color':'black'})
        for patch,m in zip(box['boxes'],ms):patch.set_facecolor(COLORS[m]);patch.set_alpha(.65)
        ax.axhline(0,c=GREY,ls='--');ax.set(ylabel='Prediction minus archived DFT range (eV)',title=TITLES[task])
    save(fig,6,'Residual boxes show quartiles, median and 1.5-IQR whiskers; all fliers are retained. Each model/input panel uses 1,681 nested framework-test predictions.',
        'Bias and high-error tails complement average scores. No physical cause is inferred from residual shape alone.', ['outer_predictions_seed_mean.csv.gz'],model='CP22M_v1')
    # 07 Host composition union is a stronger holdout, not a fully independent publication.
    fig,axes=plt.subplots(1,2,figsize=(12.8,6.4),layout='constrained',sharey=True)
    for ax,task in zip(axes,['P_structural','P_BVSE_aux']):
        ms=['Median','XGBoost','GP','AIGINN'];x=np.arange(4)
        for offset,scheme,color,label in [(-.18,'framework',NAVY,'826 framework groups'),(.18,'host_chemistry',ORANGE,'594 host components')]:
            values=metrics[(metrics.scheme==scheme)&(metrics.task==task)].set_index('model').loc[ms].group_macro_MAE_eV
            ax.bar(x+offset,values,width=.34,color=color,label=label)
        ax.set(xticks=x,xticklabels=ms,ylabel='Group-average MAE (eV)',title=TITLES[task]);ax.legend(fontsize=9)
    save(fig,7,'Both schemes cover all 1,681 records. Host components connect identical normalized non-Li compositions and existing coordinate groups, purging related host chemistries across splits.',
        'The harder split tests source-specific host transfer. It does not certify unseen structural families, publications or Na chemistry.', ['model_metrics.csv','group_registry.csv'],model='CP22M_v1')
    # 08 Direct comparison of representation ablations on the same paths.
    fig,ax=plt.subplots(figsize=(11.5,6.4),layout='constrained')
    ms=['Median','AIGINN_graph_only','XGBoost_geometry_only','XGBoost','GP','AIGINN'];q0=metrics[(metrics.scheme=='framework')&(metrics.task=='P_structural')].set_index('model')
    labels=['Fold median','Neural: graph PCs only','Tree: three geometric scalars','Tree: 27 physical scalars','GP: 27 physical scalars','Neural: graph PCs + physical scalars']
    bars=ax.barh(range(6),q0.loc[ms].group_macro_MAE_eV,color=[GREY,ORANGE,NAVY,NAVY,BLUE,ORANGE]);ax.bar_label(bars,fmt='%.3f',padding=4)
    ax.set(yticks=range(6),yticklabels=labels,xlabel='Group-average MAE (eV)',title='Local physical descriptors add predictive information');ax.invert_yaxis();ax.set_xlim(0,.57)
    save(fig,8,'The neural graph-only and geometric-tree ablations use prespecified fixed configurations; full models use nested selection. All evaluate the same 1,681 framework-test paths.',
        'The comparison supports adding local physical representation. It does not isolate a causal mechanism or prove that any individual descriptor controls migration.', ['model_metrics.csv'],model='CP22M_v1')
    # 09 Three fixed train-group fractions, never optimized on outer test scores.
    curves=csv('learning_curves.csv');fig,ax=plt.subplots(figsize=(11.5,6.4),layout='constrained')
    for model in ['XGBoost','GP','AIGINN']:
        r=curves[curves.model==model].groupby('fraction').agg(x=('training_groups','mean'),y=('group_MAE_eV','mean'),sd=('group_MAE_eV','std'))
        ax.errorbar(r.x,r.y,yerr=r.sd,marker='o',capsize=4,color=COLORS[model],label=model)
    ax.set(xlabel='Independent training coordinate groups (mean over 3 folds)',ylabel='Outer-test group-average MAE (eV)',title='Learning curves from training-group subsets');ax.legend()
    save(fig,9,'Points use 25%, 50% and 100% of each outer training group population. Configurations are inherited from the full outer-training inner search: these are fixed-configuration subset curves, not separately nested tuning at each sample size. Error bars show variation across three outer folds, not confidence intervals.',
        'More coverage can help, but the curves do not establish a required sample size or justify extrapolation to an unrelated source.', ['learning_curves.csv'],model='CP22M_v1')
    # 10 Calibration is reported, not repaired using test labels.
    u=csv('GP_nominal_interval_calibration.csv');fig,axes=plt.subplots(1,2,figsize=(12.8,6.4),layout='constrained')
    for task,color in [('P_structural',NAVY),('P_BVSE_aux',ORANGE)]:
        a=u[(u.scheme=='host_chemistry')&(u.task==task)];axes[0].plot(a.nominal_coverage,a.group_macro_coverage,'o-',color=color,label=TITLES[task])
    axes[0].plot([.4,1],[.4,1],c=GREY,ls='--');axes[0].set(xlim=(.45,1),ylim=(.45,1),xlabel='Nominal Gaussian coverage',ylabel='Observed group-average coverage',title='A   GP intervals on held-out hosts');axes[0].legend(fontsize=9)
    a=pred[(pred.scheme=='host_chemistry')&(pred.task=='P_BVSE_aux')&(pred.model=='GP')]
    axes[1].hexbin(a.GP_SD_eV,a.absolute_error_eV,gridsize=35,mincnt=1,bins='log',cmap=UIUC_MAP);axes[1].set(xlabel='Conditional GP observation SD (eV)',ylabel='Absolute outer-test error (eV)',title='B   Uncertainty versus error')
    save(fig,10,'GP intervals include learned WhiteKernel noise. Coverage uses 594 host components / 1,681 paths; the error panel shows all paths. No calibration model is fitted to these test results.',
        'Conditional uncertainty is useful only to the extent demonstrated by coverage and error association. It is not a guarantee for external materials.', ['GP_nominal_interval_calibration.csv','outer_predictions_seed_mean.csv.gz'],model='CP22M_v1 optimized GP')
    # 11 Query-cost distinction between observed BVSE and learned low fidelity.
    fig,axes=plt.subplots(1,2,figsize=(12.8,6.4),layout='constrained',sharex=True)
    combinations=[('P_structural','XGBoost','DFT structural'),('P_BVSE_aux','XGBoost','DFT + observed BVSE'),('P_delta','XGBoost','Observed-BVSE delta'),('P_structural','Paired_two_stage_XGBoost','Cross-fitted two-stage')]
    for ax,scheme in zip(axes,['framework','host_chemistry']):
        vals=[metrics[(metrics.scheme==scheme)&(metrics.task==t)&(metrics.model==m)].group_macro_MAE_eV.iloc[0] for t,m,_ in combinations]
        ax.barh(range(4),vals,color=[NAVY,ORANGE,BLUE,GREY]);ax.set(yticks=range(4),yticklabels=[v[2] for v in combinations],xlabel='Group-average MAE (eV)',title=scheme.replace('_',' ').capitalize());ax.invert_yaxis()
    save(fig,11,'The same XGBoost family and outer records compare four fidelity strategies. The two-stage model predicts BVSE from structure and fits a correction using training-only cross-fitted low-fidelity outputs.',
        'Observed BVSE requires an original independent low-fidelity query; the two-stage model does not. Paired bootstrap comparisons determine whether improvements are resolved.', ['model_metrics.csv','multi_fidelity_paired_comparisons.csv'],model='CP22M_v1')
    # 12 Fold-local explanation and separately labeled all-data interactions.
    importance=csv('feature_importance_stability.csv');q1=importance[importance.task.eq('P_BVSE_aux')].head(8)
    interactions=csv('deployment_SHAP_interactions.csv');interactions=interactions[interactions.task.eq('P_BVSE_aux')].nlargest(5,'mean_abs_pair_SHAP_eV')
    fig,axes=plt.subplots(1,2,figsize=(14.4,6.4),layout='constrained',gridspec_kw={'width_ratios':[1,1.35]})
    axes[0].barh(range(len(q1)),q1.fold_mean_abs_SHAP_eV,xerr=q1.fold_SD_abs_SHAP_eV.fillna(0),color=NAVY,capsize=3)
    axes[0].set(yticks=range(len(q1)),yticklabels=[short_feature(s) for s in q1.feature],xlabel='Mean |SHAP contribution| (eV)',title='A   Three outer-training explanations');axes[0].invert_yaxis()
    labels=['\n'.join(textwrap.wrap(short_feature(r.feature_a)+' × '+short_feature(r.feature_b),38)) for r in interactions.itertuples()]
    axes[1].barh(range(len(interactions)),interactions.mean_abs_pair_SHAP_eV,color=ORANGE);axes[1].set(yticks=range(len(labels)),yticklabels=labels,xlabel='Mean |pair SHAP interaction| (eV)',title='B   All-data tree interactions');axes[1].invert_yaxis()
    save(fig,12,'Left: mean absolute TreeSHAP contributions with fold-to-fold standard deviation. Right: five largest off-diagonal interactions on 128 prespecified random training rows of the deployment tree.',
        'SHAP describes this fitted model and correlated inputs. It is neither causal proof nor a measured physical interaction energy.', ['feature_importance_stability.csv','deployment_SHAP_interactions.csv','SHAP_integrity_checks.csv'],model='CP22M_v1 XGBoost, BVSE auxiliary')
    # 13 Original projection of the actual existing site0 local environment.
    manifestI=pd.read_csv(I/'endpoint_manifest.csv');record=manifestI[manifestI.candidate_id.eq('CP22I_P18')].iloc[0];request=js(I/record.request_path)
    initial=request['initial'];cell=np.array(initial['lattice_mat']);frac=np.array(initial['coords']);coords=frac@cell if not initial.get('cartesian',False) else frac
    mover=request['mover_index'];origin=coords[mover];delta=coords-origin
    # Exact nearest images via the existing certified batch periodic utility.
    sys.path.insert(0,str(ROOT));from src.transport.checkpoint18_geometry import certified_batch_image_search
    relative=np.linalg.solve(cell.T,delta.T).T;vectors,_,proof=certified_batch_image_search(cell,relative)
    mask=(np.linalg.norm(vectors,axis=1)<5.)&(np.arange(len(coords))!=mover);elements=np.array(initial['elements'])
    fig,axes=plt.subplots(1,2,figsize=(13.4,6.4),layout='constrained',gridspec_kw={'width_ratios':[1,1.1]})
    for element,color,size in [('O',GREY,38),('Mn',NAVY,90),('Si',BLUE,65),('Li',ORANGE,48)]:
        pick=mask&(elements==element);axes[0].scatter(vectors[pick,0],vectors[pick,2],s=size,color=color,alpha=.65,label=element)
    for r in manifestI[manifestI.candidate_id.eq('CP22I_P18')].itertuples():
        v=np.array(json.loads(r.Li_displacement_A));axes[0].annotate('',xy=(v[0],v[2]),xytext=(0,0),arrowprops=dict(arrowstyle='->',color=ORANGE,lw=2));axes[0].text(v[0],v[2],'Path 0→18',fontsize=9)
    axes[0].scatter([0],[0],s=90,c='white',edgecolors=NAVY,marker='s',label='Moving Li origin');axes[0].set_aspect('equal');axes[0].set(xlabel='Cartesian x relative to mover (Å)',ylabel='Cartesian z relative to mover (Å)',title='A   Verified local geometry (projection)');axes[0].legend(fontsize=8,ncol=2,loc='upper center',bbox_to_anchor=(.5,-.13))
    cp=csv('candidate_prediction_summary.csv');cp=cp[cp.prospective & cp.task.eq('P_structural')]
    for i,pid in enumerate(manifestI.candidate_id):
        for offset,model in [(-.13,'XGBoost'),(0,'GP'),(.13,'AIGINN')]:
            r=cp[(cp.path_id==pid)&(cp.model==model)].iloc[0];error=r.GP_SD_eV if model=='GP' else (r.seed_SD_eV if model=='AIGINN' else None)
            axes[1].errorbar(r.mean_prediction_eV,i+offset,xerr=error,fmt='o',capsize=3,color=COLORS[model],label=model if i==0 else None)
    axes[1].set(yticks=range(4),yticklabels=[s.replace('CP22I_P','0→') for s in manifestI.candidate_id],xlabel='Predicted sampled-profile range (eV)',title='B   Known-parent proposals');axes[1].invert_yaxis();axes[1].legend(loc='upper center',bbox_to_anchor=(.5,-.13),ncol=3,fontsize=9)
    save(fig,13,'Atoms are an x–z projection of the verified original 0→18 initial-site neighborhood, not a relaxed migration trajectory. The arrow is its actual migrating-Li displacement; path labels follow the vacancy-edge convention. The edge remains 4.463 Å. The right panel covers all four proposals. GP bars show conditional SD; neural bars show seed SD; these are different diagnostics.',
        'All proposals remain qualified with limitations. No TS, new intermediate or directional barrier is generated. Parent chemistry is already seen during training.', ['candidate_prediction_summary.csv',str((I/'endpoint_manifest.csv').relative_to(ROOT)),str((I/record.request_path).relative_to(ROOT))],model='CP22M_v1 structural deployment models')
    # 14 Independent primary-paper aggregates, never synthetic microstructure.
    micro=csv('new_literature_microstructure_observations.csv');categories=micro.defect_category.drop_duplicates().tolist();fig,ax=plt.subplots(figsize=(12.8,6.8),layout='constrained')
    y=np.arange(7)
    for offset,spec,color in [(-.18,'Material 1',NAVY),(.18,'Commercial comparison',ORANGE)]:
        a=micro[micro.specimen.eq(spec)].set_index('defect_category').loc[categories];bars=ax.barh(y+offset,a.reported_percent,height=.34,color=color,label=f'{spec} (reported n = {a.reported_n_particles.iloc[0]})');ax.bar_label(bars,fmt='%.1f',padding=3,fontsize=9)
    ax.set(yticks=y,yticklabels=categories,xlabel='Reported share of pristine particles (%)',title='NMC811 particle defects are present before cycling',xlim=(0,83));ax.invert_yaxis();ax.legend(loc='lower right')
    save(fig,14,'Original plot of reported Table1 aggregates from Heenan et al., DOI 10.1002/aenm.202002655. The inspected paper reports 158 and 401 particles in the two comparisons. Percentages are transcribed, not renormalized; the reported column sums are 99.0% and 99.9%.',
        'These specimen-specific observations motivate morphology-aware design. They are not new project tomography, universal defect rates or migration-model validation labels.', ['new_literature_microstructure_observations.csv'])
    # 15 Original conceptual framework with explicit qualification gates.
    fig,ax=plt.subplots(figsize=(16,9),layout='constrained');ax.set_xlim(0,16);ax.set_ylim(0,9);ax.axis('off')
    ax.text(.4,8.5,'Connecting atomic information to electrode design',fontsize=22,fontweight='bold')
    boxes=[(.5,'Atomic migration','Path geometry and energetics\nDefect state and electronic protocol\nForward / reverse rates',r'$k_{ij}=\nu_{ij}\exp(-\Delta G^\ddagger_{ij}/k_BT)$'),
        (4.4,'Crystal and particle','Connected pathways and carriers\nOriented mobility tensor\nSurface reactions and contacts',r'$\mathbf{D}_{lab}=\mathbf{R}\mathbf{D}_{crystal}\mathbf{R}^{T}$'),
        (8.3,'Microstructure evolution','Phase free energy and elasticity\nGrain boundaries and cracks\nChanging exposed surface area',r'$\mathbf{J}=-\mathbf{L}\nabla\mu$'),
        (12.2,'Effective electrode','Pore / solid / electronic phases\nCBD and electrolyte connectivity\nRepresentative volume and interfaces',r'$\mathbf{\sigma}=nq^2\mathbf{D}_{\sigma}/(k_BT)$')]
    for i,(x,title,content,equation) in enumerate(boxes):
        ax.add_patch(FancyBboxPatch((x,3.5),3.25,3.65,boxstyle='round,pad=.16',facecolor='#f2f4f7',edgecolor=NAVY,lw=1.5));ax.text(x+.12,6.7,title,fontsize=15,fontweight='bold')
        ax.text(x+.12,6.12,content,fontsize=11,linespacing=1.7,va='top');ax.text(x+.12,3.95,equation,fontsize=12)
        if i<3:ax.add_patch(FancyArrowPatch((x+3.48,5.3),(x+3.78,5.3),arrowstyle='->',mutation_scale=20,color=ORANGE,lw=2))
    ax.text(.5,2.55,'Available now: typed profile-range models, exact paired BVSE, qualified-limited LMSO geometry, literature and catalogue evidence.',fontsize=13)
    ax.text(.5,1.85,'Missing: accepted directional free-energy rates, carrier/correlation conventions, specimen-linked particle parameters and qualified RVE.',fontsize=13,color=ORANGE)
    ax.text(.5,.85,'CONCEPTUAL SCHEMATIC · No new DFT, MD, KMC or phase-field simulations · RVE status remains NO-GO',fontsize=13,fontweight='bold')
    save(fig,15,'Original conceptual schematic informed by the primary literature figure inventory. Equations specify different physical quantities and the inputs required to connect them; they are not results of a newly executed multiscale simulation.',
        'Profile ranges cannot directly supply effective conductivity. Particle chemistry, carrier statistics, correlations, interfaces and representative microstructure must be qualified independently.', ['multiscale_input_contract.csv','literature_figure_inventory.csv',str((L/'microstructure_preservation_and_readiness.json').relative_to(ROOT))],concept=True)
    pd.DataFrame(manifest).to_csv(OUT/'figure_manifest.csv',index=False);pd.DataFrame(provenance).to_csv(OUT/'figure_source_manifest.csv',index=False)
    plans['status']='generated; raster/vector QA recorded separately in figure_review.json'
    plans.to_csv(OUT/'figure_planning_matrix.csv',index=False)
    selected=[3,4,7,10,11,13,15];presentation=OUT/'figures/08_Presentation_Selection';presentation.mkdir(exist_ok=True)
    story=[]
    for order,n in enumerate(selected,1):
        r=manifest[n-1];story.append(dict(order=order,figure_id=n,title=r['title'],PNG=r['PNG'],PDF=r['PDF'],purpose=plans[plans.figure_id.astype(int).eq(n)].scientific_message.iloc[0]))
    pd.DataFrame(story).to_csv(presentation/'presentation_storyboard.csv',index=False)
    (presentation/'README.md').write_text('# Presentation selection\n\nSeven figures tell the evidence-to-engineering story. The linked files remain in their scientific folders to avoid duplicate assets. Use the source captions when presenting.\n\n'+pd.DataFrame(story)[['order','figure_id','title','purpose']].to_markdown(index=False)+'\n')
INPUTS=[OUT/n for n in ['figure_planning_matrix_initial.csv','candidate_model_availability.csv','target_compatibility_matrix.csv','data_readiness.json','data/Dataset_C_Exact_Paired_BVSE_DFT_v1.csv','paired_fidelity_diagnostics.json',
 'model_metrics.csv','paired_bootstrap_vs_median.csv','outer_predictions_seed_mean.csv.gz','group_registry.csv','learning_curves.csv','GP_nominal_interval_calibration.csv','multi_fidelity_paired_comparisons.csv',
 'feature_importance_stability.csv','deployment_SHAP_interactions.csv','SHAP_integrity_checks.csv','candidate_prediction_summary.csv','new_literature_microstructure_observations.csv','multiscale_input_contract.csv','literature_figure_inventory.csv']]
INPUTS += [L/'fifteen_material_shortlist.csv',I/'endpoint_manifest.csv',I/'endpoint_requests/CP22I_P18.json',L/'microstructure_preservation_and_readiness.json',ROOT/'src/transport/checkpoint18_geometry.py',Path(__file__),OUT/'common.py']
def outputs():return ['figure_manifest.csv','figure_source_manifest.csv','figure_planning_matrix.csv']+sorted(str(p.relative_to(OUT)) for p in (OUT/'figures').rglob('*') if p.is_file())
if __name__=='__main__':stage('09_scientific_figure_library',INPUTS,outputs,work)
