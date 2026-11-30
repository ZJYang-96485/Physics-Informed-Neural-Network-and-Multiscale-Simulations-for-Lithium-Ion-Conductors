"""Configuration-dependent KRA rates for SYNTHETIC validation only.

The pair Hamiltonian and attempt frequency here are deliberately supplied test
parameters. They are never inferred from LiTraj, used as real-material rates or
inserted into the mobility preparation table. Van der Ven et al. (2001),
doi:10.1103/PhysRevB.64.184307, motivates using a common kinetically resolved
activation energy with configuration-dependent endpoint energies.
"""
from dataclasses import dataclass
from itertools import combinations
from math import comb
import numpy as np
from .checkpoint18_tst import KB_EV


@dataclass
class SyntheticPairKRA:
    network: object
    site_energies_eV: np.ndarray
    pair_energies_eV: np.ndarray
    edge_KRA_eV: np.ndarray
    attempt_frequency_Hz: np.ndarray
    temperature_K: float
    provenance: str = 'synthetic pair lattice gas with specified KRA; NOT material rates'

    def __post_init__(self):
        self.network.validate()
        if not self.network.provenance.lower().startswith('synthetic') or not self.provenance.lower().startswith('synthetic'):
            raise ValueError('Hypothetical pair Hamiltonian is restricted to synthetic validation')
        M, E = len(self.network.fractional_sites), len(self.network.edges)
        self.site_energies_eV = np.asarray(self.site_energies_eV, float)
        self.pair_energies_eV = np.asarray(self.pair_energies_eV, float)
        self.edge_KRA_eV = np.broadcast_to(self.edge_KRA_eV, (E,)).astype(float).copy()
        self.attempt_frequency_Hz = np.broadcast_to(self.attempt_frequency_Hz, (E,)).astype(float).copy()
        if self.site_energies_eV.shape != (M,) or self.pair_energies_eV.shape != (M, M):
            raise ValueError('Site and pair energies must match the explicit periodic supercell')
        if not all(np.isfinite(a).all() for a in [self.site_energies_eV, self.pair_energies_eV, self.edge_KRA_eV, self.attempt_frequency_Hz]):
            raise ValueError('Finite Hamiltonian, KRA and frequency inputs required')
        if not np.allclose(self.pair_energies_eV, self.pair_energies_eV.T, atol=1e-14, rtol=0) or np.any(np.diag(self.pair_energies_eV) != 0):
            raise ValueError('Symmetric pair energies with zero diagonal required')
        if np.any(self.edge_KRA_eV < 0) or np.any(self.attempt_frequency_Hz <= 0) or not np.isfinite(self.temperature_K) or self.temperature_K <= 0:
            raise ValueError('Nonnegative KRA, positive ordinary frequency and temperature required')
        lookup = {edge:i for i, edge in enumerate(self.network.edges)}
        for i, edge in enumerate(self.network.edges):
            j = lookup[edge.reverse()]
            if abs(self.edge_KRA_eV[i]-self.edge_KRA_eV[j]) > 1e-14 or self.attempt_frequency_Hz[i] != self.attempt_frequency_Hz[j]:
                raise ValueError('A common saddle convention and matched prefactors are required for reverse pairs')
        self.sources, self.targets, _ = self.network.arrays()

    def occupation_vector(self, occupancy):
        occupancy = np.asarray(occupancy)
        if occupancy.shape != self.site_energies_eV.shape or not np.issubdtype(occupancy.dtype, np.integer) or np.any(occupancy < -1):
            raise ValueError('Integer occupancy array with -1 for vacancies required')
        return (occupancy >= 0).astype(float)

    def energy_eV(self, occupancy):
        n = self.occupation_vector(occupancy)
        return float(self.site_energies_eV@n + .5*n@self.pair_energies_eV@n)

    def delta_energy_eV(self, occupancy, edge_index):
        n = self.occupation_vector(occupancy)
        a, b = self.sources[edge_index], self.targets[edge_index]
        if not (n[a] == 1 and n[b] == 0):
            raise ValueError('Energy change requires an occupied source and vacant destination')
        # Remove the moving ion before computing its interactions at either site.
        spectators = n.copy(); spectators[a] = 0
        return float(self.site_energies_eV[b]-self.site_energies_eV[a]
                     +(self.pair_energies_eV[b]-self.pair_energies_eV[a])@spectators)

    def rates(self, occupancy, network):
        if network is not self.network:
            raise ValueError('Configuration model is bound to a specific ordered edge list')
        n = self.occupation_vector(occupancy)
        allowed = (n[self.sources] == 1) & (n[self.targets] == 0)
        result = np.zeros(len(network.edges))
        for index in np.flatnonzero(allowed):
            delta = self.delta_energy_eV(occupancy, index)
            barrier = self.edge_KRA_eV[index]+delta/2
            # Never clip a negative barrier: the assumed common saddle failed.
            if self.edge_KRA_eV[index] < abs(delta)/2-1e-14:
                raise ValueError('Synthetic KRA places the saddle below an endpoint; revise the test Hamiltonian')
            log_rate = np.log(self.attempt_frequency_Hz[index])-barrier/(KB_EV*self.temperature_K)
            if not np.log(np.finfo(float).tiny) < log_rate < np.log(np.finfo(float).max):
                raise FloatingPointError('Rate exceeds float range; rescale time without inventing blocked hops')
            result[index] = np.exp(log_rate)
        return result

    def canonical_states(self, n_ions, max_states=5000):
        M = len(self.site_energies_eV)
        if int(n_ions) != n_ions or not 0 < n_ions < M or comb(M, int(n_ions)) > max_states:
            raise ValueError('Small nontrivial canonical ensemble required for synthetic validation')
        states = []
        for sites in combinations(range(M), int(n_ions)):
            state = np.full(M, -1, int); state[list(sites)] = np.arange(n_ions)
            states.append(state)
        energies = np.array([self.energy_eV(state) for state in states])
        log_weight = -(energies-energies.min())/(KB_EV*self.temperature_K)
        probability = np.exp(log_weight); probability /= probability.sum()
        return np.array(states), probability

    def equilibrium_occupancy(self, n_ions, rng):
        states, probability = self.canonical_states(n_ions)
        occupancy = states[rng.choice(len(states), p=probability)].copy()
        # Labels do not change the Hamiltonian. Randomize them for a tagged test.
        selected = occupancy >= 0
        occupancy[selected] = rng.permutation(int(n_ions))
        return occupancy
