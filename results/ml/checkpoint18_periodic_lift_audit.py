"""Audit exact winding sublattices of existing parent and source-cell graphs."""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from pymatgen.core import Structure

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify
from src.transport.checkpoint18_geometry import PeriodicEdge,enumerate_edges,graph_topology
from src.transport.checkpoint18_winding_lattice import audit_periodic_lift,finite_torus_component_prediction


def main():
    verify();parents=json.loads((R/'checkpoint18_parent_structures.json').read_text())
    registry=pd.read_csv(R/'checkpoint18_complete_network_registry.csv')
    source_events=pd.read_csv(R/'checkpoint18_source_cell_vacancy_events.csv')
    source_states=pd.read_csv(R/'checkpoint18_source_cell_vacancy_states.csv');rows=[];components=[]
    def audit(mid,scope,cutoff,n_sites,edges):
        edges=tuple(edges);result=audit_periodic_lift(n_sites,edges);old=graph_topology(n_sites,edges)
        finite={L:sum(finite_torus_component_prediction(c['cycle_vectors'],L) for c in old['components']) for L in [2,3]}
        rows.append(dict(material_id=mid,graph_scope=scope,cutoff_A=cutoff,sites=n_sites,directed_events=len(edges),
            quotient_components=result['quotient_component_count'],maximum_periodic_rank=max(c['integer_rank'] for c in result['components']),
            infinite_lift_connected=result['infinite_lift_connected'],
            infinite_lift_has_infinitely_many_components=result['infinite_lift_has_infinitely_many_components'],
            finite_number_of_infinite_lift_components=result['infinite_lift_components'],
            finite_2x2x2_torus_components=finite[2],finite_3x3x3_torus_components=finite[3],
            accepted_rates=0,kinetic_network_completeness_verified=False))
        for i,c in enumerate(result['components']):
            components.append(dict(material_id=mid,graph_scope=scope,cutoff_A=cutoff,quotient_component=i,
                quotient_sites=json.dumps(c['sites']),integer_winding_rank=c['integer_rank'],
                Smith_factors=json.dumps(c['Smith_nonzero_factors']),finite_torsion_order=c['torsion_order'],
                independent_free_integer_directions=c['free_integer_directions'],
                finite_number_of_lift_components=c['infinite_lift_component_count_per_connected_quotient'],
                infinitely_many_lift_components=c['infinitely_many_lift_components'],
                all_geometry_only=True))
    for (mid,cutoff),g in registry.groupby(['material_id','cutoff_A']):
        n=int(Structure.from_dict(parents[mid]).composition['Li'])
        edges=[PeriodicEdge(int(r.source_Li_index),int(r.target_Li_index),
            (int(r.periodic_a),int(r.periodic_b),int(r.periodic_c))) for r in g.itertuples(index=False)]
        audit(mid,'parent_candidate_geometric_graph',cutoff,n,edges)
    for mid,state in source_states.groupby('material_id'):
        full=Structure.from_dict(parents[mid]);full.make_supercell(np.array(json.loads(state.iloc[0].source_cell_matrix),int))
        mobile,all_edges=enumerate_edges(full,cutoff_A=6.)
        for cutoff in [3.,3.5,4.,4.5,5.,5.5,6.]:
            audit(mid,'full_source_cell_candidate_geometry',cutoff,len(mobile),[e for e,d in all_edges.items() if d<=cutoff+1e-8])
        for cutoff,g in source_events[source_events.material_id==mid].groupby('cutoff_A'):
            for column,scope in [('parent_geometric_orbit_has_DFT_path','parent_orbit_references_not_accepted_rates'),
                                 ('exact_archived_endpoint_event_reference','exact_archived_event_references_not_accepted_rates')]:
                selected=g[g[column]]
                edges=[PeriodicEdge(int(r.vacancy_source_state),int(r.vacancy_target_state),
                    (int(r.vacancy_periodic_a),int(r.vacancy_periodic_b),int(r.vacancy_periodic_c))) for r in selected.itertuples(index=False)]
                audit(mid,scope,cutoff,len(mobile),edges)
    data=pd.DataFrame(rows);data.to_csv(R/'checkpoint18_periodic_lift_connectivity.csv',index=False)
    pd.DataFrame(components).to_csv(R/'checkpoint18_winding_lattice_components.csv',index=False)
    full=data[(data.graph_scope=='full_source_cell_candidate_geometry')&(data.cutoff_A==4.5)]
    summary=dict(graphs_audited=len(data),quotient_components_audited=len(components),
        full_source4p5A_geometric_lifts_connected=bool(full.infinite_lift_connected.all()),
        full_source4p5A_materials=full.material_id.tolist(),
        higher_rank_nonprimitive_components=sum(c['integer_winding_rank']==3 and c['finite_torsion_order']>1 for c in components),
        exact_integer_arithmetic=True,new_dependencies=0,rates_assigned=0,material_labels_generated=0,
        mathematical_scope='fundamental cycle windings generateW; Smith determinantal divisors classifyZ^3/W; finite-torus count usesW+LZ^3',
        caution='quotient components, infinite-lift components and rank are distinct; finite periodic repeats can alias components. Geometry does not certify rates, mechanisms or experimental transport.')
    (R/'checkpoint18_periodic_lift_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2));print(full[['material_id','directed_events','quotient_components','maximum_periodic_rank','infinite_lift_connected']].to_string(index=False))


if __name__=='__main__':main()
