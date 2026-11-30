"""Endpoint energy ledger for global-state consistency before any rates.

Parent-site symmetry is only an ideal reference. Neither matching that class
nor sharing an absolute source-energy cohort proves identical relaxed basins.
All original endpoint energies remain observations, not accepted free energies.
"""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from pymatgen.core import Structure
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
sys.path.insert(0,str(R));from checkpoint18_preflight import verify


def main():
    verify();rec=pd.read_csv(R/'checkpoint18_litraj_barrier_reconciliation.csv').set_index('edge_id')
    mapping=pd.read_csv(R/'checkpoint18_pilot_endpoint_mapping.csv')
    geometry=pd.read_csv(R/'checkpoint18_path_geometry_integrity.csv').set_index('edge_id')
    parents={k:Structure.from_dict(s) for k,s in json.loads((R/'checkpoint18_parent_structures.json').read_text()).items()}
    rows=[];cache={}
    for row in mapping.itertuples(index=False):
        path=rec.loc[row.edge_id];M=np.array(json.loads(geometry.loc[row.edge_id,'supercell_matrix']),int)
        key=(row.material_id,tuple(M.ravel()))
        if key not in cache:
            full=parents[row.material_id].copy();full.make_supercell(M)
            analyzer=SpacegroupAnalyzer(full,symprec=.01)
            cache[key]=(full,analyzer.get_symmetry_dataset().equivalent_atoms)
        full,equivalent=cache[key];vacancy=int(row.vacancy_supercell_site_index)
        if full[vacancy].specie.symbol!='Li':raise AssertionError('Vacancy not on exact mapped Li site')
        E=float(path.initial_energy_eV if row.endpoint=='initial' else path.final_energy_eV)
        rows.append(dict(material_id=row.material_id,source_edge_id=row.edge_id,endpoint=row.endpoint,
            source_member=path.trajectory_member,source_image_index=0 if row.endpoint=='initial' else int(path.n_images)-1,
            source_trajectory_sha256=path.trajectory_sha256,source_lattice_sha256=path.lattice_sha256,
            supercell_matrix=json.dumps(M.tolist()),actual_atom_count=int(path.atom_count),
            ideal_vacancy_supercell_site=vacancy,ideal_vacancy_symmetry_class=int(equivalent[vacancy]),
            archived_endpoint_energy_eV=E,
            raw_endpoint_fmax_eV_A=float(path.raw_endpoint_fmax_initial_eV_A if row.endpoint=='initial' else path.raw_endpoint_fmax_final_eV_A),
            relaxed_host_mapping_rms_A=row.relaxed_host_mapping_rms_A,
            relaxed_host_mapping_max_A=row.relaxed_host_mapping_max_A,
            state_free_energy_available=False,stable_minimum_phonons_verified=False,
            common_relaxed_basin_identity_verified=False,parent_symmetry_is_not_defect_rate_equivalence=True,
            primary_training_feature=False))
    ledger=pd.DataFrame(rows)
    keys=['material_id','source_lattice_sha256','actual_atom_count','ideal_vacancy_symmetry_class']
    summaries=[]
    for group_key,group in ledger.groupby(keys):
        minimum=float(group.archived_endpoint_energy_eV.min());maximum=float(group.archived_endpoint_energy_eV.max())
        ledger.loc[group.index,'energy_relative_to_minimum_same_ideal_class_eV']=group.archived_endpoint_energy_eV-minimum
        summaries.append(dict(zip(keys,group_key),endpoint_observations=len(group),source_paths=group.source_edge_id.nunique(),
            endpoint_energy_span_eV=maximum-minimum,maximum_raw_endpoint_force_eV_A=float(group.raw_endpoint_fmax_eV_A.max()),
            interpretation='spread among endpoints mapped to one ideal parent-supercell vacancy class; not a measured uncertainty or proof of degenerate relaxed basins',
            acceptance='independently refine endpoints and verify common/symmetry-related stable basins before reusing a state energy or phonon spectrum',
            state_phonon_reuse_approved=False))
    ledger.to_csv(R/'checkpoint18_pilot_endpoint_state_ledger.csv',index=False)
    summary=pd.DataFrame(summaries);summary.to_csv(R/'checkpoint18_pilot_state_consistency_summary.csv',index=False)
    verify();print(summary[['material_id','ideal_vacancy_symmetry_class','endpoint_observations','endpoint_energy_span_eV','state_phonon_reuse_approved']].to_string(index=False))


if __name__=='__main__':main()
