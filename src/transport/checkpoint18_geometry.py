"""Versioned, target-independent periodic geometry for Checkpoint 18.

No barriers or rates enter these routines. Integer image vectors are retained:
collapsing periodic edges to a finite adjacency matrix loses percolation.
"""
from collections import defaultdict, deque
from dataclasses import dataclass
from itertools import product
import numpy as np
from pymatgen.core import Lattice, Structure
from pymatgen.util.coord import pbc_shortest_vectors


def minimum_image(lattice, start_fractional, end_fractional):
    """Exact pymatgen lattice-reduced MIC; row-vector Cartesian convention."""
    matrix = np.asarray(lattice, float)
    if matrix.shape != (3, 3) or not np.isfinite(matrix).all() or abs(np.linalg.det(matrix)) < 1e-10:
        raise ValueError('Finite nonsingular 3x3 lattice required')
    a, b = np.atleast_2d(start_fractional).astype(float), np.atleast_2d(end_fractional).astype(float)
    if a.shape[1] != 3 or b.shape[1] != 3 or not (np.isfinite(a).all() and np.isfinite(b).all()):
        raise ValueError('Finite fractional coordinates required')
    return pbc_shortest_vectors(Lattice(matrix), a, b)


def certified_image_search(lattice, delta_fractional):
    """Independent finite enumeration with a singular-value completeness bound.

    An incumbent image has distance d. Any better image n must satisfy
    ||delta+n|| <= d/sigma_min(A). Enumerating this integer bounding box is
    sufficient even for a skew cell; a fixed +/-1 image box is not sufficient.
    Intended for tests/audits, not large all-pair tables.
    """
    A, delta = np.asarray(lattice, float), np.asarray(delta_fractional, float)
    if A.shape != (3, 3) or delta.shape != (3,) or not np.isfinite(A).all() or not np.isfinite(delta).all():
        raise ValueError('Finite lattice and displacement required')
    sigma = np.linalg.svd(A, compute_uv=False)[-1]
    if sigma < 1e-8:
        raise ValueError('Numerically singular cell')
    n0 = -np.rint(delta).astype(int)
    best_n, best = n0.copy(), (delta+n0) @ A
    radius = np.linalg.norm(best)/sigma + 1e-12
    low, high = np.ceil(-delta-radius).astype(int), np.floor(-delta+radius).astype(int)
    size = int(np.prod(high-low+1))
    if size > 2000000:
        raise ValueError('Audit cell too ill-conditioned for lightweight certified enumeration')
    for n in product(*(range(lo, hi+1) for lo, hi in zip(low, high))):
        vec = (delta+np.asarray(n)) @ A
        if vec @ vec < best @ best - 1e-18:
            best, best_n = vec, np.array(n, int)
    return best, best_n


def certified_batch_image_search(lattice, delta_fractional, max_image_candidates=2000000):
    """Independent vectorized MIC search with a uniform SVD completeness bound.

    Component rounding supplies an upper-bound incumbent only. The actual
    shortest image is selected from a provably sufficient integer box, which
    can extend beyond +/-1 in a skew cell. This is useful for exhaustive source
    displacement audits. Tied vectors can differ; their norms must agree.
    """
    A=np.asarray(lattice,float);delta=np.asarray(delta_fractional,float)
    if A.shape!=(3,3) or delta.ndim!=2 or delta.shape[1]!=3 or not np.isfinite(A).all() or not np.isfinite(delta).all():
        raise ValueError('Finite lattice and N-by3 fractional displacement array required')
    if not len(delta):raise ValueError('Nonempty displacement array required')
    sigma=float(np.linalg.svd(A,compute_uv=False)[-1])
    if sigma<1e-8:raise ValueError('Numerically singular lattice')
    shift=np.rint(delta).astype(int);reduced=delta-shift
    incumbent=np.linalg.norm(reduced@A,axis=1)
    radius=float(incumbent.max()/sigma+1e-12)
    shell=int(np.floor(.5+radius))
    image_count=(2*shell+1)**3
    if image_count*len(delta)>max_image_candidates:
        raise ValueError('Certified batch image box exceeds lightweight memory bound')
    images=np.array(list(product(range(-shell,shell+1),repeat=3)),int)
    vectors=(reduced[:,None,:]+images[None,:,:])@A
    norms2=np.einsum('nki,nki->nk',vectors,vectors)
    best=norms2.argmin(axis=1)
    selected=vectors[np.arange(len(delta)),best]
    offsets=images[best]-shift
    return selected,offsets,dict(certified_complete=True,integer_shell=shell,
        candidate_images_per_displacement=image_count,displacements=len(delta),
        original_lattice_sigma_min_A=sigma,incumbent_maximum_fractional_radius=radius)


@dataclass(frozen=True, order=True)
class PeriodicEdge:
    source: int
    target: int
    image: tuple

    def reverse(self):
        return PeriodicEdge(self.target, self.source, tuple(-x for x in self.image))

    def canonical_undirected(self):
        return min(self, self.reverse())


def enumerate_edges(structure, mobile_symbol='Li', cutoff_A=4.0):
    """All directed geometric edges within a sphere, including periodic self hops."""
    if not np.isfinite(cutoff_A) or cutoff_A <= 0:
        raise ValueError('Positive finite distance cutoff required')
    indices = [i for i, site in enumerate(structure) if site.specie.symbol == mobile_symbol]
    sub = Structure(structure.lattice, [mobile_symbol]*len(indices), structure.frac_coords[indices])
    i, j, image, distances = sub.get_neighbor_list(cutoff_A, numerical_tol=1e-9, exclude_self=True)
    return indices, {PeriodicEdge(int(a), int(b), tuple(int(q) for q in shift)): float(d)
                     for a, b, shift, d in zip(i, j, image, distances) if d > 1e-8}


def symmetry_site_maps(structure, mobile_indices, operations, tolerance_A=1e-4):
    """Site permutations AND integer translations for each fractional operation."""
    frac = structure.frac_coords[mobile_indices]
    maps = []
    for op in operations:
        transformed = op.operate_multi(frac)
        d = minimum_image(structure.lattice.matrix, transformed, frac)
        distances = np.linalg.norm(d, axis=2)
        permutation = distances.argmin(axis=1)
        if len(set(permutation)) != len(frac) or np.max(distances[np.arange(len(frac)), permutation]) > tolerance_A:
            raise ValueError('Symmetry operation does not map mobile sublattice within tolerance')
        translations = np.rint(transformed-frac[permutation]).astype(int)
        maps.append((np.rint(op.rotation_matrix).astype(int), permutation, translations))
    return maps


def symmetry_orbit(edge, maps, undirected=True):
    orbit = set()
    for rotation, permutation, translations in maps:
        image = rotation @ np.array(edge.image, int) + translations[edge.target]-translations[edge.source]
        mapped = PeriodicEdge(int(permutation[edge.source]), int(permutation[edge.target]), tuple(int(x) for x in image))
        orbit.add(mapped.canonical_undirected() if undirected else mapped)
    return orbit


def graph_topology(n_sites, edges):
    """Periodic connected components and integer cycle-winding rank.

    Ranks refer to each connected component's infinite lift. Separate chains
    with different orientations must not be combined into a fictitious 2D net.
    Reverse edges are required explicitly; this routine never invents rates.
    """
    edges = set(edges)
    if any(e.source < 0 or e.target < 0 or max(e.source, e.target) >= n_sites for e in edges):
        raise ValueError('Edge references an unavailable site')
    missing_reverse = [e for e in edges if e.reverse() not in edges]
    if missing_reverse:
        raise ValueError('Topology audit requires explicit reverse edges')
    adjacency = defaultdict(list)
    for e in sorted(edges):
        adjacency[e.source].append(e)
    seen, components = set(), []
    for root in range(n_sites):
        if root in seen:
            continue
        potentials = {root: np.zeros(3, int)}
        queue, winding = deque([root]), []
        while queue:
            i = queue.popleft()
            for edge in adjacency[i]:
                proposed = potentials[i]+np.array(edge.image)
                if edge.target not in potentials:
                    potentials[edge.target] = proposed
                    queue.append(edge.target)
                else:
                    cycle = proposed-potentials[edge.target]
                    if np.any(cycle):
                        winding.append(cycle)
        seen.update(potentials)
        unique = np.array(sorted(set(tuple(int(x) for x in v) for v in winding)), int).reshape(-1, 3)
        rank = int(np.linalg.matrix_rank(unique.astype(float), tol=1e-9)) if len(unique) else 0
        # Rank is exact for the small integer translations used here; tests
        # independently exercise skew, disconnected, diagonal and self loops.
        components.append({'sites': sorted(potentials), 'winding_rank': rank,
                           'cycle_vectors': unique.tolist(),
                           'axis_projections': np.any(unique != 0, axis=0).tolist() if len(unique) else [False]*3})
    return {'quotient_component_count': len(components), 'components': components,
            'max_component_dimension': max((c['winding_rank'] for c in components), default=0),
            'component_dimensions': [c['winding_rank'] for c in components],
            'directed_edge_count': len(edges), 'undirected_edge_count': len(edges)//2}


def line_clearance(structure, mobile_indices, edge, samples=101):
    """Straight-segment point distance to NONmobile host atoms under PBC.

    A geometric proxy only. Not a relaxed NEB bottleneck, ionic-radius free
    radius, accessible volume or guaranteed migration mechanism.
    """
    if samples < 2:
        raise ValueError('At least two samples required')
    frac = structure.frac_coords
    start = frac[mobile_indices[edge.source]]
    end = frac[mobile_indices[edge.target]]+np.array(edge.image)
    points = start+np.linspace(0, 1, samples)[:, None]*(end-start)
    host = [i for i in range(len(structure)) if i not in set(mobile_indices)]
    if not host:
        return float('nan')
    distance = np.linalg.norm(minimum_image(structure.lattice.matrix, points, frac[host]), axis=2)
    return float(distance.min())


def exact_segment_clearance(structure, mobile_indices, edge, host_indices=None,
                            max_images=2000000):
    """Certified minimum point-atom distance to an unrelaxed straight segment.

    This geometric proxy needs only proposed endpoints, not NEB images. It is
    not an ionic free radius or an energy-dependent migration bottleneck. Host
    images are enumerated with a singular-value bound: an image closer than the
    endpoint-distance incumbent lies inside a sphere of radius R+L/2 about the
    segment midpoint. Its fractional coordinates are bounded by that radius
    divided by the smallest lattice singular value. Projection onto each image
    segment is then analytic, avoiding a sampled-midpoint approximation.
    """
    cell = np.asarray(structure.lattice.matrix, float)
    frac = structure.frac_coords
    start_frac = frac[mobile_indices[edge.source]]
    end_frac = frac[mobile_indices[edge.target]]+np.array(edge.image, int)
    start, end = start_frac@cell, end_frac@cell
    segment = end-start; length2 = float(segment@segment)
    if length2 < 1e-16:
        raise ValueError('Distinct proposed endpoints required')
    if host_indices is None:
        host_indices = [i for i in range(len(structure)) if i not in set(mobile_indices)]
    host_indices = list(host_indices)
    if not host_indices:
        return {'clearance_A':float('nan'),'certified_complete':False,'reason':'no selected host atoms'}
    endpoint_distances = np.linalg.norm(minimum_image(cell,np.array([start_frac,end_frac]),frac[host_indices]),axis=2)
    incumbent = float(endpoint_distances.min())
    midpoint = (start_frac+end_frac)/2
    radius = incumbent+np.sqrt(length2)/2+1e-9
    sigma = float(np.linalg.svd(cell,compute_uv=False)[-1])
    if sigma <= 1e-8:
        raise ValueError('Numerically singular cell')
    fractional_radius = radius/sigma
    best = float('inf'); best_index = None; best_image = None; best_t = None
    total = 0
    for index in host_indices:
        delta = frac[index]-midpoint
        low = np.ceil(-delta-fractional_radius).astype(int)
        high = np.floor(-delta+fractional_radius).astype(int)
        count = int(np.prod(high-low+1)); total += count
        if total > max_images:
            raise ValueError('Exact segment image search exceeds lightweight bound')
        for image in product(*(range(a,b+1) for a,b in zip(low,high))):
            point = (frac[index]+np.array(image))@cell
            t = float(np.clip((point-start)@segment/length2,0.,1.))
            distance = float(np.linalg.norm(point-(start+t*segment)))
            if distance < best:
                best, best_index, best_image, best_t = distance, int(index), list(image), t
    if not np.isfinite(best) or best > incumbent+1e-7:
        raise RuntimeError('Certified segment search failed its endpoint upper bound')
    return dict(clearance_A=best,closest_host_index=best_index,closest_host_image=best_image,
                segment_fraction=best_t,enumerated_images=total,
                midpoint_search_radius_A=radius,certified_complete=True,
                definition='straight-segment distance to selected host point atoms; not NEB or ionic free radius')
