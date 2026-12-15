"""Blind comparison. Only label IDs in each policy's own train set and the fixed calibration set are readable during each fit."""
from screenw import *
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern
from scipy.special import ndtr
import joblib
policies=['GP','Small margin','Coarse leader']
basecols='g area bulk harm total size cv turn'.split()
fieldcols=basecols+'spread flux sheet hot low incident meanG'.split()
models=['coarse','offset','ridge','GP']
def labels(ids):
 return pd.DataFrame([json.loads((R/'labels'/f'{i}.json').read_text()) for i in ids]).set_index('id')
def predict(q,train,cal,path=None):
 z=labels(train+cal)
 ok=z.eligible&q.valid.reindex(z.index)
 tr=[i for i in train if ok.loc[i]];ca=[i for i in cal if ok.loc[i]]
 assert len(tr)>=6 and len(ca)>=9
 e=z.loc[tr,'true_gap'].values-q.loc[tr,'g'].values
 pred=q[['g']].rename(columns={'g':'coarse'}).copy()
 pred['offset']=pred.coarse+e.mean();modelsave=dict(train=tr,cal=ca,offset=e.mean())
 for name,cols in [('ridge',basecols),('GP',fieldcols)]:
    norm=StandardScaler().fit(q.loc[tr,cols]);X=norm.transform(q[cols])
    m=Ridge(alpha=1.) if name=='ridge' else GaussianProcessRegressor(kernel=Matern(length_scale=np.sqrt(len(cols)),nu=1.5),normalize_y=True,optimizer=None,alpha=.015)
    m.fit(norm.transform(q.loc[tr,cols]),e)
    pred[name]=pred.coarse+m.predict(X)
    if name=='GP':sd=m.predict(X,return_std=True)[1]
    modelsave[name]=(norm,m,cols)
 pred['sd']=sd
 for name in models:
    errors=np.sort(abs(z.loc[ca,'true_gap'].values-pred.loc[ca,name].values))
    pred[name+'_q']=errors[int(np.ceil((len(ca)+1)*.9))-1]
    modelsave[name+'_q']=pred[name+'_q'].iloc[0]
 if path:joblib.dump(modelsave,path)
 return pred
def freeze(path,x):
 if not path.exists():write(path,x)
 return json.loads(path.read_text())
def query(q,policy,known,pred):
 a=q.loc[(q.split=='pool')&~q.index.isin(known)]
 match=pred.loc[a.index]
 if policy=='GP':
    # Expected absolute loss from choosing the wrong sign in a Gaussian approximation.
    u=abs(match.GP)/np.maximum(match.sd,1e-12)
    v=match.sd*np.exp(-.5*u*u)/np.sqrt(2*np.pi)-abs(match.GP)*ndtr(-u)
 elif policy=='Small margin':v=-abs(a.g)/a.meanG
 else:v=a[['ga','gb']].max(axis=1)
 return int(v.idxmax()),float(v.max())
def collect(pool,q,ids):
 tasks=[(int(i),float(q.loc[i,'beta'])) for i in sorted(set(ids))]
 return list(pool.map(refine_one,tasks))
def execute():
 t=timer();q=df('Screen_W').set_index('id');path=R/'forecasts';path.mkdir(exist_ok=True)
 lock=freeze(L/'ML_Lock.json',dict(start=stamp(),code=sha256(Path(__file__)),inputs=sha256(D/'Screen_W.csv'),plan=sha256(D/'Split_W.csv'),rounds=4,policies=policies,models=models,kernel='Matern 3/2, length sqrt(p), alpha .015',common_pair_limit=32,bootstrap_unit='pool',audit='all unselected candidates and all untouched test labels after the last forecast',penalty='full feature costs plus all attempted solves and own calibration and acquisition, then blind verification charged separately'))
 assert lock['code']==sha256(Path(__file__)) and lock['inputs']==sha256(D/'Screen_W.csv')
 manifest=[]
 with ProcessPoolExecutor(2) as pool:
    for k,sub in q.groupby('pool'):
        train=sub.index[sub.split=='train'].tolist();cal=sub.index[sub.split=='cal'].tolist()
        collect(pool,q,train+cal)
        known={pol:train.copy() for pol in policies}
        for j in range(5):
            f=path/f'{k}_{j}.json'
            if not f.exists():
                forecasts=[]
                for pol in policies:
                    guard();tt=timer()
                    out=predict(sub,known[pol],cal,(W/'models'/f'pool{k}_{pol.replace(" ","_")}.joblib') if j==4 else None)
                    nxt,score=query(sub,pol,known[pol],out)
                    forecasts.append(dict(policy=pol,train=known[pol].copy(),cal=cal,proposal=nxt if j<4 else -1,score=score if j<4 else 0.,predictions=out.reset_index().to_dict('records'),cpu_s=time.process_time()-tt[1],wall_s=time.perf_counter()-tt[0]))
                freeze(f,dict(pool=k,step=j,locked=stamp(),policies=forecasts))
            hist=json.loads(f.read_text());proposals=[]
            for r in hist['policies']:
                assert known[r['policy']]==r['train']
                if j<4:
                    nxt=r['proposal'];assert nxt not in known[r['policy']] and sub.loc[nxt,'split']=='pool'
                    known[r['policy']].append(nxt);proposals.append(nxt)
                manifest.append(dict(pool=k,step=j,policy=r['policy'],train=' '.join(map(str,r['train'])),proposed=r['proposal'],score=r['score'],freeze_time=hist['locked'],sha=sha256(f),cpu_s=r['cpu_s'],wall_s=r['wall_s']))
            tab('Prospective_Ledger',manifest)
            if j<4:collect(pool,q,proposals)
            print('sealed',k,j,proposals,flush=True)
    a=freeze(L/'Blind_Audit.json',dict(stamp=stamp(),ledger=sha256(D/'Prospective_Ledger.csv'),remaining=[int(i) for i in q.index if not (R/'labels'/f'{i}.json').exists()]))
    collect(pool,q,a['remaining'])
 x=labels(q.index);tab('Reference_W',x.reset_index())
 done('Acquisition',t,labels=len(x),paid_attempts=len(x),eligible=int(x.eligible.sum()),resolved=int(x.resolved.sum()),blind=len(a['remaining']),worker_cpu_s=x.cpu_s.sum())
if __name__=='__main__':execute()
