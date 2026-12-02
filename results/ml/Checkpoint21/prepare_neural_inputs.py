"""Target-free endpoints and geometric virtual-midpoint queries for MPT."""
from pathlib import Path
import json,sys,hashlib
import numpy as np
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];sys.path[:0]=[str(ROOT),str(OUT)]
from preflight import initialize,verify,log,sha
from src.transport.checkpoint18_geometry import certified_batch_image_search

def main():
    initialize();folder=OUT/'IonPath_ALIGNN';folder.mkdir(exist_ok=True);file=folder/'encoder_requests_v1.json'
    if file.exists():raise FileExistsError('Preserve frozen neural request')
    records=json.loads((OUT/'Data/independent_endpoint_inputs_v1.json').read_text())['records'];structures=[];paths=[];seen={}
    for row in records:
        vector=np.asarray(row['specified_edge_vector_A']);a=row['initial'];matrix=np.asarray(a['lattice_mat']);initial_cart=np.asarray(a['coords'])@matrix;mid=initial_cart[0]+vector/2;keys=[]
        for which in ['initial','final']:
            raw=row[which];cell=np.asarray(raw['lattice_mat']);cart=np.asarray(raw['coords'])@cell
            vectors,_,proof=certified_batch_image_search(cell,(cart-mid)@np.linalg.inv(cell));distance=np.linalg.norm(vectors,axis=1)
            weight=np.exp(-.5*(distance/3.)**2);weight[0]=0;weight/=weight.sum()
            host=np.arange(1,len(cart));rank=host[np.argsort(distance[host],kind='stable')];threshold=distance[rank[min(11,len(rank)-1)]];bank=host[distance[host]<=threshold+1e-8]
            if len(bank)>32:bank=[]
            digest=hashlib.sha256(json.dumps(dict(raw=raw,mover=0,weights=weight.tolist(),bank=list(map(int,bank))),sort_keys=True).encode()).hexdigest()
            key=row['source_record_id']+':'+which
            if digest not in seen:
                seen[digest]=key;structures.append(dict(key=key,structure=raw,mover_index=0,virtual_midpoint_weights=weight.tolist(),bank_indices=list(map(int,bank)),bank_distances_A=distance[bank].tolist(),geometry_MIC_certified=proof['certified_complete']))
            keys.append(seen[digest])
        paths.append(dict(source_record_id=row['source_record_id'],initial_key=keys[0],final_key=keys[1],edge_length_A=float(np.linalg.norm(vector))))
    file.write_text(json.dumps(dict(version='CP21_frozen_encoder_requests_v1',structures=structures,paths=paths,target_labels_present=False,virtual_centroid='geometric query only;not an atom or chemical embedding;Gaussian sigma3A host pooling',bank='nearest12 real atom basis sites by certified periodic MIC with tied shells;max32 or unavailable;not a coordination number'),separators=(',',':'))+'\n')
    (folder/'encoder_request_manifest.json').write_text(json.dumps(dict(paths=len(paths),structures=len(structures),sha256=sha(file),target_information_used=False,sigma_A=3.,bank_max32=True),indent=2)+'\n');log('neural_inputs_prepared',command=' '.join(sys.argv),paths=len(paths),structures=len(structures),sha256=sha(file));verify();print('Prepared',len(structures),'target-free endpoint graphs')

if __name__=='__main__':main()
