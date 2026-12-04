"""Independent full-species symmetry and exact-integer network qualification.

No inherited orbit or topology function is called. Earlier tables are compared
only after construction. Geometric symmetry never transfers energies or rates.
"""
import sys,time,json
import numpy as np,pandas as pd
from scipy.optimize import linear_sum_assignment
from pymatgen.core import Structure
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer
from cp22j_common import *
from geometry import minimum_images,orbit,reverse,topology
environment()

def species_maps(full,tolerance):
    analyzer=SpacegroupAnalyzer(full,symprec=tolerance,angle_tolerance=5)
    symbols=np.array([s.specie.symbol for s in full]);frac=full.frac_coords;maps=[];record=[]
    for number,op in enumerate(analyzer.get_symmetry_operations(cartesian=False)):
        transformed=op.operate_multi(frac);permutation=np.empty(len(full),int);translations=np.empty((len(full),3),int)
        maximum=0.
        rotation=np.rint(op.rotation_matrix).astype(int)
        assert np.allclose(rotation,op.rotation_matrix,atol=1e-12)
        for symbol in sorted(set(symbols)):
            indices=np.flatnonzero(symbols==symbol)
            vectors,shifts,proof=minimum_images(full.lattice.matrix,frac[indices][None,:,:]-transformed[indices][:,None,:])
            cost=np.linalg.norm(vectors,axis=-1);a,b=linear_sum_assignment(cost)
            permutation[indices[a]]=indices[b];translations[indices[a]]=shifts[a,b]
            maximum=max(maximum,float(cost[a,b].max()))
        assert len(set(permutation))==len(full) and np.array_equal(symbols,symbols[permutation])
        direct=(transformed-frac[permutation]-translations)@full.lattice.matrix
        assert np.max(np.linalg.norm(direct,axis=1))<=tolerance+1e-10
        assert maximum<=tolerance+1e-10
        maps.append((rotation,permutation,translations))
        record.append(dict(operation=number,rotation=rotation.tolist(),fractional_translation=op.translation_vector.tolist(),
            full_species_permutation=permutation.tolist(),image_lifts=translations.tolist(),max_species_mapping_residual_A=maximum))
    return analyzer,maps,record

def run():
    began=time.monotonic();scope=js(OUT/'qualification_scope.json')
    full=Structure.from_dict(js(G/'structures/mp559240_pristine128_unrelaxed.json'))
    li=[i for i,s in enumerate(full) if s.specie.symbol=='Li'];assert li==list(range(32))
    sub=Structure(full.lattice,['Li']*32,full.frac_coords[li])
    i,j,image,distance=sub.get_neighbor_list(4.5,numerical_tol=1e-9,exclude_self=True)
    enumerated={(int(a),int(b),tuple(int(q) for q in n)):float(d) for a,b,n,d in zip(i,j,image,distance) if d>1e-8}
    assert all(reverse(e) in enumerated for e in enumerated)
    old_events=pd.read_csv(R/'checkpoint18_source_cell_vacancy_events.csv')
    old_events=old_events[(old_events.material_id=='mp-559240')&old_events.cutoff_A.eq(4.5)]
    old_lookup={(int(r.vacancy_source_state),int(r.vacancy_target_state),(int(r.vacancy_periodic_a),int(r.vacancy_periodic_b),int(r.vacancy_periodic_c))):r for r in old_events.itertuples()}
    assert set(enumerated)==set(old_lookup)
    assert max(abs(v-old_lookup[e].hop_length_A) for e,v in enumerated.items())<1e-9
    archived={e for e,r in old_lookup.items() if r.exact_archived_endpoint_event_reference}
    identity=pd.read_csv(OUT/'pathway_identity_geometry.csv').set_index('candidate_id')
    candidates={cid:(int(row.vacancy_IS_site),int(row.vacancy_FS_site),tuple(json.loads(row.supercell_vacancy_image))) for cid,row in identity.iterrows()}
    assert set(candidates)==set(CANDIDATES)
    summary=[];pairwise=[];site_rows=[];mapping_records={};primary_orbits=None;primary_known=None;six=[];expanded=[];network_sensitivity=[]
    for tolerance in scope['symmetry_tolerances_A']:
        analyzer,maps,records=species_maps(full,tolerance);mapping_records[str(tolerance)]=records
        current={cid:orbit(edge,maps,include_reverse=True) for cid,edge in candidates.items()}
        for values in current.values():assert values<=set(enumerated)
        known=set()
        for edge in archived:known|=orbit(edge,maps,include_reverse=True)
        for cid,edge in candidates.items():
            directed=orbit(edge,maps,include_reverse=False);complete=current[cid]
            site_initial={int(p[edge[0]]) for _,p,_ in maps};site_final={int(p[edge[1]]) for _,p,_ in maps}
            equivalent=edge[1] in site_initial
            summary.append(dict(candidate_id=cid,symmetry_tolerance_A=tolerance,space_group=analyzer.get_space_group_symbol(),
               full_species_operations=len(maps),max_full_species_residual_A=max(r['max_species_mapping_residual_A'] for r in records),
               directed_operation_orbit_members=len(directed),explicit_with_reverse_members=len(complete),
               undirected_geometric_events=len(complete)//2,reverse_in_same_directed_operation_orbit=reverse(edge) in directed,
               known_archived_orbit_overlap=bool(complete&known),endpoint_vacancy_sites_geometrically_equivalent=equivalent,
               initial_vacancy_site_orbit_representative=min(site_initial),final_vacancy_site_orbit_representative=min(site_final),
               primary_geometric_protocol=tolerance==scope['primary_symmetry_tolerance_A'],
               relaxed_electronic_kinetic_equivalence_verified=False))
            for endpoint,index,values in [('initial',edge[0],site_initial),('final',edge[1],site_final)]:
                site_rows.append(dict(candidate_id=cid,endpoint=endpoint,vacancy_site=index,symmetry_tolerance_A=tolerance,
                    ideal_vacancy_site_orbit_representative=min(values),site_orbit_size=len(values),
                    same_endpoint_site_orbit=equivalent,geometric_only=True))
        for first,e in candidates.items():
            for second,f in candidates.items():
                pairwise.append(dict(pathway_A=first,pathway_B=second,symmetry_tolerance_A=tolerance,
                    exact_same_directed_edge=e==f,exact_reverse_edge=reverse(e)==f,
                    symmetry_equivalent_directed=f in orbit(e,maps,False),
                    symmetry_equivalent_allowing_reverse=f in current[first],
                    distinct_finite_cell_geometric_orbits=f not in current[first]))
        for cid,values in current.items():
            for name,base in [('exact_archived_only',archived),('archived_orbits_geometry_only',known)]:
                before=topology(32,base);after=topology(32,base|values)
                network_sensitivity.append(dict(candidate_id=cid,symmetry_tolerance_A=tolerance,assumption=name,
                    symmetry_operations=len(maps),base_directed_events=len(base),added_geometric_events=len(values),
                    base_winding_rank=before['max_component_dimension'],after_winding_rank=after['max_component_dimension'],
                    base_components=before['quotient_component_count'],after_components=after['quotient_component_count'],
                    geometry_only=True,no_physical_symmetry_acceptance=True))
        if tolerance==scope['primary_symmetry_tolerance_A']:
            primary_orbits=current;primary_known=known
            todo=set(enumerated)
            while todo:
                seed=min(todo);values=orbit(seed,maps,True);assert values<=set(enumerated)
                todo-=values
                six.append(dict(representative=seed,events=values))
            six.sort(key=lambda row:row['representative'])
            for n,row in enumerate(six):
                row['source_cell_orbit_id']=f'mp-559240_4.5_SCF{n:02d}'
                for edge in sorted(row['events']):expanded.append(dict(source_cell_orbit_id=row['source_cell_orbit_id'],source=edge[0],target=edge[1],image=json.dumps(edge[2]),length_A=enumerated[edge],exact_archived_reference=edge in archived))
    assert primary_orbits is not None
    original_six=pd.read_csv(F/'pilot_six_orbit_evidence_index.csv').set_index('source_cell_orbit_id')
    orbit_rows=[]
    for row in six:
        n=row['source_cell_orbit_id'];edge=row['representative'];old=original_six.loc[n]
        assert edge==(int(old.representative_vacancy_source),int(old.representative_vacancy_target),tuple(json.loads(old.representative_image)))
        assert len(row['events'])==int(old.directed_event_members)
        orbit_rows.append(dict(source_cell_orbit_id=n,representative_source=edge[0],representative_target=edge[1],image=json.dumps(edge[2]),
            directed_events=len(row['events']),exact_archived_events=len(row['events']&archived),
            independent_reconstruction_matches_CP22F=True))
    older=pd.read_csv(I/'candidate_symmetry_expanded_edges.csv')
    for cid,values in primary_orbits.items():
        old=older[older.candidate_id.eq(cid)]
        old_set={(int(r.source),int(r.target),tuple(json.loads(r.image))) for r in old.itertuples()}
        assert values==old_set
    network=[]
    for cid,values in primary_orbits.items():
        for name,base in [('exact_archived_only',archived),('archived_orbits_geometry_only',primary_known)]:
            before=topology(32,base);after=topology(32,base|values)
            network.append(dict(candidate_id=cid,assumption=name,base_directed_events=len(base),
                added_candidate_geometric_events=len(values),base_winding_rank=before['max_component_dimension'],
                after_winding_rank=after['max_component_dimension'],rank_gain=after['max_component_dimension']-before['max_component_dimension'],
                base_components=before['quotient_component_count'],after_components=after['quotient_component_count'],
                component_reduction=before['quotient_component_count']-after['quotient_component_count'],
                geometric_symmetry_expansion_assumed=True,physical_event_or_rate_equivalence_verified=False,
                exact_integer_winding_rank=True))
    older_network=pd.read_csv(I/'network_acquisition_value.csv').set_index(['candidate_id','reference_scope'])
    for row in network:
        old=older_network.loc[(row['candidate_id'],row['assumption'])]
        assert row['after_winding_rank']==old.after_winding_rank and row['after_components']==old.after_components
    for name,data in [('symmetry_tolerance_audit.csv',summary),('pairwise_path_symmetry.csv',pairwise),
        ('endpoint_vacancy_site_symmetry.csv',site_rows),('six_orbit_reconstruction.csv',orbit_rows),
        ('independent_symmetry_expanded_edges.csv',expanded),('independent_network_priority_audit.csv',network),
        ('symmetry_tolerance_network_sensitivity.csv',network_sensitivity)]:
        pd.DataFrame(data).to_csv(OUT/name,index=False)
    dump('full_species_symmetry_maps.json',mapping_records)
    dump('symmetry_network_summary.json',dict(finished_UTC=now(),seconds=time.monotonic()-began,
        enumerated_directed_events=len(enumerated),archived_exact_directed_events=len(archived),
        archived_geometric_orbit_events=len(primary_known),six_orbits=len(six),
        complete_geometry_topology=topology(32,set(enumerated)),
        four_primary_candidates_pairwise_distinct=all(not(primary_orbits[a]&primary_orbits[b]) for i,a in enumerate(CANDIDATES) for b in CANDIDATES[i+1:]),
        CP22F_six_orbits_reproduced=True,CP22I_network_priorities_reproduced=True,
        kinetic_equivalence_accepted=False,physical_calculations=0))
    print(pd.DataFrame(summary).query('primary_geometric_protocol')[['candidate_id','full_species_operations','explicit_with_reverse_members','endpoint_vacancy_sites_geometrically_equivalent']].to_string(index=False))
    print(pd.DataFrame(network)[['candidate_id','assumption','after_winding_rank','after_components']].to_string(index=False))
if __name__=='__main__':run()
