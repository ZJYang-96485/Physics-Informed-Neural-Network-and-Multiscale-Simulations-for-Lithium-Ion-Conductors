"""Compare sampled and certified analytic parent-graph segment geometry.

No barrier, NEB image or KMC output enters this calculation. The MP-derived
geometry remains a separate candidate-graph proposal, outside the strict DFT
feature table. All candidate orbits through 8 angstrom are retained.
"""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from pymatgen.core import Structure

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(R))
from checkpoint18_preflight import verify
from src.transport.checkpoint18_descriptors import ANION_PROXY
from src.transport.checkpoint18_geometry import PeriodicEdge,exact_segment_clearance


def main():
    verify()
    parents={mid:Structure.from_dict(s) for mid,s in json.loads((R/'checkpoint18_parent_structures.json').read_text()).items()}
    registry=pd.read_csv(R/'checkpoint18_complete_network_registry.csv')
    representatives=registry.drop_duplicates('orbit_id')
    rows=[]
    for number,row in enumerate(representatives.itertuples(index=False)):
        structure=parents[row.material_id]
        mobile=[i for i,site in enumerate(structure) if site.specie.symbol=='Li']
        anions=[i for i,site in enumerate(structure) if site.specie.symbol in ANION_PROXY]
        cations=[i for i,site in enumerate(structure) if site.specie.symbol!='Li' and site.specie.symbol not in ANION_PROXY]
        edge=PeriodicEdge(int(row.orbit_representative_source),int(row.orbit_representative_target),tuple(json.loads(row.orbit_representative_image)))
        all_host=exact_segment_clearance(structure,mobile,edge)
        anion=exact_segment_clearance(structure,mobile,edge,host_indices=anions)
        cation=exact_segment_clearance(structure,mobile,edge,host_indices=cations)
        error=row.straight_line_host_clearance_A-all_host['clearance_A']
        bound=row.hop_length_A/400 # 201 points -> at most half a sample spacing.
        if error < -1e-7 or error > bound+1e-7:
            raise ValueError('Sampled-to-analytic distance violates its Lipschitz error bound')
        rows.append(dict(material_id=row.material_id,orbit_id=row.orbit_id,
            source_Li_index=edge.source,target_Li_index=edge.target,periodic_image=json.dumps(edge.image),
            hop_length_A=row.hop_length_A,minimum_included_cutoff_A=row.cutoff_A,
            sampled_201_point_clearance_A=row.straight_line_host_clearance_A,
            exact_segment_host_clearance_A=all_host['clearance_A'],sampled_upper_bound_error_A=error,
            guaranteed_sampling_error_bound_A=bound,closest_host_index=all_host['closest_host_index'],
            closest_host_image=json.dumps(all_host['closest_host_image']),closest_segment_fraction=all_host['segment_fraction'],
            exact_segment_anion_proxy_clearance_A=anion['clearance_A'],
            exact_segment_framework_cation_clearance_A=cation['clearance_A'],
            enumerated_host_images=all_host['enumerated_images'],certified_complete=all_host['certified_complete'],
            geometry_fidelity='MP-derived parent; independent candidate geometry, not DFT vacancy structure',
            predictive_feature_ready_in_strict_DFT_cohort=False,
            caveat='point distances along straight proposed segment; not ionic radii, relaxed saddle, or physical channel admission rule'))
        if number%100==0:print('Certified segment orbits',number+1,'/',len(representatives),flush=True)
    table=pd.DataFrame(rows);table.to_csv(R/'checkpoint18_segment_clearance_integrity.csv',index=False)
    summary=dict(orbits=len(table),all_certified=bool(table.certified_complete.all()),
        maximum_sampling_error_A=float(table.sampled_upper_bound_error_A.max()),
        median_sampling_error_A=float(table.sampled_upper_bound_error_A.median()),
        number_exceeding_0p01A=int((table.sampled_upper_bound_error_A>.01).sum()),
        primary_DFT_feature_matrix_modified=False)
    (R/'checkpoint18_segment_clearance_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
