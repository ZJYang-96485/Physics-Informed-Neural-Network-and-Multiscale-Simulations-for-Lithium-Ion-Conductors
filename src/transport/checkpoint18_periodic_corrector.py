"""Reversible periodic master-equation diffusion and rate sensitivities.

Independent of stochastic KMC. Mathematical support: Trinkle2018, PRL121,
235901, Eqs7-12 (Poisson relaxation and variational transport). The implementation
below uses one explicit finite quotient and Cartesian additive increments.
It accepts periodic self hops and parallel image-distinct events. It neither
supplies missing rates nor certifies a material's mechanism/network completeness.
"""
from collections import defaultdict,deque
import numpy as np
from .checkpoint18_balance_graph import audit_log_rate_network


def reversible_periodic_diffusion(fractional_sites,cell_A,edges,rates_s,
                                  rate_provenance,log_tolerance=1e-9,max_states=512):
    """D=1/2 sum(pi_i*k_ij*(d+chi_j-chi_i) outer itself).

    Q chi=-b, b_i=sum(k_ij*d_ij). Rate magnitudes are scaled before solving a
    symmetric weighted Laplacian; positions remain in angstrom until output.
    The equilibrium stationary weights follow globally integrable rate ratios.
    No single-particle/tracer/charge carrier identification is inferred here.

    Multiplying an undirected pair's rates by exp(epsilon) keeps pi fixed. Its
    derivative dD/d(epsilon) is the corresponding nonnegative pair contribution
    at the variational minimizer (envelope theorem). It is post-rate information,
    never a leakage-safe input to a mobility model built from those same rates.
    """
    f=np.asarray(fractional_sites,float);A=np.asarray(cell_A,float);rates=np.asarray(rates_s,float)
    edges=tuple(edges)
    if f.ndim!=2 or f.shape[1]!=3 or not len(f) or len(f)>max_states or not np.isfinite(f).all():
        raise ValueError('Finite N-by3 sites required within explicit dense-solver state limit')
    if A.shape!=(3,3) or not np.isfinite(A).all() or abs(np.linalg.det(A))<1e-10 or not rate_provenance:
        raise ValueError('Finite nonsingular periodic lattice and explicit rate provenance required')
    if rates.shape!=(len(edges),) or not len(edges) or not np.isfinite(rates).all() or np.any(rates<=0):
        raise ValueError('Finite strictly positive rates required for every explicit event')
    N=len(f);audit=audit_log_rate_network(N,edges,np.log(rates),log_tolerance=log_tolerance)
    if not audit['rate_ratios_integrable'] or audit['connected_components']!=1:
        raise ValueError('One irreducible reversible quotient required; no driven cycle or unknown component weights')
    index={e:i for i,e in enumerate(edges)};adj=defaultdict(list)
    for e in edges:adj[e.source].append(e)
    logpi=np.full(N,np.nan);logpi[0]=0.;queue=deque([0])
    while queue:
        s=queue.popleft()
        for edge in adj[s]:
            if np.isfinite(logpi[edge.target]):continue
            logpi[edge.target]=logpi[s]+np.log(rates[index[edge]])-np.log(rates[index[edge.reverse()]])
            queue.append(edge.target)
    if not np.isfinite(logpi).all() or np.ptp(logpi)>650:
        raise ValueError('Equilibrium weight range needs a higher-precision solver')
    pi=np.exp(logpi-logpi.max());pi/=pi.sum()
    source=np.array([e.source for e in edges],int);target=np.array([e.target for e in edges],int)
    image=np.array([e.image for e in edges],int)
    d=(f[target]+image-f[source])@A
    scale=float(rates.max());scaled=rates/scale;weights=pi[source]*scaled
    reverse_weights=np.array([weights[index[e.reverse()]] for e in edges])
    if np.max(abs(weights-reverse_weights))>log_tolerance*weights.max():
        raise ValueError('Stationary edge-flow balance fails numerical tolerance')
    laplacian=np.zeros((N,N));weighted_drift=np.zeros((N,3))
    np.add.at(laplacian,(source,source),weights);np.add.at(laplacian,(source,target),-weights)
    np.add.at(weighted_drift,source,weights[:,None]*d)
    current=weighted_drift.sum(axis=0)
    reference=max(float(np.max(weights*np.linalg.norm(d,axis=1))),1e-300)
    if np.linalg.norm(current)>log_tolerance*reference:
        raise ValueError('Nonzero equilibrium current: review periodic displacement/reverse mapping')
    corrector=np.zeros((N,3));condition=1.
    if N>1:
        reduced=laplacian[1:,1:];condition=float(np.linalg.cond(reduced))
        if not np.isfinite(condition) or condition>1e12:
            raise ValueError('Rate contrast/quotient needs higher precision or another solver; do not return an unchecked tensor')
        corrector[1:]=np.linalg.solve(reduced,weighted_drift[1:])
        corrector-=pi@corrector
    effective=d+corrector[target]-corrector[source]
    tensor=.5*np.einsum('e,ei,ej->ij',weights,effective,effective)*scale*1e-20
    uncorrelated=.5*np.einsum('e,ei,ej->ij',weights,d,d)*scale*1e-20
    residual=laplacian@corrector-weighted_drift
    relative_residual=float(np.max(abs(residual))/reference)
    if relative_residual>1e-8:raise ValueError('Poisson solve failed residual acceptance')
    pairs=[]
    for i,e in enumerate(edges):
        if e>e.reverse():continue
        j=index[e.reverse()]
        contribution=.5*scale*1e-20*(weights[i]*np.outer(effective[i],effective[i])+weights[j]*np.outer(effective[j],effective[j]))
        pairs.append(dict(source=e.source,target=e.target,image=e.image,
            dD_dlog_pair_rate_tensor_m2_s=contribution,
            trace_log_rate_elasticity=float(np.trace(contribution)/np.trace(tensor)) if np.trace(tensor)>0 else None))
    return dict(D_tensor_m2_s=tensor,uncorrelated_tensor_m2_s=uncorrelated,
        equilibrium_probability=pi,corrector_A=corrector,
        scaled_weighted_Poisson_relative_residual=relative_residual,
        pinned_laplacian_condition_number=condition,equilibrium_cycle_audit=audit,
        geometric_periodic_dimension=audit['geometric_max_component_dimension'],
        undirected_pair_sensitivities=pairs,rate_provenance=rate_provenance,
        physical_network_completeness_verified_by_solver=False,
        quantity='additive-process diffusion tensor; carrier interpretation requires separate proof',
        units='m^2/s; input cell in angstrom, rates in s^-1')
