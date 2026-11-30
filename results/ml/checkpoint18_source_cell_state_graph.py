"""Lift parent geometry into exact finite-concentration one-vacancy source cells.

Nodes are IDEAL vacancy configurations, not accepted relaxed electronic basins.
The graph distinguishes exact archived endpoint/event references from mere
parent-symmetry orbit coverage. No G, prefactor or rate is filled from symmetry.
"""
import io,json,sys,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from ase.io import read
from pymatgen.core import Structure

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify,sha
from src.transport.checkpoint18_geometry import PeriodicEdge,enumerate_edges,graph_topology


def main():
    verify();parents=json.loads((R/'checkpoint18_parent_structures.json').read_text())
    identity=pd.read_csv(R/'checkpoint18_path_geometry_integrity.csv')
    mapping=pd.read_csv(R/'checkpoint18_pilot_endpoint_mapping.csv')
    parent_graph=pd.read_csv(R/'checkpoint18_complete_network_registry.csv')
    states=[];events=[];references=[];summaries=[]
    with zipfile.ZipFile('/tmp/checkpoint17_nebDFT2k.zip') as archive:
        for mid in ['mp-559240','mp-1199122']:
            selected=identity[identity.material_id==mid].sort_values('edge_id')
            parent=Structure.from_dict(parents[mid]);M=np.array(json.loads(selected.iloc[0].supercell_matrix),int)
            if not all(np.array_equal(M,json.loads(x)) for x in selected.supercell_matrix):
                raise ValueError('Split source-cell cohorts before constructing a single state graph')
            full=parent.copy();full.add_site_property('full_parent_index',list(range(len(parent))));full.make_supercell(M)
            mobile,all_edges=enumerate_edges(full,cutoff_A=4.5)
            full_to_mobile={full_index:i for i,full_index in enumerate(mobile)}
            parent_mobile=[i for i,s in enumerate(parent) if s.specie.symbol=='Li']
            parent_to_mobile={full_index:i for i,full_index in enumerate(parent_mobile)}
            parent_index=np.array(full.site_properties['full_parent_index'],int)
            offset_float=full.frac_coords@M-parent.frac_coords[parent_index]
            offset=np.rint(offset_float).astype(int)
            if np.max(abs(offset_float-offset))>1e-7:raise AssertionError('Noninteger parent replication image')
            exact_events={};endpoint_references={i:[] for i in range(len(mobile))}
            for row in selected.itertuples(index=False):
                g=mapping[mapping.edge_id==row.edge_id].set_index('endpoint')
                j_full=int(g.loc['initial','vacancy_supercell_site_index'])
                i_full=int(g.loc['final','vacancy_supercell_site_index'])
                initial_vacancy,final_vacancy=full_to_mobile[j_full],full_to_mobile[i_full]
                member=f'nebDFT2k/{row.edge_id}_init.xyz'
                images=read(io.StringIO(archive.read(member).decode()),index=':',format='extxyz')
                dr_ion=images[-1].positions[0]-images[0].positions[0]
                df_vacancy=full.frac_coords[i_full]-full.frac_coords[j_full]
                image_float=(-dr_ion)@np.linalg.inv(full.lattice.matrix)-df_vacancy
                image=np.rint(image_float).astype(int)
                if np.max(abs(image_float-image))>1e-7:raise AssertionError('Archived hop does not map to an integer source-cell event')
                event=PeriodicEdge(initial_vacancy,final_vacancy,tuple(int(v) for v in image))
                ion_event=event.reverse()
                if ion_event not in all_edges:raise AssertionError('Archived path lies outside declared4.5A source-cell candidate graph')
                reconstructed=(df_vacancy+image)@full.lattice.matrix
                vector_error=float(np.linalg.norm(reconstructed+dr_ion))
                if vector_error>1e-6:raise AssertionError('Vacancy and total-ion current do not have opposite geometric increments')
                for direction,e in [('archived_forward_ion_event',event),('explicit_reverse_of_archived_event',event.reverse())]:
                    exact_events.setdefault(e,[]).append(row.edge_id+':'+direction)
                    references.append(dict(material_id=mid,source_edge_id=row.edge_id,direction=direction,
                        vacancy_initial_state=e.source,vacancy_final_state=e.target,vacancy_image=json.dumps(e.image),
                        initial_vacancy_full_supercell_site=mobile[e.source],final_vacancy_full_supercell_site=mobile[e.target],
                        ion_vacancy_opposite_vector_error_A=vector_error,unrelaxed_source_member=member,
                        archived_geometry_correspondence_verified=True,stable_relaxed_basin_correspondence_verified=False,
                        source_transition_state_verified=False,accepted_rate_available=False))
                endpoint_references[initial_vacancy].append(row.edge_id+':initial')
                endpoint_references[final_vacancy].append(row.edge_id+':final')
            for i,full_index in enumerate(mobile):
                states.append(dict(material_id=mid,vacancy_state_index=i,full_supercell_site_index=full_index,
                    source_full_parent_atom_index=int(parent_index[full_index]),
                    source_parent_Li_index=parent_to_mobile[int(parent_index[full_index])],
                    parent_replica_image=json.dumps(offset[full_index].tolist()),
                    fractional_a=full.frac_coords[full_index,0],fractional_b=full.frac_coords[full_index,1],fractional_c=full.frac_coords[full_index,2],
                    total_Li_sites=len(mobile),modeled_Li_ions=len(mobile)-1,vacancy_count=1,vacancy_fraction=1/len(mobile),
                    configuration_atom_count=len(full)-1,source_cell_matrix=json.dumps(M.tolist()),
                    archived_endpoint_references=';'.join(endpoint_references[i]),
                    state_G_eV=np.nan,accepted_state_spectrum_available=False,relaxed_basin_verified=False,
                    geometry_fidelity='parent-replicated ideal source-cell configuration, not a new DFT equilibrium minimum',
                    electronic_and_polaron_substates_resolved=False,primary_training_feature=False,primary_material_label=False))
            for cutoff in [4.,4.5]:
                selected_edges={e:d for e,d in all_edges.items() if d<=cutoff+1e-8};vacancy_edges={e.reverse():d for e,d in selected_edges.items()}
                previous=parent_graph[(parent_graph.material_id==mid)&(parent_graph.cutoff_A==cutoff)]
                parent_lookup={(int(r.source_Li_index),int(r.target_Li_index),int(r.periodic_a),int(r.periodic_b),int(r.periodic_c)):r for r in previous.itertuples(index=False)}
                covered=[];exact=[];max_lift_error=0.
                for vacancy,distance in sorted(vacancy_edges.items()):
                    ion=vacancy.reverse();i_full,j_full=mobile[ion.source],mobile[ion.target]
                    parent_image=offset[j_full]+np.array(ion.image)@M-offset[i_full]
                    key=(parent_to_mobile[int(parent_index[i_full])],parent_to_mobile[int(parent_index[j_full])],*tuple(int(v) for v in parent_image))
                    if key not in parent_lookup:raise AssertionError('Source-cell event has no exact parent geometric edge')
                    p=parent_lookup[key]
                    dr_ion=(full.frac_coords[j_full]+np.array(ion.image)-full.frac_coords[i_full])@full.lattice.matrix
                    parent_dr=(parent[parent_mobile[key[1]]].frac_coords+parent_image-parent[parent_mobile[key[0]]].frac_coords)@parent.lattice.matrix
                    err=float(np.linalg.norm(dr_ion-parent_dr));max_lift_error=max(max_lift_error,err)
                    if err>1e-7:raise AssertionError('Parent/source-cell periodic vector lift differs')
                    if p.DFT_path_available:covered.append(vacancy)
                    if vacancy in exact_events:exact.append(vacancy)
                    events.append(dict(material_id=mid,cutoff_A=cutoff,vacancy_source_state=vacancy.source,vacancy_target_state=vacancy.target,
                        vacancy_periodic_a=vacancy.image[0],vacancy_periodic_b=vacancy.image[1],vacancy_periodic_c=vacancy.image[2],
                        ion_source_Li_site=ion.source,ion_target_Li_site=ion.target,ion_periodic_image=json.dumps(ion.image),
                        source_parent_geometric_orbit_id=p.orbit_id,source_parent_edge=json.dumps(key),hop_length_A=distance,
                        parent_geometric_orbit_has_DFT_path=bool(p.DFT_path_available),exact_archived_endpoint_event_reference=vacancy in exact_events,
                        exact_source_references=';'.join(exact_events.get(vacancy,[])),
                        accepted_rate_s=np.nan,accepted_forward_barrier_eV=np.nan,accepted_node_G_available=False,
                        parent_symmetry_rate_transfer_verified=False,source_cell_vector_lift_error_A=err,
                        geometry_fidelity='source-parent-replicated candidate graph only; no accepted defect kinetics',
                        primary_training_feature=False,primary_material_label=False))
                top=graph_topology(len(mobile),vacancy_edges);orbit_top=graph_topology(len(mobile),covered);exact_top=graph_topology(len(mobile),exact)
                summaries.append(dict(material_id=mid,cutoff_A=cutoff,source_cell_Li_sites=len(mobile),modeled_Li_ions=len(mobile)-1,
                    candidate_directed_vacancy_events=len(vacancy_edges),candidate_components=top['quotient_component_count'],
                    candidate_dimension=top['max_component_dimension'],parent_orbit_reference_events=len(covered),
                    parent_orbit_reference_dimension=orbit_top['max_component_dimension'],exact_archived_directed_event_references=len(exact),
                    exact_reference_dimension=exact_top['max_component_dimension'],accepted_rates=0,valid_material_labels=0,
                    maximum_parent_source_cell_vector_error_A=max_lift_error,
                    full_state_space_warning='ideal one-vacancy locations only; distinct relaxed/polaron/magnetic substates may enlarge the physical state graph',
                    exact_solver_option='after complete accepted rates, solve vacancy-current periodic Poisson graph; all-Li Dcharge=Dvacancy/(modeled_Li_ions), then cross-check guarded KMC'))
    pd.DataFrame(states).to_csv(R/'checkpoint18_source_cell_vacancy_states.csv',index=False)
    pd.DataFrame(events).to_csv(R/'checkpoint18_source_cell_vacancy_events.csv',index=False)
    pd.DataFrame(references).to_csv(R/'checkpoint18_source_cell_DFT_event_crosswalk.csv',index=False)
    pd.DataFrame(summaries).to_csv(R/'checkpoint18_source_cell_network_summary.csv',index=False)
    summary=dict(state_rows=len(states),candidate_event_rows_across_cutoffs=len(events),exact_directional_source_references=len(references),
        material_ids=['mp-559240','mp-1199122'],accepted_free_energies_or_rates=0,material_targets_generated=0,
        parent_graph_does_not_replace_actual_source_cell=True,source_datasets_or_primary_features_modified=False,
        state_space_limit='one-vacancy ideal-site quotient; geometry cannot establish unique relaxed or electronic basins',
        current_normalization='sum(dr_Li)=-dr_vacancy event by event; Dcharge_Li=Dvacancy/N_Li for this exact one-vacancy configuration process',
        source_parent_sha256=sha(R/'checkpoint18_parent_structures.json'))
    (R/'checkpoint18_source_cell_state_graph_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(pd.DataFrame(summaries)[['material_id','cutoff_A','source_cell_Li_sites','candidate_directed_vacancy_events','candidate_components','candidate_dimension','exact_archived_directed_event_references']].to_string(index=False),flush=True)


if __name__=='__main__':main()
