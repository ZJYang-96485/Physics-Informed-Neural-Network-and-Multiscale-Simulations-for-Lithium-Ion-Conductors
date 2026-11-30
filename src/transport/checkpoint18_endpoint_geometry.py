"""Conditional site geometry from independently relaxed migration endpoints.

The empty site's reference coordinate is borrowed from the final occupied site
after a robust host translation alignment. It is NOT a relaxed stoichiometric
structure, an empty-basin proof, or an atom inserted into the material. This
optional block remains separate from equilibrium-structure-only features.
"""
import numpy as np
from pymatgen.core import Structure
from .checkpoint18_geometry import minimum_image, enumerate_edges, graph_topology


def endpoint_site_reference(initial, final, mover_index=0, mobile_symbol='Li'):
    if len(initial)!=len(final) or list(initial.species)!=list(final.species):
        raise ValueError('Exactly matching labeled species and ordering required')
    if not np.allclose(initial.lattice.matrix,final.lattice.matrix,atol=1e-8,rtol=0):
        raise ValueError('One fixed periodic lattice required')
    if initial[mover_index].specie.symbol!=mobile_symbol:
        raise ValueError('Explicit mobile-atom identity required')
    mobile=[i for i,s in enumerate(initial) if s.specie.symbol==mobile_symbol]
    host=[i for i in range(len(initial)) if i not in mobile]
    if not host:raise ValueError('Nonmobile host required for frame alignment')
    # Pairwise diagonal vectors respect atom labels. Componentwise median is a
    # robust translation estimator, not a structural re-relaxation or rotation.
    delta=final.frac_coords[host]-initial.frac_coords[host]
    vectors=minimum_image(initial.lattice.matrix,np.zeros((1,3)),delta)[0]
    translation=np.median(vectors,axis=0)
    residual=vectors-translation
    empty_cart=final[mover_index].coords-translation
    empty_frac=initial.lattice.get_fractional_coords(empty_cart)
    frac=np.vstack([initial.frac_coords[mobile],empty_frac])
    distances=np.linalg.norm(minimum_image(initial.lattice.matrix,empty_frac[None,:],initial.frac_coords[mobile])[0],axis=1)
    if distances.min()<.2:
        raise ValueError('Endpoint does not define a distinct empty-site reference')
    # This site-only object deliberately omits the host and must never be
    # exported as a chemical structure or used to compute composition/mass.
    site_reference=Structure(initial.lattice,[mobile_symbol]*len(frac),frac)
    return site_reference,dict(occupied_sites=len(mobile),empty_reference_sites=1,
        site_atom_indices=mobile+[-1],empty_site_index=len(mobile),
        host_translation_FS_minus_IS_A=translation.tolist(),
        host_alignment_residual_rms_A=float(np.sqrt(np.mean(np.sum(residual**2,axis=1)))),
        host_alignment_residual_max_A=float(np.linalg.norm(residual,axis=1).max()),
        empty_reference_nearest_occupied_site_A=float(distances.min()),
        missing_equilibrium_full_site_structure=True,
        interpretation='conditional hybrid site geometry only; empty reference is not an atom or a verified basin')


def conditional_graph_descriptors(site_reference,cutoff_A=4.):
    indices,edges=enumerate_edges(site_reference,cutoff_A=cutoff_A)
    topology=graph_topology(len(indices),edges)
    degrees=np.bincount([e.source for e in edges],minlength=len(indices))
    if edges:
        displacement=np.array([(site_reference.frac_coords[e.target]+np.asarray(e.image)-site_reference.frac_coords[e.source])@site_reference.lattice.matrix for e in edges])
        unit=displacement/np.linalg.norm(displacement,axis=1)[:,None]
        moment=unit.T@unit/len(unit)
        eigenvalues=np.linalg.eigvalsh(moment)
    else:eigenvalues=np.zeros(3)
    return dict(cutoff_A=cutoff_A,directed_edges=len(edges),quotient_components=topology['quotient_component_count'],
        maximum_component_winding_dimension=topology['max_component_dimension'],
        degree_mean=float(degrees.mean()),degree_min=int(degrees.min()),degree_max=int(degrees.max()),
        unit_edge_orientation_moment_eigenvalue_min=float(eigenvalues[0]),
        unit_edge_orientation_moment_eigenvalue_mid=float(eigenvalues[1]),
        unit_edge_orientation_moment_eigenvalue_max=float(eigenvalues[2]),
        energetic_or_kinetic_completeness_verified=False)
