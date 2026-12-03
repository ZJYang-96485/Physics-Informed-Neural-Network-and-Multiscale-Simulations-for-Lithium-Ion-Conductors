"""Read-only source audit. Target images never enter an inference request.

Run with the repository .venv Python and PYTHONDONTWRITEBYTECODE=1.
All writes are confined to this new checkpoint directory.
"""
import sys, gzip, json, time
from itertools import product
import numpy as np
import pandas as pd
from pymatgen.core import Structure
from preservation import ROOT, OUT, sha, dump, initialize
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from src.transport.checkpoint18_geometry import certified_batch_image_search

SOURCE = ROOT/'results/ml/Checkpoint20A/XGBoost/sources/fpdeerr_ion_migration_neb_reference.json.gz'

def shortest_vectors(cell, delta):
    vectors, offsets, certificate = certified_batch_image_search(cell, np.atleast_2d(delta))
    assert certificate['certified_complete']
    return vectors, offsets

def mic_ties(cell, delta):
    v, _ = shortest_vectors(cell, delta)
    radius = np.linalg.norm(v[0])/np.linalg.svd(cell,compute_uv=False)[-1]+1e-10
    low, high = np.ceil(-delta-radius).astype(int), np.floor(-delta+radius).astype(int)
    candidates=np.array(list(product(*(range(a,b+1) for a,b in zip(low,high)))))
    lengths=np.linalg.norm((delta+candidates)@cell,axis=1)
    return int(np.sum(abs(lengths-lengths.min()) < 1e-7))

def profile_targets(energy):
    energy=np.asarray(energy,float)
    return dict(profile_range_eV=float(np.ptp(energy)), forward_from_image0_eV=float(energy.max()-energy[0]),
                reverse_from_image6_eV=float(energy.max()-energy[-1]), endpoint_delta_eV=float(energy[-1]-energy[0]))

def main():
    initialize(); started=time.monotonic()
    compressed=SOURCE.read_bytes(); raw=gzip.decompress(compressed); reference=json.loads(raw)
    assert sha(SOURCE)=='e211dc4a88fe5739218d6b1e47404624225c5a0d787f4dcce3ef61a5574087c4'
    import hashlib
    assert hashlib.sha256(raw).hexdigest()=='f673135dd05b42371f23de1f89e3cd14729605c5ddd2f3672376785d8c88b4bf'
    assert set(reference['pathways'])==set(reference['common_pathway_keys']) and len(reference['pathways'])==154
    prior=pd.read_csv(ROOT/'results/ml/Checkpoint20A/XGBoost/Checkpoint20A_XGB_FPDeErr_DFT154.csv').set_index('pathway_key')
    paths=[]; targets=[]; images_out=[]; requests=[]
    for key in reference['common_pathway_keys']:
        row=reference['pathways'][key]; source=row['full_fp_neb_input']
        a=Structure.from_dict(source['source_start_endpoint_structure']); b=Structure.from_dict(source['source_end_endpoint_structure'])
        cell=a.lattice.matrix; same_order=a.species==b.species
        vectors,offsets=shortest_vectors(cell,b.frac_coords-a.frac_coords)
        changed=np.where(np.linalg.norm(vectors,axis=1)>1e-6)[0]
        mover=int(changed[0]) if len(changed)==1 else -1
        ion=a[mover].specie.symbol if mover>=0 else ''
        ties=mic_ties(cell,b.frac_coords[mover]-a.frac_coords[mover]) if mover>=0 else 0
        ordered=sorted(row['dft_neb_reference']['images'],key=lambda x:x['image_index'])
        structures=[Structure.from_dict(x['structure']) for x in ordered]
        energies=np.array([x['energy_total_eV'] for x in ordered],float)
        assert len(ordered)==7 and [x['image_index'] for x in ordered]==list(range(7))
        assert all(s.species==a.species for s in structures) and same_order
        same_cell=all(np.allclose(s.lattice.matrix,cell,rtol=0,atol=1e-7) for s in [b]+structures)
        pbc_ok=all(tuple(s.lattice.pbc)==(True,True,True) for s in [a,b]+structures)
        force_max=[]; step_vectors=[]; maximum_step=0.
        for i,(image,s) in enumerate(zip(ordered,structures)):
            force=np.asarray(image['forces_eV_per_angstrom'],float)
            assert force.shape==(len(s),3) and np.isfinite(force).all() and np.isfinite(energies[i])
            fmax=float(np.linalg.norm(force,axis=1).max()); force_max.append(fmax)
            delta0,_=shortest_vectors(cell,s.frac_coords-a.frac_coords)
            images_out.append(dict(source_record_id='FPDeErr2026:'+key,pathway_key=key,image_index=i,
              endpoint_role=image['endpoint_role'],energy_total_eV=energies[i],maximum_atomic_force_eV_A=fmax,
              atom_count=len(s),ordered_species_matches_source=s.species==a.species,cell_matches_source=same_cell,
              source_start_ordered_RMS_displacement_A=float(np.sqrt(np.mean(np.sum(delta0**2,axis=1)))),
              structural_input_class='post_target_DFT_reference_only'))
            if i:
                dv,_=shortest_vectors(cell,s.frac_coords-structures[i-1].frac_coords)
                maximum_step=max(maximum_step,float(np.linalg.norm(dv,axis=1).max()))
                step_vectors.append(dv[mover])
        source_to_initial,_=shortest_vectors(cell,structures[0].frac_coords-a.frac_coords)
        source_to_final,_=shortest_vectors(cell,structures[-1].frac_coords-b.frac_coords)
        target_vector=np.sum(step_vectors,axis=0)
        source_vector=vectors[mover]
        # Audit comparison only. This target-derived vector is NEVER used as a feature.
        vector_error=float(np.linalg.norm(target_vector-source_vector))
        data=profile_targets(energies)
        targets.append(dict(source_record_id='FPDeErr2026:'+key,pathway_key=key,**data,
             energies_eV_json=json.dumps(energies.tolist()),highest_image_index=int(energies.argmax()),
             minimum_image_index=int(energies.argmin()),internal_minimum=bool(0<energies.argmin()<6),
             endpoint_adjacent_descent=bool(energies[1]<energies[0]-1e-8 or energies[-2]<energies[-1]-1e-8),
             interior_above_both_endpoints=bool(energies[1:-1].max()>max(energies[0],energies[-1])+1e-8),
             source_low_endpoint_barrier_eV=float(energies.max()-min(energies[0],energies[-1])),
             source_high_endpoint_barrier_eV=float(energies.max()-max(energies[0],energies[-1])),
             prior_forward_difference_eV=data['forward_from_image0_eV']-prior.loc[key,'forward_barrier_eV'],
             prior_reverse_difference_eV=data['reverse_from_image6_eV']-prior.loc[key,'reverse_barrier_eV'],
             prior_endpoint_delta_difference_eV=data['endpoint_delta_eV']-prior.loc[key,'endpoint_energy_difference_eV'],
             source_stored_scalar_label_present=False,original_precision_retained=True))
        source_geometry_ok=bool(mover>=0 and ion in ['Li','Na'] and same_cell and pbc_ok)
        geometry=dict(source_record_id='FPDeErr2026:'+key,pathway_key=key,
             icsd_id=row['identifiers']['icsd_id'],source_path_id=row['identifiers']['source_path_id'],
             source_formula=row['identifiers']['sum_formula'],actual_supercell_formula=a.composition.alphabetical_formula,
             mobile_ion=ion,mover_index=mover,changed_source_sites=len(changed),atom_count=len(a),
             ordered_species_verified=same_order,common_cell_verified=same_cell,periodicity_verified=pbc_ok,
             DFT_image_count=7,DFT_finite_energy_forces=True,source_geometry_valid=source_geometry_ok,
             source_unique_MIC=ties==1,MIC_tie_count=ties,source_MIC_vector_A=json.dumps(source_vector.tolist()),
             source_raw_cartesian_delta_A=json.dumps((b.cart_coords[mover]-a.cart_coords[mover]).tolist()),
             source_MIC_integer_offset=json.dumps(offsets[mover].tolist()),
             independent_explicit_target_path_winding_present=False,
             source_to_DFT_orientation_metadata=row['endpoint_correspondence']['orientation_relation'],
             DFT_path_unwrapped_displacement_A=json.dumps(target_vector.tolist()),
             source_MIC_vs_DFT_net_displacement_error_A=vector_error,
             maximum_neighbor_image_atom_motion_A=maximum_step,
             source_initial_to_DFT_initial_RMS_A=float(np.sqrt(np.mean(np.sum(source_to_initial**2,axis=1)))),
             source_final_to_DFT_final_RMS_A=float(np.sqrt(np.mean(np.sum(source_to_final**2,axis=1)))),
             DFT_initial_max_force_eV_A=force_max[0],DFT_final_max_force_eV_A=force_max[-1],
             DFT_endpoint_relaxation_documented_sourcewide=True,per_record_relaxation_log_present=False,
             per_record_DFT_protocol_complete=False,per_record_NEB_convergence_log_present=False,
             material_original_publication_DOI_present=False,
             target_use='reference/reconstruction only; never inference geometry')
        paths.append(geometry)
        if source_geometry_ok and ties==1:
            requests.append(dict(source_record_id=geometry['source_record_id'],initial=source['source_start_endpoint_structure'],
                  final=source['source_end_endpoint_structure'],mover_index=mover,mobile_ion=ion,
                  specified_edge_vector_A=source_vector.tolist(),lattice_units='angstrom',
                  final_endpoint_independently_available=True,
                  edge_provenance='unique MIC from unrelaxed endpoints under documented FP generation convention; NOT independently verified DFT winding',
                  request_status='conditional diagnostic only until target-edge correspondence is independently verified'))
    pd.DataFrame(paths).to_csv(OUT/'path_integrity_audit.csv',index=False)
    pd.DataFrame(targets).to_csv(OUT/'DFT_target_reconstruction.csv',index=False,float_format='%.17g')
    pd.DataFrame(images_out).to_csv(OUT/'DFT_reference_image_audit.csv',index=False,float_format='%.17g')
    dump('conditional_source_requests.json',dict(records=requests,target_images_used_for_inputs=False))
    dump('source_verification.json',dict(compressed_sha256=sha(SOURCE),uncompressed_sha256=hashlib.sha256(raw).hexdigest(),
         published_checksum_verified=True,active_paths=len(paths),materials_by_source_ICSD=len(set(p['icsd_id'] for p in paths)),
         complete_images=len(images_out),ions=pd.DataFrame(paths).mobile_ion.value_counts().to_dict(),
         excluded_records=reference['excluded_pathways'],original_metadata=reference['dft_calculation_metadata'],
         seconds=time.monotonic()-started,new_dataset_downloads=0))
    print(json.dumps(json.loads((OUT/'source_verification.json').read_text()),indent=2))

if __name__=='__main__':main()
