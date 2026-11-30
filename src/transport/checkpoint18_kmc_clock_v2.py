"""Version2 SSA with compensated physical clock and residence accumulation.

An inhomogeneous synthetic study exposed positive waiting times below the ULP
of the accumulated binary64 clock. Changing units does not change that relative
dynamic range. This version retains the low-order clock component instead of
skipping the event, forcing a minimum time step or silently biasing rates.
The original CP18 implementation/studies remain preserved.
"""
import math
import numpy as np


def compensated_clock_add(high,low,increment):
    """Two-sum/renormalized double-double addition of a positive waiting time."""
    if not all(np.isfinite(x) for x in [high,low,increment]) or increment<=0:
        raise ValueError('Finite compensated clock and positive waiting time required')
    total=high+increment;part=total-high
    error=(high-(total-part))+(increment-part)
    tail=low+error;new_high=total+tail;new_low=tail-(new_high-total)
    if not np.isfinite(new_high) or not (new_high>high or (new_high==high and new_low>low)):
        raise FloatingPointError('Waiting time below compensated-clock resolution or clock overflow')
    return float(new_high),float(new_low)


def compare_clock_to_float(high,low,boundary):
    """Compare a normalized high+low clock with an exactly represented float."""
    return (1 if high>boundary else -1 if high<boundary else 1 if low>0 else -1 if low<0 else 0)


def simulate(network,occupancy,observation_times_s,seed=404,max_events=50000000,
             configuration_model=None):
    """Same explicit-event SSA/RNG order as v1, with a compensated clock.

    Observation boundaries and the terminal horizon use high+low comparisons.
    The terminal waiting interval remains censored. Site residence uses vector
    Kahan accumulation. The clock safeguard is diagnosed, never a new material
    mechanism, artificial rate adjustment or additional stochastic observation.
    """
    source,target,displacement=network.arrays()
    occ_input=np.asarray(occupancy)
    if not np.issubdtype(occ_input.dtype,np.integer):raise ValueError('Integer occupancy labels required')
    occ=occ_input.astype(int,copy=True);labels=sorted(occ[occ>=0].tolist())
    if occ.shape!=(len(network.fractional_sites),) or not labels or labels!=list(range(len(labels))) or np.any(occ<-1):
        raise ValueError('Unique consecutive ion labels and -1 vacancies required')
    grid=np.asarray(observation_times_s,float)
    if grid.ndim!=1 or len(grid)<2 or not np.isfinite(grid).all() or grid[0]!=0 or np.any(np.diff(grid)<=0):
        raise ValueError('Strictly increasing physical-time grid from zero required')
    horizon=float(grid[-1]);rng=np.random.default_rng(seed)
    positions=np.zeros((len(labels),3));samples=np.empty((len(grid),len(labels),3));samples[0]=positions
    residence=np.zeros(len(occ));residence_compensation=np.zeros(len(occ))
    high=0.;low=0.;cursor=1;events=0;absorbed=False;subulp=0;first_subulp=None
    while compare_clock_to_float(high,low,horizon)<0:
        allowed=(occ[source]>=0)&(occ[target]==-1)
        if configuration_model is None:event_rates=network.rates_s*allowed
        else:
            event_rates=np.asarray(configuration_model.rates(occ,network),float)
            if event_rates.shape!=allowed.shape or not np.isfinite(event_rates).all() or np.any(event_rates<0) or np.any(event_rates[~allowed]!=0):
                raise ValueError('Invalid configuration-dependent event rates')
        cumulative=np.cumsum(event_rates);total=float(cumulative[-1]) if len(cumulative) else 0.
        if not np.isfinite(total) or total<0:raise ValueError('Invalid total event rate')
        if total==0:
            absorbed=True;terminal=True;next_high=math.inf;next_low=0.
            interval=math.fsum([horizon,-high,-low])
        else:
            interval=-math.log(max(rng.random(),np.finfo(float).tiny))/total
            next_high,next_low=compensated_clock_add(high,low,interval)
            if high+interval==high:
                subulp+=1
                if first_subulp is None:first_subulp=dict(event_index=events,clock_high_s=high,clock_low_s=low,waiting_time_s=interval)
            terminal=compare_clock_to_float(next_high,next_low,horizon)>0
            if terminal:interval=math.fsum([horizon,-high,-low])
        if interval<0:raise FloatingPointError('Negative censored residence interval')
        increment=interval*(occ>=0)-residence_compensation
        updated=residence+increment
        residence_compensation=(updated-residence)-increment;residence=updated
        if terminal:
            while cursor<len(grid):samples[cursor]=positions;cursor+=1
            high=horizon;low=0.;break
        while cursor<len(grid) and compare_clock_to_float(next_high,next_low,float(grid[cursor]))>0:
            samples[cursor]=positions;cursor+=1
        chosen=int(np.searchsorted(cumulative,rng.random()*total,side='right'))
        moving=occ[source[chosen]]
        if moving<0 or occ[target[chosen]]>=0:raise RuntimeError('Ineligible selected event')
        occ[target[chosen]],occ[source[chosen]]=moving,-1
        positions[moving]+=displacement[chosen];high,low=next_high,next_low;events+=1
        if events>max_events:raise RuntimeError('Explicit event safety limit exceeded')
        while cursor<len(grid) and compare_clock_to_float(high,low,float(grid[cursor]))==0:
            samples[cursor]=positions;cursor+=1
    while cursor<len(grid):samples[cursor]=positions;cursor+=1
    return dict(times_s=grid.copy(),unwrapped_m=samples,final_occupancy=occ,
        site_residence_fraction=residence/horizon,events=events,physical_horizon_s=horizon,
        absorbing_state_reached=absorbed,seed=seed,provenance=network.provenance,
        stopping_rule='fixed physical time; compensated clock and censored final waiting interval',
        ion_count=len(labels),vacancy_count=int(sum(occ==-1)),
        configuration_rate_provenance='static edge rates plus exclusion' if configuration_model is None else configuration_model.provenance,
        clock_version='CP18_compensated_binary64_pair_v2',sub_binary64_ULP_waits_preserved=subulp,
        first_sub_binary64_ULP_wait=first_subulp,terminal_clock_high_s=high,terminal_clock_low_s=low,
        residence_accumulation='vector Kahan; no waiting-time or rate clipping')
