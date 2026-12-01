"""Render Checkpoint 19 presentation figures from frozen outputs; never fit models."""
from pathlib import Path
import hashlib
import json
import os
os.environ.setdefault('MPLCONFIGDIR', '/tmp/checkpoint17_mpl')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
ML = ROOT/'results/ml'
OUT = ML/'figures/checkpoint19'
NAVY, ORANGE, GREY = '#13294B', '#FF5F05', '#8B939E'
CMAP = LinearSegmentedColormap.from_list('Illinois', [NAVY, '#FFFFFF', ORANGE])
plt.rcParams.update({'font.family':'DejaVu Sans', 'font.size':10,
 'axes.labelsize':10, 'axes.titlesize':11, 'axes.spines.top':False,
 'axes.spines.right':False, 'pdf.fonttype':42, 'svg.fonttype':'none',
 'axes.unicode_minus':False, 'savefig.facecolor':'white'})
LABELS = {
 'feat_mobile_ion_Na':'Na identity', 'robust_hop_length_A':'Robust hop (Å)',
 'feat_hop_length_A':'Original hop (Å)',
 'feat_mobile_ion_density_1e22_cm3':'Ion density (10²² cm⁻³)',
 'feat_volume_per_atom_A3':'Volume / atom (Å³)',
 'cp19_host_Z_mean':'Host mean Z', 'cp19_host_Z_std':'Host Z spread',
 'feat_host_fraction_O':'Host O fraction', 'feat_host_fraction_F':'Host F fraction',
 'feat_host_fraction_P':'Host P fraction',
 'feat_cell_volume_A3':'Cell volume', 'feat_cell_length_scale_A':'Cell length scale',
 'feat_total_atom_count_in_cell':'Total atoms', 'feat_host_atom_count_in_cell':'Host atoms',
 'feat_mobile_ion_mean_spacing_proxy_A':'Ion spacing proxy',
 'cp19_initial_radial_distortion':'Radial distortion',
 'cp19_initial_anion_q4':'Anion-shell Q₄',
 'cp19_initial_point_voronoi_A3':'Site Voronoi volume (Å³)'}
MODELS = ['M0','Ridge_M2','M1','M2','M3','M4','M5','M6','M7','M8','M9','XGB_nested_selection']
MODEL_LABELS = {**{f'M{i}':f'M{i}' for i in range(10)},
 'M0':'Median', 'Ridge_M2':'Ridge / M2', 'XGB_nested_selection':'Nested selection'}
GROUP_LABELS = {'A-C01':'C01 · VOPO₄ polymorphs', 'A-C03':'C03 · Li borates',
 'A-C04':'C04 · Na oxides / phosphates','A-C05':'C05 · Na₂MnO₃',
 'A-C06':'C06 · Li tavorite','A-C07':'C07 · Na NASICON',
 'A-C08':'C08 · Na carbonophosphates','A-C09':'C09 · Na tavorite',
 'A-C10':'C10 · β-NaVP₂O₇','A-C11':'C11 · Mixed Li tavorite'}
CAPTIONS=[]

def read(name): return pd.read_csv(ML/f'checkpoint19_{name}.csv')

def save(fig, number, slug, caption, sources):
    fig.set_layout_engine('constrained')
    stem=f'{number:02d}_{slug}'
    for ext in ['pdf','svg','png']:
        fig.savefig(OUT/f'{stem}.{ext}', dpi=300)
    plt.close(fig)
    CAPTIONS.append({'number':number,'stem':stem,'caption':caption,
        'source_files':sources,'population':'B unless explicitly indicated',
        'units':'Migration barriers and errors in eV; descriptor axes state other units.'})

def scatter_ions(ax, data, x, y, legend=False):
    for ion,color in [('Li',NAVY),('Na',ORANGE)]:
        s=data[data.mobile_ion==ion]
        ax.scatter(s[x],s[y],s=28,c=color,alpha=.8,label=f'{ion} (n={len(s)})',
                   edgecolor='white',linewidth=.35)
    if legend: ax.legend(frameon=False,fontsize=9)

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    data=read('modeling_dataset'); b=data[data.population_B_confirmed_cathode].copy()
    comp=read('model_comparison'); overall=comp[comp.aggregation_level=='overall']
    oof=read('oof_predictions'); primary=oof[oof.population=='B']
    fig,ax=plt.subplots(figsize=(7,4))
    bins=np.arange(0,2.601,.15)
    ax.hist(data.migration_barrier_eV,bins=bins,histtype='step',linewidth=1.7,color=GREY,label='A: 71 paths')
    ax.hist(b.migration_barrier_eV,bins=bins,color=NAVY,alpha=.88,label='B: 61 paths')
    ax.axvline(b.migration_barrier_eV.median(),color=ORANGE,ls='--',label='B median')
    ax.set(xlabel='DFT migration barrier (eV)',ylabel='Migration paths',xlim=(0,2.6))
    ax.legend(frameon=False);save(fig,1,'barrier_distribution',
      'Reported DFT barriers in exploratory A and primary B. All original labels, including the 2.308 eV record, are retained. Paths are not independent materials.', ['checkpoint19_modeling_dataset.csv'])
    fig,ax=plt.subplots(figsize=(6,4)); rng=np.random.default_rng(404)
    for i,(ion,color) in enumerate([('Li',NAVY),('Na',ORANGE)]):
        s=b[b.mobile_ion==ion].migration_barrier_eV
        ax.boxplot(s,positions=[i],widths=.4,showfliers=False,patch_artist=True,
          boxprops={'facecolor':color,'alpha':.16},medianprops={'color':color,'linewidth':2})
        ax.scatter(i+rng.uniform(-.12,.12,len(s)),s,c=color,s=26,alpha=.8)
    ax.set(xticks=[0,1],xticklabels=['Li (28 paths)','Na (33 paths)'],ylabel='DFT migration barrier (eV)')
    save(fig,2,'li_na_comparison','Primary B ion distributions. Jitter is for display only (seed 404). Ion identity is confounded with framework and publication; this comparison is descriptive.', ['checkpoint19_modeling_dataset.csv'])
    fig,ax=plt.subplots(figsize=(8,5)); groups=sorted(b.connected_group.unique())
    for i,g in enumerate(groups):
        s=b[b.connected_group==g]
        for ion,color in [('Li',NAVY),('Na',ORANGE)]:
            t=s[s.mobile_ion==ion]
            ax.scatter(t.migration_barrier_eV,i+rng.uniform(-.15,.15,len(t)),s=23,c=color,label=ion if i==0 else None)
        ax.plot(s.migration_barrier_eV.median(),i,'|',color='black',ms=15,mew=2)
    ax.set(yticks=range(len(groups)),yticklabels=[f'{GROUP_LABELS[g]}  [n={sum(b.connected_group==g)}]' for g in groups],xlabel='DFT migration barrier (eV)')
    ax.invert_yaxis();ax.legend(frameon=False);save(fig,3,'connected_groups',
      'All 10 framework/paper connected units in B. Black ticks mark within-group medians. C01 contributes 32/61 paths (52.5%); a connected unit is not necessarily one crystal framework.', ['checkpoint19_modeling_dataset.csv'])
    features=list(pd.read_csv(ML/'checkpoint19_final_feature_manifest.csv').feature_name)
    corr=b[features].corr(method='spearman')
    fig,ax=plt.subplots(figsize=(8,7));im=ax.imshow(corr,vmin=-1,vmax=1,cmap=CMAP)
    ax.set(xticks=range(len(features)),yticks=range(len(features)),xticklabels=[LABELS[f] for f in features],yticklabels=[LABELS[f] for f in features])
    plt.setp(ax.get_xticklabels(),rotation=55,ha='right',fontsize=8);plt.setp(ax.get_yticklabels(),fontsize=8)
    fig.colorbar(im,ax=ax,shrink=.7,label='Spearman correlation')
    save(fig,4,'feature_correlation','Descriptive full-B rank correlations among final feature definitions. This matrix was not used to select features; M9 filtering is recalculated inside each training split.', ['checkpoint19_modeling_dataset.csv','checkpoint19_final_feature_manifest.csv'])
    fig,axes=plt.subplots(1,3,figsize=(10,3.7),sharey=True)
    for i,(ax,f) in enumerate(zip(axes,features[-3:])):
        scatter_ions(ax,b,f,'migration_barrier_eV',i==0);ax.set(xlabel=LABELS[f],title=f'({chr(97+i)})')
    axes[0].set_ylabel('DFT migration barrier (eV)')
    save(fig,5,'physical_relationships','Three new initial-site descriptors against the target. Anion-shell Q₄ and radial distortion use the complete shell tied with the sixth neighbor; point Voronoi volume is geometric, not ionic free volume. Associations do not establish causation.', ['checkpoint19_modeling_dataset.csv'])
    red=read('feature_redundancy_audit').sort_values('absolute_rho',ascending=False).head(8).iloc[::-1]
    sel=read('outer_selection_manifest');sel=sel[(sel.population=='B')&(sel.validation_protocol=='threefold')]
    fig,axes=plt.subplots(1,2,figsize=(10,4.8),gridspec_kw={'width_ratios':[2.1,1]})
    axes[0].barh(range(len(red)),red.absolute_rho,color=NAVY)
    def short(s):return LABELS.get(s,s.replace('feat_','').replace('initial_','ini ').replace('final_','fin '))
    axes[0].set(yticks=range(len(red)),yticklabels=[short(r.feature_1)+' / '+short(r.feature_2) for r in red.itertuples()],xlabel='Absolute Spearman correlation',xlim=(0,1.05),title='(a) Descriptive redundancy')
    plt.setp(axes[0].get_yticklabels(),fontsize=7)
    counts=[len(x.split(';')) for x in sel.selected_features]
    axes[1].bar(sel.split_id,counts,color=ORANGE);axes[1].set(ylabel='Retained feature count',title='(b) Training-only selections',ylim=(0,max(counts)+3));axes[1].tick_params(axis='x',rotation=25)
    save(fig,6,'feature_redundancy','Highest rank-correlated pairs in the audited candidate pool and actual feature counts selected using outer training data only. Full-B correlations are descriptive. Selected sets may differ by fold.', ['checkpoint19_feature_redundancy_audit.csv','checkpoint19_outer_selection_manifest.csv'])
    fig,axes=plt.subplots(1,2,figsize=(9,4.2),sharex=True,sharey=True)
    for i,(ax,protocol) in enumerate(zip(axes,['threefold','LOGO'])):
        s=primary[(primary.model_id=='XGB_nested_selection')&(primary.validation_protocol==protocol)]
        scatter_ions(ax,s,'actual_barrier_eV','prediction_eV',i==0)
        ax.plot([0,2.5],[0,2.5],ls='--',c=GREY);ax.set(xlim=(0,2.5),ylim=(0,2.5),xlabel='Actual DFT barrier (eV)',title=f'({chr(97+i)}) {protocol}')
    axes[0].set_ylabel('Out-of-fold prediction (eV)')
    save(fig,7,'predicted_actual','Nested selection procedure predictions for all 61 primary paths. Each point is held out from fitting and selection. The final full-B estimator is a separate fit; these are not its training predictions.', ['checkpoint19_oof_predictions.csv'])
    for number,protocol in [(8,'threefold'),(9,'LOGO')]:
        s=overall[(overall.population=='B')&(overall.validation_protocol==protocol)].set_index('model_id').loc[MODELS]
        fig,axes=plt.subplots(1,2,figsize=(9,5),sharey=True)
        colors=[ORANGE if m=='XGB_nested_selection' else NAVY if m in ['M8','M9'] else GREY for m in MODELS]
        for i,(ax,metric,title) in enumerate(zip(axes,['mae_eV','group_balanced_mae_eV'],['Pooled path MAE','Equal-group MAE'])):
            ax.barh(range(len(s)),s[metric],color=colors);ax.axvline(s.loc['M0',metric],color=NAVY,ls='--',lw=1)
            ax.set(yticks=range(len(s)),yticklabels=[MODEL_LABELS[m] for m in MODELS],xlabel='MAE (eV)',title=f'({chr(97+i)}) {title}',xlim=(0,.4));ax.invert_yaxis() if i==0 else None
        save(fig,number,protocol+'_comparison',f'Primary B {protocol} results. M0–M7 are preserved CP16 reference predictions, M8/M9 use fixed P0, Ridge uses M2, and nested selection chooses from 12 configurations using training groups only. Dashed lines are training-fold median performance.', ['checkpoint19_model_comparison.csv'])
    g=read('group_error_summary');g=g[(g.population=='B')&(g.validation_protocol=='LOGO')]
    a=g[g.model_id=='M0'].set_index('connected_group').loc[groups];c=g[g.model_id=='XGB_nested_selection'].set_index('connected_group').loc[groups]
    fig,ax=plt.subplots(figsize=(8,5));y=np.arange(len(groups))
    ax.barh(y-.17,a.mae_eV,height=.31,color=GREY,label='Median');ax.barh(y+.17,c.mae_eV,height=.31,color=NAVY,label='Nested selection')
    ax.set(yticks=y,yticklabels=[GROUP_LABELS[x] for x in groups],xlabel='Held-out-group MAE (eV)',xlim=(0,.6));ax.invert_yaxis();ax.legend(frameon=False)
    save(fig,10,'group_balanced_errors','Each LOGO connected group receives equal weight in group-balanced MAE. Aggregate nested MAE is 0.270 eV versus 0.267 eV for the median. C01 dominates pooled path counts but is one of ten group terms.', ['checkpoint19_group_error_summary.csv'])
    fig,axes=plt.subplots(1,2,figsize=(9,4))
    s=primary[(primary.model_id=='XGB_nested_selection')&(primary.validation_protocol=='LOGO')]
    for ion,color in [('Li',NAVY),('Na',ORANGE)]:
        t=s[s.mobile_ion==ion];axes[0].hist(t.residual_eV,bins=np.linspace(-1,2,16),histtype='step',lw=2,color=color,label=ion)
    axes[0].axvline(0,c=GREY,ls='--');axes[0].set(xlabel='Actual − predicted barrier (eV)',ylabel='Paths',title='(a) LOGO residuals');axes[0].legend(frameon=False)
    scatter_ions(axes[1],s,'actual_barrier_eV','residual_eV');axes[1].axhline(0,c=GREY,ls='--');axes[1].set(xlabel='Actual DFT barrier (eV)',ylabel='Actual − predicted (eV)',title='(b) Error concentration')
    save(fig,11,'residuals','Positive residuals indicate underprediction. High barriers remain in the analysis; errors are not removed as statistical outliers. Li/Na differences are confounded by source/framework coverage.', ['checkpoint19_oof_predictions.csv'])
    gain=read('final_gain_importance').sort_values('normalized_gain').tail(8)
    perm=read('permutation_importance').groupby('feature_name').mean_delta_group_mae_eV.mean().sort_values().tail(8)
    fig,axes=plt.subplots(1,2,figsize=(10,4.8))
    axes[0].barh([short(x) for x in gain.feature_name],gain.normalized_gain,color=NAVY);axes[0].set(xlabel='Normalized gain',title='(a) Final model · fitted structure')
    axes[1].barh([short(x) for x in perm.index],perm.values,color=ORANGE);axes[1].axvline(0,c=GREY,lw=1);axes[1].set(xlabel='Mean Δ equal-group MAE (eV)',title='(b) Outer-held-out permutation')
    for ax in axes:ax.tick_params(axis='y',labelsize=8)
    save(fig,12,'feature_importance','Gain describes the final full-B fit. Permutation averages diagnostics over folds where the feature was selected; 40 shuffles per fold may break chemical correlations and are not physical interventions. These diagnostics were not used for model selection.', ['checkpoint19_final_gain_importance.csv','checkpoint19_permutation_importance.csv'])
    shap=read('final_model_shap_values');order=shap.groupby('feature_name').shap_value_eV.apply(lambda x:x.abs().mean()).sort_values().index
    fig,ax=plt.subplots(figsize=(8,5.4))
    for i,f in enumerate(order):
        s=shap[shap.feature_name==f];v=s.feature_value.to_numpy();v=(v-v.min())/(v.max()-v.min()) if v.max()>v.min() else np.zeros(len(v))+.5
        dots=ax.scatter(s.shap_value_eV,i+rng.uniform(-.21,.21,len(s)),c=v,cmap=CMAP,vmin=0,vmax=1,s=18,alpha=.8)
    ax.axvline(0,c=GREY,lw=1);ax.set(yticks=range(len(order)),yticklabels=[short(x) for x in order],xlabel='SHAP contribution to final-model output (eV)',title='Final full-B model · in-sample explanation only')
    fig.colorbar(dots,ax=ax,ticks=[0,1],label='Within-feature value',shrink=.6).ax.set_yticklabels(['Low','High'])
    save(fig,13,'shap_summary','Exact native XGBoost contributions for 61 training records explain the final estimator, not generalization. Native additivity and an independent 80-stump algebraic check passed. Correlated features and cover-weight assumptions limit physical interpretation.', ['checkpoint19_final_model_shap_values.csv','checkpoint19_diagnostics_summary.json'])
    fig,ax=plt.subplots(figsize=(8,4.5));models=['M4','M5','M6','M7','M8','M9'];y=np.arange(len(models))
    for offset,protocol,color in [(-.16,'threefold',NAVY),(.16,'LOGO',ORANGE)]:
        s=overall[(overall.population=='B')&(overall.validation_protocol==protocol)].set_index('model_id')
        delta=s.loc[models,'mae_eV']-s.loc['M2','mae_eV'];ax.barh(y+offset,delta,height=.3,color=color,label=protocol)
    ax.axvline(0,c=GREY);ax.set(yticks=y,yticklabels=['M4 · radial','M5 · angular','M6 · path','M7 · combined','M8 · new geometry','M9 · compact + robust hop'],xlabel='MAE change relative to M2 (eV)');ax.invert_yaxis();ax.legend(frameon=False)
    save(fig,14,'feature_set_contribution','Fixed-P0 feature-set comparisons relative to M2; negative values mean lower MAE. M9 changes several descriptors and the hop definition jointly. Differences are not isolated causal effects of one descriptor.', ['checkpoint19_model_comparison.csv'])
    fig,axes=plt.subplots(1,2,figsize=(9,4.5),sharey=True);pops=['A','B','B_sensitivity']
    for i,(ax,protocol) in enumerate(zip(axes,['threefold','LOGO'])):
        for j,(m,color) in enumerate([('M0',GREY),('M2','#7A91AE'),('M9',NAVY),('XGB_nested_selection',ORANGE)]):
            s=overall[(overall.model_id==m)&(overall.validation_protocol==protocol)].set_index('population').loc[pops]
            ax.plot(range(3),s.mae_eV,'o-',c=color,label=MODEL_LABELS[m])
        ax.set(xticks=range(3),xticklabels=['A\n71 / 11','B\n61 / 10','B sensitivity\n59 / 9'],ylabel='Pooled MAE (eV)' if i==0 else '',title=f'({chr(97+i)}) {protocol}',ylim=(0,.38),xlabel='Population · paths / groups')
    axes[0].legend(frameon=False,fontsize=8)
    save(fig,15,'population_sensitivity','Prespecified population sensitivity. A adds ten provisional-role Li paths; B-sensitivity removes the unresolved β-NaVP₂O₇ attribution pair together. Each population has its own training-fold median and training-only nested selection.', ['checkpoint19_model_comparison.csv'])
    domain=read('heldout_domain_diagnostics');fig,axes=plt.subplots(1,2,figsize=(9,4))
    scatter_ions(axes[0],domain,'distance_to_threshold_ratio','absolute_error_eV',True);axes[0].axvline(1,c=GREY,ls='--');axes[0].set(xlabel='Distance / training-only threshold',ylabel='Absolute held-out error (eV)',title='(a) Feature-space distance')
    counts=domain.groupby('outside_training_range_count').size();axes[1].bar(counts.index,counts,color=NAVY);axes[1].set(xlabel='Features outside training ranges',ylabel='Held-out paths',title='(b) Range coverage',xticks=counts.index)
    save(fig,16,'prediction_domain','Three-fold outer-held-out diagnostics use training-only scales, ranges and a 95th-percentile cross-group nearest-distance heuristic. All test connected families are unseen in training by construction. These checks are warnings, not calibrated uncertainty or proof of material compatibility.', ['checkpoint19_heldout_domain_diagnostics.csv'])
    (OUT/'captions.json').write_text(json.dumps(CAPTIONS,indent=2)+'\n')
    (OUT/'captions.md').write_text('# Checkpoint 19 figure captions\n\n'+'\n\n'.join(f"**Figure {x['number']}.** {x['caption']}\n\nSources: "+', '.join(x['source_files']) for x in CAPTIONS)+'\n')
    manifest={'figures':16,'formats':['pdf','svg','png'],'png_dpi':300,'random_seed_display_only':404,
       'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
       'files':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(OUT.iterdir()) if p.suffix in ['.pdf','.svg','.png']}}
    (OUT/'figure_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('Rendered 16 figures × 3 formats; no models fitted.')

if __name__=='__main__':main()
