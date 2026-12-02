"""Actually executed bounded BVSE122k-readout -> DFT transfer pilot.

Backbones are frozen; this investigates readout transfer, not full graph-network
pretraining. The pilot does not establish a full122k or cathode result.
"""
from pathlib import Path
import sys,json,time,copy,argparse
import numpy as np
import pandas as pd
import torch
from torch import nn
from pymatgen.core import Structure
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from threadpoolctl import threadpool_limits
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[2];sys.path[:0]=[str(ROOT),str(OUT),str(OUT/'XGBoost')]
from preflight import verify,sha,log
from learning import metrics,weight_values
from src.transport.checkpoint18_geometry import certified_batch_image_search
torch.set_num_threads(1)

def representation(table,parents,embeddings,random=False):
    results=[];prefix='random_' if random else ''
    for r in table.itertuples():
        p=parents[r.material_id];nodes=embeddings[r.material_id+'::'+prefix+'nodes'];g=embeddings[r.material_id+'::'+prefix+'global'];i,j=int(r.source_index),int(r.target_index);mid=np.array(json.loads(r.midpoint_cart_A));vec,_,_=certified_batch_image_search(p.lattice.matrix,(p.cart_coords-mid)@np.linalg.inv(p.lattice.matrix));w=np.exp(-np.linalg.norm(vec,axis=1)**2/18);w[[i,j]]=0;w=w/w.sum();results.append(np.r_[g,(nodes[i]+nodes[j])/2,abs(nodes[i]-nodes[j]),w@nodes,r.edge_length_A])
    return np.asarray(results,float)

class PilotHead(nn.Module):
    def __init__(self,n,correction=False):
        super().__init__();self.shared=nn.Sequential(nn.Linear(n,32),nn.SiLU());self.out=nn.Linear(33 if correction else 32,1);self.correction=correction
        if correction:nn.init.zeros_(self.out.weight);nn.init.zeros_(self.out.bias)
    def forward(self,x,bv):
        h=self.shared(x)
        return self.out(torch.cat([h,bv[:,None]],1)).flatten()+bv if self.correction else self.out(h).flatten()

def train(model,x,y,weights,epochs,val=None,bv=None):
    if bv is None:bv=torch.zeros(len(y))
    opt=torch.optim.Adam(model.parameters(),lr=.001,weight_decay=.01);best=float('inf');state=None;bestep=20;history=[]
    for ep in range(1,epochs+1):
        model.train();opt.zero_grad();pred=model(x,bv);loss=(weights*(pred-y)**2).mean();loss.backward();nn.utils.clip_grad_norm_(model.parameters(),5);opt.step()
        if val is not None:
            model.eval();vx,vy,vg,vbv=val
            with torch.no_grad():p=model(vx,vbv).numpy()
            score=metrics(vy,p,vg)['group_balanced_mae_eV'];history.append(dict(epoch=ep,validation_gMAE_eV=score))
            if ep>=20 and score<best:best=score;bestep=ep;state=copy.deepcopy(model.state_dict())
    if state is not None:model.load_state_dict(state)
    model.eval();return bestep,history

def main(version='v2'):
    verify();start=time.monotonic();source=OUT/'IonPath_ALIGNN/TransferPilot';dest=source if version=='v2' else source/'RunV3';dest.mkdir(exist_ok=True);table=pd.read_csv(source/('pilot_population_'+version+'.csv'));parents={m:Structure.from_dict(v) for m,v in json.loads((ROOT/'results/ml/checkpoint18_parent_structures.json').read_text()).items()};e=np.load(source/'parent_embeddings_v1.npz');raw=representation(table,parents,e);rnd=representation(table,parents,e,True);roles=table.role.to_numpy();train_ids=np.where(np.isin(roles,['train','BVSE_train']))[0];dfttrain=np.where(roles=='train')[0];val=np.where(roles=='validation')[0];test=np.where(roles=='test')[0];low=np.where(roles=='BVSE_train')[0]
    groups=table.structure_group.to_numpy();assert not set(groups[low])&set(groups[np.r_[val,test]])
    data=table.copy();data['fit_group']=data.structure_group;target=torch.tensor(data.target_eV.to_numpy(),dtype=torch.float32);paired=pd.read_csv(OUT/'Data/LiTraj_Path_Manifest.csv').set_index('edge_id').em_bvse;bv=torch.tensor(data.edge_id.map(paired).fillna(0).to_numpy(),dtype=torch.float32);rows=[];histories={};models={};transforms={}
    for label,features,pretraining,correction in [('N_A_bulk_frozen_DFT',raw,False,False),('N_B_bulk_frozen_BVSEreadout_DFT',raw,True,False),('N_C_random_frozen_BVSEreadout_DFT',rnd,True,False),('N_D_bulk_frozen_BVSEreadout_correction',raw,True,True)]:
        scaler=StandardScaler().fit(features[train_ids]);pca=PCA(32,svd_solver='full').fit(scaler.transform(features[train_ids]));pcscale=StandardScaler().fit(pca.transform(scaler.transform(features[train_ids])));x=torch.tensor(pcscale.transform(pca.transform(scaler.transform(features))),dtype=torch.float32);torch.manual_seed(2101);model=PilotHead(32)
        prestart=time.monotonic()
        if pretraining:train(model,x[low],target[low],torch.tensor(weight_values(data.iloc[low],'equal_group'),dtype=torch.float32),100)
        preseconds=time.monotonic()-prestart
        if correction:
            corrected=PilotHead(32,True);corrected.shared.load_state_dict(model.shared.state_dict());model=corrected
        ep,hist=train(model,x[dfttrain],target[dfttrain],torch.tensor(weight_values(data.iloc[dfttrain],'equal_group'),dtype=torch.float32),200,(x[val],target[val].numpy(),groups[val],bv[val]),bv[dfttrain]);histories[label]=hist
        with torch.no_grad():pred=model(x[test],bv[test]).numpy()
        for idx,p in zip(test,pred):r=data.iloc[idx];rows.append(dict(model_id=label,source_record_id=r.source_record_id,evaluation_group=r.structure_group,actual_eV=r.target_eV,prediction_eV=float(p),selected_epoch=ep,pretraining_seconds=preseconds))
        torch.save(dict(state_dict=model.state_dict(),correction=correction),dest/(label+'.pt'));models[label]=dict(best_validation_epoch=ep,pretraining_epochs=100 if pretraining else 0,pretraining_records=len(low) if pretraining else 0,DFT_training_records=len(dfttrain),DFT_validation_records=len(val),DFT_test_records=len(test),backbone_frozen=True,pretraining_seconds=preseconds)
        transforms[label]=dict(scaler_mean=scaler.mean_.tolist(),scaler_scale=scaler.scale_.tolist(),PCA_mean=pca.mean_.tolist(),PCA_components=pca.components_.tolist(),PC_mean=pcscale.mean_.tolist(),PC_scale=pcscale.scale_.tolist())
    predictions=pd.DataFrame(rows);predictions.to_csv(dest/'transfer_pilot_predictions.csv',index=False);summary=[]
    for m,p in predictions.groupby('model_id'):summary.append(dict(model_id=m,scope='one bounded strict structure-held-out pilot;not full nested benchmark',**metrics(p.actual_eV,p.prediction_eV,p.evaluation_group)))
    pd.DataFrame(summary).to_csv(dest/'transfer_pilot_comparison.csv',index=False);(dest/'epoch_histories.json').write_text(json.dumps(histories,separators=(',',':'))+'\n');(dest/'feature_transforms_v1.json').write_text(json.dumps(transforms,separators=(',',':'))+'\n')
    manifest=dict(status='executed_bounded_readout_transfer_pilot',version=version,population_sha256=sha(source/('pilot_population_'+version+'.csv')),BVSE122k_records=len(low),DFT_training_records=len(dfttrain),DFT_validation_records=len(val),DFT_test_records=len(test),DFT_test_structure_groups=len(set(groups[test])),models=models,seconds=time.monotonic()-start,unseen_test_BVSE_supervision=False,bulk_backbone_updates=0,random_backbone_updates=0,neural_from_scratch_trained_GNN=False,not_full122k_pretraining=True,full122k_decision='NO_GO_pending stable pilot accuracy and accelerator budget;known-parent cell mapping separately audited',outputs={p.name:sha(p) for p in dest.glob('transfer_pilot*.csv')})
    name='BVSE_pretraining_manifest.json' if version=='v2' else 'BVSE_pretraining_manifest_v3.json';(OUT/'IonPath_ALIGNN'/name).write_text(json.dumps(manifest,indent=2)+'\n')
    if version=='v2':(OUT/'IonPath_ALIGNN/DFT_finetuning_manifest.json').write_text(json.dumps(dict(readout_transfer=manifest,partial_backbone_pilot='see PartialFineTune/manifest.json when completed'),indent=2)+'\n')
    verify();log('BVSE_readout_transfer_pilot_complete',**manifest);print(pd.DataFrame(summary).to_string(index=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--version',choices=['v2','v3'],default='v2');a=p.parse_args()
    with threadpool_limits(limits=1):main(a.version)
