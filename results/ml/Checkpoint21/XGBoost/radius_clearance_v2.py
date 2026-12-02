"""Globally certified covalent-radius-adjusted straight-edge proxy.

v1's raw-clearance sphere certified the ordinary distance but not necessarily
the radius-adjusted minimum. Retain v1 as an explicitly restricted proxy;
version this stronger definition and evaluate fixed-model sensitivity.
"""
from pathlib import Path
import sys,json,time
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[2];sys.path[:0]=[str(OUT),str(OUT/'XGBoost')]
from edge_features import as_structure,periodic_cloud,property_values
from preflight import sha,verify,log
from learning import Fitted,metrics,FIT_LOG,PARTITIONS
from src.models.checkpoint19_geometry import shortest_image_audit
from src.transport.checkpoint18_geometry import certified_image_search

def certified_radius_segment(structure,mover,vector):
    host=[i for i in range(len(structure)) if i!=mover];cell=structure.lattice.matrix;cart=structure.cart_coords[host];z=np.array([structure[i].specie.Z for i in host]);a=structure.cart_coords[mover];length=np.linalg.norm(vector);rmax=property_values(z,'covalent_radius_A').max()
    # A single nearest-to-start atom gives a finite valid incumbent.
    vectors=np.array([certified_image_search(cell,(p-a)@np.linalg.inv(cell))[0] for p in cart]);t=np.clip(vectors@vector/(vector@vector),0,1);incumbent=float(np.min(np.linalg.norm(vectors-t[:,None]*vector,axis=1)-property_values(z,'covalent_radius_A')))
    radius=max(length+incumbent+rmax+1e-6,length+1e-6);v,zz,_,proof=periodic_cloud(cell,cart,z,a,radius);t=np.clip(v@vector/(vector@vector),0,1);value=float(np.min(np.linalg.norm(v-t[:,None]*vector,axis=1)-property_values(zz,'covalent_radius_A')))
    proof.update(radius_adjusted_search_certified=True,incumbent_A=incumbent,maximum_neighbor_radius_A=float(rmax),omitted_lower_bound_A=float(radius-length-rmax),final_radius_adjusted_clearance_A=value)
    assert proof['omitted_lower_bound_A']>value
    return value,proof

def main():
    verify();start=time.monotonic();dest=OUT/'XGBoost/RadiusV2';dest.mkdir(exist_ok=True)
    if (dest/'sensitivity_manifest.json').exists():raise FileExistsError('Preserve sensitivity')
    tables={};audit=[];source=json.loads((OUT/'Data/independent_endpoint_inputs_v1.json').read_text())['records'];source={r['source_record_id']:r for r in source};original=json.loads((ROOT/'results/ml/Checkpoint20A/XGBoost/sources/devi2025_original_619.json').read_text());original={f"Devi2025:{r['jid']}":r for r in original};movers=pd.read_csv(ROOT/'results/ml/xgboost_source_structure_recovery_audit.csv').set_index('source_record_id')
    for population,file in [('A','Cathode_Physics_Features_v1.csv'),('LiTraj','LiTraj_Physics_Features_v1.csv')]:
        frame=pd.read_csv(OUT/'Data'/file).set_index('source_record_id',drop=False).copy();frame['structure_equivalence_group']=frame.structure_group
        for sid in frame.index:
            if population=='A':
                row=original[sid];a,b=as_structure(row['structure_ini']),as_structure(row['structure_fin']);mover=int(movers.loc[sid,'mobile_ion_mover_index_zero_based']);image=shortest_image_audit(a,b,mover)
                if not image['path_geometry_primary_eligible']:continue
                v,_=certified_image_search(a.lattice.matrix,b.frac_coords[mover]-a.frac_coords[mover])
            else:r=source[sid];a=as_structure(r['initial']);mover=0;v=np.array(r['specified_edge_vector_A'])
            value,proof=certified_radius_segment(a,mover,v);old=frame.loc[sid,'segment_covalent_clearance_A'];frame.loc[sid,'segment_covalent_clearance_A']=value;audit.append(dict(population=population,source_record_id=sid,old_v1_A=old,corrected_v2_A=value,delta_A=value-old,certificate=json.dumps(proof)))
        frame.to_csv(OUT/'Data'/file.replace('_v1','_radius_v2'),index=False);tables[population]=frame
    protocol=json.loads((OUT/'XGBoost/training_protocol.json').read_text());splits=pd.read_csv(OUT/'Data/Validation_Split_Manifest_v1.csv');rows=[]
    for task in 'ABC':
        data=tables['A' if task=='A' else 'LiTraj'];chosen=splits[(splits.task_population==('A_cathode61' if task=='A' else 'LiTraj1681')) & (splits.inner_kind!='fixed_control_only')]
        for s in chosen.itertuples():
            train=data.loc[s.train_ids.split(';')].copy();test=data.loc[s.test_ids.split(';')].copy();train['fit_group']=train[s.group_field];test['fit_group']=test[s.group_field]
            for family,key in [('XGB','XGB_shallow'),('RF','RF_leaf2')]:
                recipe=protocol['endpoint_recipes'][key]|dict(use_BVSE=task=='C');fit=Fitted(recipe,protocol['feature_blocks'],task+':radius_v2:'+s.validation+':'+s.split_id+':'+family).fit(train)
                for r,p in zip(test.itertuples(),fit.predict(test)):rows.append(dict(task=task,validation=s.validation,split_id=s.split_id,model_id=family+'_radius_v2_fixed',source_record_id=r.source_record_id,evaluation_group=getattr(r,s.group_field),actual_eV=r.target_eV,prediction_eV=float(p)))
    predictions=pd.DataFrame(rows);predictions.to_csv(dest/'fold_predictions.csv',index=False);scores=[]
    for (t,v,m),p in predictions.groupby(['task','validation','model_id']):scores.append(dict(task=t,validation=v,model_id=m,**metrics(p.actual_eV,p.prediction_eV,p.evaluation_group)))
    pd.DataFrame(scores).to_csv(dest/'model_comparison.csv',index=False);pd.DataFrame(audit).to_csv(dest/'geometry_correction_audit.csv',index=False);(dest/'fit_lineage.json').write_text(json.dumps(dict(fits=FIT_LOG,partitions=PARTITIONS),separators=(',',':'))+'\n')
    report=dict(status='complete',seconds=time.monotonic()-start,changed_records=int(sum(abs(r['delta_A'])>1e-8 for r in audit)),training_protocol='fixed controls,no reselection based on outer outcomes',original_outputs_preserved=True,output_sha256={p.name:sha(p) for p in dest.glob('*.csv')})
    (dest/'sensitivity_manifest.json').write_text(json.dumps(report,indent=2)+'\n');verify();log('radius_v2_sensitivity_complete',**report);print(report)
if __name__=='__main__':
    with threadpool_limits(limits=1):main()
