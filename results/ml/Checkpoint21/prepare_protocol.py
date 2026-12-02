"""Freeze bounded classical/neural hypotheses and splits before new scores."""
from pathlib import Path
import json,sys,copy
import pandas as pd
from sklearn.model_selection import GroupKFold
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];sys.path.insert(0,str(OUT))
from preflight import initialize,verify,sha,log

def main():
    initialize();folder=OUT/'XGBoost';folder.mkdir(exist_ok=True)
    if (folder/'training_protocol.json').exists():raise FileExistsError('Immutable CP21 protocol already exists')
    gate=json.loads((OUT/'Tests/geometry_data_tests_v1.json').read_text());assert gate['status']=='passed'
    data=pd.read_csv(OUT/'Data/LiTraj_Path_Manifest.csv');groups=data.structure_equivalence_group
    cathode=pd.read_csv(ROOT/'results/ml/Checkpoint20B/Validation/split_manifest.csv');splits=[]
    for r in cathode.to_dict('records'):
        splits.append(dict(task_population='A_cathode61',validation=r['protocol']+'_'+r['validation'],split_id=r['split_id'],group_field=r['grouping_field'],train_ids=r['train_ids'],test_ids=r['test_ids'],inner_kind='group3',primary=r['protocol']=='A_historical',source='exact CP20B memberships'))
    for n,(a,b) in enumerate(GroupKFold(5).split(data,groups=groups),1):
        splits.append(dict(task_population='LiTraj1681',validation='structure_equivalence_5fold',split_id='fold_'+str(n),group_field='structure_equivalence_group',train_ids=';'.join(data.iloc[a].source_record_id),test_ids=';'.join(data.iloc[b].source_record_id),inner_kind='group3',primary=True,source='coordinate-evidenced826 blocks; labels not used to choose folds'))
    train=data[data['_split'].isin(['train','val'])];test=data[data['_split']=='test']
    splits.append(dict(task_population='LiTraj1681',validation='published_split_replication',split_id='official_test',group_field='material_id',train_ids=';'.join(train.source_record_id),test_ids=';'.join(test.source_record_id),inner_kind='published_row5',primary=False,source='original distributed split; species-equivalence overlaps explicitly retained for reproduction only'))
    parent=pd.read_csv(OUT/'Data/LiTraj_Structure_Manifest.csv').set_index('material_id');data['composition_group']=data.material_id.map(parent.composition_group)
    for n,(a,b) in enumerate(GroupKFold(5).split(data,groups=data.composition_group),1):
        splits.append(dict(task_population='LiTraj1681',validation='composition_family_sensitivity',split_id='fold_'+str(n),group_field='composition_group',train_ids=';'.join(data.iloc[a].source_record_id),test_ids=';'.join(data.iloc[b].source_record_id),inner_kind='fixed_control_only',primary=False,source='composition-family blocking sensitivity; not verified crystallographic phases'))
    pd.DataFrame(splits).to_csv(OUT/'Data/Validation_Split_Manifest_v1.csv',index=False)
    blocks=json.loads((folder/'feature_blocks_v1.json').read_text());old=json.loads((ROOT/'results/ml/Checkpoint20B/XGBoost/training_protocol.json').read_text());blocks['CP20B_compact19']=old['feature_blocks']['Endpoint_compact']
    tree=dict(objective='reg:squarederror',n_estimators=180,max_depth=2,learning_rate=.04,min_child_weight=5,reg_lambda=15.,reg_alpha=.1,subsample=.8,colsample_bytree=.8,random_state=2101,n_jobs=1,tree_method='hist',verbosity=0)
    recipes={}
    def add(name,family,params=None,weighting='equal_group',block='Combined_Physics',**extra):recipes[name]=dict(family=family,parameters=params or {},weighting=weighting,feature_block=block,**extra)
    add('Median','Median',weighting='unweighted');add('BalancedMedian','BalancedMedian')
    for alpha in [1.,10.]:add('Ridge_'+str(int(alpha)),'Ridge',dict(alpha=alpha))
    add('GP_fixed','GP',weighting='unweighted')
    for leaf,depth,mf in [(2,None,.75),(4,8,1.)]:
        params=dict(n_estimators=200,max_depth=depth,min_samples_leaf=leaf,max_features=mf,random_state=2101,n_jobs=1)
        add('RF_leaf'+str(leaf),'RF',params|dict(bootstrap=True));add('ExtraTrees_leaf'+str(leaf),'ExtraTrees',params|dict(bootstrap=False))
    add('XGB_shallow','XGB',tree);add('XGB_depth3','XGB',tree|dict(n_estimators=250,max_depth=3,learning_rate=.03,reg_lambda=10.))
    for depth,lam,child in [(3,20.,5),(6,5.,2)]:add('XGBRF_depth'+str(depth),'XGBRF',dict(n_estimators=200,max_depth=depth,learning_rate=1.,subsample=.8,colsample_bynode=.8,reg_lambda=lam,min_child_weight=child,objective='reg:squarederror',random_state=2101,n_jobs=1,tree_method='hist',verbosity=0))
    for C in [1.,10.]:add('SVR_C'+str(int(C)),'SVR',dict(C=C,epsilon=.05,kernel='rbf',gamma='scale'))
    for alpha,gamma in [(1.,1.),(.1,.5)]:add('KRR_alpha'+str(alpha),'KRR',dict(alpha=alpha,gamma_multiplier=gamma))
    for n in [5,15]:add('KNN_'+str(n),'KNN',dict(n_neighbors=n,weights='distance'),weighting='unweighted')
    for block in ['CP19_12','CP20A_35','Literature_Voronoi']:add('XGB_'+block,'XGB',tree,block=block)
    add('XGB_absolute','XGB',tree|dict(objective='reg:absoluteerror'));add('XGB_pseudohuber','XGB',tree|dict(objective='reg:pseudohubererror',huber_slope=.25,min_child_weight=1))
    corrections={k:copy.deepcopy(v) for k,v in recipes.items() if v['family'] in ['Ridge','RF','XGBRF','XGB'] and v['feature_block']=='Combined_Physics'}
    for k,v in corrections.items():v['use_BVSE']=True
    corrections['Raw_BVSE']=dict(family='Raw_BVSE',parameters={},weighting='unweighted',feature_block='BVSE_scalar',use_BVSE=True)
    corrections['Linear_BVSE']=dict(family='Linear',parameters={},weighting='equal_group',feature_block='BVSE_scalar',use_BVSE=True)
    corrections['Residual_XGB']=dict(family='XGB',parameters=tree,weighting='equal_group',feature_block='Combined_Physics',use_BVSE=True,target_mode='residual_BVSE')
    corrections['Ridge_BVSE']=dict(family='Ridge',parameters={'alpha':10.},weighting='equal_group',feature_block='BVSE_scalar',use_BVSE=True)
    protocol=dict(version='CP21_controlled_v1',created_before_new_model_scores=True,hypothesis_source='Literature/Literature_Hypotheses_v1.csv',hypothesis_sha256=sha(OUT/'Literature/Literature_Hypotheses_v1.csv'),
      task_contracts_sha256=sha(OUT/'task_contracts_v1.json'),feature_blocks=blocks,endpoint_recipes=recipes,multifidelity_recipes=corrections,
      primary_seed=2101,sensitivity_seeds=[2102,2103],selection='inner equal-group MAE;0.01eV practical band then simpler family/fewer features/shallow depth/tree count; never select from outer predictions',
      preprocessing='training-only numeric median;drop all-missing/constants;standardize Ridge/GP/SVR/KRR/KNN;no source/framework/target feature',
      weights=dict(unweighted='1',equal_group='N/(G*n_g)',tempered='n_g^(-1/2) normalized mean1'),
      source_refit_controls='CP20B saved predictions compared on identical A memberships; no historical weight replacement',
      ablations='fixed shallow XGB equal-group on all blocks;descriptive,not used to select outer results',
      sensitivities='fixed Combined_Physics XGB/RF unweighted/equal/tempered;XGB squared/absolute/pseudoHuber/log1p targets;three seeds;all eV metrics on inverse-transformed raw predictions',
      importance='native XGB TreeSHAP;held-out block permutations;training-only top-feature-out;leave-block-out;fold/seed rank Spearman and selection frequencies;not causal',
      retrospective='separate TaskD completed-path peak geometry;not admitted to endpoint matrices',
      split_sha256=sha(OUT/'Data/Validation_Split_Manifest_v1.csv'),feature_table_hashes={name:sha(OUT/'Data'/name) for name in ['Cathode_Physics_Features_v1.csv','LiTraj_Physics_Features_v1.csv']},
      neural=dict(encoder='verified frozen bulk MPT;no overlapping barrier-finetuned weights',N1='Ridge/linear and small MLP regularized readouts;global/local ablations',
        N2='virtual midpoint token over real node features;no dummy elemental embedding',N3='ordered synthetic snapshots only with explicit verified geometry/collision gates',
        strict_pretraining_purge='all held-out structure-equivalence groups removed from BVSE supervision and DFT fitting;pilot initially restricted to source-verified DFT-parent universe',
        full_backbone='do not unfreeze on61 cathode paths;partial last-layer pilot only with passed CPU memory/speed gate',
        pilot_budget='profile then bounded few-epoch pilot;no automatic full122k supervised run',
        no_outer_epoch_selection=True),
      no_commit_push=True,new154_training=False,published_score_not_a_promise=True)
    (folder/'training_protocol.json').write_text(json.dumps(protocol,indent=2)+'\n');log('model_protocol_frozen',command=' '.join(sys.argv),endpoint_recipes=len(recipes),correction_recipes=len(corrections),splits=len(splits),sha256=sha(folder/'training_protocol.json'));verify();print('Frozen',len(recipes),'endpoint recipes,',len(corrections),'correction recipes,',len(splits),'splits')

if __name__=='__main__':main()
