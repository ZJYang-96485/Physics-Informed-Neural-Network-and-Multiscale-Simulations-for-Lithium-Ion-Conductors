"""New versioned XGB, optimized exact GP and frozen-ALIGNN neural readouts."""
import warnings,copy
import numpy as np,pandas as pd
from scipy.optimize import minimize
from scipy.linalg import solve_triangular
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.linear_model import Ridge
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import ConstantKernel,Matern,RBF,WhiteKernel
from sklearn.model_selection import GroupShuffleSplit
from xgboost import XGBRegressor,Booster,DMatrix
import torch
from common import *
environment();torch.set_num_threads(1)
FIT_LOG=[];TRANSFORM_CACHE={};OPT_LOG=[]
def weights(groups):
    g=pd.Series(np.asarray(groups));w=1/g.map(g.value_counts()).to_numpy(float);return w/w.mean()
def macro(y,p,g):return float(pd.DataFrame({'group':np.asarray(g),'error':abs(np.asarray(p)-np.asarray(y))}).groupby('group').error.mean().mean())
def optimizer(obj,initial,bounds):
    result=minimize(obj,initial,jac=True,bounds=bounds,method='L-BFGS-B',options={'maxiter':25,'ftol':1e-7})
    OPT_LOG.append(dict(converged=bool(result.success),iterations=int(result.nit),message=str(result.message),objective=float(result.fun)))
    return result.x,float(result.fun)
class Head(torch.nn.Module):
    def __init__(self,inputs,width,dropout,positive):
        super().__init__();self.net=torch.nn.Sequential(torch.nn.Linear(inputs,width),torch.nn.SiLU(),torch.nn.Dropout(dropout),torch.nn.Linear(width,16),torch.nn.SiLU(),torch.nn.Linear(16,1));self.positive=positive
    def forward(self,x):
        y=self.net(x).squeeze(-1);return torch.nn.functional.softplus(y) if self.positive else y

def nn_transform(X,Z,ids,graph_only=False):
    key=(tuple(ids),bool(graph_only),X.shape[1])
    if key in TRANSFORM_CACHE:return TRANSFORM_CACHE[key]
    graph_scaler=StandardScaler().fit(Z[ids]);zz=graph_scaler.transform(Z[ids])
    pca=PCA(n_components=min(16,len(ids)-1,zz.shape[1]),svd_solver='randomized',random_state=22100).fit(zz)
    pc_scaler=StandardScaler().fit(pca.transform(zz))
    phys=StandardScaler().fit(X[ids]) if not graph_only else None
    t=dict(graph_scaler=graph_scaler,pca=pca,pc_scaler=pc_scaler,phys=phys,graph_only=graph_only)
    TRANSFORM_CACHE[key]=t;return t
def nn_input(t,X,Z):
    z=t['pc_scaler'].transform(t['pca'].transform(t['graph_scaler'].transform(Z)))
    if not t['graph_only']:z=np.c_[z,t['phys'].transform(X)]
    return z.astype(np.float32)
def epochs_fit(model,X,y,w,epochs,seed,valid=None):
    torch.manual_seed(seed);opt=torch.optim.AdamW(model.parameters(),lr=.002,weight_decay=model.weight_decay)
    xt=torch.tensor(X);yt=torch.tensor(y,dtype=torch.float32);wt=torch.tensor(w,dtype=torch.float32)
    rng=np.random.default_rng(seed);best=np.inf;best_epoch=1;stale=0;history=[]
    for epoch in range(1,epochs+1):
        model.train()
        for ix in np.array_split(rng.permutation(len(X)),max(1,int(np.ceil(len(X)/128)))):
            opt.zero_grad();loss=(wt[ix]*(model(xt[ix])-yt[ix]).square()).mean();loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),5.);opt.step()
        if valid is not None:
            model.eval()
            with torch.no_grad():p=model(torch.tensor(valid[0])).numpy()
            score=macro(valid[1],p,valid[2]);history.append(dict(epoch=epoch,group_MAE_eV=score))
            if score<best-1e-5:best=score;best_epoch=epoch;stale=0
            else:stale+=1
            if stale>=15:break
    return best_epoch if valid is not None else epochs,history

class Fitted:
    def __init__(self,family,task,names,config,seed=22101,graph_only=False):
        self.family=family;self.task=task;self.names=names;self.config=config;self.seed=seed;self.graph_only=graph_only
    def fit(self,data,Z,indices,groups,context):
        start=time.monotonic();self.ids=np.array(indices,int);self.training_ids=data.iloc[self.ids].source_record_id.tolist()
        self.training_groups=sorted(set(np.asarray(groups)[self.ids]));X=data[self.names].to_numpy(float)
        y=data.target_eV.to_numpy(float).copy();self.residual=self.task=='P_delta'
        if self.residual:y-=data.BVSE_input_eV.to_numpy(float)
        assert np.isfinite(X[self.ids]).all() and np.isfinite(y[self.ids]).all()
        w=weights(np.asarray(groups)[self.ids]);self.extra={};self.transform=None
        if self.family in ['Mean','Median']:
            self.value=float(np.mean(y[self.ids]) if self.family=='Mean' else np.median(y[self.ids]));self.est=None
        elif self.family=='XGBoost':
            self.est=XGBRegressor(**self.config,objective='reg:squarederror',random_state=self.seed,n_jobs=1,tree_method='hist')
            self.est.fit(X[self.ids],y[self.ids],sample_weight=w,verbose=False)
        elif self.family=='Ridge':
            self.scaler=StandardScaler().fit(X[self.ids]);self.est=Ridge(alpha=self.config['alpha']).fit(self.scaler.transform(X[self.ids]),y[self.ids],sample_weight=w)
        elif self.family=='GP':
            self.scaler=StandardScaler().fit(X[self.ids]);kernel=ConstantKernel(1.,(1e-2,100.))*(Matern(1.,(.05,100.),nu=1.5) if self.config['kernel']=='Matern32' else RBF(1.,(.05,100.)))+WhiteKernel(.1,(1e-5,2.))
            self.est=GaussianProcessRegressor(kernel=kernel,alpha=1e-6,normalize_y=True,optimizer=optimizer,n_restarts_optimizer=0,random_state=self.seed)
            with warnings.catch_warnings(record=True) as captured:
                warnings.simplefilter('always');self.est.fit(self.scaler.transform(X[self.ids]),y[self.ids])
            self.extra=dict(kernel_fitted=str(self.est.kernel_),log_marginal_likelihood=float(self.est.log_marginal_likelihood_value_),optimizer_result=OPT_LOG[-1],warnings=[str(c.message) for c in captured])
        elif self.family=='AIGINN':
            # Epoch selection is inside this fit partition; it never sees the caller's validation/test labels.
            a,b=next(GroupShuffleSplit(n_splits=1,test_size=.15,random_state=22111).split(self.ids,groups=np.asarray(groups)[self.ids]))
            a,b=self.ids[a],self.ids[b];assert not set(np.asarray(groups)[a])&set(np.asarray(groups)[b])
            t=nn_transform(X,Z,a,self.graph_only);xb=nn_input(t,X,Z)
            torch.manual_seed(self.seed);model=Head(xb.shape[1],self.config['width'],self.config['dropout'],not self.residual);model.weight_decay=self.config['weight_decay']
            best,history=epochs_fit(model,xb[a],y[a],weights(np.asarray(groups)[a]),120,self.seed,(xb[b],y[b],np.asarray(groups)[b]))
            self.transform=nn_transform(X,Z,self.ids,self.graph_only);xb=nn_input(self.transform,X,Z)
            torch.manual_seed(self.seed);self.est=Head(xb.shape[1],self.config['width'],self.config['dropout'],not self.residual);self.est.weight_decay=self.config['weight_decay']
            epochs_fit(self.est,xb[self.ids],y[self.ids],w,best,self.seed);self.est.eval()
            self.extra=dict(selected_epochs=best,early_stop_train_ids=data.iloc[a].source_record_id.tolist(),early_stop_validation_ids=data.iloc[b].source_record_id.tolist(),early_stop_history=history,backbone_updates=0)
        else:raise ValueError(self.family)
        FIT_LOG.append(dict(context=context,family=self.family,task=self.task,seed=self.seed,config=self.config,training_ids=self.training_ids,
            transformation_fit_ids=self.training_ids,training_groups=self.training_groups,seconds=time.monotonic()-start,**self.extra))
        return self
    def predict(self,data,Z,return_std=False):
        X=data[self.names].to_numpy(float)
        if self.family in ['Mean','Median']:p=np.full(len(data),self.value);std=None
        elif self.family=='AIGINN':
            with torch.no_grad():p=self.est(torch.tensor(nn_input(self.transform,X,Z))).numpy().astype(float)
            std=None
        elif self.family=='GP':p,std=self.est.predict(self.scaler.transform(X),return_std=True)
        else:p=self.est.predict(self.scaler.transform(X) if self.family=='Ridge' else X);std=None
        if self.residual:p=p+data.BVSE_input_eV.to_numpy(float)
        return (p,std) if return_std else p
    def save(self,folder,metadata):
        folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
        state=dict(version='CP22M_v1',family=self.family,task=self.task,names=self.names,config=self.config,seed=self.seed,graph_only=self.graph_only,residual=self.residual,
            training_ids=self.training_ids,training_groups=self.training_groups,metadata=metadata,extra=self.extra,target=metadata.get('source_target','nonspin-PBE sampled-profile range,eV'))
        a={}
        if self.family=='XGBoost':self.est.save_model(folder/'booster.json')
        elif self.family in ['Mean','Median']:state['value']=self.value
        elif self.family=='Ridge':
            a.update(scaler_mean=self.scaler.mean_,scaler_scale=self.scaler.scale_,coef=self.est.coef_,intercept=np.array(self.est.intercept_))
        elif self.family=='GP':
            n=len(self.training_ids);ii=np.tril_indices(n);k=self.est.kernel_
            a.update(scaler_mean=self.scaler.mean_,scaler_scale=self.scaler.scale_,X_train=self.est.X_train_,alpha=self.est.alpha_,chol_packed=self.est.L_[ii],
                n=np.array(n),y_mean=np.asarray(self.est._y_train_mean),y_std=np.asarray(self.est._y_train_std),constant=np.array(k.k1.k1.constant_value),
                length=np.array(k.k1.k2.length_scale),noise=np.array(k.k2.noise_level))
            state['kernel_type']=self.config['kernel'];state['predictive_SD']='conditional Gaussian observation SD, including learned WhiteKernel noise; not externally calibrated'
        elif self.family=='AIGINN':
            torch.save(self.est.state_dict(),folder/'weights.pt');t=self.transform
            a.update(graph_mean=t['graph_scaler'].mean_,graph_scale=t['graph_scaler'].scale_,pca_mean=t['pca'].mean_,pca_components=t['pca'].components_,pc_mean=t['pc_scaler'].mean_,pc_scale=t['pc_scaler'].scale_)
            if not self.graph_only:a.update(phys_mean=t['phys'].mean_,phys_scale=t['phys'].scale_)
            state['inputs']=self.est.net[0].in_features
        if a:np.savez_compressed(folder/'posterior_or_transform.npz',**a)
        (folder/'model.json').write_text(json.dumps(state,indent=2,allow_nan=False)+'\n')
        return folder

def predict_saved(folder,data,Z=None,return_std=False):
    """Portable inference: GP posterior is restored directly, never refitted."""
    folder=Path(folder);s=js(folder/'model.json');family=s['family'];X=data[s['names']].to_numpy(float);std=None
    a={}
    if (folder/'posterior_or_transform.npz').exists():
        with np.load(folder/'posterior_or_transform.npz') as z:a={k:z[k] for k in z.files}
    if family in ['Mean','Median']:p=np.full(len(data),s['value'])
    elif family=='XGBoost':
        b=Booster();b.load_model(folder/'booster.json');p=b.predict(DMatrix(X))
    elif family=='Ridge':p=((X-a['scaler_mean'])/a['scaler_scale'])@a['coef']+a['intercept']
    elif family=='GP':
        from scipy.spatial.distance import cdist
        xs=(X-a['scaler_mean'])/a['scaler_scale'];r=cdist(xs,a['X_train'])/float(a['length'])
        k=float(a['constant'])*(np.exp(-.5*r*r) if s['kernel_type']=='RBF' else (1+np.sqrt(3)*r)*np.exp(-np.sqrt(3)*r))
        p=float(a['y_mean'])+float(a['y_std'])*(k@a['alpha'])
        n=int(a['n']);chol=np.zeros((n,n));chol[np.tril_indices(n)]=a['chol_packed'];v=solve_triangular(chol,k.T,lower=True,check_finite=False)
        std=float(a['y_std'])*np.sqrt(np.maximum(0,float(a['constant']+a['noise'])-(v*v).sum(axis=0)))
    elif family=='AIGINN':
        z=((Z-a['graph_mean'])/a['graph_scale']-a['pca_mean'])@a['pca_components'].T;z=(z-a['pc_mean'])/a['pc_scale']
        if not s['graph_only']:z=np.c_[z,(X-a['phys_mean'])/a['phys_scale']]
        m=Head(s['inputs'],s['config']['width'],s['config']['dropout'],not s['residual']);m.load_state_dict(torch.load(folder/'weights.pt',map_location='cpu',weights_only=True));m.eval()
        with torch.no_grad():p=m(torch.tensor(z,dtype=torch.float32)).numpy().astype(float)
    else:raise ValueError(family)
    if s['residual']:p+=data.BVSE_input_eV.to_numpy(float)
    return (p,std) if return_std else p
