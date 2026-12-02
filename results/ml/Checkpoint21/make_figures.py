"""UIUC scientific figures from verified saved OOF results; no model fitting."""
from pathlib import Path
import sys,json,os
OUT=Path(__file__).resolve().parent
os.environ["MPLCONFIGDIR"]=str(OUT/".mpl_cache");os.environ["XDG_CACHE_HOME"]=str(OUT/".cache")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.transforms import Bbox
OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT))
from preflight import sha,verify,log
from report_format import readable
NAVY='#13294B';ORANGE='#E84A27';GRAY='#66758A';PALE='#D8DFE8'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.titlesize':13,'axes.labelsize':11,'axes.titleweight':'bold','axes.edgecolor':NAVY,'axes.labelcolor':NAVY,'text.color':NAVY,'xtick.color':NAVY,'ytick.color':NAVY,'axes.spines.top':False,'axes.spines.right':False,'savefig.facecolor':'white','svg.fonttype':'none'})

def primary(d,task):return d[(d.task==task)&(d.validation==('A_historical_LOGO' if task=='A' else 'structure_equivalence_5fold'))].copy()
def main():
    verify();folder=OUT/'figures';folder.mkdir(exist_ok=True);registry=[];classical=pd.read_csv(OUT/'XGBoost/all_task_comparison_v2.csv');neural=pd.read_csv(OUT/'IonPath_ALIGNN/neural_model_comparison.csv');hybrid=pd.read_csv(OUT/'Hybrid/hybrid_model_comparison.csv')
    def save(fig,name,caption):
        caption=readable(caption)
        fig.savefig(folder/(name+'.png'),dpi=300,bbox_inches='tight');fig.savefig(folder/(name+'.svg'),bbox_inches='tight')
        panels=[]
        if len(fig.axes)==3:
            fig.canvas.draw();renderer=fig.canvas.get_renderer()
            for letter,axis in zip('ABC',fig.axes):
                tight=axis.get_tightbbox(renderer).transformed(fig.dpi_scale_trans.inverted());box=Bbox.from_extents(tight.x0-.03,tight.y0-.03,tight.x1+.03,tight.y1);stem=name+'_panel_'+letter;fig.savefig(folder/(stem+'.png'),dpi=300,bbox_inches=box);fig.savefig(folder/(stem+'.svg'),bbox_inches=box);panels.append(stem)
        plt.close(fig);(folder/(name+'_caption.md')).write_text(caption+'\n');registry.append(dict(figure=name,caption=caption,standalone_report_panels=panels,png_sha256=sha(folder/(name+'.png')),svg_sha256=sha(folder/(name+'.svg'))))
    def panel(ax,d,order,labels,title):
        d=d.set_index('model_id');order=[m for m in order if m in d.index];rows=d.loc[order];y=np.arange(len(rows));colors=[ORANGE if ('XGB' in m or m=='inner_selected_ensemble') else NAVY for m in order];ax.barh(y,rows.mae_eV,color=colors,height=.65);ax.scatter(rows.group_balanced_mae_eV,y,color=ORANGE,edgecolor='white',s=38,zorder=3,linewidth=.5);ax.set_yticks(y,[labels.get(m,m) for m in order]);ax.invert_yaxis();ax.set_xlabel('Out-of-fold MAE (eV)');ax.set_title(title,loc='left',pad=13);ax.grid(axis='x',alpha=.13);ax.set_axisbelow(True);ax.set_xlim(0,float(max(rows.mae_eV.max(),rows.group_balanced_mae_eV.max()))*1.30)
        for i,(v,g) in enumerate(zip(rows.mae_eV,rows.group_balanced_mae_eV)):ax.text(max(v,g)+ax.get_xlim()[1]*.025,i,f'{v:.3f}',va='center',fontsize=9)
    fig,axes=plt.subplots(1,3,figsize=(16.8,5.4),layout='constrained');order=['Median','GP','Ridge','RF','ExtraTrees','XGBRF','XGB','SVR','KRR','KNN','Nested_selected','Raw_BVSE','Linear'];labels={'Nested_selected':'Inner-selected family','GP':'Gaussian process','XGB':'XGBoost boosting','XGBRF':'XGBoost RF','Raw_BVSE':'Raw paired BVSE','Linear':'BVSE linear calibration'}
    for ax,t,title in zip(axes,'ABC',['A · Cathode endpoints\n61 paths / 10 historical groups','B · LiTraj endpoint DFT range\n1,681 paths / 826 structure blocks','C · Paired BVSE-assisted DFT range\nSame 1,681 paths / 826 blocks']):panel(ax,primary(classical,t),order,labels,title)
    fig.suptitle('Classical models: keep populations and prediction contracts separate',fontsize=16,color=NAVY);fig.legend([plt.Rectangle((0,0),1,1,color=NAVY),plt.Line2D([],[],marker='o',linestyle='',color=ORANGE)],['Path-weighted MAE','Group-balanced MAE'],loc='outside lower center',ncol=2,frameon=False)
    save(fig,'CP21_01_classical_comparison','Classical family configurations are chosen inside outer training folds;the family-comparison minimum is descriptive. A uses historical LOGO;B/C use five folds holding out all paths from coordinate-equivalence groups. Orange dots show group-balanced MAE. The official source split and alternative A protocols are reported separately. Error units are eV;source-range labels are not conductivity.')
    pred=pd.read_csv(OUT/'XGBoost/TaskC/fold_predictions.csv');pred=pred[pred.validation=='structure_equivalence_5fold'];order=['Raw_BVSE','Linear','Direct_RF_matched','Weight_RF_equal_group','Direct_XGB_matched','Weight_XGB_equal_group'];names=['Raw BVSE','Linear calibration','Fixed RF, no BVSE','Same RF + BVSE','Fixed XGB, no BVSE','Same XGB + BVSE'];fig,ax=plt.subplots(1,2,figsize=(13.8,4.8),layout='constrained');rng=np.random.default_rng(2101)
    for i,m in enumerate(order):
        p=pred[pred.model_id==m];fold=p.assign(error=abs(p.actual_eV-p.prediction_eV)).groupby('split_id').error.mean();ax[0].scatter(fold.to_numpy(),i+np.linspace(-.13,.13,len(fold)),color=ORANGE if 'XGB' in m else GRAY,s=30);ax[0].scatter(abs(p.actual_eV-p.prediction_eV).mean(),i,marker='D',color=NAVY,s=65,zorder=4)
    ax[0].set_yticks(range(len(order)),names);ax[0].invert_yaxis();ax[0].set_xlabel('MAE (eV)');ax[0].set_title('Paired, structure-held-out comparison',loc='left');ax[0].grid(axis='x',alpha=.15)
    direct=pred[pred.model_id=='Direct_RF_matched'].assign(error=lambda d:abs(d.actual_eV-d.prediction_eV)).groupby('evaluation_group').error.mean();assisted=pred[pred.model_id=='Weight_RF_equal_group'].assign(error=lambda d:abs(d.actual_eV-d.prediction_eV)).groupby('evaluation_group').error.mean();delta=direct-assisted;ax[1].hist(delta,bins=35,color=NAVY,alpha=.9);ax[1].axvline(0,color=ORANGE,linewidth=1.8);ax[1].set_xlabel('Group MAE improvement with BVSE (eV)');ax[1].set_ylabel('Coordinate-equivalence groups');ax[1].set_title('Improvement varies across 826 groups',loc='left');ax[1].text(.98,.95,f'{(delta>0).mean():.0%} of groups improve\nMean change: {delta.mean():.3f} eV',transform=ax[1].transAxes,ha='right',va='top',fontsize=11)
    save(fig,'CP21_02_multifidelity_groups','Left:five outer-fold path MAEs (dots) and pooled OOF MAE (diamonds). Right:per-group RF control MAE minus RF+BVSE MAE;positive indicates improvement. All1,681 exact paired preconditioners are included;separate122k labels are not substituted. RF/XGB use identical prespecified parameters within each assisted/unassisted pair;family-selected results are shown separately. No confidence interval or causal BVSE effect is claimed.')
    blocks=['CP19_12','Literature_Voronoi','Local_Coordination','Neighbor_Chemistry','Free_Space','Edge_Geometry','Persistent_Topology','Combined_Physics'];values=np.array([[primary(classical,t).set_index('model_id').loc['Block_'+b,'mae_eV'] for b in blocks] for t in 'ABC']);fig,ax=plt.subplots(figsize=(12.5,3.6),layout='constrained');cmap=LinearSegmentedColormap.from_list('UIUC',['#F4F6F9',NAVY]);im=ax.imshow(values,cmap=cmap,aspect='auto',vmin=values.min()-.02,vmax=values.max()+.02);ax.set_xticks(range(8),['Core12','Voronoi','Coordination','Chemistry','Free space','Edge geometry','Local topology','Combined'],rotation=22,ha='right');ax.set_yticks(range(3),['A · Cathode61','B · DFT1,681','C · + paired BVSE']);ax.set_title('Fixed XGBoost representation ablations · MAE (eV)',loc='left',pad=14)
    for i in range(3):
        for j in range(8):ax.text(j,i,f'{values[i,j]:.3f}',ha='center',va='center',color='white' if values[i,j]>(values.min()+values.max())/2 else NAVY,fontweight='bold')
    ax.add_patch(plt.Rectangle((6.5,-.5),1,3,fill=False,edgecolor=ORANGE,linewidth=2.5));fig.colorbar(im,ax=ax,label='Path-weighted MAE (eV)',shrink=.9)
    save(fig,'CP21_03_feature_blocks','Each physical family is added to the12 retained core inputs with the same fixed shallow XGBoost recipe and per-fold equal-group weighting. C additionally receives the verified paired BVSE input. These are prespecified ablations,not a best-block model selected on outer tests. Local H0/H1 summaries describe finite neighbor shells rather than global transport channels. v1 radius-proxy and v2-certified sensitivities are both retained in tables.')
    fig,axes=plt.subplots(1,3,figsize=(16.8,5.8),layout='constrained');order=['Frozen_Ridge','Frozen_Linear','Global_Ridge','Local_Ridge','MLP','Regularized_MLP','Positive_MLP','Gated_Physics','Midpoint_Ridge','Virtual_Attention','Random_Frozen_Ridge'];labels={k:k.replace('_',' ') for k in order}
    for ax,t in zip(axes,'ABC'):panel(ax,primary(neural,t),order,labels,t+' · '+('Cathode61 / historical LOGO' if t=='A' else 'LiTraj · 1,681 / structure-held-out')+('\nIndependent endpoint input' if t!='C' else '\nPlus verified BVSE scalar'))
    fig.suptitle('Frozen ALIGNN backbone, controlled migration-specific readouts',fontsize=16);save(fig,'CP21_04_neural_readouts','The bulk MPT backbone is strictly frozen in these main experiments. Trainable heads use training-only PCA and inner-group epoch selection. Virtual attention uses a learned nonchemical query over real host-node embeddings plus specified edge length;its real-atom bank is not an anion coordination number. The random control is a frozen random encoder,not a fully trained network. Orange dots are group-balanced MAEs. Small parent-view pretraining/partial-layer pilots are excluded from this matched endpoint figure.')
    fig,axes=plt.subplots(1,3,figsize=(16.8,4.8),layout='constrained');order=['physics','embedding','physics_embedding','neural_Ridge','physics_BVSE','physics_embedding_BVSE','inner_selected_ensemble'];labels={'physics':'Physics XGB','embedding':'Graph-PCA XGB','physics_embedding':'Physics + graph XGB','neural_Ridge':'ALIGNN + Ridge','physics_BVSE':'Physics + BVSE XGB','physics_embedding_BVSE':'Physics + graph + BVSE','inner_selected_ensemble':'Inner-weighted ensemble'}
    for ax,t in zip(axes,'ABC'):panel(ax,primary(hybrid,t),order,labels,t+' · '+('61 cathode paths' if t=='A' else '1,681 LiTraj paths'))
    fig.suptitle('Cooperative learning: no neural contribution is forced',fontsize=16);save(fig,'CP21_05_cooperative','All views use identical outer rows and per-fold graph PCA. Ensemble weights come only from inner grouped OOF predictions on the predefined grid,including zero neural weight. The ensemble neural member is frozen ALIGNN+Ridge rather than the separately exported regularized MLP. A uses historical LOGO;B/C use structure-held-out fivefold. No outer-score-selected architecture or calibrated uncertainty claim is made.')
    (folder/'figure_manifest.json').write_text(json.dumps(dict(style=dict(navy=NAVY,orange=ORANGE),figures=registry),indent=2)+'\n');verify();log('UIUC_figures_rendered',figures=len(registry));print('Rendered',len(registry),'PNG/SVG pairs with captions')
if __name__=='__main__':main()
