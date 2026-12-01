"""Target-independent, representation-invariant CP19 stable-site descriptors.

The source endpoints can have different cell matrices and ambiguous periodic
hop images. Initial-site descriptors do not resolve or assume away those
issues. The complete tied sixth-anion shell is used, never an arbitrary subset.
"""
from __future__ import annotations
from itertools import product
import numpy as np
from pymatgen.core import Structure
from src.transport.checkpoint18_descriptors import periodic_voronoi_volumes, ANION_PROXY
from src.transport.checkpoint18_geometry import certified_image_search

REPRESENTATION = 'CP19_initial_site_complete_anion_shell_v1'
TIE_ATOL_A = 1e-8


def as_structure(raw):
    if isinstance(raw, Structure):
        return raw.copy()
    return Structure(raw['lattice_mat'], raw['elements'], raw['coords'],
                     coords_are_cartesian=bool(raw.get('cartesian', False)))


def complete_anion_shell(structure, mover, k=6):
    s = as_structure(structure)
    if not isinstance(mover, (int, np.integer)) or isinstance(mover, (bool, np.bool_)):
        raise ValueError('An explicit integer mover index is required')
    if not 0 <= mover < len(s) or s[mover].specie.symbol not in {'Li','Na'}:
        raise ValueError('Mover must identify an existing Li or Na atom')
    anions = [i for i, site in enumerate(s) if site.specie.symbol in ANION_PROXY]
    if not anions:
        raise ValueError('No recognized anion proxy atoms')
    lattice = s.lattice.matrix
    sigma = float(np.linalg.svd(lattice, compute_uv=False)[-1])
    if sigma < 1e-8:
        raise ValueError('Numerically singular periodic cell')
    delta = s.frac_coords[anions] - s.frac_coords[mover]
    delta -= np.rint(delta)
    for shell in range(13):
        images = np.array(list(product(range(-shell,shell+1),repeat=3)),dtype=int)
        vectors = ((delta[:,None,:] + images[None,:,:]) @ lattice).reshape(-1,3)
        distances = np.linalg.norm(vectors, axis=1)
        if np.any(distances < 1e-8):
            raise ValueError('Coincident mobile and anion proxy sites')
        if len(distances) < k:
            continue
        kth = float(np.partition(distances,k-1)[k-1])
        unseen_lower_bound = sigma * (shell + .5)
        if unseen_lower_bound > kth + TIE_ATOL_A:
            mask = distances <= kth + TIE_ATOL_A
            return vectors[mask], dict(certified_complete=True, shell=shell,
                kth_distance_A=kth, selected_neighbors=int(mask.sum()),
                omitted_image_distance_lower_bound_A=unseen_lower_bound,
                tie_atol_A=TIE_ATOL_A, periodic_images_counted_individually=True)
    raise ValueError('Could not certify the complete tied anion shell')


def site_descriptors(structure, mover, include_voronoi=True):
    s = as_structure(structure)
    vectors, audit = complete_anion_shell(s,mover)
    radii = np.linalg.norm(vectors,axis=1)
    unit = vectors / radii[:,None]
    cosines = np.clip(unit @ unit.T, -1., 1.)
    # Spherical-harmonic addition theorem: Q4² = mean_ij P4(u_i dot u_j).
    p4 = (35*cosines**4 - 30*cosines**2 + 3)/8
    q4_squared = float(p4.mean())
    if q4_squared < -1e-12:
        raise ValueError('Invalid negative rotational-invariant Q4 squared')
    values = dict(cp19_initial_radial_distortion=float(np.mean(abs(radii-radii.mean()))/radii.mean()),
                  cp19_initial_anion_q4=float(np.sqrt(max(0.,q4_squared))))
    if include_voronoi:
        volumes, certificate = periodic_voronoi_volumes(s)
        if not certificate['certified_complete']:
            raise ValueError('Point Voronoi partition lacks completeness proof')
        values['cp19_initial_point_voronoi_A3'] = float(volumes[mover])
        audit['Voronoi'] = certificate
        mobile_indices=[i for i,site in enumerate(s) if site.specie.symbol==s[mover].specie.symbol]
        audit['point_voronoi_mobile_mean_A3']=float(volumes[mobile_indices].mean())
        audit['point_voronoi_mobile_std_A3']=float(volumes[mobile_indices].std())
    if not all(np.isfinite(v) for v in values.values()):
        raise ValueError('Nonfinite site descriptor')
    return values, audit


def shortest_image_audit(initial, final, mover):
    a, b = as_structure(initial), as_structure(final)
    if len(a)!=len(b) or a.species!=b.species:
        raise ValueError('Endpoint atom identities and order must correspond')
    delta = b.frac_coords[mover]-a.frac_coords[mover]
    vector, _ = certified_image_search(a.lattice.matrix,delta)
    best = float(np.linalg.norm(vector))
    sigma = float(np.linalg.svd(a.lattice.matrix,compute_uv=False)[-1])
    radius = (best+TIE_ATOL_A)/sigma
    low=np.ceil(-delta-radius-1e-12).astype(int)
    high=np.floor(-delta+radius+1e-12).astype(int)
    offsets=np.array(list(product(*(range(lo,hi+1) for lo,hi in zip(low,high)))))
    lengths=np.linalg.norm((delta+offsets)@a.lattice.matrix,axis=1)
    n=int(np.sum(abs(lengths-best)<=TIE_ATOL_A))
    max_delta=float(abs(a.lattice.matrix-b.lattice.matrix).max())
    return dict(shortest_image_count=n, shortest_distance_initial_cell_A=best,
                endpoint_cell_max_delta_A=max_delta,
                endpoint_volume_relative_change=float(b.volume/a.volume-1),
                same_endpoint_cell=bool(max_delta<=1e-8),
                unique_shortest_image=bool(n==1),
                path_geometry_primary_eligible=bool(n==1 and max_delta<=1e-8),
                geometry_convention='Source fractional displacement interpreted in initial cell; not an independently verified NEB image vector.')
