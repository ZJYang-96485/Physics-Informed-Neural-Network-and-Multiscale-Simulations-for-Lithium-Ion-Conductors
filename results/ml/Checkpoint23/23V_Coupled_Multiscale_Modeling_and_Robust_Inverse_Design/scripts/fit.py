from common import *
from sklearn.gaussian_process import GaussianProcessRegressor as GP
from sklearn.gaussian_process.kernels import Matern
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from xgboost import XGBRegressor
from scipy.stats import spearmanr
from src.cathode_transport.coupled.grain import Surrogate
import torch,joblib
def graph_inputs(a,tr):
    x=[];adj=[];w=[]
    for i in a.id:
        z=read(F/f'graph_{i}.npz')
        x.append(z['X']);adj.append(z['A']);w.append(z['mass'])
    scaler=StandardScaler().fit(np.vstack([x[i] for i in np.flatnonzero(tr)]))
    m=max(map(len,x));A=np.zeros((len(x),m,m));X=np.zeros((len(x),m,x[0].shape[1]));W=np.zeros((len(x),m))
    for i,a in enumerate(x):
        n=len(a);X[i,:n]=scaler.transform(a);W[i,:n]=w[i]
        A[i,:n,:n]=adj[i]/np.maximum(adj[i].sum(1,keepdims=True),1.e-8)
    return scaler,tuple(torch.FloatTensor(z) for z in (X,W,A))
def net(kind,data,tr,y):
    t=timer();hist=[];sc,T=data;train=tuple(x[tr] for x in T)
    Y=torch.FloatTensor(y[tr]);avg=Y.mean();std=Y.std()
    preds=[]
    for seed in [90,91,92]:
        torch.manual_seed(seed);m=Surrogate(T[0].shape[2],kind)
        opt=torch.optim.AdamW(m.parameters(),lr=.004,weight_decay=.015)
        for epoch in range(151):
            opt.zero_grad()
            loss=((m(*train)-(Y-avg)/std)**2).mean()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(m.parameters(),1.)
            opt.step()
            if epoch%10==0:hist.append(dict(epoch=epoch,kind=kind,seed=seed,train_rmse=loss.item()**.5*std.item()))
        m.eval()
        with torch.no_grad():preds.append((avg+std*m(*T)).numpy())
        torch.save(dict(state_dict=m.state_dict(),avg=avg,std=std,mean=torch.tensor(sc.mean_),scale=torch.tensor(sc.scale_)),V/f'models/{kind}_{seed}.pt')
    return np.mean(preds,axis=0),hist,time.perf_counter()-t[0]
def score(name,out,cost,features,need=True):
    err=out-Y;v=np.abs(err[cal]);quant=np.sort(v)[int(np.ceil(.9*(len(v)+1)))-1]
    for i in np.flatnonzero(~tr):
        p=a.iloc[i]
        preds.append(dict(id=p.id,split=p.split,model=name,truth=Y[i],predicted=out[i],error=err[i],lower=out[i]-quant,upper=out[i]+quant,covered=bool(abs(err[i])<=quant)))
    for s in a.split.unique():
        ids=a.split==s;e=err[ids]
        rows.append(dict(model=name,split=s,n=len(e),mae=np.mean(abs(e)),rmse=np.mean(e**2)**.5,bias=e.mean(),rho=spearmanr(out[ids],Y[ids]).statistic,coverage=np.mean(abs(e)<=quant),width=2*quant,fit_all_s=cost,coarse_required=need,coarse_s=a[ids].coarse_time.sum() if need else 0,reference_s=a[ids].fine_time.sum(),features=features))
def evaluate(name,kind,features,mode='add',n=96):
    t=timer();inds=tr&(a.id<1000+n)
    ss=StandardScaler().fit(a.loc[inds,features]);x=ss.transform(a[features]);res=Y-G if mode=='add' else Y
    if kind=='GP':est=GP(kernel=Matern(length_scale=4.,nu=2.5),optimizer=None,alpha=.01,normalize_y=True)
    elif kind=='ridge':est=Ridge(alpha=8.)
    else:est=XGBRegressor(n_estimators=120,learning_rate=.055,max_depth=3,n_jobs=1,random_state=23,reg_lambda=.7)
    est.fit(x[inds],res[inds]);out=est.predict(x)+(G if mode=='add' else 0)
    sec=time.perf_counter()-t[0]
    learn.append(dict(model=name,n=n,fit_all_s=sec,train=np.mean(abs(out[inds]-Y[inds])),test=np.mean(abs(out[test]-Y[test])),family=np.mean(abs(out[morph]-Y[morph]))))
    if n==96:
        joblib.dump((est,ss,features,mode),V/f'models/{name}.joblib')
        score(name,out,sec,','.join(features),mode=='add' or 'G8' in features)
if __name__=='__main__':
 torch.set_num_threads(1);t=timer()
 a=df('Field_Qualification_Table').query('scalar and coarse_pass').copy().reset_index(drop=True)
 assert a.parent.is_unique
 tr,cal,test,morph=[(a.split==s).values for s in ('train','calibration','test','morphology')]
 assert (tr.sum(),cal.sum(),test.sum())==(96,32,40)
 # Verify disjoint labels and orientations independent of display names.
 import hashlib
 from parents import parent
 seen=set()
 for j in a.itertuples():
    g,_,_=parent(j.id,j.split)
    key=hashlib.sha256(g.labels.tobytes()+g.R.tobytes()).hexdigest()
    assert key not in seen
    seen.add(key)
 Y=a.fine_G.values;G=a.G8.values
 rows=[];preds=[];hist=[];learn=[]
 orient=['fast_x','fast_y','radial_score','harmonic','voigt']
 geom=orient+['grains','solid','area','size_um','cv','L_um']
 contact=['gbx','turn','boundary','interface_count','spans','junction','beta','tau']
 fields=['c_flux_cv','c_hot_share','c_low_share','c_gb_incident','c_sheet_L1','c_sd']
 score('G8',G,0.,'G8');score('offset',G+(Y-G)[tr].mean(),0.,'G8')
 specs=[('direct_GP','GP',geom+contact,'direct'),('direct_XGB','XGB',geom+contact,'direct'),('G8_ridge','ridge',['G8'],'add'),('texture_GP','GP',orient,'add'),('shape_GP','GP',geom,'add'),('contacts_GP','GP',geom+contact,'add'),('contacts_ridge','ridge',geom+contact,'add'),('field_GP','GP',geom+contact+fields+['G8'],'add'),('field_ridge','ridge',geom+contact+fields+['G8'],'add'),('field_XGB','XGB',geom+contact+fields+['G8'],'add')]
 for z in specs:
    for n in [12,24,48,72,96]:evaluate(*z,n=n)
 start=timer();inputs=graph_inputs(a,tr);setup=time.perf_counter()-start[0]
 for kind in ['pool','messages','attention']:
    y,h,sec=net(kind,inputs,tr,Y-G);hist+=h;score(kind,G+y,sec+setup,'grain graph + coarse field')
 tab('Model_Comparison_Table',rows);tab('Predictions',preds);tab('Net_Training',hist);tab('Learning_Curves',learn)
 b=df('Predictions').query("split=='test'").pivot(index='id',columns='model',values='error').abs()
 pairs=[];rng=np.random.default_rng(23)
 for key in ['offset','contacts_ridge','field_ridge','field_GP']:
    for name in b.columns:
        delta=(b[key]-b[name]).values
        lo,hi=np.quantile(rng.choice(delta,size=(5000,len(delta))).mean(1),[.025,.975])
        pairs.append(dict(reference=key,model=name,improvement=delta.mean(),low=lo,high=hi))
 tab('Paired_MAE',pairs)
 done('Fit',t,parents=len(a),torch_threads=1,graph_input_s=setup)
