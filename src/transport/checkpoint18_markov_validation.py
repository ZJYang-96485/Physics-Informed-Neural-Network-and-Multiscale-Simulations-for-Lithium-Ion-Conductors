"""Independent exact finite-state diffusion for small SYNTHETIC KMC tests.

Enumerates hard-core occupancy states and solves the continuous-time Poisson
corrector equation. This is physical linear algebra, not ML training. It is not
used to create a label for a real material with missing rates.
"""
from itertools import combinations
from math import comb
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve


def exact_exclusion_diffusion(network, n_ions, site_energies_eV=None,
                              temperature_K=None, tagged=False, max_states=5000,
                              configuration_model=None):
    """Charge tensor or tagged-particle tracer tensor, equilibrium only.

    Q chi = -b with a pinned gauge. Effective increments are
    d_ij + chi_j - chi_i; D = sum_i pi_i sum_j k_ij d_eff outer d_eff / 2N.
    For a tagged tracer the divisor N is replaced by one, and only tagged hops
    contribute to d_ij. Other ions are indistinguishable but exclusion remains.
    Stationary probabilities are checked against Q AND detailed balance.
    """
    if not network.provenance.lower().startswith('synthetic'):
        raise ValueError('This exact enumeration helper is reserved for synthetic validation')
    sources, targets, displacement = network.arrays()
    M = len(network.fractional_sites)
    if not 0 < n_ions < M or int(n_ions) != n_ions:
        raise ValueError('A positive integer number of ions and at least one vacancy required')
    N = int(n_ions); count = comb(M, N)*(N if tagged else 1)
    if count > max_states:
        raise ValueError('Exact configuration enumeration exceeds lightweight safety bound')
    states = []
    for occupied in combinations(range(M), N):
        occupied = tuple(occupied)
        if tagged: states.extend((occupied, tag) for tag in occupied)
        else: states.append((occupied, -1))
    index = {state: i for i, state in enumerate(states)}
    row, col, rates, jumps = [], [], [], []
    energy = np.zeros(count)
    if configuration_model is not None:
        from .checkpoint18_tst import KB_EV
        if site_energies_eV is not None:
            raise ValueError('Use one explicit equilibrium Hamiltonian, not two competing energy inputs')
        for i, (occupied, tag) in enumerate(states):
            occupancy = np.full(M, -1, int); occupancy[list(occupied)] = np.arange(N)
            energy[i] = configuration_model.energy_eV(occupancy)/(KB_EV*configuration_model.temperature_K)
    elif site_energies_eV is not None:
        from .checkpoint18_tst import KB_EV
        e = np.asarray(site_energies_eV, float)
        if e.shape != (M,) or not np.isfinite(e).all() or temperature_K is None or not np.isfinite(temperature_K) or temperature_K <= 0:
            raise ValueError('Finite site energies and positive explicit temperature required')
        for i, (occupied, tag) in enumerate(states): energy[i] = e[list(occupied)].sum()/(KB_EV*temperature_K)
    probability = np.exp(-(energy-energy.min())); probability /= probability.sum()
    for i, (occupied, tag) in enumerate(states):
        occupied_set = set(occupied)
        if configuration_model is not None:
            occupancy = np.full(M, -1, int); occupancy[list(occupied)] = np.arange(N)
            edge_rates = configuration_model.rates(occupancy, network)
        else:
            edge_rates = network.rates_s
        for edge_index, (a, b) in enumerate(zip(sources, targets)):
            if a not in occupied_set or b in occupied_set: continue
            dest = tuple(sorted(occupied_set-{int(a)}|{int(b)}))
            next_tag = int(b) if tag == a else tag
            j = index[(dest, next_tag)]
            row.append(i); col.append(j); rates.append(edge_rates[edge_index])
            jumps.append(displacement[edge_index] if not tagged or tag == a else np.zeros(3))
    row, col, rates, jumps = np.array(row, int), np.array(col, int), np.array(rates), np.array(jumps).reshape(-1,3)
    off = coo_matrix((rates, (row, col)), shape=(count, count)).tocsr()
    Q = off-diags(np.asarray(off.sum(axis=1)).ravel())
    components, labels = connected_components(off, directed=True, connection='strong')
    if components != 1:
        raise ValueError('Configuration process is not irreducible; restrict to an actual equilibrium component')
    stationary_error = float(np.max(abs(probability@Q)))
    weighted = off.multiply(probability[:,None])
    balance_error = float(abs(weighted-weighted.T).max())
    scale = max(1., float(rates.max()))
    if stationary_error > 1e-10*scale or balance_error > 1e-10*scale:
        raise ValueError('Specified equilibrium weights conflict with event rates')
    drift = np.zeros((count,3))
    np.add.at(drift, row, rates[:,None]*jumps)
    average_drift = probability@drift
    # Compare cancellation against the event-current scale. On a homogeneous
    # rotated lattice every configuration drift is zero up to roundoff; scaling
    # by the residual drift itself would incorrectly reject a valid rotation.
    event_current_scale = float(np.max(rates*np.linalg.norm(jumps,axis=1)))
    if np.linalg.norm(average_drift) > 1e-10*max(1e-30,event_current_scale):
        raise ValueError('Unexpected equilibrium current; inspect displacement/reverse conventions')
    corrector = np.zeros((count,3))
    for axis in range(3):
        corrector[1:,axis] = spsolve(Q[1:,1:], -drift[1:,axis])
    corrector -= probability@corrector
    corrected = jumps+corrector[col]-corrector[row]
    weights = probability[row]*rates
    divisor = 1 if tagged else N
    tensor = np.einsum('e,ei,ej->ij',weights,corrected,corrected)/(2*divisor)
    residual = Q@corrector+drift
    return {'D_tensor_m2_s':tensor, 'quantity':'tracer' if tagged else 'charge',
        'configuration_states':count,'configuration_events':len(row),
        'stationarity_residual_s':stationary_error,'detailed_balance_residual_s':balance_error,
        'corrector_residual_m_s':float(np.max(abs(residual))),
        'equilibrium_current_m_s':average_drift,
        'definition':'asymptotic finite-cell exclusion process; synthetic validation only',
        'rate_provenance':network.provenance if configuration_model is None else configuration_model.provenance}
