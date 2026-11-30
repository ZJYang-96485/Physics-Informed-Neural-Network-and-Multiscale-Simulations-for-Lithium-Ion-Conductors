"""Topological value of missing pilot orbits; no hypothetical material rates.

Adding/removing an entire parent-symmetry orbit is a geometry-only scenario.
Source coverage does not establish defect-configuration rate transferability.
The output ranks calculation questions, never material mobility.
"""
import json,sys
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(R))
from checkpoint18_preflight import verify
from src.transport.checkpoint18_geometry import PeriodicEdge,graph_topology


def edge_set(frame):
    return {PeriodicEdge(int(r.source_Li_index),int(r.target_Li_index),
        (int(r.periodic_a),int(r.periodic_b),int(r.periodic_c))) for r in frame.itertuples(index=False)}


def main():
    verify();registry=pd.read_csv(R/'checkpoint18_complete_network_registry.csv')
    summary=pd.read_csv(R/'checkpoint18_network_summary.csv');rows=[]
    for (mid,cutoff),table in registry[registry.cutoff_A.isin([4.,4.5,6.])].groupby(['material_id','cutoff_A']):
        n=int(summary[(summary.material_id==mid)&(summary.cutoff_A==cutoff)].iloc[0].parent_site_count)
        all_edges=edge_set(table);covered=edge_set(table[table.DFT_path_available])
        full=graph_topology(n,all_edges);base=graph_topology(n,covered)
        for orbit,group in table.groupby('orbit_id'):
            added=edge_set(group);first=group.iloc[0]
            removed=graph_topology(n,all_edges-added);increment=graph_topology(n,covered|added)
            gain=increment['max_component_dimension']-base['max_component_dimension']
            loss=full['max_component_dimension']-removed['max_component_dimension']
            rows.append(dict(material_id=mid,cutoff_A=cutoff,orbit_id=orbit,
                representative_source_Li_index=int(first.orbit_representative_source),
                representative_target_Li_index=int(first.orbit_representative_target),
                representative_image=first.orbit_representative_image,
                hop_length_A=float(group.hop_length_A.min()),orbit_directed_multiplicity=len(group),
                archived_DFT_orbit_available=bool(first.DFT_path_available),
                covered_graph_dimension=base['max_component_dimension'],
                dimension_after_this_orbit_added=increment['max_component_dimension'],
                dimension_gain_from_single_missing_orbit=gain,
                covered_quotient_components=base['quotient_component_count'],
                components_after_this_orbit_added=increment['quotient_component_count'],
                full_candidate_dimension=full['max_component_dimension'],
                dimension_if_orbit_removed=removed['max_component_dimension'],
                dimension_loss_if_orbit_removed=loss,
                missing_calculation_question='source orbit already present; still requires configuration/rate/phonon acceptance' if first.DFT_path_available else
                    'can this proposed orbit provide an additional periodic transport direction?' if gain>0 else
                    'does this parallel/short-range route materially alter rates despite unchanged winding rank?',
                geometry_only_priority_score=0 if first.DFT_path_available else 10*gain+2*loss+(base['quotient_component_count']-increment['quotient_component_count']),
                geometric_source='MP-derived parent coordinates; no DFT/KMC energy-weighted importance',
                used_for_training=False,accepted_mobility_inference=False))
    out=pd.DataFrame(rows).sort_values(['material_id','cutoff_A','geometry_only_priority_score','hop_length_A'],ascending=[True,True,False,True])
    out.to_csv(R/'checkpoint18_missing_orbit_acquisition_priorities.csv',index=False)
    note=dict(geometric_orbit_scenarios=len(out),energy_or_rate_assumptions=0,
        priority_rule='10*new winding dimensions + 2*dimension loss on removal + quotient components connected; geometry only, prespecified',
        cannot_conclude='A non-critical topological edge may still dominate kinetics; a dimension-raising geometric edge may have a prohibitive barrier.',
        preferred_cathode='Within4.5A, test both short-hop closure and cross-layer routes before calling trace(mu)/3 a complete 3D target.',
        source_orbit_transfer='Parent symmetry and archived path coverage are not proof of equivalent finite-vacancy configuration rates.')
    (R/'checkpoint18_missing_orbit_priority_summary.json').write_text(json.dumps(note,indent=2)+'\n')
    verify();print(out[(out.material_id=='mp-559240')&(out.cutoff_A==4.5)][['representative_source_Li_index','representative_target_Li_index','representative_image','hop_length_A','archived_DFT_orbit_available','dimension_after_this_orbit_added','geometry_only_priority_score']].to_string(index=False))


if __name__=='__main__':main()
