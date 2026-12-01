"""Prepared nested grouped experiments. Default is a no-fit dry run.

Use --run only in the next explicitly requested training checkpoint. No import,
notebook execution or dry run fits an estimator. Results go to a new run folder.
"""
from pathlib import Path
import argparse,json,sys
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern,WhiteKernel,ConstantKernel
from xgboost import XGBRegressor
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3];sys.path[:0]=[str(ROOT),str(HERE)]
from checkpoint20a_preflight import verify,sha
from src.models.checkpoint19_training import metrics
FIT_CALLS=0

def group_weights(frame):
    sizes=frame.groupby('connected_group').size()
    return frame.connected_group.map(len(frame)/(len(sizes)*sizes)).to_numpy(float)

def purge_overlap(pool,test):
    required={'source_record_id','global_connected_group'}
    if not required<=set(pool) or not required<=set(test):raise ValueError('Global dependence identifiers are required for transfer')
    if pool.global_connected_group.isna().any() or test.global_connected_group.isna().any():raise ValueError('Unknown global dependence component')
    train=pool[~pool.global_connected_group.isin(test.global_connected_group)&~pool.source_record_id.isin(test.source_record_id)].copy()
    assert not set(train.global_connected_group)&set(test.global_connected_group)
    return train

class FoldTransform:
    """Train-only finite-value median fill; empty columns removed, no indicators."""
    def fit(self,frame,names,scale=False,keep_constants=False):
        forbidden={'migration_barrier_eV','actual_barrier_eV','source_record_id','connected_group','global_connected_group','upstream_jid','framework_key','source_bibtex_key','cp4_threefold_fold','highest_energy_image_index'}
        if any(name in forbidden for name in names):raise ValueError('Metadata/target supplied as predictor')
        x=frame[names].astype(float).replace([np.inf,-np.inf],np.nan)
        self.names=[name for name in names if x[name].notna().any() and (keep_constants or x[name].nunique()>1)]
        if not self.names:raise ValueError('No usable training predictors')
        self.medians=x[self.names].median();filled=x[self.names].fillna(self.medians)
        self.scaler=StandardScaler().fit(filled) if scale else None
        self.training_ids=list(frame.source_record_id)
        return self
    def transform(self,frame):
        x=frame[self.names].astype(float).replace([np.inf,-np.inf],np.nan).fillna(self.medians)
        values=self.scaler.transform(x) if self.scaler is not None else x.to_numpy(float)
        if not np.isfinite(values).all():raise ValueError('Nonfinite transformed values')
        return pd.DataFrame(values,index=frame.index,columns=self.names)

def interaction_blocks(names):
    chemistry=[f for f in names if 'host_' in f or f in {'feat_mobile_ion_Na','x20_mobile_atomic_Z'}]
    geometry=[f for f in names if f not in chemistry]
    return [block for block in [chemistry,geometry] if block]

class RecipeFit:
    def __init__(self,recipe,names):self.recipe=recipe;self.names=list(names)
    def fit(self,train):
        global FIT_CALLS
        r=self.recipe;self.training_ids=list(train.source_record_id)
        self.training_groups=set(train.connected_group)
        y=train.migration_barrier_eV.to_numpy(float)
        weights=group_weights(train) if r.get('weighting')=='equal_group' else np.ones(len(train))
        self.transformer=FoldTransform().fit(train,self.names,scale=r['kind'] in {'Ridge','GP','Linear'},keep_constants=r.get('frozen_CP19',False))
        x=self.transformer.transform(train);self.base=None
        if r['kind']=='Median':self.median=float(np.median(y));return self
        if r['kind']=='Ridge':self.model=Ridge(alpha=10.)
        elif r['kind']=='GP':
            kernel=ConstantKernel(1.,constant_value_bounds='fixed')*Matern(length_scale=np.sqrt(x.shape[1]),length_scale_bounds='fixed',nu=1.5)+WhiteKernel(.05,noise_level_bounds='fixed')
            self.model=GaussianProcessRegressor(kernel=kernel,optimizer=None,alpha=1e-8,normalize_y=True,random_state=404)
        else:
            params=dict(r['parameters'])
            if r.get('interaction_constraints'):params['interaction_constraints']=interaction_blocks(list(x.columns))
            self.model=XGBRegressor(**params)
            if r['kind']=='Residual':
                if train.connected_group.nunique()<2:raise ValueError('Cross-fitted residual baseline requires >=2 groups')
                prediction=np.empty(len(train));base_recipe={'kind':'Ridge','weighting':r['weighting']}
                for positions,held in GroupKFold(min(3,train.connected_group.nunique())).split(train,groups=train.connected_group):
                    base=RecipeFit(base_recipe,self.names).fit(train.iloc[positions])
                    prediction[held]=base.predict(train.iloc[held])[0]
                self.base=RecipeFit(base_recipe,self.names).fit(train)
                y=y-prediction
        FIT_CALLS+=1
        if r['kind']=='GP':self.model.fit(x,y)
        else:self.model.fit(x,y,sample_weight=weights)
        return self
    def predict(self,frame):
        x=self.transformer.transform(frame)
        if self.recipe['kind']=='Median':return np.full(len(frame),self.median),np.full(len(frame),np.nan)
        if self.recipe['kind']=='GP':mean,sd=self.model.predict(x,return_std=True)
        else:mean=self.model.predict(x);sd=np.full(len(frame),np.nan)
        if self.base is not None:mean=mean+self.base.predict(frame)[0]
        return np.asarray(mean,float),np.asarray(sd,float)

def select(train,recipes,feature_sets,forbidden_groups=()):
    if set(train.connected_group)&set(forbidden_groups):raise ValueError('Outer held-out group reached inner selection')
    if train.connected_group.nunique()<3:raise ValueError('At least three outer training groups required')
    scores=[]
    for name,recipe in recipes.items():
        actual=[];pred=[];groups=[]
        for positions,held in GroupKFold(3).split(train,groups=train.connected_group):
            fitted=RecipeFit(recipe,feature_sets[recipe['feature_block']]).fit(train.iloc[positions])
            values,_=fitted.predict(train.iloc[held]);actual.extend(train.iloc[held].migration_barrier_eV);pred.extend(values);groups.extend(train.iloc[held].connected_group)
        score=metrics(actual,pred,groups);scores.append(dict(recipe_id=name,**score))
    best=min(x['group_balanced_mae_eV'] for x in scores)
    band=[x for x in scores if x['group_balanced_mae_eV']<=best+.01]
    def complexity(row):
        recipe=recipes[row['recipe_id']];p=recipe['parameters']
        return (len(feature_sets[recipe['feature_block']]),recipe.get('complexity_rank',0),p.get('max_depth',0),p.get('n_estimators',0),row['mae_eV'],row['recipe_id'])
    winner=min(band,key=complexity)['recipe_id']
    return winner,scores

def load_task(task,transfer=False):
    cathode=pd.read_csv(HERE/'Checkpoint20A_XGB_Endpoint_Features_71.csv')
    roster=pd.read_csv(HERE/'Checkpoint20A_XGB_Source_Audit_619.csv')
    cathode=cathode.merge(roster[['source_record_id','global_connected_group']],on='source_record_id',validate='one_to_one')
    cathode=cathode[cathode.population_B_confirmed_cathode].copy()
    if task=='Cathode':return cathode,cathode
    path=HERE/'Checkpoint20A_XGB_Broad_Features_619.csv'
    if not path.exists():raise FileNotFoundError('Run checkpoint20a_prepare_broad_features.py explicitly before broad training. The 154 new-source records remain staged and excluded.')
    pool=pd.read_csv(path);pool=pool[pool.feature_row_eligible].copy()
    if task=='LiNa':pool=pool[pool.mobile_ion.isin(['Li','Na'])]
    pool['connected_group']=pool.global_connected_group
    cathode['x20_mobile_atomic_Z']=cathode.mobile_ion.map({'Li':3.,'Na':11.})
    return pool,cathode if transfer else pool

def outer_splits(pool,target,validation,transfer=False):
    if validation=='threefold':
        if transfer or target.connected_group.str.startswith('A-C').all():
            for fold in [1,2,3]:
                test=target[target.cp4_threefold_fold==fold]
                train=purge_overlap(pool,test) if transfer else pool[pool.cp4_threefold_fold!=fold].copy()
                yield 'fold_'+str(fold),train,test
        else:
            for i,(a,b) in enumerate(GroupKFold(3).split(target,groups=target.connected_group),1):yield 'fold_'+str(i),target.iloc[a].copy(),target.iloc[b].copy()
    else:
        for group,test in target.groupby('connected_group'):
            train=purge_overlap(pool,test) if transfer else pool[pool.connected_group!=group].copy()
            yield 'leave_'+str(group),train,test

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--run',action='store_true');parser.add_argument('--task',choices=['Cathode','General','LiNa'],default='Cathode')
    parser.add_argument('--validation',choices=['threefold','LOGO','both'],default='both');parser.add_argument('--cathode-transfer',action='store_true');parser.add_argument('--output',type=Path)
    args=parser.parse_args();verify();protocol=json.loads((HERE/'Checkpoint20A_XGB_Controlled_Protocol.json').read_text())
    for filename,key in [('Checkpoint20A_XGB_Endpoint_Features_71.csv','dataset_sha256'),('Checkpoint20A_XGB_Feature_Registry.csv','registry_sha256'),('Checkpoint20A_XGB_Source_Audit_619.csv','source_roster_sha256')]:
        if sha(HERE/filename)!=protocol[key]:raise ValueError('Protocol-pinned input changed: '+filename)
    if not args.run:
        print(json.dumps(dict(status='DRY_RUN_NO_FITS',task=args.task,validation=args.validation,cathode_transfer=args.cathode_transfer,
          candidate_recipes=list(protocol['recipes']),feature_blocks=protocol['feature_blocks'],new_model_fits=0,
          broad_feature_file_available=(HERE/'Checkpoint20A_XGB_Broad_Features_619.csv').exists(),
          new_source_154_status='staged, not admitted to pooled training'),indent=2));return
    if args.cathode_transfer and args.task=='Cathode':raise ValueError('Transfer requires a broad task')
    if args.output is None:raise ValueError('--run requires a new, explicit --output directory')
    output=args.output.resolve()
    if output.exists():raise FileExistsError('Refuse to overwrite a run directory')
    pool,target=load_task(args.task,args.cathode_transfer)
    sets={k:list(v) for k,v in protocol['feature_blocks'].items()}
    recipes={k:dict(v) for k,v in protocol['recipes'].items()}
    if args.task=='General':
        sets={k:['x20_mobile_atomic_Z' if f=='feat_mobile_ion_Na' else f for f in v] for k,v in sets.items()}
        # Frozen CP19 ion encoding is incompatible with non-Li/Na rows.
        recipes={k:v for k,v in recipes.items() if not v.get('frozen_CP19')}
    output.mkdir(parents=True);predictions=[];trials=[];lineage=[]
    validations=['threefold','LOGO'] if args.validation=='both' else [args.validation]
    for validation in validations:
        for split,train,test in outer_splits(pool,target,validation,args.cathode_transfer):
            if set(train.connected_group)&set(test.connected_group) and not args.cathode_transfer:raise ValueError('Outer group overlap')
            if args.cathode_transfer:assert not set(train.global_connected_group)&set(test.global_connected_group)
            forbidden=tuple(test.global_connected_group) if args.cathode_transfer else tuple(test.connected_group)
            winner,inner=select(train,recipes,sets,forbidden)
            trials.extend(dict(validation=validation,split_id=split,**row) for row in inner)
            comparisons={**{name:{'kind':name,'feature_block':'CP19_12','weighting':'unweighted'} for name in ['Median','Ridge','GP']},
              **recipes,'Nested_selected':recipes[winner]}
            for model,recipe in comparisons.items():
                fitted=RecipeFit(recipe,sets[recipe['feature_block']]).fit(train);values,sd=fitted.predict(test)
                spread=np.full(len(test),np.nan)
                if model=='Nested_selected':
                    groups=sorted(train.connected_group.unique());rng=np.random.default_rng(404)
                    draws=[]
                    for dropped in rng.permutation(groups)[:protocol['uncertainty_max_delete_group_models']]:
                        sample=train[train.connected_group!=dropped].copy()
                        if sample.connected_group.nunique()<2:continue
                        draws.append(RecipeFit(recipe,sets[recipe['feature_block']]).fit(sample).predict(test)[0])
                    if len(draws)>=2:spread=np.std(draws,axis=0,ddof=1)
                for i,row in enumerate(test.itertuples()):
                    predictions.append(dict(task=args.task,cathode_transfer=args.cathode_transfer,validation=validation,split_id=split,model_id=model,
                      selected_recipe=winner if model=='Nested_selected' else model,source_record_id=row.source_record_id,mobile_ion=row.mobile_ion,connected_group=row.connected_group,
                      actual_barrier_eV=row.migration_barrier_eV,prediction_eV=values[i],GP_model_sd_eV=sd[i],train_delete_group_model_spread_eV=spread[i],
                      uncertainty_calibrated=False,n_train=len(train),n_test=len(test),negative_raw_prediction=values[i]<0))
                lineage.append(dict(validation=validation,split_id=split,model_id=model,training_ids=';'.join(train.source_record_id),test_ids=';'.join(test.source_record_id),
                  train_groups=';'.join(sorted(set(train.connected_group))),test_groups=';'.join(sorted(set(test.connected_group))),features=';'.join(fitted.transformer.names)))
            if args.cathode_transfer:
                cpool,_=load_task('Cathode');matched=purge_overlap(cpool,test)
                if len(matched):
                    reference_recipe=protocol['recipes']['X0_CP19_fixed']
                    reference=RecipeFit(reference_recipe,protocol['feature_blocks']['CP19_12']).fit(matched)
                    values,_=reference.predict(test)
                    for value,row in zip(values,test.itertuples()):predictions.append(dict(task=args.task,cathode_transfer=True,validation=validation,split_id=split,model_id='CP19_configuration_matched_cathode_only',source_record_id=row.source_record_id,mobile_ion=row.mobile_ion,connected_group=row.connected_group,actual_barrier_eV=row.migration_barrier_eV,prediction_eV=value,uncertainty_calibrated=False,n_train=len(matched),n_test=len(test)))
            # Fixed block ablations are descriptive; never fed into selection above.
            for block,names in sets.items():
                recipe={**protocol['feature_ablation_recipe'],'feature_block':block}
                fitted=RecipeFit(recipe,names).fit(train);values,_=fitted.predict(test)
                for value,row in zip(values,test.itertuples()):predictions.append(dict(task=args.task,cathode_transfer=args.cathode_transfer,validation=validation,split_id=split,model_id='Ablation_'+block,source_record_id=row.source_record_id,mobile_ion=row.mobile_ion,connected_group=row.connected_group,actual_barrier_eV=row.migration_barrier_eV,prediction_eV=value,uncertainty_calibrated=False,n_train=len(train),n_test=len(test)))
    pd.DataFrame(predictions).to_csv(output/'predictions.csv',index=False);pd.DataFrame(trials).to_csv(output/'inner_selection.csv',index=False);pd.DataFrame(lineage).to_csv(output/'split_lineage.csv',index=False)
    result=[]
    frame=pd.DataFrame(predictions)
    for (validation,model),part in frame.groupby(['validation','model_id']):result.append(dict(validation=validation,model_id=model,**metrics(part.actual_barrier_eV,part.prediction_eV,part.connected_group)))
    pd.DataFrame(result).to_csv(output/'metrics.csv',index=False)
    for filename,keys in [('fold_metrics.csv',['validation','model_id','split_id']),('per_group_metrics.csv',['validation','model_id','connected_group']),('ion_metrics.csv',['validation','model_id','mobile_ion'])]:
        rows=[]
        for labels,part in frame.groupby(keys):
            rows.append(dict(zip(keys,labels))|metrics(part.actual_barrier_eV,part.prediction_eV,part.connected_group))
        pd.DataFrame(rows).to_csv(output/filename,index=False)
    (output/'run_manifest.json').write_text(json.dumps(dict(task=args.task,transfer=args.cathode_transfer,fit_calls=FIT_CALLS,protocol_sha256=sha(HERE/'Checkpoint20A_XGB_Controlled_Protocol.json'),
      scientific_status='developmental grouped evaluation; no confirmatory claim or production-model promotion',uncertainty='GP assumption-dependent SD and train-only delete-group model spread; uncalibrated',no_commit_push=True),indent=2)+'\n');verify()

if __name__=='__main__':main()
