"""Repair provenance deduplication, without changing any fitted prediction.

v1 keyed a partition only by record IDs. The same IDs can have different
grouping policies in cathode sensitivities. Actual fits always used the right
groups; v2 reconstructs and independently checks their exact weight extrema.
"""
from pathlib import Path
import json,hashlib,sys,time
import numpy as np
import pandas as pd
OUT=Path(__file__).resolve().parent;sys.path[:0]=[str(OUT),str(OUT/'XGBoost')]
from preflight import verify,sha,log
from learning import weight_values

def corrected(task,fitlist,partitions,data,splits):
    registry={};rows=[]
    for r in fitlist:
        ids=partitions[r['partition_id']]['source_record_ids'];context=r['context'];candidates=[s for s in splits.itertuples() if task+':'+s.validation+':'+s.split_id+':' in context or (':radius_v2:'+s.validation+':'+s.split_id+':') in context or (':diagnostic_v2:'+s.validation+':'+s.split_id+':') in context]
        field=candidates[0].group_field if candidates else ('connected_group' if task=='A' else 'structure_equivalence_group');groups=data.loc[ids,field].astype(str).tolist();frame=pd.DataFrame({'fit_group':groups});w=weight_values(frame,r['weighting']);assert np.isclose(w.min(),r['weight_min']) and np.isclose(w.max(),r['weight_max']) and np.isclose(w.mean(),r['weight_mean']),context
        key=hashlib.sha256(json.dumps(sorted(zip(ids,groups)),separators=(',',':')).encode()).hexdigest();registry.setdefault(key,dict(source_record_ids=ids,fit_groups=groups,group_field=field,contexts=[]));registry[key]['contexts'].append(context);rows.append(r|dict(original_partition_id_v1=r['partition_id'],partition_id=key,actual_group_field=field))
    return rows,registry

def main():
    verify();splits=pd.read_csv(OUT/'Data/Validation_Split_Manifest_v1.csv');counts={}
    for task in 'ABC':
        data=pd.read_csv(OUT/'Data'/('Cathode_Physics_Features_v1.csv' if task=='A' else 'LiTraj_Physics_Features_v1.csv')).set_index('source_record_id',drop=False);data['structure_equivalence_group']=data.structure_group
        if task!='A':data['composition_group']=data.material_id.map(pd.read_csv(OUT/'Data/LiTraj_Structure_Manifest.csv').set_index('material_id').composition_group)
        folder=OUT/'XGBoost'/('Task'+task);lineage=pd.read_csv(folder/'fit_lineage.csv');parts=json.loads((folder/'training_partitions.json').read_text());rows,registry=corrected(task,lineage.to_dict('records'),parts,data,splits);pd.DataFrame(rows).to_csv(folder/'fit_lineage_v2.csv',index=False);(folder/'training_partitions_v2.json').write_text(json.dumps(registry,separators=(',',':'))+'\n');counts[task]=len(rows)
    report=dict(status='corrected_and_verified',fit_calls=counts,models_retrained=0,predictions_changed=0,scope='partition registry grouping metadata only;actual recorded weights independently reproduce from context-specific grouping',original_v1_files_preserved=True)
    (OUT/'Tests/fit_registry_repair_v2.json').write_text(json.dumps(report,indent=2)+'\n');verify();log('fit_registry_group_metadata_repaired',**report);print(report)
if __name__=='__main__':main()
