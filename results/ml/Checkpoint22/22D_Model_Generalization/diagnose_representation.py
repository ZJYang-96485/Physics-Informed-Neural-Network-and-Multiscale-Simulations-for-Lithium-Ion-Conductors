"""Post-fit representation diagnostics;never select or train a model."""
import sys,json
sys.dont_write_bytecode=True
import numpy as np,pandas as pd
from preflight import OUT,CP21,dump
from common import load_arrays,data_table

def main():
    a=load_arrays();d=data_table().set_index('source_record_id');r=pd.read_csv(OUT/'periodic_path_representation_audit.csv');lookup={s:i for i,s in enumerate(data_table().source_record_id)};rows=[]
    for pair,g in r.groupby('wrapped_endpoint_pair'):
        if g.distinct_periodic_offsets_for_pair.iloc[0]<=1:continue
        ix=np.array([lookup[v] for v in g.source_record_id]);z=a['combined'][ix];delta=float(np.max(np.linalg.norm(z-z[0],axis=1)))
        rows.append(dict(wrapped_endpoint_pair=pair,n_paths=len(g),n_offsets=g.parent_offset.nunique(),N1_max_L2_difference=delta,N1_numerically_indistinguishable=delta<=1e-4,edge_length_range_A=float(g.specified_edge_length_A.max()-g.specified_edge_length_A.min()),DFT_range_label_spread_eV=float(d.loc[g.source_record_id].target_eV.max()-d.loc[g.source_record_id].target_eV.min()),label_spread_use='retrospective diagnostic only;not feature generation or model selection',note='same literal parent and endpoint indices;periodic offset differs;not an external validation cohort'))
    table=pd.DataFrame(rows);table.to_csv(OUT/'representation_diagnosis.csv',index=False)
    dump(OUT/'representation_diagnosis_summary.json',dict(wrapped_pairs_with_multiple_offsets=len(table),N1_indistinguishable_pairs=int(table.N1_numerically_indistinguishable.sum()),tolerance_L2=1e-4,paths_in_multiple_offset_pairs=int(table.n_paths.sum()),N1_indistinguishable_with_edge_length_range_gt0p1A=int((table.N1_numerically_indistinguishable&(table.edge_length_range_A>.1)).sum()),training_altered=False,new_architecture=False))
    print('Diagnosed',len(table),'periodic-offset endpoint pairs')
if __name__=='__main__':main()
