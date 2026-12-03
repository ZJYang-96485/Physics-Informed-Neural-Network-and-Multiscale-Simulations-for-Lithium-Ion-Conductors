"""Exact provenance/site maps for unrelaxed reference geometries,not DFT results."""
import sys,json,io,zipfile,hashlib
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from pymatgen.core import Structure
from pymatgen.analysis.structure_matcher import StructureMatcher
from ase.io import read
from common import ROOT,OUT,now,dump,sha
sys.dont_write_bytecode=True;sys.path.insert(0,str(ROOT))
from src.transport.checkpoint18_geometry import certified_batch_image_search

def mic(cell,frac):
    v,offset,proof=certified_batch_image_search(cell,frac)
    assert proof['certified_complete'];return v,offset
def write_structure(name,s):
    folder=OUT/'structures';folder.mkdir(exist_ok=True)
    (folder/(name+'.json')).write_text(json.dumps(s.as_dict(),indent=2)+'\n')
def main():
    parent=Structure.from_dict(json.loads((ROOT/'results/ml/checkpoint18_parent_structures.json').read_text())['mp-559240'])
    assert len(parent)==32 and [i for i,x in enumerate(parent) if x.specie.symbol=='Li']==list(range(8))
    assert [i for i,x in enumerate(parent) if x.specie.symbol=='Mn']==list(range(8,12))
    original=parent.copy();parent.add_site_property('native_parent_index',list(range(32)))
    write_structure('mp559240_parent32_unrelaxed',parent)
    pd.DataFrame([dict(native_parent_index=i,element=x.specie.symbol,frac_a=x.a,frac_b=x.b,frac_c=x.c) for i,x in enumerate(parent)]).to_csv(OUT/'parent_site_registry.csv',index=False)
    # Independently reproduce experimental basis map;do not overwrite previous
    # symmetry-equivalent choices of translation/permutation.
    exp=Structure.from_file(ROOT/'results/ml/checkpoint18_sources/Sato2012_table_reconstruction.cif')
    basis=pd.read_csv(ROOT/'results/ml/checkpoint18_pilot_crystallographic_basis_audit.csv').set_index('material_id').loc['mp-559240']
    M=np.array(json.loads(basis.experimental_to_input_parent_supercell_matrix));exp.add_site_property('experimental_native_index',list(range(len(exp))))
    transformed=exp.copy();transformed.make_supercell(M)
    sm=StructureMatcher(ltol=.15,stol=.1,angle_tol=3,scale=True,primitive_cell=False,attempt_supercell=False)
    assert sm.fit(parent,transformed)
    aligned=sm.get_s2_like_s1(parent,transformed);transform=sm.get_transformation(parent,transformed)
    vec,_=mic(parent.lattice.matrix,aligned.frac_coords-parent.frac_coords)
    maprows=[dict(MP_native_index=i,element=parent[i].specie.symbol,
       mapped_experimental_native_index=int(aligned.site_properties['experimental_native_index'][i]),
       transformed_experimental_index=int(transform[2][i]),affine_coordinate_residual_A=float(np.linalg.norm(vec[i])),
       map_scope='scaled prototype/basis correspondence;not identical coordinates or stable defect phase') for i in range(32)]
    pd.DataFrame(maprows).to_csv(OUT/'experimental_basis_site_crosswalk.csv',index=False)
    dump('parent_basis_mapping.json',dict(MP_atoms=32,experimental_atoms=len(exp),
      experimental_to_MP_basis_matrix=M.tolist(),fractional_translation=transform[1].tolist(),
      transformed_experimental_permutation=[int(x) for x in transform[2]],
      MP_volume_per_atom_A3=parent.volume/32,experimental_volume_per_atom_A3=exp.volume/len(exp),
      MP_minus_experimental_volume_per_atom_percent=100*((parent.volume/32)/(exp.volume/len(exp))-1),
      affine_RMS_A=float(np.sqrt(np.mean(np.sum(vec**2,axis=1)))),affine_max_A=float(np.linalg.norm(vec,axis=1).max()),
      reproduced_phase_prototype=True,exact_coordinate_identity=False,
      previous_checkpoint_basis_choice_preserved=True,
      note='Symmetry-equivalent translation/permutation may differ from CP18;this independently verified map is recorded without editing it.'))
    cell=parent.copy();cell.make_supercell([2,2,1]);assert len(cell)==128
    rows=[]
    for i,x in enumerate(cell):
        native=int(x.properties['native_parent_index']);t=x.frac_coords@np.diag([2,2,1])-parent[native].frac_coords
        assert np.max(abs(t-np.rint(t)))<1e-9;t=np.rint(t).astype(int)
        rows.append(dict(supercell_index=i,native_parent_index=native,translation_a=int(t[0]),translation_b=int(t[1]),translation_c=int(t[2]),
           element=x.specie.symbol,frac_a=x.a,frac_b=x.b,frac_c=x.c,site_uid=f'n{native}:t{t[0]},{t[1]},{t[2]}'))
    sites=pd.DataFrame(rows);sites.to_csv(OUT/'supercell_site_mapping.csv',index=False)
    origin=lambda n:int(sites[sites.native_parent_index.eq(n)&sites[['translation_a','translation_b','translation_c']].eq(0).all(axis=1)].iloc[0].supercell_index)
    i,j=origin(3),origin(5)
    full_uid=sites.site_uid.tolist();cell.add_site_property('atom_uid',full_uid)
    write_structure('mp559240_pristine128_unrelaxed',cell)
    keep=[x for x in range(128) if x!=j];initial=cell.copy();initial.remove_sites([j])
    moving=keep.index(i);final=initial.copy();final.replace(moving,'Li',coords=cell[j].frac_coords,coords_are_cartesian=False,
       properties=initial[moving].properties)
    assert initial.species==final.species and initial.site_properties==final.site_properties
    assert len(initial)==127 and initial.composition.get_el_amt_dict()=={'Li':31.,'Mn':16.,'Si':16.,'O':64.}
    vector=(parent.frac_coords[5]-parent.frac_coords[3])@parent.lattice.matrix
    actual=(final.frac_coords[moving]-initial.frac_coords[moving])@cell.lattice.matrix
    assert np.allclose(vector,actual,atol=1e-10,rtol=0)
    write_structure('vacancy5_IS127_unrelaxed',initial);write_structure('vacancy3_FS127_unrelaxed',final)
    atomrows=[]
    for k,full in enumerate(keep):
        atomrows.append(dict(endpoint_atom_index=k,atom_uid=full_uid[full],element=initial[k].specie.symbol,
          original_supercell_atom_index=full,native_parent_identity=int(sites.iloc[full].native_parent_index),
          IS_occupied_site_uid=full_uid[full],FS_occupied_site_uid=full_uid[j] if k==moving else full_uid[full],
          IS_frac_a=initial[k].a,IS_frac_b=initial[k].b,IS_frac_c=initial[k].c,
          FS_frac_a=final[k].a,FS_frac_b=final[k].b,FS_frac_c=final[k].c,
          is_moving_Li=k==moving,periodic_a=0,periodic_b=0,periodic_c=0))
    pd.DataFrame(atomrows).to_csv(OUT/'initial_final_endpoint_mapping.csv',index=False)
    configs=[]
    for name,n,s in [('IS',5,initial),('FS',3,final)]:
        configs.append(dict(configuration_id=f'CP22G_{name}',vacancy_native_site=n,vacancy_translation='[0,0,0]',
          atom_count=127,Li_count=31,Mn_count=16,Si_count=16,O_count=64,nominal_vacancy_fraction=1/32,
          experimental_SOC=None,net_cell_charge_e=0,neutral_electron_count=None,formal_oxidation_holes=1,
          hole_localization_assigned=False,independently_relaxed=False,electronically_qualified=False,
          geometry_only=True,structure_path=f'structures/vacancy{n}_{name}127_unrelaxed.json'))
    pd.DataFrame(configs).to_csv(OUT/'vacancy_configuration_table.csv',index=False)
    # Rank nearby Mn by geometry only;do not label Mn3+ or prescribe a localized
    # solution. The final DFT spin/occupation branch remains unobserved.
    localization=[]
    for name,vacancy,s in [('IS',j,initial),('FS',i,final)]:
        mn=[k for k,x in enumerate(s) if x.specie.symbol=='Mn']
        vectors,_=mic(s.lattice.matrix,s.frac_coords[mn]-cell[vacancy].frac_coords)
        order=np.argsort(np.linalg.norm(vectors,axis=1),kind='stable')
        for rank,which in enumerate(order[:2],1):
            k=mn[which];localization.append(dict(configuration=name,proposal_id=f'{name}_near_Mn_{rank}',
              endpoint_Mn_index=k,atom_uid=s[k].properties['atom_uid'],native_parent_index=s[k].properties['native_parent_index'],
              vacancy_distance_A=float(np.linalg.norm(vectors[which])),role='candidate Mn-centered initialization only',
              electronic_evidence_available=False,oxidation_state_assigned=False,run_planned_only=True,
              bounded_action='after parent protocol:screen two Mn candidates for best parent seed,then reproduce winning branch at partner endpoint;no full Cartesian sweep'))
    pd.DataFrame(localization).to_csv(OUT/'hole_localization_candidate_registry.csv',index=False)
    seedsource=pd.read_csv(ROOT/'results/ml/checkpoint18_proposed_magnetic_initializations.csv');seeds=[]
    for r in seedsource.itertuples():
        moments=np.array(json.loads(r.MAGMOM_initialization_muB));assert len(moments)==32
        for name,s in [('parent32',parent),('IS127',initial),('FS127',final)]:
            mag=[float(moments[int(x.properties['native_parent_index'])]) for x in s]
            seeds.append(dict(seed_id=r.proposal_id,configuration=name,seed_character=r.seed_character,
              atoms=len(s),Mn_indices_json=json.dumps([k for k,x in enumerate(s) if x.specie.symbol=='Mn']),
              initial_moments_muB_json=json.dumps(mag),nominal_net_initial_moment_muB=sum(mag),
              source_seed_registry='results/ml/checkpoint18_proposed_magnetic_initializations.csv',
              source_sign_pattern=r.sign_pattern,NUPDOWN_fixed=False,final_moments_observed=False,
              ground_state_verified=False,executed=False))
    pd.DataFrame(seeds).to_csv(OUT/'magnetic_seed_registry.csv',index=False)
    # Geometry diagnostics do not imply relaxation,force convergence or stable basins.
    geom=[]
    for name,s in [('parent32',parent),('IS127',initial),('FS127',final)]:
        v,_=mic(s.lattice.matrix,(s.frac_coords[:,None,:]-s.frac_coords[None,:,:]).reshape(-1,3))
        d=np.linalg.norm(v,axis=1).reshape(len(s),len(s));np.fill_diagonal(d,np.inf)
        anion=np.array([x.specie.symbol=='O' for x in s])
        for k,x in enumerate(s):
            if x.specie.symbol in ['Li','Mn']:
                geom.append(dict(configuration=name,atom_index=k,atom_uid=x.properties.get('atom_uid',f'n{k}'),element=x.specie.symbol,
                   nearest_O_distance_A=float(d[k,anion].min()),O_neighbors_within_2p8A=int(np.sum(d[k,anion]<=2.8)),
                   neighbor_definition='fixed2.8-A geometric count;not inferred chemical bond or oxidation state',
                   relaxed=False))
    pd.DataFrame(geom).to_csv(OUT/'unrelaxed_coordination_diagnostics.csv',index=False)
    # Verify archived initializer geometry,without treating it as a relaxed basin.
    pathrows=pd.read_csv(ROOT/'results/ml/Checkpoint21/Data/LiTraj_Path_Manifest.csv')
    path=pathrows[pathrows.edge_id.eq('mp-559240_3_5_0_0_0')].iloc[0]
    archive=ROOT/'results/ml/Checkpoint21/Data/sources/nebDFT2k.zip'
    if not archive.exists():archive=Path('/tmp/checkpoint17_nebDFT2k.zip')
    assert sha(archive)=='b7a99d89337902e9e1da319f57547170fdb132bf15bf6ffef03a0140e2207d7f'
    with zipfile.ZipFile(archive) as z:
        data=z.read(path.initial_member);assert hashlib.sha256(data).hexdigest()==path.initial_member_sha256
        frames=read(io.StringIO(data.decode()),index=':',format='extxyz')
    checks=[]
    # Source initializers are centered around the moving atom. Establish one
    # common full-species mapping on IS,then apply that exact transformation to
    # FS. Independent endpoint permutations could conceal an identity mismatch.
    reference=Structure(frames[0].cell.array,frames[0].get_chemical_symbols(),frames[0].get_scaled_positions())
    exact=StructureMatcher(ltol=1e-6,stol=1e-6,angle_tol=.001,scale=False,primitive_cell=False,attempt_supercell=False)
    transform=exact.get_transformation(initial,reference);assert transform is not None
    matrix,shift,permutation=transform
    for label,s,frame in [('IS',initial,frames[0]),('FS',final,frames[-1])]:
        assert np.allclose(s.lattice.matrix,frame.cell.array,atol=1e-6,rtol=0)
        transformed=Structure(frame.cell.array,frame.get_chemical_symbols(),frame.get_scaled_positions())
        transformed.make_supercell(matrix);transformed.translate_sites(list(range(127)),shift)
        reordered=Structure.from_sites([transformed[k] for k in permutation])
        assert reordered.species==s.species
        v,_=mic(s.lattice.matrix,reordered.frac_coords-s.frac_coords);res=np.linalg.norm(v,axis=1)
        assert res.max()<1e-6,('centered archive common mapping failed',label,res.max())
        checks.append(dict(endpoint=label,source_member=path.initial_member,source_sha256=path.initial_member_sha256,
          mapped_max_periodic_residual_A=float(res.max()),exact_initializer_geometry_match=bool(res.max()<1e-6),
          common_cell_transform_json=json.dumps(matrix.tolist()),common_fractional_translation_json=json.dumps(shift.tolist()),
          new_index_to_archived_index=json.dumps([int(k) for k in permutation]),
          centering_and_atom_permutation_verified=True,same_mapping_applied_to_both_endpoints=True,old_DFT_or_BVSE_energy_used=False,
          independent_stable_basin_verified=False))
    pd.DataFrame(checks).to_csv(OUT/'archived_initializer_geometry_crosswalk.csv',index=False)
    dump('structure_preparation_summary.json',dict(parent_atoms=32,experimental_atoms=16,pristine_supercell_atoms=128,
      endpoint_atoms=127,modeled_Li=31,nominal_vacancy_fraction=1/32,experimental_SOC=None,
      native_Li_indices=list(range(8)),native_Mn_indices=list(range(8,12)),
      source_full_supercell_index=i,target_full_supercell_index=j,moving_endpoint_atom_index=moving,
      native_Li_motion='3->5',vacancy_motion='5->3',explicit_periodic_image=[0,0,0],
      explicit_hop_vector_A=vector.tolist(),explicit_hop_length_A=float(np.linalg.norm(vector)),
      only_one_atom_changes=True,identity_order_preserved=True,DFT_accepted_parent=False,
      DFT_endpoint_relaxations=0,NEB_ready=False,geometry_not_target_data=True,
      existing_archive_path=str(archive),existing_archive_sha256=sha(archive)))
    print('Prepared unrelaxed32/128/127 structures,exact site/atom maps and four propagated seed classes.')

from pathlib import Path
if __name__=='__main__':main()
