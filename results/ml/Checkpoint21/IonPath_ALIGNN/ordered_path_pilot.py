"""Matched44-path synthetic-sequence sensitivity; never uses actual NEB images."""
from pathlib import Path
import sys,json,time
import numpy as np
import pandas as pd
import torch
from torch import nn
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupShuffleSplit
from threadpoolctl import threadpool_limits
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[2];sys.path[:0]=[str(OUT),str(OUT/'XGBoost'),str(OUT/'IonPath_ALIGNN')]
from preflight import verify,sha,log
from learning import metrics,weight_values
from readouts import fit_epochs,load_population,fit_readout,predict_readout
torch.set_num_threads(1)

class Sequence(nn.Module):
    def __init__(self,n):super().__init__();self.kind='Ordered_GRU';self.rnn=nn.GRU(n,16,batch_first=True);self.out=nn.Linear(16,1)
    def forward(self,b):_,h=self.rnn(b['z']);return self.out(h[-1]).flatten()

def main():
    verify();start=time.monotonic();dest=OUT/'IonPath_ALIGNN/OrderedPilot';dest.mkdir(exist_ok=True);data,arrays=load_population('A');old=np.load(ROOT/'results/ml/Checkpoint20B/Hybrid/frozen_endpoint_path_embeddings_v1.npz');order=list(old['ordered_source_record_ids']);z=old['ordered'].reshape(-1,5,512).astype(float);lookup={s:i for i,s in enumerate(order)};full_lookup={s:i for i,s in enumerate(data.source_record_id)};frame=data.set_index('source_record_id',drop=False).loc[order].reset_index(drop=True);splits=pd.read_csv(OUT/'Data/Validation_Split_Manifest_v1.csv');splits=splits[splits.task_population=='A_cathode61'];pred=[];lineage=[]
    def make_transform(indices):
        raw=z[indices].reshape(-1,512);scaler=StandardScaler().fit(raw);pca=PCA(8,svd_solver='full').fit(scaler.transform(raw));pcs=StandardScaler().fit(pca.transform(scaler.transform(raw)));return lambda ids:torch.tensor(pcs.transform(pca.transform(scaler.transform(z[ids].reshape(-1,512)))).reshape(-1,5,8),dtype=torch.float32)
    for s in splits.itertuples():
        tr=np.array([lookup[k] for k in s.train_ids.split(';') if k in lookup]);te=np.array([lookup[k] for k in s.test_ids.split(';') if k in lookup])
        if not len(te):continue
        groups=frame[s.group_field].to_numpy();assert not set(groups[tr])&set(groups[te]);train=frame.iloc[tr].copy();train['fit_group']=groups[tr];weight=weight_values(train,'equal_group');scaler=StandardScaler().fit(z[tr].reshape(len(tr),-1));pca=PCA(min(8,len(tr)-1),svd_solver='full').fit(scaler.transform(z[tr].reshape(len(tr),-1)));reg=Ridge(alpha=10).fit(pca.transform(scaler.transform(z[tr].reshape(len(tr),-1))),train.target_eV,sample_weight=weight);flatten=reg.predict(pca.transform(scaler.transform(z[te].reshape(len(te),-1))))
        fulltr=np.array([full_lookup[x] for x in frame.iloc[tr].source_record_id]);fullte=np.array([full_lookup[x] for x in frame.iloc[te].source_record_id]);endpoint=fit_readout('A','Frozen_Ridge',data,arrays,fulltr,s.group_field,'Ordered44:'+s.validation+':'+s.split_id);ep=predict_readout(endpoint,data,arrays,fullte)
        a,b=next(GroupShuffleSplit(n_splits=1,test_size=.15,random_state=2101).split(tr,groups=groups[tr]));itr,iv=tr[a],tr[b];fn=make_transform(itr);inner=frame.iloc[itr].copy();inner['fit_group']=groups[itr];torch.manual_seed(2101);model=Sequence(8);epoch,hist=fit_epochs(model,{'z':fn(itr)},torch.tensor(frame.iloc[itr].target_eV.to_numpy(),dtype=torch.float32),torch.tensor(weight_values(inner,'equal_group'),dtype=torch.float32),100,32,2101,({'z':fn(iv)},frame.iloc[iv].target_eV.to_numpy(),groups[iv]));fn=make_transform(tr);torch.manual_seed(2101);model=Sequence(8);fit_epochs(model,{'z':fn(tr)},torch.tensor(train.target_eV.to_numpy(),dtype=torch.float32),torch.tensor(weight,dtype=torch.float32),epoch,32,2101)
        with torch.no_grad():sequence=model({'z':fn(te)}).numpy();reverse=model({'z':fn(te).flip(1)}).numpy()
        for label,p in [('matched_endpoint_Ridge',ep),('five_snapshot_flatten_Ridge',flatten),('five_snapshot_GRU',sequence)]:
            for idx,value in zip(te,p):r=frame.iloc[idx];pred.append(dict(validation=s.validation,split_id=s.split_id,model_id=label,source_record_id=r.source_record_id,evaluation_group=r[s.group_field],actual_eV=r.target_eV,prediction_eV=float(value),synthetic_interpolation=True,actual_target_path_used=False))
        lineage.append(dict(validation=s.validation,split_id=s.split_id,training_ids=frame.iloc[tr].source_record_id.tolist(),test_ids=frame.iloc[te].source_record_id.tolist(),early_stop_train_ids=frame.iloc[itr].source_record_id.tolist(),early_stop_validation_ids=frame.iloc[iv].source_record_id.tolist(),selected_epoch=epoch,reversal_mean_abs_prediction_change_eV=float(np.mean(abs(sequence-reverse))),reversal_is_physical_equivalence_assumed=False))
    predictions=pd.DataFrame(pred);predictions.to_csv(dest/'fold_predictions.csv',index=False);scores=[dict(validation=v,model_id=m,**metrics(p.actual_eV,p.prediction_eV,p.evaluation_group)) for (v,m),p in predictions.groupby(['validation','model_id'])];pd.DataFrame(scores).to_csv(dest/'model_comparison.csv',index=False);(dest/'lineage.json').write_text(json.dumps(lineage,indent=2)+'\n');report=dict(status='complete',n_paths=44,synthetic_snapshots=5,actual_NEB_used=False,seconds=time.monotonic()-start,scope='44path matched sensitivity;not coverage of all61',output_sha256={p.name:sha(p) for p in dest.glob('*.csv')});(dest/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');verify();log('ordered_synthetic_pilot_complete',**report);print(report)
if __name__=='__main__':
    with threadpool_limits(limits=1):main()
