"""Fixed-physical-time, explicit-edge exclusion KMC for CP18 validation.

Synthetic benchmarks establish implementation correctness only. A real crystal
still needs verified, configuration-appropriate rates, state free energies and
finite-size/time convergence before this produces a physical target.
"""
from dataclasses import dataclass
import numpy as np
from scipy.stats import t as student_t
from .checkpoint18_geometry import PeriodicEdge, graph_topology


@dataclass
class ExplicitNetwork:
    fractional_sites: np.ndarray
    cell_A: np.ndarray
    edges: tuple
    rates_s: np.ndarray
    provenance: str

    def validate(self):
        f = np.asarray(self.fractional_sites, float); cell = np.asarray(self.cell_A, float)
        rates = np.asarray(self.rates_s, float)
        if f.ndim != 2 or f.shape[1] != 3 or cell.shape != (3, 3) or not (np.isfinite(f).all() and np.isfinite(cell).all()):
            raise ValueError('Finite sites and cell required')
        if abs(np.linalg.det(cell)) < 1e-10 or not self.provenance:
            raise ValueError('Nonsingular cell and explicit rate provenance required')
        if rates.shape != (len(self.edges),) or not np.isfinite(rates).all() or np.any(rates <= 0):
            raise ValueError('Every explicit event needs one finite positive rate')
        if len(set(self.edges)) != len(self.edges):
            raise ValueError('Duplicate directed edge: multiplicity must not be double counted')
        graph_topology(len(f), self.edges)
        if any(e.source == e.target for e in self.edges):
            raise ValueError('Exclusion KMC needs a sufficiently large explicit supercell; quotient self hops are ambiguous')
        self.fractional_sites, self.cell_A, self.rates_s = f, cell, rates
        return self

    def arrays(self):
        self.validate()
        sources = np.array([e.source for e in self.edges], int)
        targets = np.array([e.target for e in self.edges], int)
        images = np.array([e.image for e in self.edges], int)
        displacement = (self.fractional_sites[targets]+images-self.fractional_sites[sources])@self.cell_A*1e-10
        return sources, targets, displacement


def cubic_exclusion_network(shape=(4, 4, 4), rate_by_axis=(1., 1., 1.), spacing_A=1.):
    """Synthetic simple-cubic/ring/slab lattice; shape=1 axes are absent."""
    if len(shape) != 3 or any(int(n) != n or n < 1 for n in shape) or any(n == 2 for n in shape):
        raise ValueError('Three positive sizes required; active dimensions must be at least three')
    if np.ndim(spacing_A) != 0 or not np.isfinite(spacing_A) or spacing_A <= 0:
        raise ValueError('Positive finite lattice spacing required')
    shape = tuple(int(n) for n in shape)
    coordinates = np.array(list(np.ndindex(shape)), int)
    indices = {tuple(c): i for i, c in enumerate(coordinates)}
    edges, rates = [], []
    for i, c in enumerate(coordinates):
        for axis in range(3):
            if shape[axis] == 1:
                continue
            for sign in [-1, 1]:
                dest = c.copy(); dest[axis] += sign
                image = np.floor_divide(dest, shape)
                target = np.mod(dest, shape)
                edges.append(PeriodicEdge(i, indices[tuple(target)], tuple(image.tolist())))
                rates.append(rate_by_axis[axis])
    return ExplicitNetwork(coordinates/np.array(shape), np.diag(np.array(shape)*spacing_A),
        tuple(edges), np.array(rates, float), 'synthetic constant-rate exclusion process; NOT material predictions').validate()


def canonical_occupancy(n_sites, n_ions, rng):
    if not 0 < n_ions <= n_sites or int(n_ions) != n_ions:
        raise ValueError('Positive integer ion count no greater than site count required')
    occupancy = np.full(n_sites, -1, int)
    occupancy[rng.choice(n_sites, int(n_ions), replace=False)] = np.arange(n_ions)
    return occupancy


def select_event(rates, rng):
    """Independent categorical event and exponential waiting-time draws."""
    rates = np.asarray(rates, float)
    if rates.ndim != 1 or not len(rates) or not np.isfinite(rates).all() or np.any(rates < 0):
        raise ValueError('Finite nonnegative one-dimensional rates required')
    cumulative = np.cumsum(rates); total = float(cumulative[-1])
    if total <= 0 or not np.isfinite(total):
        raise ValueError('Positive finite total rate required')
    index = int(np.searchsorted(cumulative, rng.random()*total, side='right'))
    u = max(rng.random(), np.finfo(float).tiny)
    return index, float(-np.log(u)/total)


def simulate(network, occupancy, observation_times_s, seed=404, max_events=50000000,
             configuration_model=None):
    """Exact SSA observed at prespecified physical times, ending at fixed time.

    The last waiting time is censored at the horizon. No event-count stopping
    rule, no fictitious final hop, and no artificial failure for absorbing fully
    occupied configurations. By default rates are static with hard-core
    exclusion. An explicit configuration model may provide rates for the current
    occupancy; it must return one rate per directed edge, including zeros for
    ineligible events. A hypothetical interaction model is not material data.
    """
    source, target, displacement = network.arrays()
    occ_input = np.asarray(occupancy)
    if not np.issubdtype(occ_input.dtype, np.integer):
        raise ValueError('Occupancy labels must be integers')
    occ = occ_input.astype(int, copy=True)
    ion_labels = sorted(occ[occ >= 0].tolist())
    if occ.shape != (len(network.fractional_sites),) or not ion_labels or ion_labels != list(range(len(ion_labels))) or np.any(occ < -1):
        raise ValueError('Unique consecutive labels and -1 vacancies required')
    grid = np.asarray(observation_times_s, float)
    if grid.ndim != 1 or len(grid) < 2 or not np.isfinite(grid).all() or grid[0] != 0 or np.any(np.diff(grid) <= 0):
        raise ValueError('Strictly increasing finite physical-time grid beginning at zero required')
    horizon = float(grid[-1]); rng = np.random.default_rng(seed)
    positions = np.zeros((len(ion_labels), 3))
    samples = np.empty((len(grid), len(ion_labels), 3)); samples[0] = positions
    residence = np.zeros(len(occ)); time = 0.; cursor = 1; events = 0; absorbed = False
    while time < horizon:
        allowed = (occ[source] >= 0) & (occ[target] == -1)
        if configuration_model is None:
            event_rates = network.rates_s*allowed
        else:
            event_rates = np.asarray(configuration_model.rates(occ, network), float)
            if event_rates.shape != allowed.shape or not np.isfinite(event_rates).all() or np.any(event_rates < 0):
                raise ValueError('Configuration model must return finite nonnegative edge rates')
            if np.any(event_rates[~allowed] != 0):
                raise ValueError('Configuration model assigned a rate to an ineligible hop')
        cumulative = np.cumsum(event_rates); total = float(cumulative[-1]) if len(cumulative) else 0.
        if total == 0:
            absorbed = True; next_time = float('inf')
        else:
            dt = -np.log(max(rng.random(), np.finfo(float).tiny))/total
            next_time = time+dt
            if next_time <= time:
                raise FloatingPointError('Waiting time below clock resolution; rescale physical time explicitly')
        until = min(next_time, horizon)
        residence += (until-time)*(occ >= 0)
        while cursor < len(grid) and grid[cursor] < next_time:
            samples[cursor] = positions; cursor += 1
        if next_time > horizon:
            time = horizon
            break
        chosen = int(np.searchsorted(cumulative, rng.random()*total, side='right'))
        moving = occ[source[chosen]]
        if moving < 0 or occ[target[chosen]] >= 0:
            raise RuntimeError('Selected ineligible hop')
        occ[target[chosen]], occ[source[chosen]] = moving, -1
        positions[moving] += displacement[chosen]
        time = next_time; events += 1
        if events > max_events:
            raise RuntimeError('Explicit event safety limit exceeded; do not treat truncated run as converged')
        while cursor < len(grid) and grid[cursor] == time:
            samples[cursor] = positions; cursor += 1
    while cursor < len(grid):
        samples[cursor] = positions; cursor += 1
    return {'times_s': grid.copy(), 'unwrapped_m': samples, 'final_occupancy': occ,
            'site_residence_fraction': residence/horizon, 'events': events,
            'physical_horizon_s': horizon, 'absorbing_state_reached': absorbed,
            'seed': seed, 'provenance': network.provenance,
            'stopping_rule': 'fixed physical time; censored final waiting interval',
            'ion_count': len(ion_labels), 'vacancy_count': int(sum(occ == -1)),
            'configuration_rate_provenance': 'static edge rates plus exclusion' if configuration_model is None else configuration_model.provenance}


def block_displacements(trajectory, blocks):
    times = trajectory['times_s']; positions = trajectory['unwrapped_m']
    if int(blocks) != blocks or blocks < 2 or (len(times)-1) % blocks:
        raise ValueError('Observation intervals must divide into at least two equal blocks')
    stride = (len(times)-1)//int(blocks)
    boundaries = np.arange(0, len(times), stride)
    selected_times = times[boundaries]
    durations = np.diff(selected_times)
    if not np.allclose(durations, durations[0], rtol=1e-10, atol=0):
        raise ValueError('Equal physical block durations required')
    dr = np.diff(positions[boundaries], axis=0); N = positions.shape[1]
    collective_dr = dr.sum(axis=1)
    tracer = np.einsum('bni,bnj->bij', dr, dr)/(2*N*durations[:, None, None])
    collective = np.einsum('bi,bj->bij', collective_dr, collective_dr)/(2*N*durations[:, None, None])
    return {'tracer_block_tensors_m2_s': tracer, 'charge_block_tensors_m2_s': collective,
            'D_tracer_tensor_m2_s': tracer.mean(axis=0), 'D_charge_tensor_m2_s': collective.mean(axis=0),
            'block_duration_s': float(durations[0]), 'blocks': int(blocks),
            'collective_drift_m_s_per_ion': collective_dr.sum(axis=0)/(N*durations.sum()),
            'uncertainty_warning': 'Within-run blocks can remain correlated; compare block lengths and independent seeds'}


def independent_replica_summary(tensors, confidence=.95):
    """Student-t uncertainty across genuinely independent seed-level estimates."""
    values = np.asarray(tensors, float)
    if values.ndim != 3 or values.shape[1:] != (3, 3) or len(values) < 2 or not np.isfinite(values).all() or not 0 < confidence < 1:
        raise ValueError('At least two finite independent 3x3 estimates and valid confidence required')
    mean = values.mean(axis=0); se = values.std(axis=0, ddof=1)/np.sqrt(len(values))
    width = float(student_t.ppf((1+confidence)/2, len(values)-1))*se
    return {'mean_tensor_m2_s': mean, 'standard_error_tensor_m2_s': se,
            'confidence_lower_tensor_m2_s': mean-width, 'confidence_upper_tensor_m2_s': mean+width,
            'independent_replicas': len(values), 'confidence': confidence}


def exact_canonical_charge_diagonal(shape, n_ions, rate_by_axis=(1., 1., 1.), spacing_A=1.):
    """Exact equilibrium exclusion-process charge D for validation.

    For M sites, N labeled ions sampled uniformly from canonical configurations,
    D_sigma,aa=Gamma_a*a²*(M-N)/(M-1). Reverse bond currents cancel the collective
    drift configuration by configuration. This is a finite-canonical correction,
    not an approximate tracer correlation factor or real-material law.
    """
    M = int(np.prod(shape))
    if not 0 < n_ions <= M or M < 2:
        raise ValueError('Nontrivial finite lattice and valid ion count required')
    return np.array([rate_by_axis[a]*spacing_A**2*1e-20*(M-n_ions)/(M-1)
                     if shape[a] > 1 else 0. for a in range(3)])
