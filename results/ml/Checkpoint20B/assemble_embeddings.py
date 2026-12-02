"""Assemble fixed representations; no label-driven representation learning."""
from pathlib import Path
import json,sys
import numpy as np
import pandas as pd
OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT))
from preflight import initialize,verify,sha,log

def main():
    initialize();folder=OUT/'IonPath_ALIGNN';hybrid=OUT/'Hybrid';hybrid.mkdir(exist_ok=True)
    if (hybrid/'embedding_dataset_manifest.json').exists():raise FileExistsError('Frozen embedding dataset already exists')
    audit=pd.read_csv(folder/'pathway_audit.csv');values=np.load(folder/'frozen_structure_embeddings_v1.npz');endpoints=[];paths=[];pathids=[];manifest=[]
    for row in audit.itertuples():
        g0=values[row.initial_key+'::global'];g1=values[row.final_key+'::global'];l0=values[row.initial_key+'::local'];l1=values[row.final_key+'::local']
        endpoints.append(np.concatenate([(g0+g1)/2,g1-g0,(l0+l1)/2,l1-l0]))
        if row.ordered_path_eligible:
            keys=row.path_keys.split(';');paths.append(np.concatenate([np.concatenate([values[k+'::global'],values[k+'::local']]) for k in keys]));pathids.append(row.source_record_id)
        manifest.append(dict(source_record_id=row.source_record_id,initial_structure_key=row.initial_key,final_structure_key=row.final_key,
          embedding_dims=1024,ordered_path_eligible=row.ordered_path_eligible,ordered_dims=2560 if row.ordered_path_eligible else 0,
          local_mover_index=row.mover_index,encoder='published bulk MPT ALIGNN; fixed weights; no barrier supervision',target_labels_used=False))
    np.savez_compressed(hybrid/'frozen_endpoint_path_embeddings_v1.npz',source_record_ids=audit.source_record_id.to_numpy(dtype='U'),endpoint=np.array(endpoints),ordered_source_record_ids=np.array(pathids,dtype='U'),ordered=np.array(paths))
    pd.DataFrame(manifest).to_csv(folder/'embedding_manifest.csv',index=False)
    protocol=dict(version='ordered_path_sensitivity_v1_before_neural_outcomes',representation='ordered concatenation [global256, mover-local256] at t=0,.25,.5,.75,1; 2560dims',
      dimensionality_reduction='same train-only standardized PCA min(8,n_train-1)',models='same fixed X2 embedding-only and physics+embedding controls; Ridge alpha10 probe; no new search',
      comparison='endpoint and interpolated-path models on exactly identical 44-record eligible subset and restricted frozen outer splits; separate from main61 evaluation',
      exclusions='different cells, nonunique image, or gross <.5A collision only; no label-based exclusions',target_path_images_used=False)
    (hybrid/'ordered_path_protocol_v1.json').write_text(json.dumps(protocol,indent=2)+'\n')
    m=dict(version='frozen_MPT_endpoint_path_v1',endpoint_paths=len(endpoints),ordered_paths=len(paths),endpoint_dimensions=1024,ordered_dimensions=2560,
      barrier_supervised_encoder_updates=0,structure_request_sha256=sha(folder/'structure_requests.json'),
      tensor_state_sha256=sha(folder/'weights/bulk_mpt_tensor_state.pt'),source_embeddings_sha256=sha(folder/'frozen_structure_embeddings_v1.npz'),
      representation_file_sha256=sha(hybrid/'frozen_endpoint_path_embeddings_v1.npz'),PCA_fitted_globally=False,
      pretraining_structure_overlap='unresolved: bulk pretraining structures may overlap barrier-held-out structures; no barrier-supervised checkpoint used',ordered_protocol_sha256=sha(hybrid/'ordered_path_protocol_v1.json'))
    (hybrid/'embedding_dataset_manifest.json').write_text(json.dumps(m,indent=2)+'\n');log('frozen_embeddings_assembled',command=' '.join(sys.argv),**m);verify();print(json.dumps(m,indent=2))

if __name__=='__main__':main()
