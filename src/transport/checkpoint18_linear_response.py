"""Synthetic field-response verification of the collective Einstein relation.

This deterministic stationary-current calculation is independent of the
equilibrium Poisson-corrector solve. It does not apply fields to real materials,
fit response curves, or return a real-material mobility label.
"""
import numpy as np
from .checkpoint18_balance_graph import audit_log_rate_network


def synthetic_stationary_drift(fractional_sites,cell_A,edges,zero_field_rates_s,
                               driving_inverse_m,provenance):
    """Stationary drift under local-detailed-balance bias exp(g dot d/2).

    g=F/(kBT) has units inverse metres. Physical hops include periodic images;
    self hops contribute displacement/current but cancel in the node generator.
    This is a continuous-time model. A fixed-step discrete jump chain has a
    different clock and must not replace it (Koza1999, SectionsII-III).
    """
    if not str(provenance).lower().startswith('synthetic'):
        raise ValueError('Finite-field helper reserved for synthetic verification')
    f=np.asarray(fractional_sites,float);A=np.asarray(cell_A,float)
    rates=np.asarray(zero_field_rates_s,float);g=np.asarray(driving_inverse_m,float);edges=tuple(edges)
    if f.ndim!=2 or f.shape[1]!=3 or not len(f) or len(f)>512 or not np.isfinite(f).all():
        raise ValueError('Finite site quotient with at most512 states required')
    if A.shape!=(3,3) or not np.isfinite(A).all() or abs(np.linalg.det(A))<1e-10 or g.shape!=(3,) or not np.isfinite(g).all():
        raise ValueError('Finite lattice and explicit3-vector F/kBT required')
    if rates.shape!=(len(edges),) or not len(rates) or not np.isfinite(rates).all() or np.any(rates<=0):
        raise ValueError('Positive finite zero-field event rates required')
    audit=audit_log_rate_network(len(f),edges,np.log(rates))
    if not audit['rate_ratios_integrable'] or audit['connected_components']!=1:
        raise ValueError('One reversible zero-field quotient required before applying the synthetic bias')
    s=np.array([e.source for e in edges],int);t=np.array([e.target for e in edges],int)
    d=(f[t]+np.array([e.image for e in edges])-f[s])@A*1e-10
    log_rates=np.log(rates)+d@g/2
    maximum=float(log_rates.max());scaled=np.exp(log_rates-maximum)
    if np.min(scaled)<=0 or maximum>700:raise ValueError('Bias/rate range needs another numerical representation')
    Q=np.zeros((len(f),len(f)));np.add.at(Q,(s,t),scaled);np.add.at(Q,(s,s),-scaled)
    matrix=Q.T.copy();matrix[-1,:]=1.;rhs=np.zeros(len(f));rhs[-1]=1.
    condition=float(np.linalg.cond(matrix))
    if not np.isfinite(condition) or condition>1e12:raise ValueError('Stationary solve ill-conditioned')
    pi=np.linalg.solve(matrix,rhs)
    if np.any(pi<-1e-12) or abs(pi.sum()-1)>1e-10 or np.max(abs(pi@Q))>1e-10:
        raise ValueError('Invalid stationary solution; no silent clipping')
    velocity=np.einsum('e,ei->i',pi[s]*scaled,d)*np.exp(maximum)
    return dict(drift_m_s=velocity,stationary_probability=pi,
        stationary_residual_scaled=float(np.max(abs(pi@Q))),
        driving_inverse_m=g,interpretation='SYNTHETIC stationary current; biased raw MSD is not an equilibrium diffusion estimate')


def synthetic_response_diffusion(fractional_sites,cell_A,edges,rates_s,
                                  epsilon=1e-4,reference_length_A=1.):
    """Centered derivative: D_ab=a_ref*d(v_a)/d(epsilon_b), no curve fitting."""
    if not np.isfinite(epsilon) or epsilon<=0 or not np.isfinite(reference_length_A) or reference_length_A<=0:
        raise ValueError('Positive explicit perturbation and reference length required')
    reference=reference_length_A*1e-10;response=np.zeros((3,3))
    for axis in range(3):
        g=np.zeros(3);g[axis]=epsilon/reference
        plus=synthetic_stationary_drift(fractional_sites,cell_A,edges,rates_s,g,'synthetic positive bias')
        minus=synthetic_stationary_drift(fractional_sites,cell_A,edges,rates_s,-g,'synthetic negative bias')
        response[:,axis]=(plus['drift_m_s']-minus['drift_m_s'])*reference/(2*epsilon)
    return response
