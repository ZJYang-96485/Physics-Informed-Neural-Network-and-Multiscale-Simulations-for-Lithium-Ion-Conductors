"""Extend preserved3362-endpoint sensitivity audit with invariant angular shape.

Reuses certified v1 point-Voronoi values; no pointless recomputation of the same
partition. Exact source trajectory hashes and image ordering remain checked.
All endpoints are geometry sensitivity diagnostics, not new labeled materials.
"""
import hashlib,io,json,sys,time,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from ase.io import read
from pymatgen.core import Structure
from pymatgen.io.ase import AseAtomsAdaptor

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify,sha
from src.transport.checkpoint18_descriptors_v2 import configuration_descriptors

NEW='f_four_nearest_anion_tie_averaged_angle_variance_deg2_mean'


def main():
    verify();start=time.monotonic();original=R/'checkpoint18_endpoint_feature_sensitivity.csv'
    baseline=pd.read_csv(original);values=[];failures=[]
    with zipfile.ZipFile('/tmp/checkpoint17_nebDFT2k.zip') as archive:
        for number,(member,g) in enumerate(baseline.groupby('source_member'),1):
            payload=archive.read(member)
            if hashlib.sha256(payload).hexdigest()!=g.source_trajectory_sha256.iloc[0]:
                raise AssertionError('Endpoint source hash changed')
            images=read(io.StringIO(payload.decode()),format='extxyz',index=':')
            for row in g.to_dict('records'):
                s=AseAtomsAdaptor.get_structure(images[int(row['image_index'])])
                descriptors,meta=configuration_descriptors(s)
                reverse=Structure(s.lattice,list(reversed(s.species)),list(reversed(s.frac_coords)))
                changed,_=configuration_descriptors(reverse)
                if not np.isclose(descriptors[NEW],changed[NEW],rtol=1e-8,atol=1e-7,equal_nan=True):
                    failures.append(dict(edge_id=row['edge_id'],endpoint=row['endpoint'],difference=changed[NEW]-descriptors[NEW]))
                values.append(dict(edge_id=row['edge_id'],endpoint=row['endpoint'],**{NEW:descriptors[NEW]},
                    fourth_neighbor_tie_Li_count=meta['mobile_sites_with_fourth_neighbor_tie'],
                    shape_v2_permutation_invariant=bool(np.isclose(descriptors[NEW],changed[NEW],rtol=1e-8,atol=1e-7,equal_nan=True))))
            if number%100==0:print('Endpoint shape paths',number,'/',baseline.edge_id.nunique(),flush=True)
    result=baseline.merge(pd.DataFrame(values),on=['edge_id','endpoint'],validate='one_to_one')
    if len(result)!=3362:raise AssertionError('Every original endpoint must remain present')
    result.to_csv(R/'checkpoint18_endpoint_feature_sensitivity_v2.csv',index=False)
    local=[c for c in result if c.startswith('f_') and c!='f_four_nearest_anion_tetra_angle_variance_deg2_mean']
    rows=[]
    for stratum,g in result.groupby('configuration_stratum'):
        for f in local:
            v=pd.to_numeric(g[f],errors='coerce').dropna();median=float(v.median()) if len(v) else np.nan
            rows.append(dict(configuration_stratum=stratum,material_id=g.material_id.iloc[0],feature_name=f,
                endpoint_count=len(g),source_path_count=g.edge_id.nunique(),valid_count=len(v),
                median=median,minimum=float(v.min()) if len(v) else np.nan,maximum=float(v.max()) if len(v) else np.nan,
                absolute_range=float(v.max()-v.min()) if len(v) else np.nan,
                interpretation='endpoint geometry sensitivity at fixed occupied composition/lattice; no equilibrium weights or independent material labels'))
    pd.DataFrame(rows).to_csv(R/'checkpoint18_endpoint_feature_group_spread_v2.csv',index=False)
    candidate=pd.read_csv(R/'checkpoint18_dft_structure_candidate_features.csv')
    initial=result[result.endpoint=='initial'].set_index('edge_id')
    errors=[abs(float(row[NEW])-float(initial.loc[row['representative_edge_id'],NEW])) for row in candidate.to_dict('records')]
    summary=dict(endpoint_rows=len(result),source_paths=result.edge_id.nunique(),source_materials=result.material_id.nunique(),
        endpoints_with_fourth_neighbor_ties=int((result.fourth_neighbor_tie_Li_count>0).sum()),
        new_shape_permutation_failures=failures,all_new_shapes_permutation_invariant=not failures,
        maximum_primary_representative_shape_disagreement_deg2=float(np.nanmax(errors)),
        original_v1_audit_preserved_sha256=sha(original),certified_Voronoi_values_reused=True,
        features_from_transition_states_or_barriers=False,additional_independent_material_labels=0,
        source_archive_sha256=sha(Path('/tmp/checkpoint17_nebDFT2k.zip')),wall_seconds=time.monotonic()-start)
    (R/'checkpoint18_endpoint_shape_v2_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2))
    if failures or np.nanmax(errors)>1e-6:raise ValueError('New endpoint shape integrity check failed')


if __name__=='__main__':main()
