"""Assemble a globally consistent explicit harmonic configuration-rate graph.

This numerical bridge accepts supplied stable-state and common-saddle records.
It performs no electronic calculation, mode inference, symmetry expansion or
material acceptance. In particular, metadata/mode dimensions do not certify a
stable basin, reaction eigenvector, convergence, or a complete mechanism list.
No real-material record is available or evaluated in Checkpoint18.
"""
from dataclasses import dataclass
import numpy as np
from .checkpoint18_tst import (HarmonicSpectrum,KB_EV,finite_scalar,
    classical_vibrational_delta_G,quantum_vibrational_delta_G,
    log_vineyard_prefactor,log_rate,quantum_harmonic_log_rate,rate_from_log)
from .checkpoint18_balance_graph import audit_log_rate_network


@dataclass(frozen=True)
class HarmonicNode:
    electronic_energy_eV:float
    spectrum:HarmonicSpectrum
    protocol_id:str
    evidence_reference:str


@dataclass(frozen=True)
class CommonSaddle:
    electronic_energy_eV:float
    spectrum:HarmonicSpectrum
    protocol_id:str
    evidence_reference:str


def harmonic_configuration_rates(n_states,edges,nodes,saddles,temperature_K,
                                 approximation='classical',provenance=''):
    """One explicit event pair shares one supplied saddle, no extra multiplicity.

    ``nodes`` has integer keys0..n_states-1. ``saddles`` has exactly the set of
    canonical undirected PeriodicEdge keys, including image-distinct pairs.
    Energies must use one electronic convention/cohort; spectra must use one
    atom/mass/cell/constraint mode space. Rates are returned in the original
    directed event order. NodeG is referenced to node0 and includes the selected
    harmonic vibrational contribution, never electronic smearing entropy.

    The result describes a generic configuration-current graph. Its directed
    edges cannot be passed blindly to an ion-exclusion KMC engine: vacancy
    configuration events and ion exchanges have opposite directions.
    """
    if isinstance(n_states,(bool,np.bool_)) or not isinstance(n_states,(int,np.integer)) or n_states<1:
        raise ValueError('Positive integer explicit configuration count required')
    edges=tuple(edges)
    if not edges or len(set(edges))!=len(edges) or any(e.reverse() not in edges for e in edges):
        raise ValueError('Unique explicit events and all reverse pairs required')
    if any(any(isinstance(v,(bool,np.bool_)) or not isinstance(v,(int,np.integer)) for v in [e.source,e.target,*e.image]) or len(e.image)!=3 for e in edges):
        raise ValueError('Integer configuration indices and three integer periodic-image components required')
    if any(min(e.source,e.target)<0 or max(e.source,e.target)>=n_states for e in edges):
        raise ValueError('Event references an absent configuration')
    if (set(nodes)!=set(range(n_states)) or any(isinstance(k,(bool,np.bool_)) or not isinstance(k,(int,np.integer)) for k in nodes)
        or any(not isinstance(v,HarmonicNode) for v in nodes.values())):
        raise ValueError('One explicit harmonic state record per configuration required')
    pairs={e.canonical_undirected() for e in edges}
    if set(saddles)!=pairs or any(not isinstance(v,CommonSaddle) for v in saddles.values()):
        raise ValueError('Exactly one common saddle record per explicit undirected image-distinct event required')
    T=finite_scalar(temperature_K,'temperature')
    if T<=0 or approximation not in ['classical','quantum_harmonic'] or not isinstance(provenance,str) or not provenance.strip():
        raise ValueError('Positive temperature, explicit harmonic approximation and provenance required')
    records=list(nodes.values())+list(saddles.values())
    protocols={r.protocol_id for r in records}
    if len(protocols)!=1 or any(not isinstance(r.protocol_id,str) or not r.protocol_id.strip() or
        not isinstance(r.evidence_reference,str) or not r.evidence_reference.strip() for r in records):
        raise ValueError('One declared cohort and nonempty evidence references required')
    for r in records:
        finite_scalar(r.electronic_energy_eV,'electronic energy')
        if not isinstance(r.spectrum,HarmonicSpectrum):raise ValueError('Explicit audited signed mode spectrum required')
    vibrational_delta=classical_vibrational_delta_G if approximation=='classical' else quantum_vibrational_delta_G
    G=np.array([nodes[i].electronic_energy_eV-nodes[0].electronic_energy_eV+
        vibrational_delta(nodes[0].spectrum,nodes[i].spectrum,T) for i in range(n_states)])
    logs=[];pair_rows=[]
    for edge in edges:
        node=nodes[edge.source];saddle=saddles[edge.canonical_undirected()]
        barrier=saddle.electronic_energy_eV-node.electronic_energy_eV
        if barrier<0:raise ValueError('Common saddle electronic energy is below an endpoint; activated pair not established')
        if approximation=='classical':
            value=log_rate(barrier,T,log_vineyard_prefactor(node.spectrum,saddle.spectrum))
        else:value=quantum_harmonic_log_rate(barrier,T,node.spectrum,saddle.spectrum)
        logs.append(value)
        pair_rows.append(dict(source=edge.source,target=edge.target,image=list(edge.image),
            directional_electronic_barrier_eV=float(barrier),log_rate_s=float(value),
            state_evidence=node.evidence_reference,saddle_evidence=saddle.evidence_reference,
            predictive_input_eligible=False))
    logs=np.asarray(logs)
    audit=audit_log_rate_network(n_states,edges,logs,G,T,log_tolerance=1e-8)
    if not audit['rate_ratios_integrable'] or not audit['matches_provided_node_free_energies']:
        raise ValueError('Assembled harmonic rates fail global state-free-energy detailed balance')
    # Preserve logarithms; an out-of-range rate is an explicit numerical block,
    # never an invented zero-rate absorbing pathway.
    rates=np.array([rate_from_log(x) for x in logs])
    return dict(edges=edges,rates_s=rates,log_rates_s=logs,node_G_relative_eV=G,
        temperature_K=T,approximation=approximation,protocol_id=next(iter(protocols)),
        pair_records=pair_rows,global_balance_audit=audit,provenance=provenance,
        extra_orbit_multiplicity_applied=False,
        material_acceptance_established_by_assembly=False,
        physical_network_completeness_established_by_assembly=False,
        warning='input/equilibrium algebra only; material phase, basin, spectrum, saddle, convergence and completeness require separate evidence review')


def one_vacancy_ion_exchange_network(fractional_full_sites,cell_A,assembled,*,
                                    modeled_ion_count,full_physical_site_quotient_verified=False):
    """Reverse explicit vacancy events for the finite-cell ion-exclusion engine.

    Allowed only for a full physical mobile-site cell with exactly one vacancy.
    Electronic/relaxation substates or a reduced symmetry quotient cannot be
    encoded merely as additional/different occupancy sites. Caller verification
    is not inferred from the number of input rows or a material formula.
    """
    from .checkpoint18_kmc import ExplicitNetwork
    f=np.asarray(fractional_full_sites,float)
    if (not isinstance(full_physical_site_quotient_verified,(bool,np.bool_)) or
        not bool(full_physical_site_quotient_verified)):
        raise ValueError('Verified full physical site quotient required; no reduced-quotient carrier inference')
    if (isinstance(modeled_ion_count,(bool,np.bool_)) or not isinstance(modeled_ion_count,(int,np.integer)) or
        f.ndim!=2 or f.shape[1]!=3 or modeled_ion_count!=len(f)-1 or modeled_ion_count<1):
        raise ValueError('Exactly one vacancy and explicit physical Nsites-1 ion count required')
    if len(assembled['node_G_relative_eV'])!=len(f):raise ValueError('Configuration states do not match full physical vacancy sites')
    return ExplicitNetwork(f,np.asarray(cell_A,float),tuple(e.reverse() for e in assembled['edges']),
        np.asarray(assembled['rates_s'],float).copy(),
        assembled['provenance']+'; vacancy-config rates reversed into full-site ion exchanges').validate()
