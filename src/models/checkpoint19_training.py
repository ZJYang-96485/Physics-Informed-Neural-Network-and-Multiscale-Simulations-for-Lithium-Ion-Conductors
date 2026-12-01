"""Small prespecified grouped XGBoost selection with training-only preprocessing.

Individual DFT barriers only. No calculations, data acquisition, neural models,
row-random splits, target-derived predictors, or calibrated uncertainty claims.
"""
from __future__ import annotations
from dataclasses import dataclass
import hashlib,json
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold
from sklearn.metrics import mean_absolute_error,mean_squared_error,r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from xgboost import XGBRegressor


def identifier_hash(ids):
    return hashlib.sha256('\n'.join(sorted(map(str,ids))).encode()).hexdigest()


def metrics(actual,prediction,groups):
    actual=np.asarray(actual,float);prediction=np.asarray(prediction,float);groups=np.asarray(groups)
    if len(actual)!=len(prediction) or len(actual)!=len(groups) or not len(actual):
        raise ValueError('Aligned nonempty actual/prediction/groups required')
    if not np.isfinite(actual).all() or not np.isfinite(prediction).all():
        raise ValueError('Finite observed and predicted barriers required')
    errors=pd.DataFrame(dict(group=groups,absolute=abs(actual-prediction))).groupby('group').absolute.mean()
    return dict(n_paths=len(actual),n_groups=len(errors),mae_eV=float(mean_absolute_error(actual,prediction)),
                rmse_eV=float(np.sqrt(mean_squared_error(actual,prediction))),
                r2=float(r2_score(actual,prediction)) if len(actual)>1 and np.ptp(actual)>0 else np.nan,
                group_balanced_mae_eV=float(errors.mean()),max_group_mae_eV=float(errors.max()))


def split_groups(data,protocol):
    if protocol=='threefold':
        for fold in [1,2,3]:
            test=data.cp4_threefold_fold.eq(fold)
            train=~test
            if set(data.loc[train,'connected_group'])&set(data.loc[test,'connected_group']):
                raise ValueError('Frozen outer fold leaks a connected group')
            yield 'fold_'+str(fold),data.loc[train].copy(),data.loc[test].copy()
    elif protocol=='LOGO':
        for group in sorted(data.connected_group.unique()):
            yield 'leave_'+group,data.loc[data.connected_group.ne(group)].copy(),data.loc[data.connected_group.eq(group)].copy()
    else:raise ValueError('Unknown grouped validation protocol')


def retained_features(train,features,compact=False):
    if len(features)!=len(set(features)):raise ValueError('Duplicate feature names')
    if not np.isfinite(train[features].to_numpy(float)).all():raise ValueError('No missing/nonfinite feature imputation is permitted')
    if not compact:return list(features),{}
    kept=[];excluded={}
    for feature in features:
        values=train[feature].to_numpy(float)
        if np.std(values)<=1e-12:
            excluded[feature]='constant in this training split';continue
        previous=None
        for other in kept:
            if abs(float(np.corrcoef(values,train[other].to_numpy(float))[0,1]))>=.98:
                previous=other;break
        if previous:
            excluded[feature]='training-only absolute Pearson >=0.98 with '+previous
        else:kept.append(feature)
    if not kept:raise ValueError('No variable compact features in this training split')
    return kept,excluded


@dataclass
class FittedConfiguration:
    estimator:object
    features:list
    exclusions:dict
    model_id:str
    parameter_id:str
    training_ids_sha256:str

    def predict(self,data):
        values=data[self.features]
        if not np.isfinite(values.to_numpy(float)).all():raise ValueError('Finite complete candidate features required')
        return np.asarray(self.estimator.predict(values),float)


class SelectionEngine:
    def __init__(self,feature_sets,protocol):
        self.feature_sets=feature_sets;self.protocol=protocol
        self.fit_count=0;self.fit_lineage=[]

    def fit(self,train,model_id,parameter_id,context):
        features,excluded=retained_features(train,self.feature_sets[model_id],compact=model_id=='M9')
        params={**self.protocol['common_XGBoost_parameters'],
                **self.protocol['parameter_candidates'][parameter_id],'importance_type':'gain'}
        model=XGBRegressor(**params)
        model.fit(train[features],train.migration_barrier_eV.to_numpy(float))
        self.fit_count+=1
        self.fit_lineage.append(dict(context=context,model_id=model_id,parameter_id=parameter_id,
            n_train=len(train),n_train_groups=train.connected_group.nunique(),
            train_group_ids=';'.join(sorted(train.connected_group.unique())),
            training_ids_sha256=identifier_hash(train.canonical_path_id),
            training_path_ids=';'.join(train.canonical_path_id),
            actual_feature_names=';'.join(features),n_features=len(features),
            excluded_training_only=json.dumps(excluded,sort_keys=True),target_units='eV'))
        return FittedConfiguration(model,features,excluded,model_id,parameter_id,identifier_hash(train.canonical_path_id))

    def select(self,outer_train,context,forbidden_groups=()):
        groups=outer_train.connected_group
        if groups.nunique()<3:raise ValueError('At least three training groups required for inner grouped selection')
        if set(groups)&set(forbidden_groups):raise ValueError('Outer held-out group supplied to selector')
        candidates=[]
        folds=list(GroupKFold(n_splits=3).split(outer_train,groups=groups))
        for model_id in ['M2','M8','M9']:
            for parameter_id in self.protocol['parameter_candidates']:
                actual=[];prediction=[];held_groups=[];widths=[]
                for inner,(train_positions,test_positions) in enumerate(folds,1):
                    train=outer_train.iloc[train_positions];test=outer_train.iloc[test_positions]
                    if set(train.connected_group)&set(test.connected_group):raise ValueError('Inner group leakage')
                    fitted=self.fit(train,model_id,parameter_id,context+':inner_'+str(inner))
                    actual.extend(test.migration_barrier_eV);prediction.extend(fitted.predict(test));held_groups.extend(test.connected_group)
                    widths.append(len(fitted.features))
                score=metrics(actual,prediction,held_groups)
                candidates.append(dict(model_id=model_id,parameter_id=parameter_id,**score,
                    mean_retained_features=float(np.mean(widths)),maximum_retained_features=max(widths),
                    context=context,selection_input_group_ids=';'.join(sorted(groups.unique())),
                    selection_input_path_ids=';'.join(outer_train.canonical_path_id),
                    selection_input_sha256=identifier_hash(outer_train.canonical_path_id),
                    outer_held_out_groups=';'.join(sorted(forbidden_groups))))
        best=min(row['group_balanced_mae_eV'] for row in candidates)
        margin=self.protocol['selection']['tie_margin_eV']
        eligible=[row for row in candidates if row['group_balanced_mae_eV']<=best+margin]
        def order(row):
            params=self.protocol['parameter_candidates'][row['parameter_id']]
            return (row['mean_retained_features'],params['max_depth'],params['n_estimators'],
                    row['mae_eV'],row['model_id'],row['parameter_id'])
        chosen=min(eligible,key=order)
        for row in candidates:
            row['selected']=(row is chosen)
            row['within_practical_tie_margin']=row in eligible
            row['selection_used_outer_test_targets']=False
        return dict(chosen),candidates


def ridge_fit_predict(train,test,features):
    model=make_pipeline(StandardScaler(),Ridge(alpha=10.))
    model.fit(train[features],train.migration_barrier_eV)
    return np.asarray(model.predict(test[features]),float)
