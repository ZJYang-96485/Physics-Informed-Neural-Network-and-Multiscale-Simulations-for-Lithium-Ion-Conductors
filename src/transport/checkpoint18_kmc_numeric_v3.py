"""Version3 event-selection guard around the preserved compensated-clock SSA.

Positive rates can disappear in a binary64 cumulative sum, even before physical
rate underflow. A53-bit uniform draw also has finite probability resolution.
Unsupported contrasts are rejected, never clipped to zero or called blocked
pathways. The tolerance is a declared numerical policy, not a physical rate
cutoff or a confidence statement. Existing v1/v2 studies remain unchanged.
"""
import numpy as np
from .checkpoint18_kmc_clock_v2 import simulate as simulate_clock_v2


def audit_event_selection_rates(rates,relative_probability_resolution_tolerance=1e-8):
    raw=np.asarray(rates)
    if np.iscomplexobj(raw):raise ValueError('Complex event rates are invalid')
    rates=np.asarray(raw,float);tolerance=float(relative_probability_resolution_tolerance)
    if rates.ndim!=1 or not len(rates) or not np.isfinite(rates).all() or np.any(rates<0):
        raise ValueError('Finite nonnegative one-dimensional event rates required')
    if not np.isfinite(tolerance) or not 0<tolerance<1:
        raise ValueError('Explicit relative numerical probability tolerance in(0,1) required')
    positive=rates>0
    if not positive.any():
        return dict(status='absorbing_no_eligible_events',representable=True,positive_events=0,
            collapsed_positive_event_indices=[],conservative_relative_resolution_bound=0.,tolerance=tolerance)
    with np.errstate(over='raise',invalid='raise'):
        try:cumulative=np.cumsum(rates)
        except FloatingPointError as error:raise ValueError('Total event rate exceeds binary64 range') from error
    total=float(cumulative[-1]);increments=np.diff(np.r_[0.,cumulative])
    lost=np.flatnonzero(positive & (increments==0))
    # Standard positive-sum gamma_n plus a generous four-eps envelope for
    # individual CDF-bin rounding, scaling and the53-bit uniform grid. S/min(r)
    # also dominates the number of positive additions. This is a conservative
    # numerical policy, not a material error bar or a simultaneous MC guarantee.
    eps=np.finfo(float).eps;n=int(positive.sum())
    gamma=n*eps/(1-n*eps) if n*eps<.5 else np.inf
    bound=float(gamma+4*eps*(1+gamma)*total/rates[positive].min())
    actual=float(np.max(abs(increments[positive]-rates[positive])/rates[positive]))
    supported=not len(lost) and np.isfinite(bound) and bound<=tolerance
    return dict(status='supported_at_declared_numerical_tolerance' if supported else 'unsupported_event_probability_resolution',
        representable=bool(supported),positive_events=int(positive.sum()),total_rate_s=total,
        collapsed_positive_event_indices=lost.tolist(),
        minimum_positive_event_probability=float(rates[positive].min()/total),
        conservative_relative_resolution_bound=bound,actual_largest_CDF_increment_relative_error=actual,tolerance=tolerance,
        positive_sum_relative_error_envelope=float(gamma),
        no_rate_clipping=True,no_material_label=True)


class _CheckedStateRates:
    def __init__(self,network,model,tolerance):
        self.network=network;self.model=model;self.tolerance=tolerance
        self.provenance='numerically audited '+(model.provenance if model is not None else 'static source edge rates with exclusion')

    def rates(self,occupancy,network):
        if network is not self.network:raise ValueError('Numerical rate audit bound to exact network')
        source=np.array([e.source for e in network.edges]);target=np.array([e.target for e in network.edges])
        allowed=(np.asarray(occupancy)[source]>=0)&(np.asarray(occupancy)[target]==-1)
        rates=network.rates_s*allowed if self.model is None else np.asarray(self.model.rates(occupancy,network),float)
        report=audit_event_selection_rates(rates,self.tolerance)
        if not report['representable']:
            raise FloatingPointError('Positive event probabilities exceed the declared numerical resolution; use a justified rare-event/high-precision method, never drop or clip pathways: '+str(report))
        return rates


def simulate(network,occupancy,observation_times_s,seed=404,max_events=50000000,
             configuration_model=None,relative_probability_resolution_tolerance=1e-8):
    """Guard event probabilities; delegate unchanged fixed-horizon clock to v2.

    A static all-edges bound certifies every possible exclusion mask, since
    masking cannot increase the sum or reduce the minimum remaining rate.
    Exact enumerated synthetic canonical tables can be certified row by row.
    Other configuration models are checked at each visited state before any
    waiting-time/event draw. No random numbers are consumed by the audit.
    """
    network.validate();tolerance=relative_probability_resolution_tolerance;model=configuration_model
    if model is None:
        certificate=audit_event_selection_rates(network.rates_s,tolerance)
        certificate['scope']='all static occupancy masks, conservative full-network bound'
    else:
        from .checkpoint18_configuration_table import EnumeratedSyntheticRates
        if isinstance(model,EnumeratedSyntheticRates):
            reports=[audit_event_selection_rates(row,tolerance) for row in model.rate_table]
            certificate=dict(representable=all(r['representable'] for r in reports),scope='every exact enumerated synthetic canonical state',
                states=len(reports),conservative_relative_resolution_bound=max(r['conservative_relative_resolution_bound'] for r in reports),tolerance=tolerance)
        else:certificate=dict(representable=False,scope='no all-state certificate; audit every visited state',tolerance=tolerance)
    checked=model if certificate['representable'] else _CheckedStateRates(network,model,tolerance)
    result=simulate_clock_v2(network,occupancy,observation_times_s,seed,max_events,checked)
    result.update(event_selection_audit_version='CP18_probability_resolution_v3',
        event_selection_certificate=certificate,visited_state_audit_required=not certificate['representable'])
    return result
