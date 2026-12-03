"""Audit saved fits/OOF evidence and reconstruct source-only vacancy endpoints.

No prior checkpoint main, target pathway, optimizer, or model fitting is run.
"""
import sys,json,io,time
from pathlib import Path
import numpy as np,pandas as pd
from cp22i_common import *
environment();sys.path.insert(0,str(ROOT))
from pymatgen.core import Structure
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer
from src.transport.checkpoint18_geometry import (PeriodicEdge,symmetry_site_maps,
    symmetry_orbit,graph_topology,certified_batch_image_search)

def table():
    d=pd.read_csv(CP21/'Data/LiTraj_Physics_Features_v1.csv')
    sys.path.insert(0,str(D))
    from feature_rules import add_symmetry
    return add_symmetry(d)

def lineage_and_oof():
    data=table();assign=pd.read_csv(D/'validation_assignments.csv')
    assert data.source_record_id.tolist()==assign.source_record_id.tolist()
    assert assign[assign.fit_group.eq(GROUP)].source_record_id.tolist()==KNOWN
    assert assign[assign.fit_group.eq(GROUP)].outer_fold.eq(2).all()
    train=data[assign.outer_fold.ne(2)].copy();groups=set(train.structure_group)
    ids=set(train.source_record_id);assert GROUP not in groups and not train.material_id.eq('mp-559240').any()
    audits=[];details=[];oof=[]
    for seed in SEEDS:
        job=D/'jobs'/f'B_outer2_seed{seed}';result=js(job/'job_result.json')
        state=js(model_folder(seed,'XGBoost')/'model.state.json')
        nn=js(model_folder(seed,'AIGINN')/'readout_v1.json')
        rows=js(job/'neural_fit_lineage.json');partitions=js(job/'classical_training_partitions.json')
        assert set(result['outer_training_ids'])==ids==set(state['training_ids'])
        assert set(result['outer_training_groups'])==groups==set(nn['metadata']['fit_groups'])
        assert not set(result['outer_test_ids'])&ids
        selection=pd.read_csv(job/'model_selection.csv')
        assert not selection.outer_targets_used.any()
        selected_nn=selection.loc[selection.selected_AIGINN,'candidate'].item()
        selected_xgb=selection.loc[selection.selected_XGB,'candidate'].item()
        assert selected_nn==nn['metadata']['selected_kind']
        assert selected_xgb==state['recipe']['recipe_id']
        expected_context=f'B:2:{seed}:outer:{selected_nn}'
        chosen=[r for r in rows if r['context']==expected_context];assert len(chosen)==1
        for row in rows:
            assert row['backbone_updates']==0 and row['outer_targets_used'] is False
            assert set(row['training_ids'])<=ids and set(row['training_groups'])<=groups
            for key in ['transformation_fit_ids','PCA_fit_ids','epoch_selection_train_ids','epoch_selection_validation_ids']:
                if key in row:assert set(row[key])<=ids
            if 'epoch_selection_validation_ids' in row:
                lookup=assign.set_index('source_record_id').fit_group
                assert not set(lookup.loc[row['epoch_selection_train_ids']])&set(lookup.loc[row['epoch_selection_validation_ids']])
        assert set(chosen[0]['training_ids'])==set(chosen[0]['PCA_fit_ids'])==ids
        for p in partitions.values():
            assert set(p['source_record_ids'])<=ids and set(p['fit_groups'])<=groups
        inner=pd.read_csv(job/'inner_predictions.csv.gz')
        assert set(inner.source_record_id)==ids
        inner_errors=inner.groupby(['model_id','evaluation_group']).absolute_error_eV.mean().groupby(level=0).mean()
        for choice in selection.itertuples():
            assert abs(inner_errors[choice.candidate]-choice.inner_group_MAE_eV)<1e-12
        med=np.nanmedian(train[state['transform']['names']].to_numpy(float),axis=0)
        saved_medians=state['transform']['medians']
        if isinstance(saved_medians,dict):saved_medians=[saved_medians[k] for k in state['transform']['names']]
        assert np.allclose(med,saved_medians,atol=1e-12,rtol=0)
        tr=nn['transform'];raw=np.load(D/'runtime/population_arrays.npz')['combined'][assign.outer_fold.ne(2)].astype(float)
        assert np.allclose(raw.mean(0),tr['scaler']['mean'],atol=1e-10,rtol=1e-10)
        # Saved PCA was computed on float32 embeddings; retain its weights and
        # use a float32-appropriate orthogonality check, not a float64 claim.
        comp=np.array(tr['pca_components']);assert np.allclose(comp@comp.T,np.eye(len(comp)),atol=1e-5,rtol=0)
        p=train[tr['phys_names']].to_numpy(float)
        assert np.allclose(p.mean(0),tr['phys_scaler']['mean'],atol=1e-10)
        audits.append(dict(seed=seed,job_id=job.name,task='B',outer_fold=2,
          training_records=len(ids),training_groups=len(groups),heldout_parent=GROUP,
          parent_excluded=True,all_training_and_transform_lineage_excludes_parent=True,
          neural_lineage_entries_verified=len(rows),classical_partitions_verified=len(partitions),
          XGB_recipe=selected_xgb,AIGINN_selected_kind=selected_nn,
          XGB_features=len(state['transform']['names']),AIGINN_physical_features=len(tr['phys_names']),
          graph_PCA_dimensions=len(comp),training_only_selection_verified=True,
          saved_transform_statistics_verified=True,backbone_updates=0,
          model_XGB_sha256=sha(model_folder(seed,'XGBoost')/'model.model.json'),
          model_AIGINN_sha256=sha(model_folder(seed,'AIGINN')/nn['weight_file']),
          pretraining_parent_exposure_ruled_out=False))
        details.append(dict(seed=seed,outer_training_ids=sorted(ids),outer_training_groups=sorted(groups),
          selected_nn_context=expected_context,inner_OOF_source_ids_verified=True,
          selection_table_sha256=sha(job/'model_selection.csv')))
        pred=pd.read_csv(job/'outer_predictions.csv')
        pred=pred[pred.source_record_id.isin(KNOWN)&pred.model_id.isin(['XGB_selected','AIGINN_selected','GP'])].copy()
        assert len(pred)==6 and pred.evaluation_group.eq(GROUP).all()
        archived=pd.read_csv(F/'pilot_existing_reference_verification.csv').set_index('edge_id')
        for row in pred.itertuples():
            reference=float(archived.loc[row.source_record_id.split(':',1)[1],'raw_profile_range_eV'])
            assert abs(row.actual_eV-reference)<1e-8
        oof.append(pred)
    pd.DataFrame(audits).to_csv(OUT/'fold_model_lineage_verification.csv',index=False)
    dump('lineage_evidence.json',details)
    pred=pd.concat(oof,ignore_index=True);pred.to_csv(OUT/'known_path_OOF_per_seed.csv',index=False)
    summary=pred.groupby(['source_record_id','model_id']).agg(actual_eV=('actual_eV','first'),
      mean_prediction_eV=('prediction_eV','mean'),seed_SD_eV=('prediction_eV','std'),
      minimum_eV=('prediction_eV','min'),maximum_eV=('prediction_eV','max'),
      mean_absolute_error_eV=('absolute_error_eV','mean'),signed_bias_eV=('mean_error_eV','mean')).reset_index()
    summary['absolute_error_of_mean_eV']=abs(summary.mean_prediction_eV-summary.actual_eV)
    summary.to_csv(OUT/'known_path_OOF_summary.csv',index=False)
    means=summary.pivot(index='source_record_id',columns='model_id',values='mean_prediction_eV')
    (means.assign(XGB_minus_AIGINN_eV=means.XGB_selected-means.AIGINN_selected,
      absolute_disagreement_eV=abs(means.XGB_selected-means.AIGINN_selected)).reset_index()
      .to_csv(OUT/'known_path_model_disagreement.csv',index=False))
    train[['source_record_id','material_id','structure_group']].to_csv(OUT/'fold2_training_population.csv',index=False)
    return data,assign

def endpoints_only(path):
    """Parse only the first and last XYZ blocks; skip all intermediate geometry."""
    from ase.io import read
    lines=Path(path).read_text().splitlines();blocks=[];i=0
    while i<len(lines):
        n=int(lines[i]);end=i+n+2
        if not blocks:blocks.append(lines[i:end])
        last=lines[i:end];i=end
    blocks.append(last)
    result=[read(io.StringIO('\n'.join(b)+'\n'),format='extxyz') for b in blocks]
    assert all(not a.calc and a.pbc.all() for a in result)
    return result

def qualify_inputs():
    full=Structure.from_dict(js(G/'structures/mp559240_pristine128_unrelaxed.json'))
    parent=Structure.from_dict(js(ROOT/'results/ml/checkpoint18_parent_structures.json')['mp-559240'])
    parent.make_supercell([2,2,1])
    assert parent.species==full.species and np.allclose(parent.cart_coords,full.cart_coords,atol=1e-10)
    site=pd.read_csv(G/'supercell_site_mapping.csv').set_index('supercell_index')
    proposals=pd.read_csv(ROOT/'results/ml/checkpoint18_missing_path_input_proposal_manifest.csv')
    idpps=pd.read_csv(ROOT/'results/ml/checkpoint18_IDPP_initializer_manifest.csv').set_index('proposal_id')
    evidence=pd.read_csv(F/'pilot_six_orbit_evidence_index.csv')
    events=pd.read_csv(ROOT/'results/ml/checkpoint18_source_cell_vacancy_events.csv')
    events=events[(events.material_id=='mp-559240')&(events.cutoff_A==4.5)]
    lookup={PeriodicEdge(int(r.vacancy_source_state),int(r.vacancy_target_state),
       (int(r.vacancy_periodic_a),int(r.vacancy_periodic_b),int(r.vacancy_periodic_c))):r for r in events.itertuples()}
    maps=symmetry_site_maps(full,list(range(32)),SpacegroupAnalyzer(full,symprec=.01).get_symmetry_operations(),tolerance_A=.01)
    archived={e for e,r in lookup.items() if r.exact_archived_endpoint_event_reference}
    known_orbits=set()
    for e in archived:
        for q in symmetry_orbit(e,maps,undirected=True):known_orbits.update([q,q.reverse()])
    assert len(archived)==4
    requests={};manifest=[];cross=[];overlap=[];atoms=[];network=[];orbit_rows=[]
    resolution=js(OUT/'path_image_resolution.json') if (OUT/'path_image_resolution.json').exists() else {}
    for number,target in enumerate([8,16,18,25]):
        cid=f'CP22I_P{target:02d}';p=proposals.iloc[number]
        assert p.material_id=='mp-559240' and int(p.initial_vacant_full_supercell_site)==target
        f=evidence[evidence.representative_vacancy_target.eq(target)].iloc[0]
        canonical=tuple(json.loads(f.representative_image));requested=(1,0,0) if target==18 else canonical
        edge=PeriodicEdge(0,target,canonical);assert edge in lookup
        assert sha(ROOT/p.relative_input_path)==p.input_sha256
        idpp=idpps.loc[p.proposal_id];assert sha(ROOT/idpp.IDPP_only_initializer)==idpp.IDPP_initializer_sha256
        original=endpoints_only(ROOT/p.relative_input_path);initializer=endpoints_only(ROOT/idpp.IDPP_only_initializer)
        for a,b in zip(original,initializer):assert a.get_chemical_symbols()==b.get_chemical_symbols() and np.allclose(a.positions,b.positions,atol=1e-10)
        # Retain CP18 atom identities/order, reversing its endpoints so the
        # requested vacancy travels 0 -> target; the one Li travels oppositely.
        initial,final=original[::-1];mover=int(p.moving_atom_index)
        vector=-(full.cart_coords[target]+np.array(canonical)@full.lattice.matrix-full.cart_coords[0])
        assert np.allclose(final.positions[mover]-initial.positions[mover],vector,atol=2e-8)
        assert initial.get_chemical_symbols()==final.get_chemical_symbols()
        changed=np.linalg.norm(final.positions-initial.positions,axis=1)>1e-7
        assert changed.sum()==1 and changed[mover] and len(initial)==127
        counts=dict(zip(*np.unique(initial.get_chemical_symbols(),return_counts=True)))
        assert counts=={'Li':31,'Mn':16,'O':64,'Si':16}
        order=[i for i in range(128) if i!=target]
        assert np.allclose(final.positions,full.cart_coords[order],atol=2e-8)
        minimum=[]
        for a in [initial,final]:
            fr=a.get_scaled_positions(wrap=False);delta=(fr[:,None,:]-fr[None,:,:]).reshape(-1,3)
            v,_,proof=certified_batch_image_search(a.cell.array,delta)
            dist=np.linalg.norm(v,axis=1).reshape(127,127);np.fill_diagonal(dist,np.inf)
            assert proof['certified_complete'] and dist.min()>1e-6;minimum.append(float(dist.min()))
        raw=lambda a:dict(lattice_mat=a.cell.array.tolist(),coords=a.get_scaled_positions(wrap=False).tolist(),
            elements=a.get_chemical_symbols(),cartesian=False)
        request=dict(initial=raw(initial),final=raw(final),mover_index=mover,mobile_ion='Li',
            lattice_units='angstrom',final_endpoint_independently_available=True,
            specified_edge_vector_A=vector.tolist())
        dump(f'endpoint_requests/{cid}.json',request);requests[cid]=request
        image_resolved=requested==canonical or (target==18 and resolution.get('use_canonical_supercell_edge') is True)
        orbit=set()
        for e in symmetry_orbit(edge,maps,undirected=True):orbit.update([e,e.reverse()])
        assert orbit<=lookup.keys() and not orbit&known_orbits and not orbit&archived
        assert len(orbit)==int(f.directed_event_members)
        for e in sorted(orbit):orbit_rows.append(dict(candidate_id=cid,source=e.source,target=e.target,image=json.dumps(e.image)))
        basis_image=np.array([p.periodic_a,p.periodic_b,p.periodic_c],int)
        sc_parent_image=site.loc[target,['translation_a','translation_b','translation_c']].to_numpy(int)+np.array(canonical)*[2,2,1]
        assert np.array_equal(sc_parent_image,basis_image)
        requested_vector=full.cart_coords[target]+np.array(requested)@full.lattice.matrix-full.cart_coords[0]
        cross.append(dict(candidate_id=cid,source_supercell_site=0,target_supercell_site=target,
            brief_image=json.dumps(requested),canonical_supercell_image=json.dumps(canonical),
            CP18_parent_source=int(p.source_full_parent_index),CP18_parent_target=int(p.target_full_parent_index),
            CP18_parent_image=json.dumps(basis_image.tolist()),target_site_parent_translation=json.dumps(site.loc[target,['translation_a','translation_b','translation_c']].astype(int).tolist()),
            canonical_edge_length_A=float(np.linalg.norm(vector)),literal_brief_edge_length_A=float(np.linalg.norm(requested_vector)),
            image_conventions_identical=requested==canonical,user_resolution_received=bool(resolution),
            mapping_qualified=image_resolved,interpretation='Parent translation already represented by supercell site 18' if target==18 else 'Verified exact CP18/CP22F source-cell edge'))
        manifest.append(dict(candidate_id=cid,proposal_id=p.proposal_id,source_cell_orbit_id=f.source_cell_orbit_id,
            vacancy_initial_site=0,vacancy_final_site=target,canonical_vacancy_image=json.dumps(canonical),
            moving_Li_index=mover,Li_displacement_A=json.dumps(vector.tolist()),edge_length_A=float(np.linalg.norm(vector)),
            atoms=127,Li_atoms=31,composition='Li31Mn16Si16O64',cell_volume_A3=full.volume,
            common_cell=True,same_species_order=True,only_one_atom_moves=True,PBC_verified=True,
            minimum_endpoint_separation_A=min(minimum),source_endpoints_match_IDPP_endpoints=True,
            intermediate_images_used=False,target_energies_or_forces_used=False,
            fidelity='Unrelaxed MP-parent-derived single-vacancy endpoint proposals',
            DFT_relaxed=False,stable_basins_verified=False,mapping_qualified=image_resolved,
            request_path=f'endpoint_requests/{cid}.json',request_sha256=sha(OUT/f'endpoint_requests/{cid}.json'),
            source_linear_path=p.relative_input_path,source_linear_sha256=p.input_sha256,
            source_IDPP_path=idpp.IDPP_only_initializer,source_IDPP_sha256=idpp.IDPP_initializer_sha256,
            directed_event_multiplicity=len(orbit)))
        overlap.append(dict(candidate_id=cid,canonical_edge_classification='New geometric pathway',
            literal_brief_classification='New geometric pathway' if image_resolved else 'Unresolved: mixed parent/supercell image conventions',
            exact_archived_overlap=False,symmetry_known_orbit_overlap=False,reverse_known_orbit_overlap=False,
            full_fold2_training_parent_overlap=False,training_group_excluded=GROUP,
            same_parent_in_all_data_training=True,all_data_models_prohibited=True,
            kinetic_equivalence_claimed=False))
        for i,original_index in enumerate(order):
            atoms.append(dict(candidate_id=cid,atom_index=i,atom_uid=site.loc[original_index,'site_uid'],
                original_supercell_site=original_index,element=initial.get_chemical_symbols()[i],
                is_moving_Li=i==mover,initial_occupied_site=target if i==mover else original_index,
                final_occupied_site=original_index))
        for label,base in [('exact_archived_only',archived),('archived_orbits_geometry_only',known_orbits)]:
            old=graph_topology(32,base);new=graph_topology(32,base|orbit)
            network.append(dict(candidate_id=cid,reference_scope=label,base_directed_events=len(base),
                added_orbit_directed_events=len(orbit),base_winding_rank=old['max_component_dimension'],
                after_winding_rank=new['max_component_dimension'],winding_rank_gain=new['max_component_dimension']-old['max_component_dimension'],
                base_components=old['quotient_component_count'],after_components=new['quotient_component_count'],
                component_reduction=old['quotient_component_count']-new['quotient_component_count'],
                ideal_geometric_event_expansion_only=True,kinetic_closure_verified=False))
    for name,rows in [('endpoint_manifest.csv',manifest),('periodic_edge_crosswalk.csv',cross),
        ('parent_path_overlap_audit.csv',overlap),('endpoint_atom_identity_registry.csv',atoms),
        ('network_acquisition_value.csv',network),('candidate_symmetry_expanded_edges.csv',orbit_rows)]:
        pd.DataFrame(rows).to_csv(OUT/name,index=False)
    dump('input_qualification_summary.json',dict(candidates=4,mapping_qualified=sum(r['mapping_qualified'] for r in manifest),
       exact_archived_directed_events=len(archived),archived_orbit_geometric_events=len(known_orbits),
       all_geometric_events=len(lookup),all_geometry_topology=graph_topology(32,set(lookup)),
       independent_endpoints=True,physical_calculations=0,source_images_used='Endpoints 0 and 6 only; never intermediate coordinates',
       pending_image_resolution=not all(r['mapping_qualified'] for r in manifest)))
    return manifest

def main():
    began=time.monotonic();baseline();lineage_and_oof();m=qualify_inputs()
    dump('preparation_execution.json',dict(finished_UTC=now(),seconds=time.monotonic()-began,
        candidate_requests=4,mapping_qualified=sum(r['mapping_qualified'] for r in m),model_fits=0,physical_calculations=0))
    print(pd.read_csv(OUT/'periodic_edge_crosswalk.csv')[['candidate_id','canonical_edge_length_A','literal_brief_edge_length_A','mapping_qualified']].to_string(index=False))
if __name__=='__main__':main()
