"""Geometric coverage screen of all existing 867 parents; no target generation.

The minimal radius that reaches the graph's dimension within 8 angstrom is a
candidate-list criterion, NOT a proven kinetic cutoff. No rates are invented,
no source barrier is substituted for mobility, no experimental role inferred.
"""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from pymatgen.core import Structure
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path.insert(0,str(ROOT));sys.path.insert(0,str(R))
from checkpoint18_preflight import verify
from checkpoint18_network_reconstruction import parse_edge
from src.transport.checkpoint18_geometry import PeriodicEdge,enumerate_edges,symmetry_site_maps,symmetry_orbit,graph_topology,line_clearance


def main():
    verify();parents={k:Structure.from_dict(s) for k,s in json.loads((R/'checkpoint18_parent_structures.json').read_text()).items()}
    rec=pd.read_csv(R/'checkpoint18_litraj_barrier_reconciliation.csv');rows=[]
    for number,(mid,parent) in enumerate(sorted(parents.items())):
        record={'material_id':mid,'parent_formula':parent.composition.reduced_formula,
            'screen_scope':'MP-derived parent geometry only; not the primary DFT structural feature matrix',
            'kinetic_network_verified_complete':False,'valid_material_mobility_label':False}
        try:
            li,edges=enumerate_edges(parent,cutoff_A=8.)
            analyzer=SpacegroupAnalyzer(parent,symprec=.01)
            maps=symmetry_site_maps(parent,li,analyzer.get_symmetry_operations(cartesian=False),tolerance_A=.02)
            full=graph_topology(len(li),edges);max_dimension=full['max_component_dimension']
            distances=sorted(set(round(d,6) for d in edges.values()))
            if not distances:raise ValueError('No candidate mobile hops within 8 angstrom')
            lo,hi=0,len(distances)-1
            while lo<hi:
                middle=(lo+hi)//2
                subset={e for e,d in edges.items() if d<=distances[middle]+1e-6}
                dimension=graph_topology(len(li),subset)['max_component_dimension']
                if dimension>=max_dimension:hi=middle
                else:lo=middle+1
            cutoff=distances[lo]+1e-6
            minimum={e for e,d in edges.items() if d<=cutoff}
            # Expand each existing geometric path explicitly, then reverse it.
            covered=set();source_orbits=set();selected=rec[rec.material_id==mid]
            for path in selected.itertuples(index=False):
                _,source_edge=parse_edge(path.edge_id)
                edge=PeriodicEdge(li.index(source_edge.source),li.index(source_edge.target),source_edge.image)
                orbit=symmetry_orbit(edge,maps)
                source_orbits.add(min(orbit))
                for e in orbit:covered.add(e);covered.add(e.reverse())
            covered_min=minimum&covered
            # Canonical orbit enumeration only for the minimum candidate graph.
            unique={min(symmetry_orbit(e,maps)) for e in minimum}
            missing=minimum-covered
            missing_unique={min(symmetry_orbit(e,maps)) for e in missing}
            covered_topology=graph_topology(len(li),covered_min)
            record.update(parent_mobile_sites=len(li),parent_spacegroup=analyzer.get_space_group_number(),
                candidate_dimension_within_8A=max_dimension,min_radius_for_that_dimension_A=cutoff,
                directed_edges_at_min_radius=len(minimum),symmetry_unique_edges_at_min_radius=len(unique),
                source_DFT_paths=len(selected),source_DFT_geometric_orbits=len(source_orbits),
                DFT_covered_directed_edges_at_min_radius=len(covered_min),missing_orbits_at_min_radius=len(missing_unique),
                all_minimum_geometric_edges_covered=(len(missing)==0),
                covered_graph_dimension_at_min_radius=covered_topology['max_component_dimension'],
                candidate_quotient_components_at_min_radius=graph_topology(len(li),minimum)['quotient_component_count'],
                all_archived_paths_endpoint_minimum=not bool(selected.minimum_is_internal.any()),
                all_archived_paths_source_force_norm_pass=bool(selected.NEB_norm_below_nominal_threshold.all()),
                interpretation='candidate coverage only; no phonons, state stability or kinetic truncation certified',status='screened')
            if len(missing)==0:
                clearances=[line_clearance(parent,li,e,101) for e in unique]
                record['minimum_covered_straight_line_host_clearance_A']=min(clearances) if clearances else np.nan
        except (ValueError,RuntimeError,TypeError) as error:
            record.update(status='explicit_geometry_review_required',error=str(error))
        rows.append(record)
        if number%25==0:
            pd.DataFrame(rows).to_csv(R/'checkpoint18_all_parent_geometric_coverage.csv',index=False)
            print('Parent network screen',number+1,'/',len(parents),flush=True)
    out=pd.DataFrame(rows);out.to_csv(R/'checkpoint18_all_parent_geometric_coverage.csv',index=False)
    verify();print(out.status.value_counts().to_dict());print('Complete minimum geometric coverage, not kinetic completeness:',int(out.all_minimum_geometric_edges_covered.fillna(False).sum()))


if __name__=='__main__':main()
