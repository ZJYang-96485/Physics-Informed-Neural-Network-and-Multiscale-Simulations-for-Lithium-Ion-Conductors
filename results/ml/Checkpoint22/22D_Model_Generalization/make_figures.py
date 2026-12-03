"""Six UIUC scientific review figures from retained held-out predictions."""
import sys,os,json
sys.dont_write_bytecode=True
from preflight import OUT,sha,dump
os.environ['MPLCONFIGDIR']=str(OUT/'runtime/matplotlib')
import numpy as np,pandas as pd,matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
NAVY,ORANGE,GRAY='#13294B','#E84A27','#7D8793';FIG=OUT/'figures';manifest=[]
SOURCE='Existing LiTraj PBE/paired-preconditioner cohort: [Dembitskiy et al. (2025)](https://doi.org/10.1038/s41524-025-01571-z). 1,681 paths,826 coordinate groups;no external experimental validation.'

def save(fig,name,caption):
    finding={
      'CP22D_01_model_comparison':'GP remains the strongest comparable predictor on both primary tasks;selected XGBoost/neural/cooperative procedures do not earn superiority promotion.',
      'CP22D_02_BVSE_residual_learning':'Matched residual XGBoost correction increases equal-group MAE by about0.021eV(depth3)and0.042eV(PseudoHuber);the RF comparison is inconclusive.',
      'CP22D_03_heldout_predictions':'Large-range paths remain difficult and are generally underpredicted;all retained paths appear in the plots.',
      'CP22D_04_generalization_stress':'High-barrier extrapolation is much harder than primary CV. TaskC PathMLP has a lower error than GP on this one fixed-seed stress;this does not establish overall or external superiority.',
      'CP22D_05_neural_representation':'Path conditioning improves the matched regularized neural readout on both tasks;7of96multiple-offset pairs have numerically indistinguishable N1 inputs.',
      'CP22D_06_cooperation_and_uncertainty':'Most inner selections assign zero neural contribution,and cooperation does not beat the strongest GP comparator. Group calibration improves whole-group coverage but yields broad intervals.'
    }[name]
    fig.savefig(FIG/(name+'.png'),dpi=220);fig.savefig(FIG/(name+'.svg'))
    from write_reports import prose
    (FIG/(name+'_caption.md')).write_text(prose(finding+'\n\n'+caption+'\n\n'+SOURCE));plt.close(fig)
    manifest.append(dict(name=name,caption=name+'_caption.md',PNG_sha256=sha(FIG/(name+'.png')),SVG_sha256=sha(FIG/(name+'.svg'))))

def main():
    FIG.mkdir(exist_ok=True);plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.titleweight':'bold','text.color':NAVY,'axes.labelcolor':NAVY,'axes.spines.top':False,'axes.spines.right':False,'legend.frameon':False,'svg.fonttype':'none'})
    metrics=pd.read_csv(OUT/'model_metrics_by_seed.csv');pred=pd.read_csv(OUT/'cross_validated_predictions.csv.gz');boot=pd.read_csv(OUT/'paired_group_bootstrap_comparisons.csv');selected=pd.read_csv(OUT/'model_selection_manifest.csv')
    names=['Median','Raw_BVSE','Linear_BVSE','GP','RF','Residual_RF','XGB_original_recipe','XGB_selected','AIGINN_selected','Inner_selected_ensemble']
    labels=['Training median','Raw paired BVSE','Linear BVSE calibration','Gaussian process','Random forest','Residual random forest','CP21 XGB recipe · same new folds','Inner-selected XGBoost','Inner-selected AIGINN','Inner-selected cooperation']
    fig,axs=plt.subplots(1,2,figsize=(13,6.8),sharex=True,sharey=True,layout='constrained')
    for ax,task in zip(axs,['B','C']):
        for i,name in enumerate(names):
            q=metrics[(metrics.task==task)&(metrics.model_id==name)];values=q.group_balanced_mae_eV.to_numpy();color=ORANGE if 'XGB' in name else NAVY if 'AIGINN' in name or 'ensemble' in name else GRAY
            if len(values):ax.barh(i,values.mean(),height=.62,color=color,alpha=.85);ax.scatter(values,i+np.linspace(-.14,.14,len(values)),s=17,c='black',zorder=3)
            else:ax.text(.01,i,'not applicable',va='center',fontsize=8,color=GRAY)
        ax.set(title=f'Task {task} · '+('parent + edge' if task=='B' else 'parent + edge + paired BVSE'),yticks=range(len(names)),yticklabels=labels,xlabel='Equal-group MAE (eV)');ax.grid(axis='x',alpha=.15)
    axs[0].invert_yaxis()
    save(fig,'CP22D_01_model_comparison','Means of three seed-specific held-out equal-group MAEs;black points show the individual seeds,not confidence intervals. All configurations use the same frozen outer structure folds. The original XGB recipe is rerun on these folds as a matched historical-recipe control. GP/RF retain their actual names;inner-selected families were selected without outer targets. Raw BVSE is a TaskC input/control,not a DFT target.')
    cmap=LinearSegmentedColormap.from_list('UIUC_density',['#EEF1F5',NAVY,ORANGE])
    fig,axs=plt.subplots(1,2,figsize=(12.5,5.2),layout='constrained')
    raw=pred[(pred.task=='C')&(pred.model_id=='Raw_BVSE')&(pred.seed==22041)]
    im=axs[0].hexbin(raw.prediction_eV,raw.actual_eV,gridsize=40,mincnt=1,cmap=cmap,bins='log');lim=max(raw.prediction_eV.max(),raw.actual_eV.max());axs[0].plot([0,lim],[0,lim],'--',color=GRAY,lw=1);axs[0].set(xlabel='Independent paired BVSE range (eV)',ylabel='Original DFT profile range (eV)',title='a  Raw fidelity discrepancy',ylim=(-.1,raw.actual_eV.max()*1.06));fig.colorbar(im,ax=axs[0],label='Paths per hexagon')
    pairs=[('Residual_XGB_depth3','XGB_sym_depth3'),('Residual_XGB_pseudo','XGB_sym_pseudo'),('Residual_RF','RF')]
    for i,(a,b) in enumerate(pairs):
        q=boot[(boot.task=='C')&(boot.model_A==a)&(boot.model_B==b)].iloc[0];axs[1].errorbar(q.delta_group_MAE_eV,i,xerr=[[q.delta_group_MAE_eV-q.lower95_eV],[q.upper95_eV-q.delta_group_MAE_eV]],fmt='o',color=ORANGE if 'XGB' in a else NAVY,capsize=4)
    axs[1].axvline(0,color=GRAY,ls='--');axs[1].set(title='b  Residual correction versus direct model',yticks=range(3),yticklabels=['XGB depth 3','XGB PseudoHuber','Random forest'],xlabel='Residual − direct equal-group MAE (eV)\nNegative favors residual correction');axs[1].grid(axis='x',alpha=.15)
    save(fig,'CP22D_02_BVSE_residual_learning','Raw BVSE and DFT ranges differ substantially on exactly corresponding paths. Right:paired 95% structure-group bootstrap intervals of residual-minus-direct absolute-error differences,averaged over seeds before group resampling. Each pair uses identical features,outer folds and model recipe except for learning DFT−BVSE and adding BVSE back. Intervals describe represented structure groups with fixed fitted models;they are not experimental-specimen uncertainty or a guarantee of external transfer. No negative prediction or high barrier is discarded.')
    means=pred.groupby(['task','model_id','source_record_id'],as_index=False).agg(actual_eV=('actual_eV','first'),prediction_eV=('prediction_eV','mean'))
    fig,axs=plt.subplots(2,3,figsize=(12,8),sharex=True,sharey=True,layout='constrained');models=['XGB_selected','AIGINN_selected','GP'];plotted=means[means.model_id.isin(models)];lo=min(0,plotted.prediction_eV.min())-.03;hi=max(plotted.actual_eV.max(),plotted.prediction_eV.max())*1.04;density=[]
    for row,task in enumerate(['B','C']):
        for col,name in enumerate(models):
            ax=axs[row,col];g=means[(means.task==task)&(means.model_id==name)];density.append(ax.hexbin(g.actual_eV,g.prediction_eV,gridsize=34,mincnt=1,cmap=cmap,bins='log'));ax.plot([lo,hi],[lo,hi],'--',color=GRAY,lw=1);m=metrics[(metrics.task==task)&(metrics.model_id==name)].group_balanced_mae_eV.mean();ax.set(title=f'{task} · '+{'XGB_selected':'XGBoost','AIGINN_selected':'AIGINN','GP':'GP'}[name]+f'\ngroup MAE = {m:.3f} eV',xlim=(lo,hi),ylim=(lo,hi),xlabel='Actual DFT range (eV)' if row==1 else '',ylabel='Predicted range (eV)' if col==0 else '')
    largest_count=max(float(a.get_array().max()) for a in density)
    for a in density:a.set_clim(1,largest_count)
    fig.colorbar(density[-1],ax=axs.ravel().tolist(),label='Paths per hexagon',shrink=.8)
    save(fig,'CP22D_03_heldout_predictions','Held-out predictions for inner-selected XGBoost,AIGINN and the fixed GP comparator. The visual averages the three predictions for each path;annotated group MAEs remain averages of seed-specific metrics,not performance of a newly selected seed ensemble. Every path is shown,including high barriers and negative outputs. These are source-domain energy-profile ranges,not conductivity or automatically directional activation barriers.')
    stress=pd.read_csv(OUT/'generalization_stress_metrics.csv');order=pd.read_csv(OUT/'generalization_split_manifest.csv').split_id.tolist();modelnames={'B':['Median','RF','GP','XGB_sym_pseudo','Gated_Physics','Path_MLP'],'C':['Median','RF','GP','XGB_sym_depth3','Gated_Physics','Path_MLP']};vmax=stress.group_balanced_mae_eV.max();fig,axs=plt.subplots(1,2,figsize=(14,6),layout='constrained')
    for ax,task in zip(axs,['B','C']):
        matrix=stress[stress.task==task].pivot(index='split_id',columns='model_id',values='group_balanced_mae_eV').reindex(index=order,columns=modelnames[task]);values=matrix.to_numpy();im=ax.imshow(values,cmap=cmap,vmin=0,vmax=vmax,aspect='auto')
        for i in range(values.shape[0]):
            for j in range(values.shape[1]):ax.text(j,i,f'{values[i,j]:.2f}' if np.isfinite(values[i,j]) else 'missing',ha='center',va='center',color='white' if values[i,j]>.35*vmax else NAVY,fontsize=8)
        ax.set(title=f'Task {task} · group-purged stress tests',xticks=range(6),xticklabels=['Median','RF','GP','Fixed XGB','Gated','Path MLP'],yticks=range(len(order)),yticklabels=[v.replace('host_elements_','Host: ').replace('crystal_system_','Crystal: ').replace('environment_mean_CN_4to6','Anion-proxy CN: 4–6').replace('high_barrier_ge2eV','Target ≥ 2 eV') for v in order]);ax.tick_params(axis='x',rotation=35,labelsize=8);ax.tick_params(axis='y',labelsize=9)
    fig.colorbar(im,ax=axs,label='Equal-group MAE (eV)',shrink=.85)
    save(fig,'CP22D_04_generalization_stress','Fixed-recipe,first-seed stress tests are separate from nested primary CV. Three host-element families,two spacegroup-derived crystal systems and one explicit coordination stratum are held out;all coordinate-equivalence groups touching the held-out rows are purged from training. The final row is deliberately target-defined extrapolation:held-out ranges≥2eV and training labels<2eV. It is not representative generalization CV. Element sets/crystal systems are not claimed to be verified framework-topology families. Counts/purged rows remain in the frozen split manifest.')
    fig,axs=plt.subplots(1,2,figsize=(12.8,5.4),layout='constrained');heads=['Frozen_Ridge','Regularized_MLP','Path_MLP','Virtual_Attention','Gated_Physics']
    for j,task in enumerate(['B','C']):
        mean=[metrics[(metrics.task==task)&(metrics.model_id==h)].group_balanced_mae_eV.mean() for h in heads];axs[0].plot(range(len(heads)),mean,'o-',color=ORANGE if task=='C' else NAVY,label='Task '+task)
    axs[0].set(title='a  Existing frozen encoder · readouts',xticks=range(len(heads)),xticklabels=['Frozen\nRidge','Regularized\nMLP','Path-conditioned\nMLP','Virtual\nattention','Gated\nphysics'],ylabel='Equal-group MAE (eV)');axs[0].legend();axs[0].grid(alpha=.15)
    diag=pd.read_csv(OUT/'representation_diagnosis.csv');axs[1].scatter(diag.edge_length_range_A,np.maximum(diag.N1_max_L2_difference,1e-12),s=28,color=NAVY,alpha=.65);axs[1].axhline(1e-4,color=ORANGE,ls='--');axs[1].set(yscale='log',xlabel='Specified-edge length range within wrapped pair (Å)',ylabel='N1 representation maximum L2 difference',title='b  Periodic-path information audit');axs[1].grid(alpha=.15)
    save(fig,'CP22D_05_neural_representation','N1 mean/absolute endpoint differences,nearest real-node attention and the gated head retain the existing frozen published ALIGNN backbone. The bounded PathMLP adds only three existing edge inputs to the regularized readout;no new graph architecture or backbone training is introduced. Right:96 coordinate-audited wrapped-endpoint pairs with multiple periodic translations. The L2 threshold1e−4 is a numerical collision diagnostic;exact zeros are plotted at1e−12 for visibility. Edge-length variation can remain when endpoint N1 embeddings coincide. Target-label spread is a retrospective diagnostic only. Readout performance is descriptive and architecture selection remains inner-only.')
    fig,axs=plt.subplots(2,2,figsize=(12,9),layout='constrained')
    for ax,task in zip(axs[0],['B','C']):
        g=means[means.task==task].pivot(index='source_record_id',columns='model_id',values='prediction_eV');y=means[(means.task==task)&(means.model_id=='XGB_selected')].set_index('source_record_id').loc[g.index].actual_eV;a=g.XGB_selected-y;b=g.AIGINN_selected-y;ax.hexbin(a,b,gridsize=35,mincnt=1,cmap=cmap,bins='log');ax.axhline(0,color=GRAY,lw=.7);ax.axvline(0,color=GRAY,lw=.7);ax.set(title=f'{task} · signed-error complementarity',xlabel='XGBoost prediction − target (eV)',ylabel='AIGINN prediction − target (eV)')
    for task,color,shift in [('B',NAVY,-.15),('C',ORANGE,.15)]:
        q=selected[(selected.task==task)&selected.selected_XGB];counts=q.ensemble_neural_weight.value_counts().reindex([0.,.25,.5,.75,1.],fill_value=0);axs[1,0].bar(np.arange(5)+shift,counts,width=.28,color=color,label='Task '+task)
    axs[1,0].set(title='Inner-selected neural contribution',xticks=range(5),xticklabels=['0','0.25','0.5','0.75','1'],xlabel='Neural ensemble weight',ylabel='Outer fold/seed selections');axs[1,0].legend()
    unc=pd.read_csv(OUT/'uncertainty_calibration_summary.csv');ix=np.arange(len(unc));axs[1,1].bar(ix-.15,unc.row_coverage,width=.28,color=NAVY,label='Path coverage');axs[1,1].bar(ix+.15,unc.whole_group_coverage,width=.28,color=ORANGE,label='Whole-group coverage');axs[1,1].scatter(ix,unc.nominal_coverage,marker='_',s=180,color='black',label='Method-specific nominal');axs[1,1].set(title='GP interval calibration sensitivity',xticks=ix,xticklabels=[r.task+' · '+('GP\nconditional SD' if 'conditional' in r.method else 'group\ncalibration') for r in unc.itertuples()],ylim=(0,1.05),ylabel='Held-out coverage fraction');axs[1,1].tick_params(axis='x',labelsize=8)
    handles,labels=axs[1,1].get_legend_handles_labels();fig.legend(handles,labels,loc='outside lower center',ncol=3,fontsize=9)
    save(fig,'CP22D_06_cooperation_and_uncertainty','Top:signed errors from seed-mean path predictions visualize complementarity;all quantitative comparisons remain seed-specific. Lower left:ensemble weights are chosen using inner-group OOF predictions only,with zero neural contribution allowed. Lower right:95% conditional-GP intervals have a row-level nominal reference;90% group-max split-conformal intervals use a separate proper-training GP and calibration-only structure groups,with a whole-group nominal reference. External group exchangeability is unverified. Neither seed spread nor model disagreement is calibrated uncertainty for an arbitrary new material. Cooperation must beat the strongest individual comparator,not merely one component.')
    dump(FIG/'figure_manifest.json',dict(figures=manifest,style=dict(UIUC_navy=NAVY,UIUC_orange=ORANGE),data_sha256=sha(OUT/'model_metrics_by_seed.csv'),selection_changed=False))
    print('Wrote six PNG/SVG figures and scientific captions')
if __name__=='__main__':main()
