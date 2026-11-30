"""Prepared, DISABLED-BY-DEFAULT future grouped evaluation entry point.

This module defines future estimator calls but does not import an estimator,
construct a model, fit, search or evaluate when imported. Checkpoint18 only
parses this code and checks the disabled branch. It has NOT been empirically
tested with a fitted estimator; that must occur in an authorized later checkpoint.
"""
import numpy as np
import pandas as pd
from .checkpoint18_target_contract import prepare_numeric_handoff


def regression_metrics(actual,predicted,groups):
    actual=np.asarray(actual,float);predicted=np.asarray(predicted,float);groups=np.asarray(groups)
    if actual.shape!=predicted.shape or actual.ndim!=1 or not len(actual) or len(groups)!=len(actual):
        raise ValueError('Aligned nonempty prediction and family arrays required')
    if not np.isfinite(actual).all() or not np.isfinite(predicted).all():raise ValueError('Finite prediction metrics required')
    errors=actual-predicted;denominator=float(np.sum((actual-actual.mean())**2))
    family_errors=pd.Series(abs(errors)).groupby(groups).mean()
    return dict(MAE_log10=float(abs(errors).mean()),RMSE_log10=float(np.sqrt(np.mean(errors**2))),
        R2=float(1-np.sum(errors**2)/denominator) if denominator>0 else np.nan,
        equal_family_MAE_log10=float(family_errors.mean()),samples=len(actual),families=len(family_errors))


def family_bootstrap_interval(actual,predicted,groups,repeats=2000,seed=404):
    regression_metrics(actual,predicted,groups)
    errors=pd.Series(abs(np.asarray(actual)-np.asarray(predicted))).groupby(np.asarray(groups)).mean().to_numpy()
    rng=np.random.default_rng(seed);means=rng.choice(errors,size=(repeats,len(errors)),replace=True).mean(axis=1)
    return tuple(float(v) for v in np.quantile(means,[.025,.975]))


def paired_family_error_difference(actual,candidate,baseline,groups,repeats=2000,seed=404):
    """Candidate-minus-baseline equal-family MAE, conditional on fixed OOF data.

    Families are resampled jointly for both predictors. This preserves pairing;
    bootstrapping their marginal errors separately would lose that covariance.
    The interval excludes estimator-refit and physical-target systematic
    uncertainty. It is not a p-value or a simultaneous model-selection guarantee.
    No estimator is imported, constructed or fitted by this metric helper.
    """
    regression_metrics(actual,candidate,groups);regression_metrics(actual,baseline,groups)
    group=np.asarray(groups)
    if group.ndim!=1 or pd.isna(group).any() or any(not str(g).strip() for g in group):
        raise ValueError('Complete aligned family identifiers required')
    if isinstance(repeats,(bool,np.bool_)) or not isinstance(repeats,(int,np.integer)) or repeats<1:
        raise ValueError('Positive integer bootstrap repeats required')
    a=np.asarray(actual,float);c=np.asarray(candidate,float);b=np.asarray(baseline,float)
    per_family=pd.Series(abs(a-c)-abs(a-b)).groupby(group,sort=True).mean()
    if len(per_family)<2:raise ValueError('At least two families required for a family-bootstrap comparison')
    values=per_family.to_numpy();rng=np.random.default_rng(seed)
    means=rng.choice(values,size=(int(repeats),len(values)),replace=True).mean(axis=1)
    low,high=np.quantile(means,[.025,.975])
    return dict(equal_family_MAE_difference_log10=float(values.mean()),
        paired_bootstrap_lower95_log10=float(low),paired_bootstrap_upper95_log10=float(high),
        difference_convention='candidate minus median baseline; negative favors candidate',
        families=len(values),samples=len(a),bootstrap_repeats=int(repeats),seed=int(seed),
        uncertainty_scope='conditional saved held-out predictions; no estimator refit, target-systematic or simultaneous-comparison uncertainty')


def summarize_paired_predictions(predictions,repeats=2000,seed=404):
    """Compare explicitly aligned saved out-of-family predictions, without fits.

    Missing/duplicate observations or differing actual/family labels are rejected
    instead of silently using an intersection. Each CV method stays separate.
    This helper can be verified with hand-specified arrays during preparation.
    """
    columns=['method','model','observation_id','structural_family',
             'actual_log10_mobility','predicted_log10_mobility']
    if not set(columns)<=set(predictions.columns) or predictions.empty:
        raise ValueError('Nonempty saved prediction table with explicit identities required')
    if predictions[columns[:4]].isna().any().any():raise ValueError('Missing prediction identity')
    if predictions.duplicated(['method','model','observation_id']).any():raise ValueError('Duplicate out-of-family prediction')
    records=[]
    for method,g in predictions.groupby('method',sort=True):
        baseline=g[g.model.eq('median')].set_index('observation_id')
        if baseline.empty:raise ValueError('Median baseline absent for method '+str(method))
        for model,c in g[~g.model.eq('median')].groupby('model',sort=True):
            c=c.set_index('observation_id')
            if set(c.index)!=set(baseline.index):raise ValueError('Candidate/baseline populations differ; no silent intersection')
            c=c.loc[baseline.index]
            if (not c.structural_family.equals(baseline.structural_family) or
                not np.array_equal(c.actual_log10_mobility.to_numpy(),baseline.actual_log10_mobility.to_numpy())):
                raise ValueError('Candidate/baseline actual values or family labels differ')
            records.append(dict(method=method,candidate=model,baseline='median',
                **paired_family_error_difference(baseline.actual_log10_mobility,c.predicted_log10_mobility,
                    baseline.predicted_log10_mobility,baseline.structural_family,repeats,seed)))
    return pd.DataFrame(records)


def grouped_evaluate_accepted_population(frame,features,registry,physical_records,root,*,execute_training=False):
    """Future fixed-config median/Ridge/XGBoost, GroupKFold3 plus LOFO.

    An explicit later authorization must enable this entry point. Passing the
    flag does not bypass physical provenance, feature or independent-family gates.
    Literature holdout data must never be passed as training/selection records.
    All preprocessing is instantiated and fitted separately in each training fold.
    """
    if execute_training is not True:
        raise RuntimeError('ML fitting disabled for Checkpoint18; no estimator imported or constructed')
    handoff=prepare_numeric_handoff(frame,features,registry,physical_records,root)
    # Lazy imports are intentionally below BOTH the explicit and physical gates.
    import json
    from pathlib import Path
    from sklearn.dummy import DummyRegressor
    from sklearn.linear_model import Ridge
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import GroupKFold,LeaveOneGroupOut
    from xgboost import XGBRegressor
    design=json.loads((Path(root)/'results/ml/checkpoint18_feature_set_manifest.json').read_text())
    config={k:v for k,v in design['models_to_compare']['XGBoost'].items() if k!='not_executed'}
    X,y,groups=handoff['X'],handoff['y'],handoff['groups'];predictions=[];fold_metrics=[]
    for method,splitter in [('GroupKFold3',GroupKFold(3)),('LeaveOneFamilyOut',LeaveOneGroupOut())]:
        for fold,(train,test) in enumerate(splitter.split(X,y,groups),1):
            if set(groups[train])&set(groups[test]):raise AssertionError('Structural family leakage across folds')
            keep=np.ptp(X[train],axis=0)>0
            # An intercept-only representation is explicit if every approved
            # predictor is constant; no physical descriptor is fabricated.
            train_X=X[train][:,keep] if keep.any() else np.zeros((len(train),1))
            test_X=X[test][:,keep] if keep.any() else np.zeros((len(test),1))
            models={'median':DummyRegressor(strategy='median'),
                'Ridge_fixed_alpha10':make_pipeline(StandardScaler(),Ridge(alpha=10.)),
                'XGBoost_fixed_configuration':XGBRegressor(**config)}
            for model_name,model in models.items():
                model.fit(train_X,y[train]);prediction=model.predict(test_X)
                for i,value in zip(test,prediction):
                    predictions.append(dict(method=method,fold=fold,model=model_name,
                        observation_id=handoff['observation_ids'][i],structural_family=groups[i],
                        actual_log10_mobility=y[i],predicted_log10_mobility=float(value)))
                fold_metrics.append(dict(method=method,fold=fold,model=model_name,
                    train_samples=len(train),train_families=len(set(groups[train])),
                    varying_predictors_in_training_fold=int(keep.sum()),
                    **regression_metrics(y[test],prediction,groups[test])))
    predictions=pd.DataFrame(predictions);summary=[]
    for (method,model),g in predictions.groupby(['method','model']):
        if not g.observation_id.is_unique:raise AssertionError('Each method must predict every observation once')
        low,high=family_bootstrap_interval(g.actual_log10_mobility,g.predicted_log10_mobility,g.structural_family)
        summary.append(dict(method=method,model=model,
            **regression_metrics(g.actual_log10_mobility,g.predicted_log10_mobility,g.structural_family),
            equal_family_MAE_bootstrap_lower95=low,equal_family_MAE_bootstrap_upper95=high))
    return dict(summary=pd.DataFrame(summary),fold_metrics=pd.DataFrame(fold_metrics),
                out_of_family_predictions=predictions,hyperparameter_search_executed=False,
                paired_baseline_comparisons=summarize_paired_predictions(predictions),
                protocol_id=handoff['protocol_id'],target_physics_model_id=handoff['target_physics_model_id'],
                target_harmonic_approximation=handoff['target_harmonic_approximation'],
                fixed_configuration_only=True,gate=handoff['gate'])
