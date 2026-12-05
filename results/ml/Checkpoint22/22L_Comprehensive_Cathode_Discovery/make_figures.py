"""Traceable UIUC scientific plots of measured inventory and frozen inference."""
import numpy as np,pandas as pd
from common import *
from portfolio import BASE
environment()
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,ListedColormap,LogNorm
N='#13294B';O='#E84A27';G='#707372';LIGHT='#e4e7eb';PALE='#f7b6a6'
LABEL={'LMSO':'Li₂MnSiO₄','LFP':'LiFePO₄','LCO':'LiCoO₂','LMO':'LiMn₂O₄','LNMO':'LiNi₀.₅Mn₁.₅O₄','LMP':'LiMnPO₄',
 'LFSO':'Li₂FeSiO₄','LFPP':'Li₂FeP₂O₇','LFSF':'LiFeSO₄F','LFPOF':'Li₂FePO₄F','NMC811':'NMC811',
 'NFP_O':'NaFePO₄ (olivine)','NVP':'Na₃V₂(PO₄)₃','NFPP':'Na₂FeP₂O₇','NTMO':'Na₀.₄₄MnO₂'}
FIGS=['CP22L_01_material_universe','CP22L_02_computational_coverage','CP22L_03_missing_inputs',
 'CP22L_04_priority_sensitivity','CP22L_05_frozen_BC_predictions','CP22L_06_legacy_A_diagnostics',
 'CP22L_07_applicability','CP22L_08_replay_and_literature','CP22L_09_framework_and_literature_coverage']
def csv(n):return pd.read_csv(OUT/n)
def work():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,
        'text.color':N,'axes.labelcolor':N,'axes.titlecolor':N,'legend.frameon':False,'svg.fonttype':'none'})
    folder=OUT/'figures';folder.mkdir(exist_ok=True);sources=[]
    def save(fig,number,caption,files):
        name=FIGS[number-1]
        for ext in ['png','svg']:fig.savefig(folder/(name+'.'+ext),dpi=240,facecolor='white',bbox_inches='tight')
        plt.close(fig);(folder/(name+'_caption.md')).write_text(caption+'\n')
        for file in files:sources.append(dict(figure=name,source_file=file,source_sha256=sha(OUT/file),new_model_fitting=False,new_physical_simulation=False))
    s=csv('fifteen_material_shortlist.csv').set_index('candidate_id').loc[BASE]
    all_candidates=csv('expanded_candidate_discovery.csv')
    fig,axes=plt.subplots(1,2,figsize=(11,5.1),layout='constrained',gridspec_kw={'width_ratios':[2,1]})
    families=s.groupby(['family','mobile_ion']).size().unstack(fill_value=0).sort_index();y=np.arange(len(families))
    axes[0].barh(y,families.get('Li',0),color=N,label='Li systems');axes[0].barh(y,families.get('Na',0),left=families.get('Li',0),color=O,label='Na systems')
    axes[0].set(yticks=y,yticklabels=families.index,xticks=range(4),xlabel='Nominal material systems',title='A   Fifteen-system portfolio');axes[0].invert_yaxis();axes[0].legend(loc='lower right')
    x=np.arange(2);w=.32
    for offset,ion,color in [(-w/2,'Li',N),(w/2,'Na',O)]:
        values=[int(all_candidates.mobile_ion.eq(ion).sum()),int(s.mobile_ion.eq(ion).sum())]
        bars=axes[1].bar(x+offset,values,w,color=color,label=ion);axes[1].bar_label(bars,padding=3)
    axes[1].set(xticks=x,xticklabels=['Discovery','Portfolio'],ylabel='Material systems',ylim=(0,28),title='B   Li / Na balance')
    save(fig,1,'Discovery contains 36 annotated nominal systems (30 locally represented computational leads and six literature extensions). The final portfolio has 11 Li and 4 Na systems across 9 nominal families. Formula/phase families are research categories, not counts of globally independent experimental crystals. Source: expanded_candidate_discovery.csv and fifteen_material_shortlist.csv.',['expanded_candidate_discovery.csv','fifteen_material_shortlist.csv'])
    columns=['source_name_DFT_paths','LiTraj_DFT_paths','BVEL_formula_lead_crystals','optimized_BVSE_formula_lead_paths','source_framework_blocks','exact_original_DFT_BVSE_pairs']
    v=s[columns].to_numpy(float);fig,ax=plt.subplots(figsize=(11.3,8.3),layout='constrained')
    cmap=LinearSegmentedColormap.from_list('uiuc_count',['#f0f2f5',N]);cmap.set_bad('white')
    ax.imshow(np.ma.masked_equal(v,0),aspect='auto',cmap=cmap,norm=LogNorm(vmin=1,vmax=max(v.max(),2)))
    ax.set_xticks(range(len(columns)),['Literature Em\nsource paths','LiTraj DFT\nprofile paths','BVEL crystal\nformula leads','Optimized BVSE\nformula-lead paths','Literature host\ncoordinate blocks','Original exact\nDFT–BVSE pairs'])
    ax.xaxis.tick_top();ax.tick_params(length=0,pad=10);ax.set_yticks(range(15),[LABEL[c] for c in BASE])
    for i in range(15):
        for j in range(len(columns)):
            value=v[i,j];ax.text(j,i,str(int(value)),ha='center',va='center',color='white' if value>15 else N)
    ax.set_title('Computational coverage by source and counting unit',loc='left',pad=55,fontweight='bold')
    ax.set_xlabel('Counts are not additive. Formula leads require phase/defect/path verification.',labelpad=14)
    save(fig,2,'Counts preserve target/fidelity distinctions. Original Em source paths can lack a unique mover; local structural availability is not readiness. Host-coordinate blocks are diagnostic units, not independent experimental phases. Optimized BVSE formula leads are not matched DFT pairs. Zero denotes no audited record in that source product. Source: shortlist_DFT_BVSE_coverage_matrix.csv.',['shortlist_DFT_BVSE_coverage_matrix.csv'])
    availability=csv('candidate_prediction_coverage_final.csv').set_index('candidate_id')
    data=np.c_[(s.source_name_DFT_paths+s.LiTraj_DFT_paths)>0,availability.loc[BASE].available_paths>0,
        s.exact_original_DFT_BVSE_pairs>0,availability.loc[BASE].actual_inference_executed,s.local_imaging_catalogue_scans>0,s.independent_external_path_validation]
    fig,ax=plt.subplots(figsize=(10,8.1),layout='constrained');ax.imshow(data.astype(int),cmap=ListedColormap([LIGHT,N]),vmin=0,vmax=1,aspect='auto')
    ax.set_xticks(range(6),['Local DFT\nsource records','Qualified input\nfor a saved model','Exact paired\nBVSE input','Actual frozen\ninference','Local imaging\ncatalogue lead','New independent\npath validation'])
    ax.xaxis.tick_top();ax.tick_params(length=0,pad=9);ax.set_yticks(range(15),[LABEL[c] for c in BASE])
    for i in range(15):
        for j in range(6):ax.text(j,i,'Yes' if data[i,j] else '—',ha='center',va='center',color='white' if data[i,j] else G)
    ax.set_title('Available inputs and remaining qualification gaps',loc='left',pad=50,fontweight='bold')
    save(fig,3,'Presence is checked by source/path contract, not inferred from formula. Valid input/inference includes conditional legacy diagnostics and LMSO proposals; it does not establish effective transport prediction. Catalogue metadata are not acquired/segmented volumes. No independently matched external validation path is available. Sources: shortlist and final prediction coverage.',['fifteen_material_shortlist.csv','candidate_prediction_coverage_final.csv'])
    sensitivity=csv('prioritization_sensitivity.csv');names=['scientific_diversity','computational_readiness','engineering_microstructure']
    rank=sensitivity.pivot(index='candidate_id',columns='scenario',values='planning_rank').loc[BASE,names]
    fig,ax=plt.subplots(figsize=(8.5,8),layout='constrained');ax.imshow((rank<=15).to_numpy(int),cmap=ListedColormap([LIGHT,N]),vmin=0,vmax=1,aspect='auto')
    ax.set_xticks(range(3),['Scientific\ndiversity','Computational\nreadiness','Engineering /\nmicrostructure']);ax.xaxis.tick_top();ax.tick_params(length=0,pad=9)
    ax.set_yticks(range(15),[LABEL[c] for c in BASE])
    for i in range(15):
        for j in range(3):ax.text(j,i,str(int(rank.iloc[i,j])),ha='center',va='center',color='white' if rank.iloc[i,j]<=15 else G)
    ax.set_title('Research allocation sensitivity',loc='left',pad=50,fontweight='bold');ax.set_xlabel('Numbers are planning ranks; navy indicates the first fifteen. No weighted performance score.')
    save(fig,4,'Explicit scenario changes test the research allocation. Scientific diversity is the fixed controlled-comparison plan; other scenarios use documented lexicographic evidence priorities. LMSO remains included. No prediction magnitude or barrier value enters the ranking. These are not predicted performance or synthesis-readiness ranks. Source: prioritization_sensitivity.csv.',['prioritization_sensitivity.csv','six_dimension_evidence_scorecard.csv'])
    summary=csv('candidate_prediction_summary.csv');targets=csv('DFT_LiNa_path_inventory.csv').set_index('source_record_id')
    primary=summary[summary.model_series.eq('CP22D_frozen_outer') & summary.candidate_id.isin(BASE)]
    def pathlabel(pid,cid):return (pid.replace('CP22I_P','LMSO proposal 0→') if pid.startswith('CP22I') else cid+' '+pid.replace('LiTrajDFT:',''))
    fig,axes=plt.subplots(1,2,figsize=(13.6,6.8),layout='constrained')
    for ax,task,title in [(axes[0],'B','A   Structural inputs'),(axes[1],'C','B   Original paired BVSE added')]:
        group=primary[primary.task.eq(task)];paths=sorted(group.path_id.unique(),key=lambda p:(not p.startswith('LiTraj'),p));labels=[]
        for i,pid in enumerate(paths):
            q=group[group.path_id.eq(pid)];cid=q.candidate_id.iloc[0];labels.append(pathlabel(pid,cid))
            for family,color,offset,marker in [('XGBoost',N,-.12,'o'),('AIGINN',O,.12,'s')]:
                r=q[q.family.eq(family)].iloc[0];ax.errorbar(r.mean_prediction_eV,i+offset,xerr=r.seed_SD_eV,fmt=marker,color=color,capsize=2,label=family if i==0 else None)
            if pid in targets.index:ax.scatter(targets.loc[pid,'target_eV'],i,c=G,marker='|',s=130,label='Archived DFT range' if i==0 else None)
        ax.set(yticks=range(len(paths)),yticklabels=labels,xlabel='Sampled-profile energy range (eV)',title=title);ax.invert_yaxis();ax.grid(axis='x',alpha=.15)
        ax.legend(loc='upper center',bbox_to_anchor=(.5,-.12),fontsize=8,ncol=2)
    save(fig,5,'Frozen CP22D mean predictions and seed standard deviations on selected source paths and four existing LMSO proposals. B/C share the sampled-profile-range target but use different inputs; they are not directional barriers. Source-path models exclude the corresponding outer coordinate group. LMSO proposals remain unrelaxed and qualified with limitations. Grey marks are archived development labels, not new external validation. Source CSV also includes a separate two-path LNP reserve control and a CP21 all-data baseline excluded from this figure.',['candidate_prediction_summary.csv','DFT_LiNa_path_inventory.csv'])
    legacy=summary[summary.model_series.eq('CP21_A_legacy')];paths=sorted(legacy.path_id.unique(),key=lambda p:(legacy[legacy.path_id.eq(p)].candidate_id.iloc[0],p))
    fig,ax=plt.subplots(figsize=(9.5,6.8),layout='constrained');labels=[]
    for i,pid in enumerate(paths):
        q=legacy[legacy.path_id.eq(pid)];labels.append(q.candidate_id.iloc[0]+' · '+pid)
        for family,color,offset,marker in [('XGBoost',N,-.1,'o'),('AIGINN',O,.1,'s')]:
            v=q[q.family.eq(family)].mean_prediction_eV.iloc[0];ax.scatter(v,i+offset,color=color,marker=marker,label=family if i==0 else None)
    ax.set(yticks=range(len(paths)),yticklabels=labels,xlabel='Legacy source-reported Em prediction (eV)',title='Legacy cathode-model diagnostics');ax.invert_yaxis();ax.grid(axis='x',alpha=.15);ax.legend(loc='upper center',bbox_to_anchor=(.5,-.10),ncol=2)
    save(fig,6,'Actual frozen CP21 Task A queries on 14 valid source endpoint pairs. These all-data legacy models include three historical NAMP training geometries and heterogeneous target conventions; every output carries that caveat. NAMP and unresolved-mover structures are never query inputs. Values are diagnostic, not new external validation or reliable material rankings. The narrow output spread should not be interpreted as physical equivalence of the materials.',['candidate_prediction_summary.csv','NAMP_structural_quarantine_manifest.csv'])
    p=csv('candidate_predictions_per_model_seed.csv');counts=p.groupby(['task','family','applicability']).size().unstack(fill_value=0)
    fig,axes=plt.subplots(1,2,figsize=(11,4.9),layout='constrained',gridspec_kw={'width_ratios':[1.7,1]})
    left=np.zeros(len(counts));y=np.arange(len(counts))
    for cat,color in [('IN_DOMAIN_EXPLORATORY',N),('LIMITED_DOMAIN',PALE),('OUT_OF_DOMAIN',O)]:
        values=counts.get(cat,pd.Series(0,index=counts.index)).to_numpy();axes[0].barh(y,values,left=left,color=color,label=cat.replace('_',' ').capitalize());left+=values
    axes[0].set(yticks=y,yticklabels=[a+' · '+b for a,b in counts.index],xlabel='Scalar prediction outputs',title='A   Input-domain classification');axes[0].invert_yaxis();axes[0].legend(loc='upper center',bbox_to_anchor=(.5,-.13),fontsize=8,ncol=2)
    av=availability.loc[BASE];v=[int(av.actual_inference_executed.sum()),int((~av.actual_inference_executed).sum())]
    bars=axes[1].bar([0,1],v,color=[N,LIGHT]);axes[1].bar_label(bars,padding=3);axes[1].set(xticks=[0,1],xticklabels=['Actual\ninference','Input\nunavailable'],ylabel='Shortlisted systems',ylim=(0,10),title='B   Seven of fifteen')
    save(fig,7,'Domain classes describe input support, not probabilities of accurate physical prediction. Legacy A has training-quality limitations; LMSO proposals have unrelaxed endpoints. A range/latent-envelope violation flags one output as out of domain. C neural counts include seven CP21 all-data seen-path baseline outputs, identified separately in the source CSV. Three seeds do not increase independent sample size. GP posterior artifacts are unavailable for new inference.',['candidate_predictions_per_model_seed.csv','prediction_applicability.csv','candidate_prediction_coverage_final.csv'])
    comparison=csv('prediction_source_comparisons.csv');q=comparison[comparison.quantitative_comparison_permitted & comparison.model_id.str.startswith('D_')]
    q=q.groupby(['path_id','task','family']).agg(actual=('source_value_eV','first'),prediction=('prediction_eV','mean')).reset_index()
    fig,axes=plt.subplots(1,2,figsize=(11.7,4.9),layout='constrained')
    for (task,family),r in q.groupby(['task','family']):axes[0].scatter(r.actual,r.prediction,c=N if family=='XGBoost' else O,marker='o' if task=='B' else '^',label=task+' · '+family,alpha=.8,s=35)
    top=max(q.actual.max(),q.prediction.max())*1.08;axes[0].plot([0,top],[0,top],color=G,lw=1,ls='--');axes[0].set(xlim=(0,top),ylim=(0,top),xlabel='Archived DFT profile range (eV)',ylabel='Frozen prediction mean (eV)',title='A   Same-source replay: seven paths');axes[0].legend(fontsize=8)
    lc=csv('literature_prediction_compatibility.csv');bc=csv('published_barrier_prediction_compatibility.csv')
    values=[len(lc),len(bc)];bars=axes[1].bar([0,1],values,color=[LIGHT,PALE]);axes[1].bar_label(bars,padding=3)
    axes[1].set(xticks=[0,1],xticklabels=['Typed published\nobservations','Published barrier\ncontext rows'],ylabel='Evidence records',ylim=(0,max(values)*1.3),title='B   Zero new matched external paths')
    axes[1].text(.5,-.20,'Errors withheld for unlike quantities\nor unverified path correspondence',ha='center',va='top',transform=axes[1].transAxes,fontsize=9)
    save(fig,8,'Left: three-seed means on seven archived development paths across three nominal systems; the LNP reserve control is included. No new external test or model selection is performed. Right: literature evidence cannot be assigned migration-energy errors without a matching target/path contract. Diffusivity/conductivity and profile ranges are distinct; the two published barrier-context rows also lack exact phase/defect/path matches. No independent external accuracy or uncertainty-coverage claim is made.',['prediction_source_comparisons.csv','literature_prediction_compatibility.csv','published_barrier_prediction_compatibility.csv'])
    refs=csv('literature_evidence_database.csv')
    primary_refs=refs[refs.original_research]
    total=[];new=[]
    for cid in BASE:
        r=primary_refs[primary_refs.candidate_ids.str.split(';').map(lambda ids:cid in ids)]
        total.append(len(r));new.append(int(r.evidence_origin.str.startswith('CP22L').sum()))
    fig,axes=plt.subplots(1,2,figsize=(12,8),layout='constrained',sharey=True)
    y=np.arange(15)
    axes[0].barh(y-.16,s.source_framework_blocks,height=.30,color=N,label='Literature host blocks')
    axes[0].barh(y+.16,s.LiTraj_coordinate_blocks,height=.30,color=O,label='LiTraj parent blocks')
    axes[0].set(yticks=y,yticklabels=[LABEL[c] for c in BASE],xlabel='Source-specific coordinate blocks',title='A   Structural coverage');axes[0].invert_yaxis()
    axes[0].legend(loc='upper center',bbox_to_anchor=(.5,-.09),fontsize=9)
    axes[1].barh(y,np.array(total)-new,color=N,label='Preserved primary references')
    axes[1].barh(y,new,left=np.array(total)-new,color=O,label='New primary references')
    axes[1].set(xlabel='Distinct primary references per material',title='B   Primary literature coverage')
    axes[1].legend(loc='upper center',bbox_to_anchor=(.5,-.09),fontsize=9)
    for i,n in enumerate(total):axes[1].text(n+.12,i,str(n),va='center',fontsize=9)
    axes[1].set_xlim(0,max(total)+2)
    save(fig,9,'Left: source-specific coordinate blocking units, not globally certified independent phases; cross-source blocks are not added. Right: distinct DOI-verified primary references per system, separating inherited and new investigation. A paper covering several materials appears in each relevant material row. Reference presence does not establish full-text/SI access or complete coverage of every evidence category. Sources: shortlist and literature evidence database.',['fifteen_material_shortlist.csv','literature_evidence_database.csv'])
    pd.DataFrame(sources).to_csv(OUT/'figure_source_manifest.csv',index=False)
INPUTS=[OUT/n for n in ['fifteen_material_shortlist.csv','expanded_candidate_discovery.csv','shortlist_DFT_BVSE_coverage_matrix.csv','candidate_prediction_coverage_final.csv',
    'prioritization_sensitivity.csv','six_dimension_evidence_scorecard.csv','candidate_prediction_summary.csv','DFT_LiNa_path_inventory.csv','NAMP_structural_quarantine_manifest.csv',
    'candidate_predictions_per_model_seed.csv','prediction_applicability.csv','prediction_source_comparisons.csv','literature_prediction_compatibility.csv','published_barrier_prediction_compatibility.csv','literature_evidence_database.csv']]
INPUTS += [Path(__file__),OUT/'common.py',OUT/'portfolio.py']
OUTPUTS=['figure_source_manifest.csv']+[f'figures/{f}.{ext}' for f in FIGS for ext in ['png','svg']]+[f'figures/{f}_caption.md' for f in FIGS]
if __name__=='__main__':stage('08b_review_figures',INPUTS,OUTPUTS,work)
