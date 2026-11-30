"""Geometric cutoff sensitivity; never a kinetic-completeness certificate.

No rate, barrier or saddle enters candidate enumeration. New long edges are
possible mechanisms only, not added training records or automatically required
DFT jobs. The initial declared 4/4.5-A graph and calculation manifest are kept.
"""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from pymatgen.core import Structure
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify
from src.transport.checkpoint18_geometry import enumerate_edges,graph_topology,symmetry_site_maps,symmetry_orbit


def main():
    verify();parents=json.loads((R/'checkpoint18_parent_structures.json').read_text())
    source=pd.read_csv(R/'checkpoint18_source_cell_vacancy_states.csv')
    existing=pd.read_csv(R/'checkpoint18_complete_network_registry.csv')
    summaries=[];orbit_rows=[]
    for mid in ['mp-559240','mp-1199122']:
        parent=Structure.from_dict(parents[mid]);M=np.array(json.loads(source[source.material_id==mid].iloc[0].source_cell_matrix),int)
        full=parent.copy();full.make_supercell(M)
        mobile,edges=enumerate_edges(parent,cutoff_A=6.)
        operations=SpacegroupAnalyzer(parent,symprec=.01).get_symmetry_operations(cartesian=False)
        maps=symmetry_site_maps(parent,mobile,operations,tolerance_A=.01)
        source_mobile,source_edges=enumerate_edges(full,cutoff_A=6.)
        old=existing[(existing.material_id==mid)&(existing.cutoff_A==4.5)]
        reference_edges={}
        from src.transport.checkpoint18_geometry import PeriodicEdge
        for r in old.itertuples(index=False):
            if r.DFT_path_available:
                e=PeriodicEdge(int(r.source_Li_index),int(r.target_Li_index),(int(r.periodic_a),int(r.periodic_b),int(r.periodic_c)))
                reference_edges[e]=r
        orbits={}
        for e in sorted(edges):
            orbit=frozenset(symmetry_orbit(e,maps,undirected=True))
            if any(x not in edges for x in orbit):raise AssertionError('Candidate orbit outside enumerated sphere')
            orbits.setdefault(orbit,[]).append(e)
        for i,(orbit,members) in enumerate(sorted(orbits.items(),key=lambda pair:(min(edges[e] for e in pair[1]),min(pair[0])))):
            rep=min(orbit);distances=[edges[e] for e in members]
            orbit_rows.append(dict(material_id=mid,orbit_id=f'{mid}_up_to6A_{i:02d}',source_Li_index=rep.source,target_Li_index=rep.target,
                periodic_a=rep.image[0],periodic_b=rep.image[1],periodic_c=rep.image[2],
                minimum_member_length_A=min(distances),maximum_member_length_A=max(distances),
                parent_directed_events=len(members),parent_undirected_event_multiplicity=len(orbit),
                any_archived_parent_geometric_orbit_reference=any(e in reference_edges for e in members),
                fully_within_declared4p5A_graph=max(distances)<=4.5+1e-8,
                physical_mechanism_or_rate_verified=False,automatic_new_calculation_request=False,
                interpretation='geometric candidate only; endpoint distance does not bound saddle energy or establish a viable mechanism'))
        for cutoff in [3.,3.5,4.,4.5,5.,5.5,6.]:
            p_edges={e:d for e,d in edges.items() if d<=cutoff+1e-8}
            s_edges={e:d for e,d in source_edges.items() if d<=cutoff+1e-8}
            P=graph_topology(len(mobile),p_edges);S=graph_topology(len(source_mobile),s_edges)
            # Distorted source geometry can place near-symmetry bonds either
            # side of an arbitrary distance threshold. Require full orbit
            # inclusion before describing a symmetry-complete sphere.
            complete_orbits=sum(all(e in p_edges for e in members) for members in orbits.values())
            partial_orbits=sum(any(e in p_edges for e in members) and not all(e in p_edges for e in members) for members in orbits.values())
            summaries.append(dict(material_id=mid,cutoff_A=cutoff,parent_sites=len(mobile),source_cell_sites=len(source_mobile),
                parent_directed_edges=len(p_edges),parent_fully_included_undirected_orbits=complete_orbits,
                parent_partially_included_orbits=partial_orbits,parent_components=P['quotient_component_count'],
                parent_periodic_dimension=P['max_component_dimension'],source_cell_directed_events=len(s_edges),
                source_cell_components=S['quotient_component_count'],source_cell_periodic_dimension=S['max_component_dimension'],
                accepted_rates=0,kinetic_truncation_error_bounded=False))
    pd.DataFrame(summaries).to_csv(R/'checkpoint18_network_cutoff_sensitivity.csv',index=False)
    pd.DataFrame(orbit_rows).to_csv(R/'checkpoint18_geometric_orbits_up_to6A.csv',index=False)
    (R/'checkpoint18_cutoff_closure_summary.json').write_text(json.dumps(dict(
        cutoff_rows=len(summaries),geometric_orbit_rows=len(orbit_rows),maximum_geometric_radius_A=6.,
        full_orbit_selection_checked=True,accepted_rates=0,physical_labels_generated=0,
        original_calculation_manifest_modified=False,
        interpretation='Dimensionality saturation cannot establish kinetic closure. Omitted rates/mechanisms and stable basins need explicit physical review; no barrier bound follows from hop length.'),indent=2)+'\n')
    verify();print(pd.DataFrame(summaries).to_string(index=False),flush=True)


if __name__=='__main__':main()
