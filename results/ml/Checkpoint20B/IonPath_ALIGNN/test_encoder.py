"""Numerical invariance, frozen-weight and safe-loader scientific checks."""
from pathlib import Path
import json,time,copy,pickle,sys,io
import numpy as np
import torch
from encoder import encode_structure,load_encoder,HERE

def main():
    started=time.monotonic();request=json.loads((HERE/'structure_requests.json').read_text())
    row=min(request['structures'],key=lambda x:len(x['structure']['elements']));raw=row['structure'];mover=int(row['mover_index'])
    base=encode_structure(raw,mover);tests=[]
    def compare(name,changed,newmover,atol=5e-5):
        value=encode_structure(changed,newmover)
        delta=max(float(abs(base[key]-value[key]).max()) for key in ['global_features','local_features'])
        tests.append(dict(test=name,passed=bool(delta<=atol),maximum_embedding_difference=delta,absolute_tolerance=atol))
    compare('frozen_repeat',raw,mover,0.)
    permutation=np.random.default_rng(404).permutation(len(raw['elements']));permuted=copy.deepcopy(raw)
    permuted['elements']=[raw['elements'][i] for i in permutation];permuted['coords']=np.array(raw['coords'])[permutation].tolist()
    compare('atom_permutation_and_mover_tracking',permuted,int(np.where(permutation==mover)[0][0]))
    changed=copy.deepcopy(raw);changed['coords']=(np.array(raw['coords'])+[.137,.281,-.429]).tolist();compare('rigid_translation',changed,mover)
    changed=copy.deepcopy(raw);changed['coords']=(np.array(raw['coords'])+np.random.default_rng(404).integers(-2,3,(len(raw['elements']),3))).tolist();compare('independent_periodic_images',changed,mover)
    q,_=np.linalg.qr(np.random.default_rng(404).normal(size=(3,3)))
    if np.linalg.det(q)<0:q[:,0]*=-1
    changed=copy.deepcopy(raw);changed['lattice_mat']=(np.array(raw['lattice_mat'])@q).tolist();compare('rigid_rotation',changed,mover)
    original=encode_structure(raw,mover,robust_ties=False)
    tests.append(dict(test='published_graph_adapter_comparison',passed=bool(original['edges']==base['edges'] and np.allclose(original['global_features'],base['global_features'],atol=2e-5)),
      published_edges=original['edges'],adapter_edges=base['edges'],maximum_embedding_difference=float(abs(original['global_features']-base['global_features']).max())))
    model=load_encoder();tests.append(dict(test='bulk_model_frozen_and_eval',passed=not model.training and all(not p.requires_grad for p in model.parameters())))
    changed=copy.deepcopy(raw);changed['migration_barrier_eV']=.5
    try:encode_structure(changed,mover);passed=False
    except ValueError:passed=True
    tests.append(dict(test='target_input_rejected',passed=passed))
    from extract_bulk_state import RestrictedUnpickler
    try:RestrictedUnpickler(io.BytesIO(pickle.dumps(eval))).load();passed=False
    except pickle.UnpicklingError:passed=True
    tests.append(dict(test='restricted_checkpoint_loader_rejects_unapproved_global',passed=passed))
    changed=copy.deepcopy(raw);changed['coords']=(np.array(raw['coords'])@np.array(raw['lattice_mat'])).tolist();changed['cartesian']=True
    compare('cartesian_fractional_input_agreement',changed,mover)
    endpoint_rows=[r for r in request['structures'] if r['key'].endswith(':initial')]
    chosen=[min(endpoint_rows,key=lambda r:len(r['structure']['elements'])),max(endpoint_rows,key=lambda r:abs(np.array(r['structure']['lattice_mat'])[1,0])),endpoint_rows[len(endpoint_rows)//2]]
    for item in chosen:
        result=encode_structure(item['structure'],int(item['mover_index']))
        tests.append(dict(test='additional_endpoint_forward',structure_key=item['key'],nodes=result['nodes'],passed=bool(np.isfinite(result['global_features']).all() and np.isfinite(result['local_features']).all())))
    result=dict(status='passed' if all(x['passed'] for x in tests) else 'failed',tests=tests,source_structure_key=row['key'],nodes=base['nodes'],
      seconds=time.monotonic()-started,device='cpu',CUDA_available=torch.cuda.is_available(),MPS_available=torch.backends.mps.is_available(),
      memory_estimate='Model parameters ~17.5 MB float32; graph and line-graph activations dominate; graph-at-a-time CPU inference, no autograd.',
      barrier_finetuning_executed=False,property_outputs_not_barriers=True)
    (HERE/'inference_smoke_test.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
    if result['status']!='passed':raise SystemExit(1)

if __name__=='__main__':main()
