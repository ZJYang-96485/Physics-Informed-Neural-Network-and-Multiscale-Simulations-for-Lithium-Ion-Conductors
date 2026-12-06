"""Small fixed-step scratch/frozen/partial/full feasibility pilot in existing encoder env.

Not a converged architecture ranking. Population is target-blind, small-cell selected,
using the original host outer-fold-0 boundary. Historical encoder remains untouched.
"""
import os,sys,copy,gc
from functools import lru_cache
import numpy as np,pandas as pd,torch
from sklearn.preprocessing import StandardScaler
from common import *
environment();torch.set_num_threads(1)
sys.path.insert(0,str(R/'Checkpoint20B/IonPath_ALIGNN'))
from encoder import load_encoder,ALIGNN,graph_pair,atoms_from_input
def run():
    started=time.monotonic();d=pd.read_csv(OUT/'data/Dataset_P_Qualified_Profile_Ranges_v1.csv');r=pd.read_csv(OUT/'group_registry.csv');req=js(C21/'IonPath_ALIGNN/encoder_requests_v1.json');lookup={v['key']:v for v in req['structures']};paths={v['source_record_id']:v for v in req['paths']}
    a=pd.read_csv(OUT/'locked_outer_splits.csv');roles=a[(a.scheme=='host_chemistry')&(a.outer_fold==0)].set_index('source_record_id').role;d['role']=d.source_record_id.map(roles);d['group']=r.host_component
    d['atoms']=[len(lookup[paths[s]['initial_key']]['structure']['elements']) for s in d.source_record_id]
    selected=pd.concat([d[(d.role==role)&(d.atoms>=7)].sort_values(['atoms','source_record_id']).drop_duplicates('group').head(n) for role,n in [('train',8),('test',4)]]).reset_index(drop=True);assert len(selected)==12
    assert not set(selected.query("role=='train'").group)&set(selected.query("role=='test'").group)
    selected.to_csv(OUT/'transfer_backbone_population.csv',index=False);tr=np.flatnonzero(selected.role.to_numpy()=='train');te=np.flatnonzero(selected.role.to_numpy()=='test');names=js(OUT/'refinement_feature_blocks.json')['BVSE'];X=selected[names].to_numpy(float);scale=StandardScaler().fit(X[tr]);xt=torch.tensor(scale.transform(X),dtype=torch.float32);y=selected.target_eV.to_numpy(float)
    graphs={}
    for sid in selected.source_record_id:
        for k in ['initial_key','final_key']:
            key=paths[sid][k];v=lookup[key];graphs[key]=(*graph_pair(atoms_from_input(v['structure'])),v['mover_index'])
    rows=[];logs=[];base=load_encoder();original={k:v.clone() for k,v in base.state_dict().items()}
    for seed in SEEDS[:2]:
        for mode in ['scratch_full','frozen_bulk','partial_last_ALIGNN','full_bulk']:
            torch.manual_seed(seed);model=ALIGNN(n_outputs=7,n_hidden=2)
            if mode!='scratch_full':model.load_state_dict(original,strict=True)
            model.eval()
            for p in model.parameters():p.requires_grad_(mode in ['scratch_full','full_bulk'])
            if mode=='partial_last_ALIGNN':
                for p in model.alignn_layers[-1].parameters():p.requires_grad_(True)
            before={k:v.detach().clone() for k,v in model.state_dict().items()};torch.manual_seed(seed);head=torch.nn.Sequential(torch.nn.Linear(1024+len(names),32),torch.nn.SiLU(),torch.nn.Linear(32,1));norm=torch.nn.LayerNorm(1024,elementwise_affine=False)
            params=[dict(params=head.parameters(),lr=.002)];active=[p for p in model.parameters() if p.requires_grad]
            if active:params.append(dict(params=active,lr=1e-5))
            opt=torch.optim.AdamW(params,weight_decay=.01);tick=time.monotonic();losses=[]
            def vector(key):
                graph,line,mover=graphs[key];captured={}
                def hook(module,args,out):captured.update(node=args[1],glob=out[0])
                h=model.readout.register_forward_hook(hook)
                try:model((graph.clone(),line.clone(),torch.ones((1,7))))
                finally:h.remove()
                return captured['glob'],captured['node'][mover]
            def live(i):
                sid=selected.source_record_id.iloc[i];p=paths[sid];g0,h0=vector(p['initial_key']);g1,h1=vector(p['final_key']);v=torch.cat([(g0+g1)/2,abs(g1-g0),(h0+h1)/2,abs(h1-h0)]);return torch.nn.functional.softplus(head(torch.cat([norm(v),xt[i]]))).squeeze()
            rng=np.random.default_rng(seed)
            for step in range(32):
                ix=int(tr[rng.integers(len(tr))]);opt.zero_grad();p=live(ix);loss=(p-y[ix])**2;loss.backward();torch.nn.utils.clip_grad_norm_([p for group in opt.param_groups for p in group['params']],5);opt.step();losses.append(float(loss.detach()))
            model.eval();head.eval()
            with torch.no_grad():pp=[float(live(int(i))) for i in te]
            changed=[k for k,v in model.state_dict().items() if not torch.equal(v,before[k])];assert mode!='frozen_bulk' or not changed
            assert all('running_' not in k and 'num_batches_tracked' not in k for k in changed)
            dest=OUT/'transfer_backbone'/f'{mode}_{seed}';dest.mkdir(parents=True,exist_ok=True);torch.save(model.state_dict(),dest/'backbone.pt');torch.save(head.state_dict(),dest/'head.pt');np.savez_compressed(dest/'physical_transform.npz',mean=scale.mean_,scale=scale.scale_)
            log=dict(mode=mode,seed=seed,training_ids=selected.source_record_id.iloc[tr].tolist(),training_groups=selected.group.iloc[tr].tolist(),test_ids=selected.source_record_id.iloc[te].tolist(),steps=32,BN_statistics_frozen=True,updated_state_tensors=changed,seconds=time.monotonic()-tick,loss_history=losses,convergence_qualified=False,target='sampled-profile max-minus-min range,eV',feature_names=names)
            (dest/'model.json').write_text(json.dumps(log,indent=2));logs.append(log)
            for i,p in zip(te,pp):rows.append(dict(mode=mode,seed=seed,source_record_id=selected.source_record_id.iloc[i],group=selected.group.iloc[i],actual_eV=y[i],prediction_eV=p))
            print('backbone feasibility',mode,seed,round(log['seconds'],2),flush=True);del model,head,opt;gc.collect()
    pd.DataFrame(rows).to_csv(OUT/'transfer_backbone_predictions.csv',index=False);dump('transfer_backbone_manifest.json',dict(actual_seconds=time.monotonic()-started,records=12,train_groups=8,test_groups=4,steps_per_fit=32,seed_count=2,matched_splits=True,fit_count=8,scope='small-cell target-blind feasibility, not converged transfer comparison',fits=logs))
if __name__=='__main__':stage('transfer_backbone_pilot',[Path(__file__),OUT/'protocol.json',C21/'IonPath_ALIGNN/encoder_requests_v1.json'],lambda:sorted(str(p.relative_to(OUT)) for p in (OUT/'transfer_backbone').rglob('*') if p.is_file())+['transfer_backbone_population.csv','transfer_backbone_predictions.csv','transfer_backbone_manifest.json'],run)
