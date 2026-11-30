"""Audit ideal source-cell vacancy/event equivalence, without transferring rates.

Parent-crystal orbits can split in a chosen finite supercell. This audit uses
the actual full source-cell lattice and species to establish only geometric
state/event equivalence. Relaxed defect, magnetic and polaron equivalence are
separate, unverified requirements. No energy or barrier enters this script.
"""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from pymatgen.core import Structure
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify
from src.transport.checkpoint18_geometry import PeriodicEdge,symmetry_site_maps,symmetry_orbit


def main():
    verify();parents=json.loads((R/'checkpoint18_parent_structures.json').read_text())
    states=pd.read_csv(R/'checkpoint18_source_cell_vacancy_states.csv')
    events=pd.read_csv(R/'checkpoint18_source_cell_vacancy_events.csv')
    site_rows=[];orbit_rows=[];summaries=[];tolerance_rows=[]
    for mid,state in states.groupby('material_id',sort=True):
        state=state.sort_values('vacancy_state_index')
        M=np.array(json.loads(state.iloc[0].source_cell_matrix),int)
        full=Structure.from_dict(parents[mid]);full.make_supercell(M)
        indices=state.full_supercell_site_index.astype(int).tolist()
        if not np.allclose(full.frac_coords[indices],state[['fractional_a','fractional_b','fractional_c']],atol=1e-10):
            raise AssertionError('Stored source-cell state order differs')
        for tolerance in [1e-4,1e-3,3e-3,1e-2]:
            a=SpacegroupAnalyzer(full,symprec=tolerance,angle_tolerance=5)
            d=a.get_symmetry_dataset();equivalent=np.array(d.equivalent_atoms)[indices]
            tolerance_maps=symmetry_site_maps(full,indices,a.get_symmetry_operations(cartesian=False),tolerance_A=tolerance)
            g0=events[(events.material_id==mid)&(events.cutoff_A==4.5)]
            edge0={PeriodicEdge(int(r.vacancy_source_state),int(r.vacancy_target_state),
                (int(r.vacancy_periodic_a),int(r.vacancy_periodic_b),int(r.vacancy_periodic_c))):r for r in g0.itertuples(index=False)}
            event_orbits={}
            for edge in edge0:
                orbit=frozenset(symmetry_orbit(edge,tolerance_maps,undirected=True))
                if any(e not in edge0 for e in orbit):raise AssertionError('Tolerance-specific event orbit leaves graph')
                event_orbits.setdefault(orbit,[]).append(edge)
            tolerance_rows.append(dict(material_id=mid,symmetry_tolerance_A=tolerance,
                source_cell_space_group=a.get_space_group_symbol(),operations=len(d.rotations),
                ideal_vacancy_site_classes=len(set(equivalent)),
                geometric_undirected_event_orbits_at4p5A=len(event_orbits),
                event_orbits_with_exact_archived_references=sum(any(edge0[e].exact_archived_endpoint_event_reference for e in members) for members in event_orbits.values()),
                accepted_defect_basin_equivalence=False,
                interpretation='numerical geometry tolerance sensitivity, not a phase transition or proof of relaxed basin symmetry'))
        analyzer=SpacegroupAnalyzer(full,symprec=.01,angle_tolerance=5)
        operations=analyzer.get_symmetry_operations(cartesian=False)
        maps=symmetry_site_maps(full,indices,operations,tolerance_A=.01)
        # Certify actual species-preserving full-structure operation residuals.
        species=np.array([s.specie.symbol for s in full]);max_residual=0.
        from src.transport.checkpoint18_geometry import minimum_image
        for op in operations:
            transformed=op.operate_multi(full.frac_coords)
            for symbol in np.unique(species):
                selected=np.flatnonzero(species==symbol)
                distances=np.linalg.norm(minimum_image(full.lattice.matrix,transformed[selected],full.frac_coords[selected]),axis=2)
                permutation=distances.argmin(axis=1)
                if len(set(permutation))!=len(selected):raise AssertionError('Symmetry is not a species-preserving permutation')
                max_residual=max(max_residual,float(distances[np.arange(len(selected)),permutation].max()))
        if max_residual>.01:raise AssertionError('Symmetry exceeds declared geometric tolerance')
        site_orbits={i:frozenset(int(perm[i]) for _,perm,_ in maps) for i in range(len(indices))}
        representatives=sorted(set(min(v) for v in site_orbits.values()))
        for i in range(len(indices)):
            stabilizer=sum(int(perm[i])==i for _,perm,_ in maps)
            if len(site_orbits[i])*stabilizer!=len(maps):raise AssertionError('Site orbit-stabilizer identity fails')
            site_rows.append(dict(material_id=mid,vacancy_state_index=i,full_supercell_site_index=indices[i],
                ideal_vacancy_orbit_representative=min(site_orbits[i]),ideal_vacancy_orbit_multiplicity=len(site_orbits[i]),
                full_source_cell_symmetry_operations=len(maps),vacancy_site_stabilizer_operations=stabilizer,
                geometric_tolerance_A=.01,maximum_full_species_symmetry_residual_A=max_residual,
                relaxed_or_electronic_basin_equivalence_verified=False,rate_or_spectrum_reuse_approved=False))
        for cutoff,g in events[events.material_id==mid].groupby('cutoff_A'):
            lookup={PeriodicEdge(int(r.vacancy_source_state),int(r.vacancy_target_state),
                (int(r.vacancy_periodic_a),int(r.vacancy_periodic_b),int(r.vacancy_periodic_c))):r for r in g.itertuples(index=False)}
            orbits={};directed_orbits=set()
            for edge in sorted(lookup):
                directed=symmetry_orbit(edge,maps,undirected=False)
                if not directed<=lookup.keys():raise AssertionError('Source-cell symmetry leaves the candidate graph')
                directed_orbits.add(frozenset(directed))
                orbit=frozenset(symmetry_orbit(edge,maps,undirected=True))
                if any(x not in lookup for x in orbit):raise AssertionError('Undirected source-cell orbit leaves graph')
                orbits.setdefault(orbit,[]).append(edge)
            for number,(orbit,members) in enumerate(sorted(orbits.items(),key=lambda pair:min(pair[0]))):
                representative=min(orbit)
                parent_orbits={lookup[e].source_parent_geometric_orbit_id for e in members}
                exact=[e for e in members if lookup[e].exact_archived_endpoint_event_reference]
                stabilizer=sum(representative in symmetry_orbit(representative,[mapping],undirected=True) for mapping in maps)
                if len(orbit)*stabilizer!=len(maps):raise AssertionError('Event orbit-stabilizer identity fails')
                # Count directions from one fixed vacancy state separately from
                # translation-related copies; this is not a rate multiplier.
                local=sum(e.source==representative.source for e in members)
                orbit_rows.append(dict(material_id=mid,cutoff_A=cutoff,source_cell_orbit_id=f'{mid}_{cutoff:g}_SCF{number:02d}',
                    representative_vacancy_source=representative.source,representative_vacancy_target=representative.target,
                    representative_image=json.dumps(representative.image),undirected_event_multiplicity=len(orbit),
                    directed_event_members=len(members),directions_from_representative_source=local,
                    parent_geometric_orbit_ids=';'.join(sorted(parent_orbits)),parent_orbit_count=len(parent_orbits),
                    exact_archived_directed_event_references=len(exact),geometric_event_stabilizer_operations=stabilizer,
                    reverse_belongs_to_same_directed_symmetry_orbit=representative.reverse() in symmetry_orbit(representative,maps,undirected=False),
                    finite_cell_geometric_equivalence_only=True,accepted_kinetic_equivalence=False,
                    magnetic_polaron_or_relaxation_splitting_ruled_out=False,
                    explicit_event_list_needs_additional_multiplicity_factor=False))
            grouped=pd.DataFrame(orbit_rows)
            current=grouped[(grouped.material_id==mid)&(grouped.cutoff_A==cutoff)]
            # Distinct source-cell orbits with one parent ID identify splitting.
            memberships={}
            for row in current.itertuples(index=False):
                for parent_id in row.parent_geometric_orbit_ids.split(';'):memberships.setdefault(parent_id,set()).add(row.source_cell_orbit_id)
            summaries.append(dict(material_id=mid,cutoff_A=cutoff,space_group=analyzer.get_space_group_symbol(),
                source_cell_operations=len(maps),ideal_vacancy_site_orbits=len(representatives),
                parent_undirected_orbits=len(memberships),source_cell_undirected_orbits=len(orbits),
                source_cell_directed_symmetry_orbits=len(directed_orbits),
                parent_orbits_split_in_source_cell=sum(len(v)>1 for v in memberships.values()),
                source_cell_orbits_with_exact_archived_events=int((current.exact_archived_directed_event_references>0).sum()),
                maximum_full_species_symmetry_residual_A=max_residual,
                accepted_rate_or_phonon_equivalence_classes=0))
    pd.DataFrame(site_rows).to_csv(R/'checkpoint18_source_cell_ideal_vacancy_equivalence.csv',index=False)
    pd.DataFrame(orbit_rows).to_csv(R/'checkpoint18_source_cell_ideal_event_orbits.csv',index=False)
    pd.DataFrame(tolerance_rows).to_csv(R/'checkpoint18_source_cell_symmetry_tolerance.csv',index=False)
    summary=pd.DataFrame(summaries);summary.to_csv(R/'checkpoint18_source_cell_symmetry_summary.csv',index=False)
    (R/'checkpoint18_source_cell_symmetry_summary.json').write_text(json.dumps(dict(
        materials=summary.material_id.nunique(),source_cell_site_rows=len(site_rows),source_cell_orbit_rows=len(orbit_rows),
        geometric_tolerance_A=.01,full_species_operations_verified=True,
        maximum_full_species_residual_A=float(summary.maximum_full_species_symmetry_residual_A.max()),
        parent_orbit_splits=int(summary.parent_orbits_split_in_source_cell.sum()),
        accepted_rate_or_phonon_equivalence_classes=0,
        conclusion='Species-preserving ideal-geometry symmetry correspondence is established within the declared0.01A tolerance; exact relaxed defect and electronic basin equivalence remains unverified.',
        no_labels_or_source_modifications=True),indent=2)+'\n')
    verify();print(summary.to_string(index=False),flush=True)


if __name__=='__main__':main()
