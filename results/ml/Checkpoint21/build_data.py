"""Verify original LiTraj paths and independent BVSE preconditioner labels."""
from pathlib import Path
import io,json,sys,time,zipfile,hashlib
from collections import Counter,defaultdict
import numpy as np
import pandas as pd
from ase.io import read
from pymatgen.core import Structure
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];sys.path[:0]=[str(ROOT),str(OUT)]
from preflight import initialize,verify,log,sha,DFT_ARCHIVE,BVEL_ARCHIVE
from src.transport.checkpoint18_geometry import certified_image_search,certified_batch_image_search

def structure_dict(atoms):return dict(lattice_mat=atoms.cell.array.tolist(),coords=atoms.get_scaled_positions(wrap=False).tolist(),elements=atoms.get_chemical_symbols(),cartesian=False)
def fingerprint(s):
    frac=np.round(np.mod(s.frac_coords,1.),8);frac[frac==1]=0
    value=dict(lattice=np.round(s.lattice.matrix,8).tolist(),sites=sorted((x.specie.symbol,*map(float,v)) for x,v in zip(s,frac)))
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def main():
    initialize();started=time.monotonic();folder=OUT/'Data';folder.mkdir(exist_ok=True)
    if (folder/'LiTraj_Path_Manifest.csv').exists():raise FileExistsError('Preserve completed data version')
    z=zipfile.ZipFile(DFT_ARCHIVE);index=pd.read_csv(z.open('nebDFT2k/nebDFT2k_index.csv'))
    bvsezip=zipfile.ZipFile(folder/'sources/nebBVSE122k.zip');bvse=pd.read_csv(bvsezip.open('nebBVSE122k/nebBVSE122k_index.csv'));bvid=bvse.set_index('edge_id')
    parents={k:Structure.from_dict(v) for k,v in json.loads((ROOT/'results/ml/checkpoint18_parent_structures.json').read_text()).items()}
    oldgroups=pd.read_csv(ROOT/'results/ml/checkpoint18_parent_equivalence_groups.csv').set_index('material_id')
    oldrec=pd.read_csv(ROOT/'results/ml/checkpoint18_litraj_barrier_reconciliation.csv').set_index('edge_id')
    paths=[];matches=[];inputs=[];structures=[]
    for mid,part in index.groupby('material_id'):
        s=parents[mid];sym=SpacegroupAnalyzer(s,symprec=.01);group=oldgroups.loc[mid,'species_aware_parent_equivalence_group']
        structures.append(dict(material_id=mid,structure_fingerprint=fingerprint(s),normalized_composition=s.composition.fractional_composition.alphabetical_formula,
          formula=s.composition.reduced_formula,parent_atom_count=len(s),volume_A3=s.volume,lattice_matrix=json.dumps(s.lattice.matrix.tolist()),spacegroup_number=sym.get_space_group_number(),spacegroup_symbol=sym.get_space_group_symbol(),
          migration_path_count=len(part),official_split=part['_split'].iloc[0],structure_equivalence_group=group,composition_group=oldgroups.loc[mid,'conservative_same_composition_group'],
          exact_parent_source='preserved CP18 parent extraction from BVEL13k',group_definition='species-aware StructureMatcher CP18 ltol=.05,stol=.05,angle2deg,scale=False; blocking relation, not a phase certificate'))
    for n,row in enumerate(index.to_dict('records'),1):
        edge=row['edge_id'];mid=row['material_id'];parts=edge.split('_');source,target=int(parts[1]),int(parts[2]);offset=np.array(list(map(int,parts[3:])))
        parent=parents[mid];expected=parent.cart_coords[target]+offset@parent.lattice.matrix-parent.cart_coords[source]
        ini_member=f'nebDFT2k/{edge}_init.xyz';rel_member=f'nebDFT2k/{edge}_relaxed.xyz';raw_init=z.read(ini_member);raw_dft=z.read(rel_member)
        initial=read(io.StringIO(raw_init.decode()),index=':',format='extxyz');dft=read(io.StringIO(raw_dft.decode()),index=':',format='extxyz')
        identity=all(a.get_chemical_symbols()==initial[0].get_chemical_symbols() for a in initial+dft)
        cell_match=all(np.allclose(a.cell.array,initial[0].cell.array,rtol=0,atol=1e-8) for a in initial+dft)
        pbc=all(a.pbc.all() for a in initial+dft);mover_Li=initial[0].numbers[0]==3
        first,last=initial[0],initial[-1];parent_indices=first.arrays['index'].astype(int);parent_offsets=first.arrays['offset']
        source_map=parent_indices[0]==source;species_map=all(first.numbers==np.array([parent[i].specie.Z for i in parent_indices]))
        reconstructed=parent.cart_coords[parent_indices]+parent_offsets@parent.lattice.matrix
        # The source centers each whole configuration around the hop. Remove
        # that single origin gauge using a nonmoving atom; verify every atom.
        origin=first.positions[1]-reconstructed[1]
        residual=(first.positions-reconstructed-origin)@np.linalg.inv(first.cell.array);vectors,_,certificate=certified_batch_image_search(first.cell.array,residual)
        metadata_error=float(np.linalg.norm(vectors,axis=1).max())
        endpoint_delta=last.positions-first.positions;host_error=float(np.linalg.norm(endpoint_delta[1:],axis=1).max())
        vector_error=float(np.linalg.norm(endpoint_delta[0]-expected))
        # Geometry identity is established before any energy label is compared.
        geometry_ok=bool(identity and cell_match and pbc and mover_Li and source_map and species_map and metadata_error<1e-5 and host_error<1e-5 and vector_error<1e-5)
        low=np.array([a.get_potential_energy() for a in initial]);high=np.array([a.get_potential_energy() for a in dft]);low_range=float(low.max()-low.min());high_range=float(high.max()-high.min())
        low_ok=bool(np.isclose(low_range,row['em_bvse'],rtol=0,atol=1e-8));high_ok=bool(np.isclose(high_range,row['em_dft'],rtol=0,atol=1e-8))
        bv=bvid.loc[edge];label_difference=float(bv.em-row['em_bvse']);mic,_=certified_image_search(first.cell.array,(last.positions[0]-first.positions[0])@np.linalg.inv(first.cell.array))
        correspondence='verified_structural_correspondence_same_source_path' if geometry_ok and low_ok and high_ok else 'ambiguous_correspondence_requires_review'
        paths.append(dict(**row,source_record_id='LiTrajDFT:'+edge,mobile_ion='Li',source_full_parent_index=source,target_full_parent_index=target,periodic_a=int(offset[0]),periodic_b=int(offset[1]),periodic_c=int(offset[2]),
          structure_equivalence_group=oldgroups.loc[mid,'species_aware_parent_equivalence_group'],parent_structure_fingerprint=fingerprint(parent),
          BVSE_preconditioner_range_eV=low_range,DFT_original_profile_range_eV=row['em_dft'],BVSE_dataset_range_eV=float(bv.em),
          BVSE_forward_eV=float(low.max()-low[0]),BVSE_reverse_eV=float(low.max()-low[-1]),DFT_forward_eV=float(high.max()-high[0]),DFT_reverse_eV=float(high.max()-high[-1]),
          DFT_minimum_internal=bool(0<np.argmin(high)<len(high)-1),DFT_maximum_internal=bool(0<np.argmax(high)<len(high)-1),
          initial_member=ini_member,initial_member_sha256=hashlib.sha256(raw_init).hexdigest(),DFT_member=rel_member,DFT_member_sha256=hashlib.sha256(raw_dft).hexdigest(),
          DFT_image_count=len(dft),BVSE_image_count=len(initial),geometry_verified=geometry_ok,paired_training_eligible=geometry_ok and low_ok and high_ok,
          specified_edge_length_A=float(np.linalg.norm(expected)),certified_MIC_length_A=float(np.linalg.norm(mic)),endpoint_geometry_primary_available=geometry_ok,
          role='Li-containing ionic material; not automatically a cathode',XC='PBE nonspin source protocol',original_labels_unchanged=True))
        matches.append(dict(edge_id=edge,material_id=mid,DFT_record_id='LiTrajDFT:'+edge,BVSE_record_id='LiTrajBVSEpreconditioner:'+edge,
          correspondence=correspondence,shared_source_identifier=True,atom_order_verified=identity,cells_verified=cell_match,source_parent_species_mapping=species_map,
          source_mover_index=0,source_mover_Li=mover_Li,source_endpoint_coordinate_max_error_A=metadata_error,source_global_origin_shift_A=json.dumps(origin.tolist()),other_endpoint_atom_motion_A=host_error,
          specified_periodic_edge_vector_error_A=vector_error,BVSE_label_range_verified=low_ok,DFT_label_range_verified=high_ok,exact_pair_training_eligible=geometry_ok and low_ok and high_ok,
          alternate_BVSE122k_record_id='LiTrajBVSE122k:'+edge,alternate_BVSE122k_label_difference_eV=label_difference,
          alternate_BVSE122k_correspondence='same edge ID; optimized path/geometry/protocol equivalence not yet verified',
          evidence='paired original index + independently reconstructed parent/edge endpoints + explicit atom ordering + both source energy-profile labels; no formula-only linkage'))
        inputs.append(dict(source_record_id='LiTrajDFT:'+edge,material_id=mid,edge_id=edge,mover_index=0,mobile_ion='Li',initial=structure_dict(first),final=structure_dict(last),
          specified_edge_vector_A=expected.tolist(),endpoint_provenance='Source init endpoints independently reproduce parent coordinates and specified edge; BVSE intermediates and target DFT endpoints excluded',
          parent_source_index=source,parent_target_index=target,parent_offset=offset.tolist(),geometry_verified=geometry_ok))
        if n%200==0:print('Verified paired paths',n,'/',len(index),flush=True)
    frame=pd.DataFrame(paths);cross=pd.DataFrame(matches);sm=pd.DataFrame(structures)
    frame.to_csv(folder/'LiTraj_Path_Manifest.csv',index=False);sm.to_csv(folder/'LiTraj_Structure_Manifest.csv',index=False);cross.to_csv(folder/'BVSE_DFT_Path_Crosswalk.csv',index=False)
    cross.to_csv(folder/'BVSE_DFT_Matching_Audit.csv',index=False)
    duplicate_sizes=sm.groupby('structure_fingerprint').size();group_sizes=sm.groupby('structure_equivalence_group').size();comp_groups=sm.groupby('normalized_composition').structure_equivalence_group.nunique()
    ids=sm.copy();ids['exact_fingerprint_multiplicity']=ids.structure_fingerprint.map(duplicate_sizes);ids['structure_equivalence_multiplicity']=ids.structure_equivalence_group.map(group_sizes)
    ids['duplicate_classification']=ids.apply(lambda r:'exact same structure' if r.exact_fingerprint_multiplicity>1 else 'symmetry-equivalent structure under declared tolerances' if r.structure_equivalence_multiplicity>1 else 'same composition, different structure' if comp_groups[r.normalized_composition]>1 else 'no matched duplicate in distributed parents',axis=1)
    ids['publication_structure_count']=876;ids['distributed_material_ID_count']=867;ids['count_discrepancy_status']='unresolved publication/distribution discrepancy; no nine additional IDs inferred'
    ids.to_csv(folder/'LiTraj_Identifier_Crosswalk.csv',index=False)
    (folder/'independent_endpoint_inputs_v1.json').write_text(json.dumps(dict(version='source_parent_verified_inputs_v1',records=inputs),separators=(',',':'))+'\n')
    bvse.to_csv(folder/'LiTraj_BVSE122k_Index_v1.csv',index=False)
    overlaps=[dict(dataset_A='nebDFT2k',dataset_B='nebBVSE122k',relationship='exact source edge IDs',count=len(set(index.edge_id)&set(bvse.edge_id)),interpretation='IDs do not establish identical optimized BVSE barriers'),
      dict(dataset_A='nebDFT2k',dataset_B='published paper',relationship='distributed IDs vs reported structures',count=9,interpretation='difference unresolved;867 is not assumed equivalent to876'),
      dict(dataset_A='old literature619',dataset_B='confirmed cathode61',relationship='source-record subset',count=61,interpretation='not additional independent observations'),
      dict(dataset_A='new154',dataset_B='all training populations',relationship='quarantine',count=154,interpretation='no training admission or label harmonization')]
    pd.DataFrame(overlaps).to_csv(folder/'Dataset_Overlap_Audit.csv',index=False)
    # Target definitions are source-specific. Directional diagnostics never overwrite labels.
    pd.DataFrame([
      dict(target='LiTraj_DFT_original',definition='max(all archived energy images)-min(all archived energy images)',units='eV',task='B/C',direction='range, not necessarily forward',status='verified against every archived path'),
      dict(target='LiTraj_BVSE_preconditioner',definition='max(init BVSE energies)-min(init BVSE energies)',units='eV',task='C scalar input',direction='profile range',status='verified separately from nebBVSE122k values'),
      dict(target='LiTraj_BVSE122k',definition='published BVSE migration range label em',units='eV',task='BVSE pretraining pilot only after source/path gates',direction='source range; not interchangeable with preconditioner',status='different optimized values retained'),
      dict(target='DFT_forward_diagnostic',definition='max(DFT energies)-E_initial',units='eV',task='D diagnostic',direction='forward',status='not substituted for original target'),
      dict(target='DFT_reverse_diagnostic',definition='max(DFT energies)-E_final',units='eV',task='D diagnostic',direction='reverse',status='not pooled with forward'),
      dict(target='old_cathode_reported_Em',definition='individual source-reported DFT barrier; original convention incomplete',units='eV',task='A',direction='not uniformly encoded',status='unchanged; separate cohort'),
      dict(target='BVEL13k',definition='1D/2D/3D percolation barrier',units='eV',task='context only',direction='network property',status='never used as individual migration barrier'),
      dict(target='conductivity',definition='macroscopic charge transport',units='S/cm',task='E future',direction='not a barrier',status='not generated')]).to_csv(folder/'Target_Definition_Registry.csv',index=False)
    protocol=[('XC','PBE'),('spin','ISPIN=1 nonspin'),('cutoff','ENCUT=520 eV'),('kpoints','Gamma only'),('PAW','recommended PAW with one-valence Li; exact releases unavailable'),('smearing','ISMEAR0, SIGMA0.1eV'),('electronic_tolerance','EDIFF1e-5eV'),('precision','PREC normal'),('optimizer','FIRE, maximum100 steps'),('NEB','improved-tangent climbing image, k5 eV/Å²'),('force_threshold','source fmax0.1eV/Å; per-run convergence not established by script'),('supercell','MP-derived lattice; integer cell construction independently checked'),('image_count','per-record archived count, not assumed fixed'),('convergence_logs','not archived'),('energy_reference','ASE energy field; free_energy separate and not silently substituted')]
    pd.DataFrame([dict(setting=k,source_value=v,evidence='preserved CP18 audit + pinned official ase_run_vasp.py',per_record_confirmation='archived geometry/energy/force checks only; exact optimizer logs and versions unavailable') for k,v in protocol]).to_csv(folder/'DFT_Protocol_Registry.csv',index=False)
    result=dict(status='verified' if frame.paired_training_eligible.all() else 'requires_record_review',DFT_paths=len(frame),distributed_material_IDs=len(sm),coordinate_equivalence_groups=sm.structure_equivalence_group.nunique(),published_structure_count=876,
      verified_pairs=int(frame.paired_training_eligible.sum()),BVSE_dataset_paths=len(bvse),BVSE_same_ID_label_median_difference_eV=float(abs(cross.alternate_BVSE122k_label_difference_eV).median()),
      BVSE_same_ID_label_max_difference_eV=float(abs(cross.alternate_BVSE122k_label_difference_eV).max()),BVSE_vs_DFT_init_geometry_failures=int((~frame.geometry_verified).sum()),
      DFT_internal_energy_minima=int(frame.DFT_minimum_internal.sum()),labels_unchanged=True,source_DFT_archive_sha256=sha(DFT_ARCHIVE),source_BVSE_archive_sha256=sha(folder/'sources/nebBVSE122k.zip'),seconds=time.monotonic()-started)
    (folder/'data_verification_v1.json').write_text(json.dumps(result,indent=2)+'\n');log('LiTraj_data_verified',command=' '.join(sys.argv),**result);verify();print(json.dumps(result,indent=2))

if __name__=='__main__':main()
