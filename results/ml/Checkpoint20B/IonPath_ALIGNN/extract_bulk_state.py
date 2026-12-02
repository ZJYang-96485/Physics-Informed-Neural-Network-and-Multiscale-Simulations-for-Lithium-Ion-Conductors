"""Extract tensor state using an allowlisted loader with inert training objects.

No unrestricted pickle loader is used. The exact published compressed checkpoint
is SHA-pinned. Optimizer/scheduler classes become inert containers and only the
tensor dictionary is exported for subsequent weights_only=True inference.
"""
from pathlib import Path
import bz2,collections,hashlib,io,json,pickle,types,os,sys
import torch
HERE=Path(__file__).resolve().parent
EXPECTED='9d200ba7378d72027c3bf912e7cdb7c1ac80267b6f6e3ba5784260e7e594af1e'
GETATTR_NAMES=[]
class InertTrainingObject:
    def __setstate__(self,state):self.__dict__.update(state)
def inert_method(*args,**kwargs):return None
def restricted_getattr(obj,name):
    if not isinstance(obj,InertTrainingObject) or name not in {'_annealing_cos','_annealing_linear'}:raise pickle.UnpicklingError('Unapproved attribute resolution '+str(name))
    GETATTR_NAMES.append(name);return inert_method
ALLOWED={('__builtin__','dict'):dict,('collections','OrderedDict'):collections.OrderedDict,
 ('collections','defaultdict'):collections.defaultdict,('__builtin__','getattr'):restricted_getattr,
 ('torch','FloatStorage'):torch.FloatStorage,('torch','LongStorage'):torch.LongStorage,
 ('torch._utils','_rebuild_parameter'):torch._utils._rebuild_parameter,
 ('torch._utils','_rebuild_tensor_v2'):torch._utils._rebuild_tensor_v2,
 ('torch.optim.adamw','AdamW'):InertTrainingObject,('torch.optim.lr_scheduler','OneCycleLR'):InertTrainingObject}
class RestrictedUnpickler(pickle.Unpickler):
    def find_class(self,module,name):
        if (module,name) not in ALLOWED:raise pickle.UnpicklingError('Unapproved global '+module+'.'+name)
        return ALLOWED[(module,name)]
MODULE=types.ModuleType('restricted_mpt_pickle');MODULE.Unpickler=RestrictedUnpickler

def main():
    if (HERE/'weights/bulk_mpt_tensor_state.pt').exists():raise FileExistsError('Preserve the existing tensor state; export a new version instead')
    source=HERE/'weights/bulk_mpt_best_model_all.pt.bz2';payload=source.read_bytes()
    if hashlib.sha256(payload).hexdigest()!=EXPECTED:raise ValueError('Bulk checkpoint hash differs')
    data=bz2.decompress(payload)
    checkpoint=torch.load(io.BytesIO(data),map_location='cpu',pickle_module=MODULE,weights_only=False)
    state=checkpoint['model']
    if not all(isinstance(x,torch.Tensor) for x in state.values()):raise ValueError('Non-tensor model state')
    exported={name:t.detach().cpu() for name,t in state.items()}
    output=HERE/'weights/bulk_mpt_tensor_state.pt'
    torch.save(exported,output)
    replay=torch.load(output,map_location='cpu',weights_only=True)
    for key in exported:
        if not torch.equal(exported[key],replay[key]):raise ValueError('Tensor export mismatch')
    sys.path[:0]=[str(HERE/'third_party/transfer-learning-material-properties/alignn-src'),str(HERE/'third_party/transfer-learning-material-properties/MULTI-PROPERTY/TRAINING-FILES/alignn_files')]
    from alignn_multi import ALIGNN
    model=ALIGNN(n_outputs=7,n_hidden=2);result=model.load_state_dict(replay,strict=True)
    report=dict(status='strict_tensor_compatibility_passed',torch=torch.__version__,tensor_count=len(replay),parameters=sum(p.numel() for p in model.parameters()),
      input_features=92,hidden_features=256,alignn_layers=4,gcn_layers=4,property_heads=7,head_hidden_layers=2,
      source_sha256=EXPECTED,tensor_state_sha256=hashlib.sha256(output.read_bytes()).hexdigest(),
      export_tensor_equality=True,missing_keys=list(result.missing_keys),unexpected_keys=list(result.unexpected_keys),
      inert_optimizer_scheduler=True,approved_attribute_names=GETATTR_NAMES,
      checkpoint_kind='bulk-property pretrained MPT; not barrier fine-tuned',
      limitations='The published training environment is adapted to isolated CPU Python3.11/DGL1.1.3/Torch2.2.1; no published barrier test score is reproduced by this loading check.')
    (HERE/'weight_compatibility.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
