"""Bounded classical models with fold-local transformations and fit lineage."""
from pathlib import Path
import sys,json,time,warnings,hashlib
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge,LinearRegression
from sklearn.ensemble import RandomForestRegressor,ExtraTreesRegressor
from sklearn.neighbors import KNeighborsRegressor
from sklearn.svm import SVR
from sklearn.kernel_ridge import KernelRidge
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern,WhiteKernel,ConstantKernel
from sklearn.model_selection import GroupKFold,KFold
from sklearn.metrics import mean_absolute_error,mean_squared_error,r2_score
from xgboost import XGBRegressor,XGBRFRegressor,Booster,DMatrix
PARTITIONS={};FIT_LOG=[];WARNINGS=[]

def weight_values(frame,kind):
    sizes=frame.groupby('fit_group').size();n=frame.fit_group.map(sizes).to_numpy(float)
    if kind=='unweighted':return np.ones(len(frame))
    if kind=='equal_group':w=1/n
    elif kind=='tempered':w=1/np.sqrt(n)
    else:raise ValueError('Unknown training weight policy')
    return w/w.mean()

def weighted_median(y,w):
    order=np.argsort(y,kind='stable');y=np.array(y)[order];w=np.array(w)[order];c=np.cumsum(w);i=int(np.searchsorted(c,c[-1]/2))
    return float((y[i]+y[i+1])/2) if i+1<len(y) and np.isclose(c[i],c[-1]/2,atol=1e-12,rtol=1e-12) else float(y[i])

def metrics(y,p,groups,materials=None):
    y,p=np.asarray(y,float),np.asarray(p,float);g=np.asarray(groups);error=abs(y-p)
    grouped=pd.DataFrame(dict(group=g,error=error)).groupby('group').error.mean()
    return dict(n_paths=len(y),n_groups=len(grouped),mae_eV=float(error.mean()),group_balanced_mae_eV=float(grouped.mean()),max_group_mae_eV=float(grouped.max()),
      rmse_eV=float(np.sqrt(mean_squared_error(y,p))),r2=float(r2_score(y,p)) if len(y)>1 else np.nan,bias_eV=float((y-p).mean()),
      structure_ID_mae_eV=float(pd.DataFrame(dict(material=materials,error=error)).groupby('material').error.mean().mean()) if materials is not None else np.nan,negative_predictions=int(sum(p<0)))

def partition(frame,context):
    ids=list(frame.source_record_id);key=hashlib.sha256(json.dumps(sorted(zip(ids,map(str,frame.fit_group))),separators=(',',':')).encode()).hexdigest()
    if key not in PARTITIONS:PARTITIONS[key]=dict(source_record_ids=ids,fit_groups=list(frame.fit_group),contexts=[])
    if context not in PARTITIONS[key]['contexts']:PARTITIONS[key]['contexts'].append(context)
    return key

class Transform:
    def fit(self,frame,names,scale=False):
        self.names=[];self.exclusions={};self.medians={};self.scaler=None
        for name in names:
            x=frame[name].to_numpy(float);valid=np.isfinite(x)
            if not valid.any():self.exclusions[name]='all missing in current training partition';continue
            median=float(np.median(x[valid]));clean=np.where(valid,x,median)
            if np.ptp(clean)<=1e-12:self.exclusions[name]='constant in current training partition';continue
            self.names.append(name);self.medians[name]=median
        if not self.names:raise ValueError('No variable features remain')
        x=self._array(frame)
        if scale:self.scaler=StandardScaler().fit(x)
        return self
    def _array(self,frame):
        x=frame[self.names].to_numpy(dtype=np.float64,copy=True)
        for j,name in enumerate(self.names):x[~np.isfinite(x[:,j]),j]=self.medians[name]
        return x
    def transform(self,frame):
        x=self._array(frame)
        if self.scaler is not None:x=self.scaler.transform(x)
        return pd.DataFrame(x,columns=self.names,index=frame.index)
    def state(self):return dict(names=self.names,medians=self.medians,exclusions=self.exclusions,mean=self.scaler.mean_.tolist() if self.scaler is not None else None,scale=self.scaler.scale_.tolist() if self.scaler is not None else None)

class Fitted:
    def __init__(self,recipe,blocks,context):self.recipe=dict(recipe);self.blocks=blocks;self.context=context
    def fit(self,train):
        started=time.monotonic();r=self.recipe;family=r['family'];self.training_ids=list(train.source_record_id);self.partition_id=partition(train,self.context)
        weighting=r['weighting'] if family not in ['GP','KNN'] else 'unweighted';w=weight_values(train,weighting);target=train.target_eV.to_numpy(float)
        if family=='Median':self.constant=float(np.median(target));self.transformer=None
        elif family=='BalancedMedian':self.constant=weighted_median(target,weight_values(train,'equal_group'));self.transformer=None
        elif family=='Raw_BVSE':self.transformer=None
        else:
            names=[] if r['feature_block']=='BVSE_scalar' else list(self.blocks[r['feature_block']])
            if r.get('use_BVSE'):names+=['BVSE_input_eV']
            self.transformer=Transform().fit(train,list(dict.fromkeys(names)),scale=family in ['Linear','Ridge','GP','KNN','SVR','KRR']);x=self.transformer.transform(train)
            p=dict(r['parameters'])
            if family=='Ridge':model=Ridge(**p)
            elif family=='Linear':model=LinearRegression()
            elif family=='RF':model=RandomForestRegressor(**p)
            elif family=='ExtraTrees':model=ExtraTreesRegressor(**p)
            elif family=='XGB':model=XGBRegressor(**p)
            elif family=='XGBRF':
                with warnings.catch_warnings(record=True) as constructor_notices:
                    warnings.simplefilter('always');model=XGBRFRegressor(**p)
                WARNINGS.extend(dict(context=self.context,message=str(z.message)) for z in constructor_notices)
            elif family=='SVR':model=SVR(**p)
            elif family=='KRR':model=KernelRidge(alpha=p['alpha'],kernel='rbf',gamma=p['gamma_multiplier']/len(self.transformer.names))
            elif family=='KNN':p['n_neighbors']=min(p['n_neighbors'],len(train));model=KNeighborsRegressor(**p)
            elif family=='GP':model=GaussianProcessRegressor(kernel=ConstantKernel(1.,'fixed')*Matern(np.sqrt(len(self.transformer.names)),length_scale_bounds='fixed',nu=1.5)+WhiteKernel(.05,'fixed'),optimizer=None,normalize_y=True,random_state=2101)
            else:raise ValueError('Unsupported family '+family)
            if r.get('target_mode')=='residual_BVSE':target=target-train.BVSE_input_eV.to_numpy(float)
            if r.get('target_mode')=='log1p':target=np.log1p(target)
            with warnings.catch_warnings(record=True) as notices:
                warnings.simplefilter('always')
                if family in ['GP','KNN']:model.fit(x,target)
                else:model.fit(x,target,sample_weight=w)
            WARNINGS.extend(dict(context=self.context,message=str(z.message)) for z in notices);self.model=model
        FIT_LOG.append(dict(context=self.context,partition_id=self.partition_id,family=family,recipe_id=r.get('recipe_id',''),n_train=len(train),n_groups=train.fit_group.nunique(),weighting=weighting,
          weight_mean=float(w.mean()),weight_min=float(w.min()),weight_max=float(w.max()),effective_weight_count=float(w.sum()**2/(w@w)),
          requested_parameters=json.dumps(r['parameters'],sort_keys=True),actual_KNN_neighbors=int(self.model.n_neighbors) if family=='KNN' else np.nan,
          features=';'.join(self.transformer.names) if self.transformer is not None else '',target_mode=r.get('target_mode','direct'),seconds=time.monotonic()-started))
        return self
    def predict(self,frame,return_std=False):
        family=self.recipe['family'];sd=np.full(len(frame),np.nan)
        if family in ['Median','BalancedMedian']:value=np.full(len(frame),self.constant)
        elif family=='Raw_BVSE':value=frame.BVSE_input_eV.to_numpy(float)
        elif family=='GP':value,sd=self.model.predict(self.transformer.transform(frame),return_std=True)
        else:value=self.model.predict(self.transformer.transform(frame))
        if self.recipe.get('target_mode')=='residual_BVSE':value=value+frame.BVSE_input_eV.to_numpy(float)
        if self.recipe.get('target_mode')=='log1p':value=np.expm1(value)
        return (np.asarray(value,float),sd) if return_std else np.asarray(value,float)
    def native_shap(self,frame):
        if self.recipe['family'] not in ['XGB','XGBRF']:raise ValueError('Native TreeSHAP only for XGBoost models')
        x=self.transformer.transform(frame);contribution=self.model.get_booster().predict(DMatrix(x),pred_contribs=True);raw=self.model.predict(x)
        if not np.allclose(contribution.sum(axis=1),raw,atol=5e-5,rtol=1e-5):raise ValueError('Native SHAP additivity failed')
        return contribution,self.transformer.names

FAMILY_RANK={'Median':0,'BalancedMedian':0,'Raw_BVSE':0,'Linear':1,'Ridge':2,'GP':3,'KRR':4,'SVR':5,'KNN':6,'RF':7,'ExtraTrees':8,'XGBRF':9,'XGB':10}
def complexity(name,recipe,blocks):
    features=0 if recipe['family'] in ['Median','BalancedMedian'] else 1 if recipe['feature_block']=='BVSE_scalar' else len(blocks[recipe['feature_block']])+int(recipe.get('use_BVSE',False))
    p=recipe['parameters'];return (features,FAMILY_RANK[recipe['family']],p.get('max_depth') or 100,p.get('n_estimators',0),name)

def select(train,recipes,blocks,context,inner_kind='group3',forbidden=()):
    if set(train.source_record_id)&set(forbidden):raise ValueError('Outer target records entered selection')
    splitter=KFold(5,shuffle=False) if inner_kind=='published_row5' else GroupKFold(3);trials=[]
    for name,recipe in recipes.items():
        actual=[];predicted=[];groups=[]
        for fold,(a,b) in enumerate(splitter.split(train,groups=train.fit_group if inner_kind!='published_row5' else None),1):
            fit=Fitted(recipe|dict(recipe_id=name),blocks,context+':inner:'+name+':'+str(fold)).fit(train.iloc[a]);p=fit.predict(train.iloc[b]);actual.extend(train.iloc[b].target_eV);predicted.extend(p);groups.extend(train.iloc[b].fit_group)
        trials.append(dict(recipe_id=name,family=recipe['family'],**metrics(actual,predicted,groups)))
    def choose(rows):
        minimum=min(r['group_balanced_mae_eV'] for r in rows);band=[r for r in rows if r['group_balanced_mae_eV']<=minimum+.01]
        return min(band,key=lambda r:complexity(r['recipe_id'],recipes[r['recipe_id']],blocks))['recipe_id']
    winner=choose(trials);families={family:choose([r for r in trials if r['family']==family]) for family in sorted(set(r['family'] for r in trials))}
    for t in trials:t.update(selected=t['recipe_id']==winner,selected_within_family=t['recipe_id']==families[t['family']])
    return winner,families,trials

def export_xgb(fitted,folder,stem):
    folder=Path(folder);folder.mkdir(exist_ok=True,parents=True)
    if fitted.recipe['family']!='XGB':raise ValueError('Permanent XGBoost interface requires genuine gradient boosting')
    fitted.model.save_model(folder/(stem+'.model.json'));state=dict(recipe=fitted.recipe,transform=fitted.transformer.state(),training_ids=fitted.training_ids,target_units='eV',native_model=stem+'.model.json')
    (folder/(stem+'.state.json')).write_text(json.dumps(state,indent=2)+'\n');return state

def predict_export(frame,folder,stem):
    folder=Path(folder);state=json.loads((folder/(stem+'.state.json')).read_text());t=state['transform'];x=frame[t['names']].to_numpy(dtype=np.float64,copy=True)
    for j,k in enumerate(t['names']):x[~np.isfinite(x[:,j]),j]=t['medians'][k]
    if t['mean'] is not None:x=(x-np.array(t['mean']))/np.array(t['scale'])
    model=Booster();model.load_model(folder/state['native_model']);value=model.predict(DMatrix(pd.DataFrame(x,columns=t['names'])))
    if state['recipe'].get('target_mode')=='residual_BVSE':value=value+frame.BVSE_input_eV.to_numpy(float)
    if state['recipe'].get('target_mode')=='log1p':value=np.expm1(value)
    return np.asarray(value,float)
