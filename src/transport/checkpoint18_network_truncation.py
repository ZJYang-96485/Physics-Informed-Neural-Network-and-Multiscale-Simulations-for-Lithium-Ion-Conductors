"""Conditional reversible-network truncation bounds, never a rate estimator.

Project derivation from the variational transport functional in Trinkle2018,
PRL121,235901 Eq10-12. At fixed state space and equilibrium probabilities,
adding nonnegative reversible conductances increases the diffusion quadratic
form. A retained-network corrector gives a further trial upper bound.

Unknown hop energies/prefactors cannot be replaced by hop distances. Numerical
Poisson solves retain the existing dense-solver limits; these are analytic bounds
evaluated in floating point, not interval-arithmetic certificates.
"""
import numpy as np
from .checkpoint18_periodic_corrector import reversible_periodic_diffusion


def bound_missing_reversible_events(fractional_sites,cell_A,retained_edges,
        retained_rates_s,omitted_edges,upper_equilibrium_conductances_s,
        rate_provenance,*,same_state_space_equilibrium_verified=False,
        omitted_event_list_complete_verified=False,bound_provenance=''):
    """Bound D when each listed missing pair has 0<=pi_i*k_ij<=cbar_pair.

    Each omitted undirected, image-distinct pair is listed ONCE. Its reverse
    has the same equilibrium conductance. All retained rates remain fixed;
    the same normalized pi and state space apply to every admitted network.
    The omitted list must include every event covered by the asserted bound.
    This API cannot certify those scientific assumptions or upper rates.

    D_retained <= D_true <= D_all_upper <= D_retained+B (Loewner order),
    B=sum_pairs cbar*(d+chi_j-chi_i) outer itself, with A^2->m^2 conversion.
    These are additive-current tensors. Carrier normalization is separate.
    """
    for flag in [same_state_space_equilibrium_verified,omitted_event_list_complete_verified]:
        if not isinstance(flag,(bool,np.bool_)) or not flag:
            raise ValueError('Verified fixed state space/equilibrium and complete omitted-event list required')
    if not isinstance(bound_provenance,str) or not bound_provenance.strip():
        raise ValueError('Independent equilibrium-conductance upper-bound provenance required')
    if any(np.iscomplexobj(np.asarray(value)) for value in [fractional_sites,cell_A,retained_rates_s]):
        raise ValueError('Geometry and retained rates must be real')
    retained_edges=tuple(retained_edges);omitted_edges=tuple(omitted_edges)
    raw=np.asarray(upper_equilibrium_conductances_s)
    if np.iscomplexobj(raw):raise ValueError('Conductance bounds must be real')
    upper=np.asarray(raw,float)
    if upper.shape!=(len(omitted_edges),) or not np.isfinite(upper).all() or np.any(upper<0):
        raise ValueError('One finite nonnegative conductance upper bound per omitted pair required')
    base=reversible_periodic_diffusion(fractional_sites,cell_A,retained_edges,
        retained_rates_s,rate_provenance)
    f=np.asarray(fractional_sites,float);A=np.asarray(cell_A,float)
    pi=base['equilibrium_probability'];chi=base['corrector_A'];N=len(f)
    known={e.canonical_undirected() for e in retained_edges};seen=set()
    augmented=list(retained_edges);rates=list(np.asarray(retained_rates_s,float))
    trial=np.zeros((3,3))
    for edge,conductance in zip(omitted_edges,upper):
        if not 0<=edge.source<N or not 0<=edge.target<N:
            raise ValueError('Omitted edge must use the same explicit state space')
        pair=edge.canonical_undirected()
        if pair in known or pair in seen or edge==edge.reverse():
            raise ValueError('Omitted pairs must be unique, image-distinct and absent from retained graph')
        seen.add(pair)
        displacement=(f[edge.target]+np.asarray(edge.image)-f[edge.source])@A
        effective=displacement+chi[edge.target]-chi[edge.source]
        trial+=conductance*np.outer(effective,effective)*1e-20
        if conductance>0:
            augmented.extend([edge,edge.reverse()])
            rates.extend([conductance/pi[edge.source],conductance/pi[edge.target]])
    maximum=reversible_periodic_diffusion(f,A,augmented,rates,
        rate_provenance+'; supplied independent upper-conductance envelope')
    if not np.allclose(maximum['equilibrium_probability'],pi,rtol=1e-9,atol=0):
        raise ValueError('Upper envelope changed the equilibrium measure numerically')
    lower=base['D_tensor_m2_s'];upper_tensor=maximum['D_tensor_m2_s']
    trial_upper=lower+trial
    scale=max(float(np.max(abs(trial_upper))),np.finfo(float).tiny)
    if min(np.linalg.eigvalsh(upper_tensor-lower).min(),
           np.linalg.eigvalsh(trial_upper-upper_tensor).min()) < -1e-9*scale:
        raise ValueError('Numerical variational ordering failed; do not return an unchecked bound')
    return dict(D_retained_tensor_m2_s=lower,D_upper_envelope_tensor_m2_s=upper_tensor,
        D_trial_upper_tensor_m2_s=trial_upper,trial_omission_budget_tensor_m2_s=trial,
        equilibrium_probability=pi,omitted_undirected_pairs=len(omitted_edges),
        bound_provenance=bound_provenance,
        assumptions='same finite states, fixed equilibrium measure, unchanged retained rates, complete listed missing pairs and independently supported conductance upper bounds',
        quantity='conditional additive-current diffusion bound; carrier interpretation requires separate proof',
        independent_material_rates_supplied_by_this_function=False,
        physical_network_completeness_verified_by_this_function=False,
        predictive_input_eligible_for_same_target=False,
        floating_point_scope='analytic variational inequality evaluated numerically; not a directed-rounding interval certificate')
