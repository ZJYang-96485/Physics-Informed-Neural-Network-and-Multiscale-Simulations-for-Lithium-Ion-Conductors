"""Compare archived endpoints after exact source-site mapping and ideal symmetry.

Geometry and electronic energies are diagnostic source observations only.
Similarity is not proof of a common stable basin, phonon equivalence or identical
polaron/magnetic state. No endpoint, energy or feature file is modified.
"""
import io,itertools,json,sys,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from ase.io import read
from pymatgen.core import Structure
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify,sha
from src.transport.checkpoint18_geometry import minimum_image,symmetry_site_maps


def main():
    verify();parents=json.loads((R/'checkpoint18_parent_structures.json').read_text())
    mappings=pd.read_csv(R/'checkpoint18_pilot_atom_mapping.csv')
    endpoints=pd.read_csv(R/'checkpoint18_pilot_endpoint_mapping.csv')
    ledger=pd.read_csv(R/'checkpoint18_pilot_endpoint_state_ledger.csv').set_index(['source_edge_id','endpoint'])
    states=pd.read_csv(R/'checkpoint18_source_cell_vacancy_states.csv')
    rows=[];source_hashes={}
    with zipfile.ZipFile('/tmp/checkpoint17_nebDFT2k.zip') as archive:
        for mid in ['mp-559240','mp-1199122']:
            selected=endpoints[endpoints.material_id==mid]
            M=np.array(json.loads(states[states.material_id==mid].iloc[0].source_cell_matrix),int)
            full=Structure.from_dict(parents[mid]);full.make_supercell(M)
            operations=SpacegroupAnalyzer(full,symprec=.01).get_symmetry_operations(cartesian=False)
            maps=symmetry_site_maps(full,list(range(len(full))),operations,tolerance_A=.01)
            full_symbols=np.array([s.specie.symbol for s in full]);loaded=[]
            for row in selected.itertuples(index=False):
                reference=ledger.loc[(row.edge_id,row.endpoint)]
                member=reference.source_member;payload=archive.read(member)
                import hashlib
                source_hashes[member]=hashlib.sha256(payload).hexdigest()
                frames=read(io.StringIO(payload.decode()),index=':',format='extxyz')
                atom=frames[0 if row.endpoint=='initial' else -1]
                if not np.allclose(atom.cell.array,full.lattice.matrix,rtol=0,atol=1e-8):raise AssertionError('Endpoint lattice mismatch')
                mapping=mappings[(mappings.edge_id==row.edge_id)&(mappings.endpoint==row.endpoint)].sort_values('atom_index')
                labels=mapping.supercell_site_index.to_numpy(int)
                if len(labels)!=len(atom) or len(set(labels))!=len(atom):raise AssertionError('Endpoint mapping is not one-to-one')
                if set(range(len(full)))-set(labels)!={int(row.vacancy_supercell_site_index)}:raise AssertionError('Vacancy identity mismatch')
                if not np.array_equal(full_symbols[labels],atom.get_chemical_symbols()):raise AssertionError('Species mapping changed')
                aligned=atom.get_scaled_positions()-np.array(json.loads(row.origin_shift_fractional))
                loaded.append(dict(name=row.edge_id+':'+row.endpoint,vacancy=int(row.vacancy_supercell_site_index),
                    labels=labels,frac=aligned,energy=float(reference.archived_endpoint_energy_eV),
                    fmax=float(reference.raw_endpoint_fmax_eV_A)))
            for A,B in itertools.combinations(loaded,2):
                candidates=[];B_index={j:i for i,j in enumerate(B['labels'])}
                for op,(rotation,permutation,translations) in zip(operations,maps):
                    if int(permutation[A['vacancy']])!=B['vacancy']:continue
                    if not np.array_equal(full_symbols,full_symbols[permutation]):raise AssertionError('Operation changes a chemical species')
                    transformed=op.operate_multi(A['frac'])
                    destination=np.array([B_index[int(permutation[j])] for j in A['labels']])
                    target=B['frac'][destination]
                    delta=minimum_image(full.lattice.matrix,np.zeros((1,3)),target-transformed)[0]
                    # A uniform Cartesian translation is a gauge degree of
                    # freedom. These small residuals stay inside one MIC branch.
                    translation=delta.mean(axis=0)
                    corrected=minimum_image(full.lattice.matrix,np.zeros((1,3)),
                        target-transformed-translation@np.linalg.inv(full.lattice.matrix))[0]
                    if not np.allclose(corrected,delta-translation,atol=1e-8):raise AssertionError('Translation fit crossed a periodic-image branch')
                    distance=np.linalg.norm(corrected,axis=1);symbols=full_symbols[A['labels']]
                    candidates.append(dict(RMS_all_A=float(np.sqrt(np.mean(distance**2))),maximum_all_A=float(distance.max()),
                        RMS_host_A=float(np.sqrt(np.mean(distance[symbols!='Li']**2))),
                        maximum_host_A=float(distance[symbols!='Li'].max()),
                        RMS_Li_A=float(np.sqrt(np.mean(distance[symbols=='Li']**2))),maximum_Li_A=float(distance[symbols=='Li'].max()),
                        fitted_uniform_translation_A=json.dumps(translation.tolist()),
                        uniform_translation_norm_A=float(np.linalg.norm(translation)),
                        ideal_rotation=json.dumps(rotation.tolist()),ideal_translation=json.dumps(op.translation_vector.tolist())))
                if not candidates:raise AssertionError('No declared ideal-symmetry operation maps vacancy sites')
                best=min(candidates,key=lambda x:x['RMS_all_A'])
                rows.append(dict(material_id=mid,endpoint_A=A['name'],endpoint_B=B['name'],
                    vacancy_full_site_A=A['vacancy'],vacancy_full_site_B=B['vacancy'],
                    species_preserving_vacancy_mapping_operations=len(candidates),ideal_symmetry_tolerance_A=.01,
                    source_endpoint_energy_B_minus_A_eV=B['energy']-A['energy'],
                    source_endpoint_fmax_A_eV_A=A['fmax'],source_endpoint_fmax_B_eV_A=B['fmax'],
                    **best,stable_basin_identity_verified=False,phonon_reuse_approved=False,
                    electronic_or_magnetic_substate_correspondence_verified=False,
                    primary_prediction_feature=False,valid_material_label=False))
    data=pd.DataFrame(rows);data.to_csv(R/'checkpoint18_relaxed_endpoint_pair_correspondence.csv',index=False)
    summary=dict(source_endpoint_pairs=len(data),materials=data.material_id.nunique(),
        material_summary={mid:dict(pairs=len(g),minimum_pair_RMS_A=float(g.RMS_all_A.min()),
            maximum_pair_RMS_A=float(g.RMS_all_A.max()),maximum_matched_atom_residual_A=float(g.maximum_all_A.max()),
            maximum_absolute_source_energy_difference_eV=float(g.source_endpoint_energy_B_minus_A_eV.abs().max())) for mid,g in data.groupby('material_id')},
        source_trajectory_sha256=source_hashes,input_atom_mapping_sha256=sha(R/'checkpoint18_pilot_atom_mapping.csv'),
        all_basin_and_spectrum_reuse_approvals_remain_false=True,real_targets_created=0,
        conclusion='Species/site-constrained geometric endpoint comparison after declared ideal symmetry and uniform translation; no force convergence, stable basin, electronic branch or phonon equivalence established.')
    (R/'checkpoint18_relaxed_endpoint_correspondence_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(data[['material_id','endpoint_A','endpoint_B','RMS_all_A','maximum_all_A','source_endpoint_energy_B_minus_A_eV']].to_string(index=False),flush=True)


if __name__=='__main__':main()
