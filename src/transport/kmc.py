"""Rejection-free exclusion-process KMC with unwrapped labeled-ion positions."""
import numpy as np

def select_event(rates, rng):
    rates = np.asarray(rates, float)
    if rates.size == 0 or np.any(rates < 0) or not np.isfinite(rates).all() or rates.sum() <= 0:
        raise ValueError('No finite positive-rate event')
    total = rates.sum()
    index = min(int(np.searchsorted(np.cumsum(rates), rng.random()*total, side='right')), len(rates)-1)
    dt = -np.log(max(rng.random(), np.finfo(float).tiny))/total
    return index, float(dt)

def initialize_occupancy(n_sites, n_ions, seed):
    if not 0 < n_ions <= n_sites:
        raise ValueError('Ion count must lie in [1, n_sites]')
    rng = np.random.default_rng(seed)
    occupancy = np.full(n_sites, -1, int)
    occupancy[rng.choice(n_sites, n_ions, replace=False)] = np.arange(n_ions)
    return occupancy

def simulate(network, occupancy, events=10000, equilibration_events=1000, seed=404, rate_provider=None):
    """Optional configuration-aware rate_provider(edge, occupancy) in s^-1.

    Caller must verify detailed balance for all configurations; static rates
    are appropriate only for their explicitly fixed/dilute configuration model.
    """
    occupancy = np.asarray(occupancy, int).copy()
    ions = sorted(occupancy[occupancy >= 0].tolist())
    if len(occupancy) != len(network.fractional_sites) or ions != list(range(len(ions))):
        raise ValueError('Each ion label must be unique and consecutive')
    rng = np.random.default_rng(seed)
    positions = np.zeros((len(ions), 3)); time = 0.; times, frames = [0.], [positions.copy()]
    for step in range(equilibration_events+events):
        available = [e for e in network.edges if occupancy[e.source] >= 0 and occupancy[e.target] < 0]
        if not available:
            raise ValueError('No allowed vacancy hop; fully occupied or disconnected configuration')
        event_rates=[(rate_provider(e,occupancy.copy()) if rate_provider else e.rate_s)*e.multiplicity for e in available]
        chosen, dt = select_event(event_rates, rng)
        edge = available[chosen]; ion = occupancy[edge.source]
        occupancy[edge.target], occupancy[edge.source] = ion, -1
        positions[ion] += network.displacement_A(edge)*1e-10
        if step < equilibration_events:
            if step == equilibration_events-1:
                positions[:] = 0
            continue
        time += dt; times.append(time); frames.append(positions.copy())
    return {'times_s': np.array(times), 'unwrapped_m': np.array(frames),
            'final_occupancy': occupancy, 'seed': seed, 'events': events,
            'equilibration_events': equilibration_events}

def block_diffusion(trajectory, blocks=10):
    """Equal physical-time blocks, piecewise-constant positions at boundaries.

    Endpoint Einstein estimates must converge with increasing block duration;
    outputs are not accepted material labels until independent convergence checks.
    """
    t, r = trajectory['times_s'], trajectory['unwrapped_m']
    if blocks < 2 or t[-1] <= 0:
        raise ValueError('At least two positive-time blocks required')
    grid = np.linspace(0, t[-1], blocks+1)
    indices = np.searchsorted(t, grid, side='right')-1
    dr = np.diff(r[indices], axis=0); dt = t[-1]/blocks; n = r.shape[1]
    tracer = np.einsum('bni,bnj->bij', dr, dr)/(2*n*dt)
    total = dr.sum(axis=1)
    collective = np.einsum('bi,bj->bij', total, total)/(2*n*dt)
    return {'D_tracer_tensor_m2_s': tracer.mean(axis=0),
            'D_charge_tensor_m2_s': collective.mean(axis=0),
            'charge_block_tensors': collective,
            'charge_tensor_standard_error': collective.std(axis=0,ddof=1)/np.sqrt(blocks),
            'block_duration_s': dt, 'blocks': blocks}
