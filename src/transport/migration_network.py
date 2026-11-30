"""Periodic site graph. Edge shifts preserve topology, not just nearest image."""
from dataclasses import dataclass
import itertools
import numpy as np

@dataclass(frozen=True)
class Edge:
    source: int
    target: int
    shift: tuple
    rate_s: float
    provenance: str
    multiplicity: int = 1
    forward_barrier_eV: float | None = None
    reverse_barrier_eV: float | None = None
    attempt_frequency_s: float | None = None
    path_id: str = ''

@dataclass
class Network:
    fractional_sites: np.ndarray
    lattice_A: np.ndarray
    edges: list
    structure_id: str
    complete: bool = False
    protocol_id: str = ''

    def __post_init__(self):
        self.fractional_sites = np.asarray(self.fractional_sites, float)
        self.lattice_A = np.asarray(self.lattice_A, float)
        if self.lattice_A.shape != (3,3) or abs(np.linalg.det(self.lattice_A)) < 1e-10:
            raise ValueError('Nonsingular 3D lattice required')
        if self.fractional_sites.ndim != 2 or self.fractional_sites.shape[1] != 3:
            raise ValueError('Sites must be n by 3')
        for e in self.edges:
            if not (0 <= e.source < len(self.fractional_sites) and 0 <= e.target < len(self.fractional_sites)):
                raise ValueError('Invalid site index')
            if e.rate_s <= 0 or e.multiplicity < 1 or len(e.shift) != 3:
                raise ValueError('Invalid event rate/multiplicity/periodic shift')
            if not np.allclose(e.shift, np.round(e.shift)):
                raise ValueError('Periodic shifts must be integer lattice translations')

    def displacement_A(self, edge):
        return (self.fractional_sites[edge.target] + np.asarray(edge.shift) - self.fractional_sites[edge.source]) @ self.lattice_A

    def topology(self):
        """Cycle winding rank per component; rank 0 finite, ranks 1-3 percolate.

        Assumes paired directed edges. Integer lifts expose noncontractible cycles.
        """
        labels, potentials, ranks, sizes = {}, {}, [], []
        for root in range(len(self.fractional_sites)):
            if root in labels:
                continue
            cid = len(ranks); labels[root] = cid; potentials[root] = np.zeros(3)
            queue, cycles = [root], []
            for node in queue:
                for e in [x for x in self.edges if x.source == node]:
                    candidate = potentials[node] + np.asarray(e.shift)
                    if e.target not in labels:
                        labels[e.target] = cid; potentials[e.target] = candidate; queue.append(e.target)
                    else:
                        cycles.append(candidate - potentials[e.target])
            ranks.append(int(np.linalg.matrix_rank(np.asarray(cycles))) if cycles else 0)
            sizes.append(len(queue))
        degree = np.array([sum(e.multiplicity for e in self.edges if e.source == i) for i in range(len(self.fractional_sites))])
        return {'components': len(ranks), 'component_sizes': sizes, 'component_winding_ranks': ranks,
                'percolating_dimensionality': max(ranks, default=0), 'coordination': degree.tolist()}

    def supercell(self, repeats):
        repeats = np.asarray(repeats, int)
        if repeats.shape != (3,) or np.any(repeats <= 0):
            raise ValueError('Three positive repeats required')
        cells = list(itertools.product(*[range(r) for r in repeats])); n = len(self.fractional_sites)
        lookup = {tuple(c): i for i,c in enumerate(cells)}
        sites = [(self.fractional_sites[i]+c)/repeats for c in cells for i in range(n)]
        edges = []
        for cidx, cell in enumerate(cells):
            for e in self.edges:
                raw = np.asarray(cell) + e.shift
                wrapped = raw % repeats
                edges.append(Edge(cidx*n+e.source, lookup[tuple(wrapped)]*n+e.target,
                                  tuple(raw//repeats), e.rate_s, e.provenance, e.multiplicity,
                                  e.forward_barrier_eV,e.reverse_barrier_eV,e.attempt_frequency_s,e.path_id))
        return Network(np.array(sites), np.diag(repeats)@self.lattice_A, edges,
                       self.structure_id+str(tuple(repeats)), self.complete, self.protocol_id)
