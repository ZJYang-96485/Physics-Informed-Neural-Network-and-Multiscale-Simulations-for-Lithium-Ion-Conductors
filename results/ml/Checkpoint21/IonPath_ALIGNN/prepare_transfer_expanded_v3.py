"""Expand the prespecified1024-path pilot after coordinate-only cell proofs.

No new test split or hyperparameter search; the existing test is reused as a
paired data-coverage sensitivity, not an independent replication.
"""
from pathlib import Path
import sys,json
import numpy as np
import pandas as pd
from pymatgen.core import Structure
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[2];sys.path.insert(0,str(OUT))
from preflight import verify,sha,log
def main():
    verify();dest=OUT/'IonPath_ALIGNN/TransferPilot';v2=pd.read_csv(dest/'pilot_population_v2.csv');dft=v2[v2.fidelity=='DFT'];requested=set(pd.read_csv(dest/'BVSE_source_geometry_audit_v1.csv').edge_id);audit=pd.read_csv(OUT/'Data/BVSE_Known_Parent_Supercell_Audit_v1.csv').set_index('edge_id');index=pd.read_csv(OUT/'Data/LiTraj_BVSE122k_Index_v1.csv').set_index('edge_id');parent={m:Structure.from_dict(v) for m,v in json.loads((ROOT/'results/ml/checkpoint18_parent_structures.json').read_text()).items()};rows=[]
    for edge in sorted(requested):
        a=audit.loc[edge];assert a.pretraining_geometry_eligible;r=index.loc[edge];p=parent[r.material_id];parts=edge.split('_');i,j=int(parts[1]),int(parts[2]);offset=np.array(list(map(int,parts[3:])));vector=p.cart_coords[j]+offset@p.lattice.matrix-p.cart_coords[i];assert set(dft[dft.material_id==r.material_id].role)=={'train'}
        rows.append(dict(source_record_id='LiTrajBVSE122k:'+edge,material_id=r.material_id,structure_group=a.structure_equivalence_group,role='BVSE_train',fidelity='BVSE',edge_id=edge,source_index=i,target_index=j,offset=json.dumps(offset.tolist()),midpoint_cart_A=json.dumps((p.cart_coords[i]+vector/2).tolist()),edge_length_A=float(np.linalg.norm(vector)),target_eV=float(r.em)))
    result=pd.concat([dft,pd.DataFrame(rows)],ignore_index=True);result.to_csv(dest/'pilot_population_v3.csv',index=False);report=dict(status='verified_cell_mapping_expansion',BVSE_paths=len(rows),BVSE_groups=pd.DataFrame(rows).structure_group.nunique(),DFT_split_unchanged=True,hyperparameters_unchanged=True,existing_test_reused_for_paired_coverage_sensitivity=True,no_test_score_used_for_mapping=True,geometry_audit_sha256=sha(OUT/'Data/BVSE_Known_Parent_Supercell_Audit_v1.csv'),population_sha256=sha(dest/'pilot_population_v3.csv'));(dest/'population_manifest_v3.json').write_text(json.dumps(report,indent=2)+'\n');log('BVSE_pilot_cell_coverage_v3',**report);print(report)
if __name__=='__main__':main()
