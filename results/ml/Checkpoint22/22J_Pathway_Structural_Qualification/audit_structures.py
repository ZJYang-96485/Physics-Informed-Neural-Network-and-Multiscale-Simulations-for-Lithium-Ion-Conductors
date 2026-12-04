"""Source recovery, independent endpoint/trajectory geometry and image audit.

Reads existing geometric images only. No interpolation, optimizer, model,
electronic solver, energy evaluation, or old checkpoint main is executed.
"""
import sys,time,json,re,resource
from pathlib import Path
import numpy as np,pandas as pd
from scipy.optimize import linear_sum_assignment
from pymatgen.core import Structure
from ase.io import read
from cp22j_common import *
from geometry import minimum_images,pair_geometry,local_oxygen
environment()

def request_structure(raw):
    return Structure(raw['lattice_mat'],raw['elements'],raw['coords'],
       coords_are_cartesian=raw.get('cartesian',False),to_unit_cell=False)

def vacancy_assignment(structure,full):
    a=np.array([i for i,s in enumerate(structure) if s.specie.symbol=='Li'])
    b=np.array([i for i,s in enumerate(full) if s.specie.symbol=='Li'])
    delta=full.frac_coords[b][None,:,:]-structure.frac_coords[a][:,None,:]
    vectors,_,proof=minimum_images(full.lattice.matrix,delta)
    cost=np.linalg.norm(vectors,axis=-1);row,col=linear_sum_assignment(cost)
    empty=sorted(set(b)-set(b[col]));assert len(empty)==1
    return int(empty[0]),float(cost[row,col].max())

def run():
    began=time.monotonic();baseline();scope=js(OUT/'qualification_scope.json')
    manifest=pd.read_csv(I/'endpoint_manifest.csv').set_index('candidate_id')
    crosswalk=pd.read_csv(I/'periodic_edge_crosswalk.csv').set_index('candidate_id')
    mapping=pd.read_csv(G/'supercell_site_mapping.csv').set_index('supercell_index')
    identities=pd.read_csv(I/'endpoint_atom_identity_registry.csv')
    full=Structure.from_dict(js(G/'structures/mp559240_pristine128_unrelaxed.json'))
    native=Structure.from_dict(js(G/'structures/mp559240_parent32_unrelaxed.json'))
    M=np.diag([2,2,1]);replicated=native.copy();replicated.make_supercell(M)
    assert replicated.species==full.species and np.allclose(replicated.cart_coords,full.cart_coords,atol=1e-10)
    assert np.linalg.det(full.lattice.matrix)>0
    rows=[];endpoint=[];atom_rows=[];source_rows=[];image_rows=[];available=[];periodic=[];trajectory=[]
    resolution=js(I/'path_image_resolution.json');assert resolution['use_canonical_supercell_edge'] is True
    brief=Path('/Users/zhy/.codex/attachments/c798385d-dd84-4338-8f93-d9ccb0f264f8/Pasted text.txt')
    original_plan=brief.read_text() if brief.exists() else None
    discrepancies=[]

    def audit_frame(s,cid,kind,index,mover):
        p=pair_geometry(s);local=local_oxygen(s,mover,p,scope['coordination_cutoffs_A'])
        assert p['pymatgen_max_abs_difference_A']<=scope['periodic_validation_tolerance_A']
        periodic.append(dict(candidate_id=cid,source_kind=kind,image_index=index,atoms=len(s),
            pymatgen_max_abs_difference_A=p['pymatgen_max_abs_difference_A'],**p['proof']))
        return p,local

    for cid in CANDIDATES:
        row=manifest.loc[cid];old=crosswalk.loc[cid];request_path=I/row.request_path
        assert sha(request_path)==row.request_sha256
        request=js(request_path);a,b=[request_structure(request[k]) for k in ['initial','final']]
        mover=int(request['mover_index']);target=int(row.vacancy_final_site)
        assert len(a)==len(b)==127 and a.species==b.species and a[mover].specie.symbol=='Li'
        assert a.composition.get_el_amt_dict()=={'Li':31.,'Mn':16.,'Si':16.,'O':64.}
        assert np.allclose(a.lattice.matrix,b.lattice.matrix,rtol=0,atol=1e-12)
        assert np.allclose(a.lattice.matrix,full.lattice.matrix,rtol=0,atol=1e-12)
        delta_fractional=b.frac_coords[mover]-a.frac_coords[mover]
        delta_cart=delta_fractional@a.lattice.matrix
        specified=np.asarray(request['specified_edge_vector_A'],float)
        assert np.allclose(delta_cart,specified,rtol=0,atol=5e-8)
        changed=np.linalg.norm(b.cart_coords-a.cart_coords,axis=1)>1e-7
        assert changed.sum()==1 and changed[mover]
        vacancies=[];maximum_site_error=0.
        order=identities[identities.candidate_id.eq(cid)].sort_values('atom_index')
        assert order.atom_index.tolist()==list(range(127)) and order.atom_uid.is_unique
        assert order.original_supercell_site.tolist()==[i for i in range(128) if i!=target]
        for label,s in [('initial',a),('final',b)]:
            vacancy,site_error=vacancy_assignment(s,full);vacancies.append(vacancy);maximum_site_error=max(maximum_site_error,site_error)
            pairs,local=audit_frame(s,cid,'CP22I_'+label,0 if label=='initial' else 6,mover)
            assert pairs['min_distance_A']>scope['coincidence_tolerance_A']
            original_indices=order.original_supercell_site.to_numpy(int)
            v,_,_=minimum_images(full.lattice.matrix,s.frac_coords-full.frac_coords[original_indices])
            keep=np.arange(127)!=mover;host_displacement=float(np.linalg.norm(v[keep],axis=1).max())
            assert host_displacement<5e-8 and site_error<5e-8
            i,j=pairs['min_pair']
            endpoint.append(dict(candidate_id=cid,endpoint=label,vacancy_site=vacancy,atoms=len(s),Li_count=31,
                cell_volume_A3=s.volume,min_interatomic_distance_A=pairs['min_distance_A'],
                closest_pair=f'{i}:{s[i].specie.symbol}--{j}:{s[j].specie.symbol}',
                maximum_nonmover_parent_displacement_A=host_displacement,Li_site_assignment_max_error_A=site_error,
                **{k:json.dumps(v) if isinstance(v,list) else v for k,v in local.items()},
                DFT_relaxed=False,equilibrium_proven=False))
            dump(f'structures/{cid}_{label}.json',s.as_dict())
            for r in order.itertuples():
                atom_rows.append(dict(candidate_id=cid,endpoint=label,atom_index=r.atom_index,atom_uid=r.atom_uid,
                    element=r.element,original_supercell_site=r.original_supercell_site,
                    occupied_site=target if label=='initial' and r.atom_index==mover else r.original_supercell_site,
                    fractional_a=s.frac_coords[r.atom_index,0],fractional_b=s.frac_coords[r.atom_index,1],fractional_c=s.frac_coords[r.atom_index,2],
                    Cartesian_x_A=s.cart_coords[r.atom_index,0],Cartesian_y_A=s.cart_coords[r.atom_index,1],Cartesian_z_A=s.cart_coords[r.atom_index,2],
                    is_moving_Li=r.atom_index==mover))
        assert vacancies==[0,target]
        source=vacancies[0];vacancy_image=np.array(json.loads(old.canonical_supercell_image),int)
        vacancy_frac=full.frac_coords[target]+vacancy_image-full.frac_coords[source]
        vacancy_cart=vacancy_frac@full.lattice.matrix
        assert np.allclose(vacancy_cart,-delta_cart,atol=5e-8,rtol=0)
        li_lattice_image=-(vacancy_image)
        ts=mapping.loc[target,['translation_a','translation_b','translation_c']].to_numpy(int)
        ss=mapping.loc[source,['translation_a','translation_b','translation_c']].to_numpy(int)
        parent_image=ts-ss+vacancy_image@M
        assert np.array_equal(parent_image,json.loads(old.CP18_parent_image))
        parent_target=int(mapping.loc[target,'native_parent_index']);parent_source=int(mapping.loc[source,'native_parent_index'])
        parent_frac=native.frac_coords[parent_target]+parent_image-native.frac_coords[parent_source]
        parent_cart=parent_frac@native.lattice.matrix
        assert np.allclose(parent_cart,vacancy_cart,atol=5e-8,rtol=0)
        brief_image=np.array(json.loads(old.brief_image),int)
        literal=(full.frac_coords[target]+brief_image-full.frac_coords[source])@full.lattice.matrix
        rows.append(dict(candidate_id=cid,CP18_proposal_id=row.proposal_id,source_cell_orbit_id=row.source_cell_orbit_id,
            vacancy_IS_site=source,vacancy_FS_site=target,mover_index=mover,mover_atom_uid=order.loc[order.atom_index.eq(mover),'atom_uid'].item(),
            native_parent_source=parent_source,native_parent_target=parent_target,
            parent_image=json.dumps(parent_image.tolist()),supercell_vacancy_image=json.dumps(vacancy_image.tolist()),
            Li_edge_image_in_canonical_site_gauge=json.dumps(li_lattice_image.tolist()),
            vacancy_fractional_displacement=json.dumps(vacancy_frac.tolist()),vacancy_Cartesian_displacement_A=json.dumps(vacancy_cart.tolist()),
            Li_fractional_displacement=json.dumps(delta_fractional.tolist()),Li_Cartesian_displacement_A=json.dumps(delta_cart.tolist()),
            specified_vector_residual_A=float(np.linalg.norm(delta_cart-specified)),
            parent_supercell_vector_residual_A=float(np.linalg.norm(parent_cart-vacancy_cart)),
            hop_length_A=float(np.linalg.norm(vacancy_cart)),original_brief_image=json.dumps(brief_image.tolist()),
            literal_brief_length_A=float(np.linalg.norm(literal)),original_plan_discrepancy=not np.array_equal(brief_image,vacancy_image),
            accepted_22I_identity_verified=True,atom_correspondence_verified=True,single_mover_verified=True,
            input_source=str(request_path.relative_to(ROOT)),input_SHA256=sha(request_path)))
        if not np.array_equal(brief_image,vacancy_image):
            snippet=next((line.strip() for line in original_plan.splitlines() if 'target 18' in line),'Original plan unavailable locally') if original_plan else 'Original plan unavailable locally'
            discrepancies.append(dict(candidate_id=cid,original_plan_line=snippet,original_plan_file=str(brief),
                original_plan_sha256=sha(brief) if brief.exists() else None,
                discrepancy='Original brief mixed parent image (1,0,0) with supercell target 18; literal addition double-counts translation',
                literal_length_A=float(np.linalg.norm(literal)),accepted_length_A=float(np.linalg.norm(vacancy_cart)),
                resolution='User explicitly approved CP22F canonical 4.463 Å edge during CP22I; retained unchanged in CP22J',
                resolution_source=str((I/'path_image_resolution.json').relative_to(ROOT)),new_22J_identity_change=False))
        source_rows.append(dict(candidate_id=cid,source_role='Screened independent endpoint pair',path=str(request_path.relative_to(ROOT)),
            sha256=sha(request_path),images=2,fidelity='Unrelaxed MP-derived vacancy structures',energy_or_force_evidence=False))
        for kind,source_path,expected_hash in [('linear',ROOT/row.source_linear_path,row.source_linear_sha256),
                                               ('IDPP_only',ROOT/row.source_IDPP_path,row.source_IDPP_sha256)]:
            assert sha(source_path)==expected_hash
            original=read(source_path,index=':',format='extxyz');assert len(original)==7
            # Existing images are reversed only to align with CP22I vacancy
            # direction. No new geometry or optimizer is generated.
            images=original[::-1]
            assert np.allclose(images[0].positions,a.cart_coords,atol=5e-8,rtol=0)
            assert np.allclose(images[-1].positions,b.cart_coords,atol=5e-8,rtol=0)
            moving_positions=[];max_host=0.;max_framework=0.;max_other_Li=0.;close=[];global_min=[];has_results=False
            for k,atoms in enumerate(images):
                assert atoms.get_chemical_symbols()==[s.specie.symbol for s in a]
                assert atoms.pbc.all() and np.allclose(atoms.cell.array,a.lattice.matrix,atol=1e-12,rtol=0)
                if atoms.calc is not None and any(key in atoms.calc.results for key in ['energy','forces']):has_results=True
                s=Structure(atoms.cell.array,atoms.get_chemical_symbols(),atoms.positions,coords_are_cartesian=True,to_unit_cell=False)
                pairs,local=audit_frame(s,cid,kind,k,mover)
                host_vec,_,_=minimum_images(s.lattice.matrix,s.frac_coords-a.frac_coords)
                displacements=np.linalg.norm(host_vec,axis=1);displacements[mover]=0
                max_host=max(max_host,float(displacements.max()))
                symbols=np.array([site.specie.symbol for site in s]);framework=symbols!='Li'
                other_Li=(symbols=='Li')&(np.arange(127)!=mover)
                max_framework=max(max_framework,float(displacements[framework].max()))
                max_other_Li=max(max_other_Li,float(displacements[other_Li].max()))
                moving_positions.append(s.cart_coords[mover]);close.append(local['nearest_O_distance_A']);global_min.append(pairs['min_distance_A'])
                i,j=pairs['min_pair']
                image_rows.append(dict(candidate_id=cid,trajectory_kind=kind,CP22I_oriented_image=k,CP18_stored_image=6-k,
                    normalized_image_index=k/6,atoms=len(s),PBC_verified=True,species_order_verified=True,
                    min_interatomic_distance_A=pairs['min_distance_A'],closest_pair=f'{i}:{s[i].specie.symbol}--{j}:{s[j].specie.symbol}',
                    nearest_moving_Li_O_A=local['nearest_O_distance_A'],O_CN_2p5A=local['O_CN_2.5A'],O_CN_3p0A=local['O_CN_3.0A'],
                    four_O_CV=local['four_O_CV'],max_nonmover_displacement_from_IS_A=float(displacements.max()),
                    largest_nonmover_displacement_element=str(symbols[np.argmax(displacements)]),
                    max_framework_displacement_from_IS_A=float(displacements[framework].max()),
                    max_other_Li_displacement_from_IS_A=float(displacements[other_Li].max()),
                    electronic_energy_available=False,DFT_transition_state_verified=False))
            assert not has_results,'Do not silently treat serialized results as physical or surrogate energies'
            moving_positions=np.asarray(moving_positions)
            increments=np.diff(moving_positions,axis=0)
            step_vec,_,step_proof=minimum_images(a.lattice.matrix,increments@np.linalg.inv(a.lattice.matrix))
            net=step_vec.sum(0);net_residual=float(np.linalg.norm(net-delta_cart));assert net_residual<1e-7
            continuous=np.r_[moving_positions[:1],moving_positions[:1]+np.cumsum(step_vec,axis=0)]
            q=continuous-continuous[0];t=q@delta_cart/(delta_cart@delta_cart)
            transverse=np.linalg.norm(q-t[:,None]*delta_cart,axis=1)
            endpoint_reference=min(close[0],close[-1]);min_contact=min(close)
            trajectory.append(dict(candidate_id=cid,trajectory_kind=kind,existing_images=len(images),
                intermediate_images=len(images)-2,endpoint_direction='CP18 order reversed; vacancy 0->target',
                net_moving_ion_vector_A=json.dumps(net.tolist()),explicit_image_closure_residual_A=net_residual,
                moving_ion_geometric_path_length_A=float(np.linalg.norm(step_vec,axis=1).sum()),
                maximum_step_length_A=float(np.linalg.norm(step_vec,axis=1).max()),
                maximum_transverse_offset_from_endpoint_segment_A=float(transverse.max()),
                minimum_Li_O_contact_A=min_contact,minimum_all_pair_distance_A=min(global_min),
                fractional_Li_O_compression_vs_endpoints=1-min_contact/endpoint_reference,
                maximum_nonmover_displacement_from_IS_A=max_host,
                maximum_framework_displacement_from_IS_A=max_framework,
                maximum_other_Li_displacement_from_IS_A=max_other_Li,
                surrogate_geometry_only=True,electronic_energies_available=False,DFT_forces_available=False,
                stable_transition_state_available=False,highest_electronic_energy_image_identifiable=False,
                source_path=str(source_path.relative_to(ROOT)),source_SHA256=expected_hash))
            source_rows.append(dict(candidate_id=cid,source_role=kind+' geometric initializer',path=str(source_path.relative_to(ROOT)),
                sha256=expected_hash,images=len(images),fidelity='Stored geometry only; no physical path convergence',energy_or_force_evidence=False))
        available.append(dict(candidate_id=cid,exact_endpoint_structures=True,existing_linear_images=7,existing_IDPP_only_images=7,
            source_intermediate_geometry_available=True,independently_relaxed_endpoints=False,endpoint_energies_available=False,
            electronic_path_energies_available=False,endpoint_DFT_forces_available=False,DFT_saddle_structure_available=False,
            highest_energy_image_defined=False,directional_activation_barrier_available=False,
            four_missing_orbits_have_archived_exact_DFT_reference=False,
            missing='Accepted defect minima, common electronic/magnetic/polaron branch, endpoint energies/forces, converged saddle and path energies'))

    for name,data in [('pathway_identity_geometry.csv',rows),('endpoint_structural_diagnostics.csv',endpoint),
      ('atom_correspondence.csv',atom_rows),('structural_source_registry.csv',source_rows),
      ('existing_image_geometry.csv',image_rows),('intermediate_structure_availability.csv',available),
      ('periodic_distance_validation.csv',periodic),('existing_trajectory_geometry.csv',trajectory)]:
        pd.DataFrame(data).to_csv(OUT/name,index=False)
    dump('screening_plan_reconciliation.json',dict(accepted_CP22I_images_preserved=True,discrepancies=discrepancies,
      CP18_to_22I_direction='Stored CP18 moving Li travels 0->target with vacancy target->0; CP22I exchanges endpoints to express vacancy 0->target.',
      UID_limit='A Li atom identity is distinct from the site it occupies; the mover retains original UID n0:t0,0,0 while occupying target site in the initial CP22I configuration.',
      copied_endpoint_structures='structures/; derived format only, original inputs remain unchanged'))
    # Compare old values only after the independent calculations are complete.
    older=pd.read_csv(I/'candidate_physical_features.csv').set_index('candidate_id');comparison=[]
    for row in endpoint:
        prefix='e21_'+row['endpoint']
        comparison.append(dict(candidate_id=row['candidate_id'],endpoint=row['endpoint'],
            independently_computed_nearest_O_A=row['nearest_O_distance_A'],CP22I_nearest_O_A=float(older.loc[row['candidate_id'],prefix+'_anion_min_A']),
            absolute_difference_A=abs(row['nearest_O_distance_A']-older.loc[row['candidate_id'],prefix+'_anion_min_A']),
            CN_3A_independent=row['O_CN_3.0A'],CN_3A_CP22I=int(older.loc[row['candidate_id'],prefix+'_anion_proxy_CN_3p0'])))
    pd.DataFrame(comparison).to_csv(OUT/'comparison_to_CP22I_endpoint_descriptors.csv',index=False)
    dump('geometry_audit_execution.json',dict(finished_UTC=now(),seconds=time.monotonic()-began,
       endpoint_pairs=4,stored_trajectory_images_read=len(image_rows),screened_endpoint_images=len(endpoint),
       complete_pair_distance_matrices_validated=len(periodic),maximum_PBC_reference_difference_A=max(x['pymatgen_max_abs_difference_A'] for x in periodic),
       new_intermediate_images_generated=0,interpolation_or_optimizer_calls=0,model_inference_or_fits=0,physical_calculations=0,
       process_peak_RSS_bytes=int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)*(1 if sys.platform=='darwin' else 1024)))
    print(pd.DataFrame(rows)[['candidate_id','vacancy_IS_site','vacancy_FS_site','parent_image','supercell_vacancy_image','hop_length_A']].to_string(index=False))
    print(pd.DataFrame(trajectory)[['candidate_id','trajectory_kind','minimum_Li_O_contact_A','maximum_nonmover_displacement_from_IS_A']].to_string(index=False))
if __name__=='__main__':run()
