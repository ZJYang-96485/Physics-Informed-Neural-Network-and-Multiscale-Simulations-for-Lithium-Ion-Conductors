"""Independent migration readouts over strictly frozen bulk ALIGNN features.

Fold-local scalers/PCA; epoch selection is restricted to inner training groups.
The frozen random control is explicitly NOT a from-scratch trained GNN.
"""
from pathlib import Path
import sys,json,copy,time,hashlib
import numpy as np
import pandas as pd
import torch
from torch import nn
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import GroupShuffleSplit
from sklearn.linear_model import Ridge,LinearRegression
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[2];sys.path[:0]=[str(OUT),str(OUT/'XGBoost')]
from learning import weight_values,metrics
from preflight import sha
torch.set_num_threads(1)
LINEAGE=[]

def load_population(task):
    data=pd.read_csv(OUT/'Data'/('Cathode_Physics_Features_v1.csv' if task=='A' else 'LiTraj_Physics_Features_v1.csv')).reset_index(drop=True)
    if task=='A':
        raw=np.load(ROOT/'results/ml/Checkpoint20B/Hybrid/frozen_endpoint_path_embeddings_v1.npz');lookup={s:i for i,s in enumerate(raw['source_record_ids'])};z=raw['endpoint'][[lookup[s] for s in data.source_record_id]].astype(float)
        arrays=dict(combined=z,global_only=z[:,:512],local_only=z[:,512:]);return data,arrays
    data['structure_equivalence_group']=data.structure_group
    parents=pd.read_csv(OUT/'Data/LiTraj_Structure_Manifest.csv').set_index('material_id');data['composition_group']=data.material_id.map(parents.composition_group)
    requests=json.loads((OUT/'IonPath_ALIGNN/encoder_requests_v1.json').read_text());lookup={r['source_record_id']:r for r in requests['paths']};arrays={k:[] for k in ['combined','global_only','local_only','random','midpoint','bank','bank_distance','bank_mask']}
    with np.load(OUT/'IonPath_ALIGNN/frozen_migration_embeddings_v1.npz') as raw:
        for row in data.itertuples():
            p=lookup[row.source_record_id];a,b=p['initial_key'],p['final_key'];g0,g1=raw[a+'::global'],raw[b+'::global'];l0,l1=raw[a+'::local'],raw[b+'::local']
            g=np.r_[(g0+g1)/2,abs(g1-g0)];l=np.r_[(l0+l1)/2,abs(l1-l0)];arrays['combined'].append(np.r_[g,l]);arrays['global_only'].append(g);arrays['local_only'].append(l)
            rg0,rg1=raw[a+'::random_global'],raw[b+'::random_global'];rl0,rl1=raw[a+'::random_local'],raw[b+'::random_local'];arrays['random'].append(np.r_[(rg0+rg1)/2,abs(rg1-rg0),(rl0+rl1)/2,abs(rl1-rl0)])
            m0,m1=raw[a+'::midpoint'],raw[b+'::midpoint'];arrays['midpoint'].append(np.r_[g,l,(m0+m1)/2,abs(m1-m0)])
            for k in ['bank','bank_distance','bank_mask']:arrays[k].append(np.concatenate([raw[a+'::'+k],raw[b+'::'+k]],axis=0))
    return data,{k:np.asarray(v) for k,v in arrays.items()}

class FeatureTransform:
    def __init__(self,dimension,virtual=False,zero_graph=False):self.dimension=dimension;self.virtual=virtual;self.zero_graph=zero_graph
    def fit(self,arrays,frame,indices,view='combined',physics=False,bvse=False):
        self.view=view;self.physics=physics;self.bvse=bvse;x=arrays[view][indices];self.scaler=StandardScaler().fit(x);dim=max(1,min(self.dimension,len(indices)-1,x.shape[1]));self.pca=PCA(dim,svd_solver='full').fit(self.scaler.transform(x));self.pc_scale=StandardScaler().fit(self.pca.transform(self.scaler.transform(x)))
        blocks=json.loads((OUT/'XGBoost/feature_blocks_v1.json').read_text());self.phys_names=blocks['CP19_12'] if physics else []
        if self.virtual:self.phys_names=self.phys_names+['edge_length_A']
        if bvse:self.phys_names=self.phys_names+['BVSE_input_eV']
        p=frame.iloc[indices][self.phys_names].to_numpy(float);self.median=np.nanmedian(p,axis=0);p=np.where(np.isfinite(p),p,self.median);self.phys_scaler=StandardScaler().fit(p) if len(self.phys_names) else None
        if self.virtual:
            bank=arrays['bank'][indices];mask=arrays['bank_mask'][indices];nodes=bank[mask];self.node_scaler=StandardScaler().fit(nodes);self.node_pca=PCA(min(16,nodes.shape[0]-1,nodes.shape[1]),svd_solver='full').fit(self.node_scaler.transform(nodes));self.node_pc_scale=StandardScaler().fit(self.node_pca.transform(self.node_scaler.transform(nodes)))
        return self
    def transform(self,arrays,frame,indices):
        z=self.pc_scale.transform(self.pca.transform(self.scaler.transform(arrays[self.view][indices])));p=frame.iloc[indices][self.phys_names].to_numpy(float);p=np.where(np.isfinite(p),p,self.median)
        if self.zero_graph:z=np.zeros_like(z)
        if self.phys_scaler is not None:p=self.phys_scaler.transform(p)
        result={'z':torch.tensor(z,dtype=torch.float32),'p':torch.tensor(p,dtype=torch.float32)}
        if self.virtual:
            raw=arrays['bank'][indices];shape=raw.shape;nodes=self.node_pc_scale.transform(self.node_pca.transform(self.node_scaler.transform(raw.reshape(-1,shape[-1])))).reshape(shape[0],shape[1],-1)
            distance=arrays['bank_distance'][indices];centers=np.linspace(0,8,8);rbf=np.exp(-(distance[:,:,None]-centers)**2/2)
            result.update(bank=torch.tensor(np.concatenate([nodes,rbf],axis=-1),dtype=torch.float32),mask=torch.tensor(arrays['bank_mask'][indices],dtype=torch.bool))
        return result
    def state(self):
        def scaler(s):return dict(mean=s.mean_.tolist(),scale=s.scale_.tolist())
        state=dict(view=self.view,dimension=self.dimension,scaler=scaler(self.scaler),pca_mean=self.pca.mean_.tolist(),pca_components=self.pca.components_.tolist(),pc_scale=scaler(self.pc_scale),phys_names=self.phys_names,median=self.median.tolist(),phys_scaler=scaler(self.phys_scaler) if self.phys_scaler is not None else None,virtual=self.virtual)
        if self.virtual:state.update(node_scaler=scaler(self.node_scaler),node_pca_mean=self.node_pca.mean_.tolist(),node_pca_components=self.node_pca.components_.tolist(),node_pc_scale=scaler(self.node_pc_scale))
        return state

from heads import Head

def sliced(batch,indices):return {k:v[indices] for k,v in batch.items()}

def fit_epochs(model,batch,y,weights,epochs,batch_size,seed,validation=None):
    torch.manual_seed(seed);optimizer=torch.optim.Adam(model.parameters(),lr=.001,weight_decay=.01 if model.kind in ['Regularized_MLP','Gated_Physics','Virtual_Attention'] else 0.);rng=np.random.default_rng(seed);best=float('inf');best_epoch=20;stale=0;history=[]
    for epoch in range(1,epochs+1):
        model.train();order=rng.permutation(len(y))
        for start in range(0,len(y),batch_size):
            ix=order[start:start+batch_size];optimizer.zero_grad();pred=model(sliced(batch,ix));loss=(weights[ix]*(pred-y[ix])**2).mean();loss.backward();nn.utils.clip_grad_norm_(model.parameters(),5);optimizer.step()
        if validation is not None:
            model.eval();vb,vy,vg=validation
            with torch.no_grad():p=model(vb).numpy()
            score=metrics(vy,p,vg)['group_balanced_mae_eV'];history.append(dict(epoch=epoch,inner_gMAE_eV=score))
            if epoch>=20:
                if score<best-1e-5:best=score;best_epoch=epoch;stale=0
                else:stale+=1
                if stale>=25:break
    model.eval();return best_epoch,history

def fit_readout(task,kind,data,arrays,indices,groupfield,context,zero_graph=False):
    started=time.monotonic();protocol=json.loads((OUT/'IonPath_ALIGNN/neural_protocol_v1.json').read_text());dimension=protocol['PCA_dimensions'][task];indices=np.asarray(indices);frame=data.copy();frame['fit_group']=frame[groupfield];virtual=kind=='Virtual_Attention';physics=kind=='Gated_Physics';view={'Global_Ridge':'global_only','Local_Ridge':'local_only','Random_Frozen_Ridge':'random','Midpoint_Ridge':'midpoint'}.get(kind,'combined')
    tr=FeatureTransform(dimension,virtual,zero_graph).fit(arrays,frame,indices,view,physics,task=='C');batch=tr.transform(arrays,frame,indices)
    ids=frame.iloc[indices].source_record_id.tolist();groups=frame.iloc[indices].fit_group.tolist();detail=dict(context=context,task=task,kind=kind,training_ids=ids,training_groups=groups,outer_targets_used=False,feature_view=view,transformation_fit_ids=ids,graph_PC_inputs_zeroed=zero_graph)
    if 'Ridge' in kind or kind=='Frozen_Linear':
        x=torch.cat([batch['z'],batch['p']],1).numpy();model=LinearRegression() if kind=='Frozen_Linear' else Ridge(alpha=10.);model.fit(x,frame.iloc[indices].target_eV,sample_weight=weight_values(frame.iloc[indices],'equal_group'));chosen=None;history=[]
    else:
        innertrain,innerval=next(GroupShuffleSplit(n_splits=1,test_size=.15,random_state=2101).split(indices,groups=np.array(groups)));a,b=indices[innertrain],indices[innerval];assert not set(frame.iloc[a].fit_group)&set(frame.iloc[b].fit_group)
        itr=FeatureTransform(dimension,virtual,zero_graph).fit(arrays,frame,a,view,physics,task=='C');ib=itr.transform(arrays,frame,a);vb=itr.transform(arrays,frame,b);torch.manual_seed(2101)
        h=protocol['hidden'][task];model=Head(kind,ib['z'].shape[1],ib['p'].shape[1],h,ib['bank'].shape[-1] if virtual else 24)
        chosen,history=fit_epochs(model,ib,torch.tensor(frame.iloc[a].target_eV.to_numpy(),dtype=torch.float32),torch.tensor(weight_values(frame.iloc[a],'equal_group'),dtype=torch.float32),protocol['max_epochs'],protocol['batch_size'][task],2101,(vb,frame.iloc[b].target_eV.to_numpy(),frame.iloc[b].fit_group.to_numpy()))
        detail.update(epoch_selection_train_ids=frame.iloc[a].source_record_id.tolist(),epoch_selection_validation_ids=frame.iloc[b].source_record_id.tolist(),selected_epochs=chosen)
        torch.manual_seed(2101);model=Head(kind,batch['z'].shape[1],batch['p'].shape[1],h,batch['bank'].shape[-1] if virtual else 24)
        fit_epochs(model,batch,torch.tensor(frame.iloc[indices].target_eV.to_numpy(),dtype=torch.float32),torch.tensor(weight_values(frame.iloc[indices],'equal_group'),dtype=torch.float32),chosen,protocol['batch_size'][task],2101)
    detail.update(seconds=time.monotonic()-started,parameter_count=sum(p.numel() for p in model.parameters()) if isinstance(model,nn.Module) else len(model.coef_)+1)
    LINEAGE.append(detail);return dict(transform=tr,model=model,epochs=chosen,history=history,kind=kind)

def predict_readout(fit,data,arrays,indices):
    b=fit['transform'].transform(arrays,data,np.asarray(indices));model=fit['model']
    if isinstance(model,nn.Module):
        model.eval()
        with torch.no_grad():return model(b).numpy().astype(float)
    return model.predict(torch.cat([b['z'],b['p']],1).numpy()).astype(float)

def export_readout(fit,folder,metadata):
    folder=Path(folder);folder.mkdir(exist_ok=True,parents=True);model=fit['model'];state=dict(transform=fit['transform'].state(),kind=fit['kind'],epochs=fit['epochs'],metadata=metadata)
    if isinstance(model,nn.Module):
        torch.save(dict(spec=model.spec,state_dict=model.state_dict()),folder/'head_v1.pt');state['weight_file']='head_v1.pt'
    else:state.update(coefficients=model.coef_.tolist(),intercept=float(model.intercept_))
    (folder/'readout_v1.json').write_text(json.dumps(state,indent=2)+'\n')
