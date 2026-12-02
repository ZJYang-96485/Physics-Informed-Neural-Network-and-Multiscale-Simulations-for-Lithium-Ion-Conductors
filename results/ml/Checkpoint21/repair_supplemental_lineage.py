"""Verify context-specific grouping metadata for auxiliary/hybrid fits."""
from pathlib import Path
import sys,json
import pandas as pd
OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT))
from preflight import verify,log
from repair_fit_registry import corrected

def main():
    verify();splits=pd.read_csv(OUT/'Data/Validation_Split_Manifest_v1.csv');tables={}
    for task in 'ABC':
        data=pd.read_csv(OUT/'Data'/('Cathode_Physics_Features_v1.csv' if task=='A' else 'LiTraj_Physics_Features_v1.csv')).set_index('source_record_id');data['structure_equivalence_group']=data.structure_group;tables[task]=data
    count=0
    for task in 'ABC':
        folder=OUT/'Hybrid'/('Task'+task);raw=json.loads((folder/'fit_lineage.json').read_text());rows,registry=corrected(task,raw['classical_fits'],raw['partitions'],tables[task],splits);result=dict(classical_fits=rows,partitions=registry,neural_fits=raw['neural_fits']);(folder/'fit_lineage_v2.json').write_text(json.dumps(result,separators=(',',':'))+'\n');count+=len(rows)
    for relative in ['XGBoost/RadiusV2/fit_lineage.json','XGBoost/diagnostic_fit_lineage_v2.json']:
        path=OUT/relative;raw=json.loads(path.read_text());registry={};fits=[]
        for task in 'ABC':
            selected=[r for r in raw['fits'] if r['context'].startswith(task+':')];rows,parts=corrected(task,selected,raw['partitions'],tables[task],splits);fits+=rows;registry.update(parts);count+=len(rows)
        target=path.with_name('fit_lineage_verified_v3.json');target.write_text(json.dumps(dict(fits=fits,partitions=registry),separators=(',',':'))+'\n')
    verify();log('supplemental_fit_group_registry_verified',fit_calls=count,predictions_changed=0);print('Verified auxiliary/hybrid weights and groups',count)
if __name__=='__main__':main()
