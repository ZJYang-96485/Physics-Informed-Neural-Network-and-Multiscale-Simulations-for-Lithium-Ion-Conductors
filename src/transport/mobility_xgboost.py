"""Executable guarded median/Ridge/XGBoost family-grouped modeling workflow."""
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import GroupKFold, LeaveOneGroupOut
from sklearn.metrics import mean_absolute_error,mean_squared_error,r2_score
from sklearn.inspection import permutation_importance
from xgboost import XGBRegressor
from .dft_provenance import target_gate
from .feature_engineering import assert_features_safe

CONFIG=dict(n_estimators=120,learning_rate=.03,max_depth=2,min_child_weight=3,
            subsample=.8,colsample_bytree=.8,reg_alpha=.1,reg_lambda=5.,gamma=0.,
            objective='reg:squarederror',tree_method='hist',n_jobs=1,random_state=404)

def models():
    return {'median':DummyRegressor(strategy='median'),
            'ridge':make_pipeline(StandardScaler(),Ridge(alpha=10.)),
            'xgboost':XGBRegressor(**CONFIG)}

def assert_group_split(groups,train,test):
    if set(np.asarray(groups)[train]) & set(np.asarray(groups)[test]):
        raise ValueError('Structural-family leakage across folds')

def metrics(actual,predicted,groups):
    errors=np.abs(np.asarray(actual)-np.asarray(predicted)); mae=float(errors.mean())
    physical=np.abs(np.power(10.,actual)-np.power(10.,predicted))
    return dict(mae_log10=mae,rmse_log10=float(np.sqrt(mean_squared_error(actual,predicted))),
                r2=float(r2_score(actual,predicted)) if len(actual)>1 and np.var(actual)>0 else np.nan,
                spearman=float(spearmanr(actual,predicted).statistic) if np.std(predicted)>0 else np.nan,
                group_balanced_mae=float(pd.Series(errors).groupby(np.asarray(groups)).mean().mean()),
                mae_physical_cm2_Vs=float(physical.mean()),factor_of_error=10.**mae)

def group_bootstrap_mae(actual,predicted,groups,seed=404,repeats=1000):
    e=pd.Series(np.abs(np.asarray(actual)-np.asarray(predicted))).groupby(np.asarray(groups)).mean()
    rng=np.random.default_rng(seed); draws=rng.choice(e.to_numpy(),(repeats,len(e)),replace=True).mean(axis=1)
    return np.quantile(draws,[.025,.975]).tolist()

def grouped_evaluate(frame,features):
    permitted,message=target_gate(frame)
    if not permitted: raise ValueError('Training blocked: '+message)
    assert_features_safe(features)
    if not np.isfinite(frame[features].to_numpy(float)).all():
        raise ValueError('Complete finite approved features required')
    rows=[]; importance=[]
    y=frame.log10_mu_charge_cm2_Vs.to_numpy(float); groups=frame.structural_family.to_numpy()
    for protocol,splitter in [('GroupKFold',GroupKFold(3)),('LOGO',LeaveOneGroupOut())]:
        for fold,(train,test) in enumerate(splitter.split(frame[features],y,groups),1):
            assert_group_split(groups,train,test)
            for name,model in models().items():
                model.fit(frame.iloc[train][features],y[train]); predicted=model.predict(frame.iloc[test][features])
                for index,p in zip(test,predicted):
                    rows.append(dict(protocol=protocol,fold=fold,model=name,observation_id=frame.iloc[index].observation_id,
                        structural_family=groups[index],actual=y[index],predicted=float(p),mobile_ion=frame.iloc[index].mobile_ion,
                        temperature_K=frame.iloc[index].temperature_K,soc=frame.iloc[index].soc))
                if name=='xgboost':
                    perm=permutation_importance(model,frame.iloc[test][features],y[test],scoring='neg_mean_absolute_error',n_repeats=10,random_state=404)
                    for f,g,p in zip(features,model.feature_importances_,perm.importances_mean):
                        importance.append(dict(protocol=protocol,fold=fold,feature=f,gain=float(g),permutation_mae=float(p)))
    predictions=pd.DataFrame(rows); summary=[]
    for (protocol,model),g in predictions.groupby(['protocol','model']):
        lower,upper=group_bootstrap_mae(g.actual,g.predicted,g.structural_family)
        summary.append(dict(protocol=protocol,model=model,**metrics(g.actual,g.predicted,g.structural_family),group_bootstrap_low=lower,group_bootstrap_high=upper))
    return pd.DataFrame(summary),predictions,pd.DataFrame(importance)

def fit_final(frame,features):
    ready,reason=target_gate(frame)
    if not ready: raise ValueError('Training blocked: '+reason)
    assert_features_safe(features)
    model=models()['xgboost']; model.fit(frame[features],frame.log10_mu_charge_cm2_Vs)
    return model

def predict_new_material(model,frame,features,protocol_id):
    assert_features_safe(features)
    if model is None: raise ValueError('No validated mobility model: target gate has not passed')
    if not frame.protocol_id.eq(protocol_id).all(): raise ValueError('Prediction protocol mismatch')
    if not np.isfinite(frame[features].to_numpy(float)).all(): raise ValueError('Incomplete new-material descriptors')
    prediction=model.predict(frame[features]); return pd.DataFrame({'log10_mu_charge_cm2_Vs':prediction,'mu_charge_cm2_Vs':10.**prediction})

def plot_model_diagnostics(predictions,importance):
    """Visible diagnostic figures after the physical gate passes."""
    import matplotlib.pyplot as plt
    selected=predictions[(predictions.protocol=='GroupKFold') & (predictions.model=='xgboost')].copy()
    if selected.empty: raise ValueError('No validated out-of-family predictions to plot')
    residual=selected.actual-selected.predicted
    fig,axes=plt.subplots(2,2,figsize=(9,7))
    axes[0,0].scatter(selected.actual,selected.predicted)
    limits=[min(selected.actual.min(),selected.predicted.min()),max(selected.actual.max(),selected.predicted.max())]
    axes[0,0].plot(limits,limits,'--',color='gray'); axes[0,0].set(xlabel='Calculated log10 mobility',ylabel='Predicted log10 mobility')
    axes[0,1].hist(residual); axes[0,1].set(xlabel='Residual (log10 mobility)',ylabel='Count')
    axes[1,0].scatter(selected.predicted,residual); axes[1,0].axhline(0,color='gray'); axes[1,0].set(xlabel='Predicted log10 mobility',ylabel='Residual')
    pd.Series(np.abs(residual).to_numpy()).groupby(selected.structural_family.to_numpy()).mean().plot.bar(ax=axes[1,1]); axes[1,1].set_ylabel('Group MAE (log10 mobility)')
    fig.tight_layout(); plt.show()
    for method in ['gain','permutation_mae']:
        importance.groupby('feature')[method].mean().sort_values().plot.barh(title=method); plt.tight_layout(); plt.show()
    for condition in ['mobile_ion','temperature_K','soc']:
        display_frame=selected.assign(abs_error=np.abs(residual)).groupby(condition,dropna=False).abs_error.agg(['mean','count'])
        print(condition,display_frame.to_string())

def plot_physical_relationships(frame):
    import matplotlib.pyplot as plt
    for x in ['temperature_K','soc','vacancy_fraction','volume_per_atom_A3','mean_mobile_anion_min_A']:
        if x in frame and frame[x].notna().any():
            frame.plot.scatter(x=x,y='log10_mu_charge_cm2_Vs'); plt.tight_layout(); plt.show()
    for group in ['structural_family','mobile_ion']:
        if group in frame:
            frame.boxplot(column='log10_mu_charge_cm2_Vs',by=group,rot=60); plt.tight_layout(); plt.show()
