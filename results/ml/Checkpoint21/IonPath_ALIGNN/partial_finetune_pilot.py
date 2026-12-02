"""24-step CPU feasibility sensitivity: last ALIGNN layer, frozen BN.

Full parent-edge representation, not vacancy endpoints. Fixed held-out pilot
groups; no selection or stopping from test outcomes. Never overwrite bulk MPT.
"""
from pathlib import Path
from functools import lru_cache
import sys,os,json,time,copy,resource
OUT=Path(__file__).resolve().parents[1];HERE=OUT/'IonPath_ALIGNN';ROOT=OUT.parents[2];sys.dont_write_bytecode=True
os.environ['MPLCONFIGDIR']=str(HERE/'.mpl_cache');os.environ['XDG_CACHE_HOME']=str(HERE/'.cache');os.environ['DGL_DOWNLOAD_DIR']=str(HERE/'.cache');os.environ['DGLBACKEND']='pytorch';sys.path[:0]=[str(ROOT/'results/ml/Checkpoint20B/IonPath_ALIGNN'),str(OUT)]
import torch,numpy as np,pandas as pd
from torch import nn
from encoder import load_encoder,graph_pair,atoms_from_input
from preflight import verify,sha,log
torch.set_num_threads(1)

def summary(y,p,g):
    error=np.abs(y-p);a=pd.DataFrame(dict(g=g,e=error)).groupby('g').e.mean();return dict(n_paths=len(y),n_groups=len(a),mae_eV=float(error.mean()),group_balanced_mae_eV=float(a.mean()),rmse_eV=float(np.sqrt(np.mean((y-p)**2))),r2=float(1-sum((y-p)**2)/sum((y-y.mean())**2)),bias_eV=float(np.mean(y-p)))

def main():
    verify();start=time.monotonic();dest=HERE/'PartialFineTune';dest.mkdir(exist_ok=True)
    if (dest/'manifest.json').exists():raise FileExistsError('Preserve partial pilot')
    table=pd.read_csv(HERE/'TransferPilot/pilot_population_v2.csv');data=table[table.fidelity=='DFT'].reset_index(drop=True);train=np.where(data.role.to_numpy()=='train')[0];test=np.where(data.role.to_numpy()=='test')[0];groups=data.structure_group.to_numpy();assert not set(groups[train])&set(groups[test]);request=json.loads((HERE/'TransferPilot/parent_encoder_requests_v1.json').read_text());structures={r['key']:r['structure'] for r in request['structures']};emb=np.load(HERE/'TransferPilot/parent_embeddings_v1.npz')
    def feature(r):
        n=emb[r.material_id+'::nodes'];g=emb[r.material_id+'::global'];i,j=int(r.source_index),int(r.target_index);return np.r_[g,(n[i]+n[j])/2,abs(n[i]-n[j]),r.edge_length_A]
    raw=np.array([feature(r) for r in data.itertuples()]);mu=raw[train].mean(0);sd=np.maximum(raw[train].std(0),1e-4);x=torch.tensor((raw-mu)/sd,dtype=torch.float32);y=torch.tensor(data.target_eV.to_numpy(),dtype=torch.float32);mean=torch.tensor(mu,dtype=torch.float32);scale=torch.tensor(sd,dtype=torch.float32);counts=data.iloc[train].groupby('structure_group').size();w=np.array([len(train)/(len(counts)*counts[g]) for g in groups[train]],np.float32);lookupweight={idx:float(v) for idx,v in zip(train,w)}
    torch.manual_seed(2101);head=nn.Sequential(nn.Linear(raw.shape[1],16),nn.SiLU(),nn.Linear(16,1));opt=torch.optim.Adam(head.parameters(),lr=.001,weight_decay=.01)
    for _ in range(100):opt.zero_grad();loss=(torch.tensor(w)*(head(x[train]).flatten()-y[train])**2).mean();loss.backward();opt.step()
    frozen=copy.deepcopy(head);partial=copy.deepcopy(head);model=load_encoder();model.eval()
    for p in model.parameters():p.requires_grad_(False)
    for p in model.alignn_layers[-1].parameters():p.requires_grad_(True)
    bn_before={k:v.clone() for k,v in model.state_dict().items() if 'running_' in k or 'num_batches_tracked' in k};last_before={k:v.detach().clone() for k,v in model.alignn_layers[-1].state_dict().items()};held_weights_before=sha(ROOT/'results/ml/Checkpoint20B/IonPath_ALIGNN/weights/bulk_mpt_tensor_state.pt')
    @lru_cache(maxsize=2)
    def graphs(mid):return graph_pair(atoms_from_input(structures[mid]))
    def live(r,gradient=False):
        g,l=graphs(r.material_id);captured={}
        def hook(module,args,out):captured.update(nodes=args[1],global_value=out[0])
        handle=model.readout.register_forward_hook(hook)
        try:model((g,l,torch.ones((1,7))))
        finally:handle.remove()
        nodes=captured['nodes'];i,j=int(r.source_index),int(r.target_index);v=torch.cat([captured['global_value'],(nodes[i]+nodes[j])/2,abs(nodes[i]-nodes[j]),torch.tensor([r.edge_length_A],dtype=torch.float32)]);return (v-mean)/scale
    row=data.iloc[train[0]]
    with torch.no_grad():check=live(row)
    assert np.allclose(check.numpy(),x[train[0]].numpy(),atol=.03,rtol=.002),'Frozen adapter mismatch'
    optimiser=torch.optim.Adam([dict(params=model.alignn_layers[-1].parameters(),lr=.00001),dict(params=partial.parameters(),lr=.001)],weight_decay=.01);fopt=torch.optim.Adam(frozen.parameters(),lr=.001,weight_decay=.01);rng=np.random.default_rng(2101);selected=rng.choice(train,size=24,replace=len(train)<24);steps=[]
    for n,idx in enumerate(selected,1):
        began=time.monotonic();r=data.iloc[idx];optimiser.zero_grad();z=live(r,True);pred=partial(z).flatten()[0];loss=lookupweight[idx]*(pred-y[idx])**2;loss.backward();gradnorm=float(torch.sqrt(sum((p.grad**2).sum() for p in model.alignn_layers[-1].parameters() if p.grad is not None)));nn.utils.clip_grad_norm_(list(model.alignn_layers[-1].parameters())+list(partial.parameters()),5);optimiser.step();fopt.zero_grad();p=frozen(x[idx]).flatten()[0];floss=lookupweight[idx]*(p-y[idx])**2;floss.backward();fopt.step();steps.append(dict(step=n,source_record_id=r.source_record_id,last_ALIGNN_gradient_norm=gradnorm,seconds=time.monotonic()-began));print('Partial ALIGNN feasibility step',n,'/24',flush=True)
    assert all(torch.equal(model.state_dict()[k],v) for k,v in bn_before.items()),'BN running statistics changed'
    changed=sum(not torch.equal(model.alignn_layers[-1].state_dict()[k],v) for k,v in last_before.items());assert changed>0
    rows=[];model.eval();frozen.eval();partial.eval()
    for idx in test:
        r=data.iloc[idx]
        with torch.no_grad():pf=float(frozen(x[idx]).flatten()[0]);pp=float(partial(live(r)).flatten()[0])
        for label,p in [('frozen_backbone_matched_head_steps',pf),('last_ALIGNN_layer_24steps',pp)]:rows.append(dict(model_id=label,source_record_id=r.source_record_id,evaluation_group=r.structure_group,actual_eV=float(y[idx]),prediction_eV=p))
    predictions=pd.DataFrame(rows);predictions.to_csv(dest/'pilot_predictions.csv',index=False);scores=[dict(model_id=m,**summary(p.actual_eV.to_numpy(),p.prediction_eV.to_numpy(),p.evaluation_group.to_numpy())) for m,p in predictions.groupby('model_id')];pd.DataFrame(scores).to_csv(dest/'pilot_comparison.csv',index=False);pd.DataFrame(steps).to_csv(dest/'training_steps.csv',index=False)
    torch.save(dict(last_ALIGNN=model.alignn_layers[-1].state_dict(),head=partial.state_dict(),mean=mean,scale=scale),dest/'partial_last_layer_v1.pt')
    assert held_weights_before==sha(ROOT/'results/ml/Checkpoint20B/IonPath_ALIGNN/weights/bulk_mpt_tensor_state.pt');report=dict(status='executed_CPU_feasibility_pilot',training_steps=24,DFT_train_records=len(train),test_records=len(test),heldout_test_groups=len(set(groups[test])),trainable_backbone_parameters=sum(p.numel() for p in model.parameters() if p.requires_grad),last_layer_tensors_changed=changed,BN_statistics_unchanged=True,original_weights_unchanged=True,full_backbone_unfrozen=False,test_used_to_stop_or_tune=False,representation='full-parent edge,not vacancy endpoint',seconds=time.monotonic()-start,peak_RSS_MiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024**2,scope='bounded24step feasibility;not full training or robust generalization comparison',outputs={p.name:sha(p) for p in dest.glob('*.csv')})
    (dest/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');verify();log('partial_ALIGNN_pilot_complete',**report);print(pd.DataFrame(scores).to_string(index=False))
if __name__=='__main__':main()
