"""Cycle-level equilibrium checks for an explicit periodic rate network.

Edge-wise forward/reverse formulas are insufficient if different pathways use
inconsistent state free energies or local phonon constraints. At equilibrium,
every rate ratio must be the difference of one global node log weight; sums
around both contractible and periodically winding cycles must vanish. This
auditor does not repair rates, invent free energies or generate mobility labels.
"""
from collections import defaultdict,deque
import numpy as np
from .checkpoint18_geometry import graph_topology
from .checkpoint18_tst import KB_EV


def audit_log_rate_network(n_states,edges,log_rates,state_free_energies_eV=None,
                           temperature_K=None,log_tolerance=1e-8):
    edges=tuple(edges);values=np.asarray(log_rates,float)
    if int(n_states)!=n_states or n_states<1 or len(set(edges))!=len(edges):
        raise ValueError('Positive state count and unique explicit directed edges required')
    if values.shape!=(len(edges),) or not np.isfinite(values).all() or not np.isfinite(log_tolerance) or log_tolerance<=0:
        raise ValueError('One finite log rate per event and a positive explicit log tolerance required')
    if any(len(e.image)!=3 or any(int(x)!=x for x in e.image) for e in edges):
        raise ValueError('Integer periodic images required')
    topology=graph_topology(int(n_states),edges)
    lookup={edge:i for i,edge in enumerate(edges)};adjacency=defaultdict(list)
    ratios={edge:float(values[i]-values[lookup[edge.reverse()]]) for i,edge in enumerate(edges)}
    for edge in sorted(edges):adjacency[edge.source].append(edge)
    weights=np.full(n_states,np.nan);components=[]
    for root in range(n_states):
        if np.isfinite(weights[root]):continue
        weights[root]=0.;queue=deque([root]);members=[]
        while queue:
            source=queue.popleft();members.append(source)
            for edge in adjacency[source]:
                if not np.isfinite(weights[edge.target]):
                    weights[edge.target]=weights[source]+ratios[edge];queue.append(edge.target)
        components.append(members)
    residual=np.array([ratios[edge]-(weights[edge.target]-weights[edge.source]) for edge in edges])
    max_cycle=float(abs(residual).max()) if len(residual) else 0.
    G=None;physical_residual=None
    if state_free_energies_eV is not None:
        G=np.asarray(state_free_energies_eV,float)
        if G.shape!=(n_states,) or not np.isfinite(G).all() or temperature_K is None or not np.isfinite(temperature_K) or temperature_K<=0:
            raise ValueError('Finite node free energies and explicit positive temperature required')
        physical_residual=np.array([ratios[e]+(G[e.target]-G[e.source])/(KB_EV*temperature_K) for e in edges])
    details=[]
    for i,edge in enumerate(edges):
        if edge>edge.reverse():continue
        details.append(dict(source=edge.source,target=edge.target,image=list(edge.image),
            log_forward_reverse_ratio=ratios[edge],cycle_consistency_residual=float(residual[i]),
            provided_free_energy_balance_residual=float(physical_residual[i]) if physical_residual is not None else None))
    return dict(rate_ratios_integrable=max_cycle<=log_tolerance,
        maximum_cycle_log_affinity=max_cycle,log_tolerance=log_tolerance,
        matches_provided_node_free_energies=bool(np.max(abs(physical_residual),initial=0)<=log_tolerance) if physical_residual is not None else None,
        maximum_provided_free_energy_log_residual=float(np.max(abs(physical_residual),initial=0)) if physical_residual is not None else None,
        connected_components=len(components),geometric_max_component_dimension=topology['max_component_dimension'],
        explicit_undirected_event_pairs=len(details),fundamental_graph_cycle_count=len(details)-n_states+len(components),
        pair_audit=details,
        interpretation='equilibrium cycle/nodal balance check only; no kinetic-completeness, lumpability, phonon-convergence or material-mobility certification')
