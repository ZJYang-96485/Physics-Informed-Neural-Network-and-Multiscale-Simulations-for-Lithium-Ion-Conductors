"""CP20B train-only learning primitives; no automatic fitting on import."""
from pathlib import Path
import sys,json,warnings
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern,WhiteKernel,ConstantKernel
from xgboost import XGBRegressor
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'results/ml/Checkpoint20A/XGBoost')]
from checkpoint20a_training import FoldTransform
from src.models.checkpoint19_training import metrics
FIT_LOG=[];WARNING_LOG=[]

def weights(frame,kind='equal_group'):
    if kind=='unweighted':return np.ones(len(frame))
    size=frame.groupby('fit_group').size();n=frame.fit_group.map(size).to_numpy(float)
    if kind=='equal_group':w=1/n
    elif kind=='tempered_group':w=1/np.sqrt(n)
    else:raise ValueError('Unknown training weighting')
    return w/w.mean()
def weighted_median(y,w):
    y,w=np.asarray(y,float),np.asarray(w,float);order=np.argsort(y,kind='stable');y,w=y[order],w[order]
    total=w.sum();cumulative=np.cumsum(w);index=int(np.searchsorted(cumulative,total/2,side='left'))
    if index+1<len(y) and np.isclose(cumulative[index],total/2,atol=1e-12,rtol=1e-12):return float((y[index]+y[index+1])/2)
    return float(y[index])
def interaction_groups(names,mode):
    if mode=='none':return None
    chemistry=[x for x in names if 'host_' in x or x in {'feat_mobile_ion_Na','x20_mobile_atomic_Z'}]
    if mode=='within':groups=[chemistry,[x for x in names if x not in chemistry]]
    elif mode=='physical':
        ion=[x for x in names if x in {'feat_mobile_ion_Na','x20_mobile_atomic_Z','x20_initial_anion_cn_3A','x20_delta_anion_cn_3A'}]
        host=[x for x in names if x in chemistry and x not in ion or x in {'x20_line_anion_clearance_A','x20_initial_anion_min_A','x20_delta_anion_min_A'}]
        groups=[ion,host,[x for x in names if x not in ion+host]]
    else:raise ValueError('Unknown interaction policy')
    groups=[g for g in groups if g]
    if sorted(x for g in groups for x in g)!=sorted(names):raise ValueError('Constraint groups must be disjoint and exhaustive')
    return groups

class Fitted:
    def __init__(self,recipe,names,context=''):
        self.recipe=dict(recipe);self.names=list(names);self.context=context;self.base=None
    def fit(self,train):
        r=self.recipe;y=train.migration_barrier_eV.to_numpy(float);w=weights(train,r.get('weighting','unweighted'))
        self.ids=list(train.source_record_id);self.groups=sorted(train.fit_group.unique());kind=r['kind']
        if kind in {'Median','BalancedMedian'}:
            self.transformer=None
            self.median=float(np.median(y)) if kind=='Median' else weighted_median(y,weights(train,'equal_group'))
            return self
        self.transformer=FoldTransform().fit(train,self.names,scale=kind in {'Ridge','GP','Linear'},keep_constants=r.get('frozen_CP19',False))
        x=self.transformer.transform(train)
        if kind=='Ridge':self.estimator=Ridge(alpha=10.)
        elif kind=='GP':
            kernel=ConstantKernel(1.,'fixed')*Matern(np.sqrt(x.shape[1]),length_scale_bounds='fixed',nu=1.5)+WhiteKernel(.05,'fixed')
            self.estimator=GaussianProcessRegressor(kernel=kernel,optimizer=None,alpha=1e-8,normalize_y=True,random_state=404)
        else:
            params=dict(r['parameters']);constraints=interaction_groups(list(x.columns),r.get('interaction_mode','none'))
            if constraints:params['interaction_constraints']=constraints
            self.estimator=XGBRegressor(**params)
            if kind=='Residual':
                if train.fit_group.nunique()<2:raise ValueError('Residual cross-fitting requires two training groups')
                prediction=np.empty(len(train));base={'kind':'Ridge','weighting':r['weighting']}
                for i,(a,b) in enumerate(GroupKFold(min(3,train.fit_group.nunique())).split(train,groups=train.fit_group)):
                    f=Fitted(base,self.names,self.context+f':base_inner{i}').fit(train.iloc[a]);prediction[b]=f.predict(train.iloc[b])[0]
                self.base=Fitted(base,self.names,self.context+':base_full').fit(train);y=y-prediction
        with warnings.catch_warnings(record=True) as notices:
            warnings.simplefilter('always')
            if kind=='GP':self.estimator.fit(x,y)
            else:self.estimator.fit(x,y,sample_weight=w)
        WARNING_LOG.extend(dict(context=self.context,message=str(n.message)) for n in notices)
        FIT_LOG.append(dict(context=self.context,kind=kind,train_ids=';'.join(self.ids),train_groups=';'.join(self.groups),n_train=len(train),n_groups=len(self.groups),features=';'.join(self.transformer.names),
          weighting=r.get('weighting','unweighted'),weight_mean=float(w.mean()),weight_min=float(w.min()),weight_max=float(w.max()),weight_effective_count=float(w.sum()**2/(w@w))))
        return self
    def predict(self,frame):
        if self.recipe['kind'] in {'Median','BalancedMedian'}:return np.full(len(frame),self.median),np.full(len(frame),np.nan)
        x=self.transformer.transform(frame)
        if self.recipe['kind']=='GP':value,sd=self.estimator.predict(x,return_std=True)
        else:value=self.estimator.predict(x);sd=np.full(len(frame),np.nan)
        if self.base is not None:value=value+self.base.predict(frame)[0]
        return np.asarray(value,float),np.asarray(sd,float)

def choose(train,recipes,blocks,context,forbidden_ids=()):
    if set(train.source_record_id)&set(forbidden_ids):raise ValueError('Outer test record passed to selector')
    if train.fit_group.nunique()<3:raise ValueError('Three inner training groups unavailable')
    results=[]
    for name,recipe in recipes.items():
        yy=[];pp=[];gg=[]
        for fold,(a,b) in enumerate(GroupKFold(3).split(train,groups=train.fit_group),1):
            if set(train.iloc[a].fit_group)&set(train.iloc[b].fit_group):raise ValueError('Inner grouping violation')
            fitted=Fitted(recipe,blocks[recipe['feature_block']],context+f':inner:{name}:{fold}').fit(train.iloc[a])
            prediction,_=fitted.predict(train.iloc[b]);yy.extend(train.iloc[b].migration_barrier_eV);pp.extend(prediction);gg.extend(train.iloc[b].fit_group)
        results.append(dict(recipe_id=name,**metrics(yy,pp,gg)))
    best=min(x['group_balanced_mae_eV'] for x in results);band=[x for x in results if x['group_balanced_mae_eV']<=best+.01]
    def order(row):
        r=recipes[row['recipe_id']];p=r['parameters']
        return (len(blocks[r['feature_block']]),r.get('complexity_rank',1),p.get('max_depth',0),p.get('n_estimators',0),row['mae_eV'],row['recipe_id'])
    selected=min(band,key=order)['recipe_id']
    for row in results:row['selected']=row['recipe_id']==selected
    return selected,results

def export_fit(fitted,folder,stem):
    """Native XGB tensors and JSON numerical transforms, never pickle."""
    folder=Path(folder);folder.mkdir(exist_ok=True,parents=True)
    t=fitted.transformer
    state=dict(recipe=fitted.recipe,names=t.names,medians={k:float(v) for k,v in t.medians.items()},
      scale_mean=t.scaler.mean_.tolist() if t.scaler is not None else None,scale_std=t.scaler.scale_.tolist() if t.scaler is not None else None,
      training_ids=fitted.ids,training_groups=fitted.groups)
    if fitted.recipe['kind']=='Ridge':state.update(coef=fitted.estimator.coef_.tolist(),intercept=float(fitted.estimator.intercept_))
    elif fitted.recipe['kind'] in {'Median','BalancedMedian'}:state['median']=fitted.median
    else:
        file=folder/(stem+'.model.json');fitted.estimator.save_model(file);state['native_model']=file.name
    if fitted.base is not None:
        export_fit(fitted.base,folder,stem+'_base');state['base_state']=stem+'_base.state.json'
    (folder/(stem+'.state.json')).write_text(json.dumps(state,indent=2)+'\n')
    return state

def predict_export(frame,folder,stem):
    from xgboost import Booster,DMatrix
    folder=Path(folder);s=json.loads((folder/(stem+'.state.json')).read_text())
    x=frame[s['names']].astype(float).fillna(pd.Series(s['medians'])).to_numpy()
    if s['scale_mean'] is not None:x=(x-np.array(s['scale_mean']))/np.array(s['scale_std'])
    if s['recipe']['kind']=='Ridge':value=x@np.array(s['coef'])+s['intercept']
    elif s['recipe']['kind'] in {'Median','BalancedMedian'}:value=np.full(len(frame),s['median'])
    else:
        model=Booster();model.load_model(folder/s['native_model']);value=model.predict(DMatrix(pd.DataFrame(x,columns=s['names'])))
    if s.get('base_state'):value=value+predict_export(frame,folder,stem+'_base')
    return np.asarray(value,float)
