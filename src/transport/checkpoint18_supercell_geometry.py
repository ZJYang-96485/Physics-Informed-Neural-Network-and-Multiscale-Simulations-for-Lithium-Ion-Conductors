"""Small exact-enumeration geometry controls for future periodic defect cells."""
from itertools import product
import numpy as np


def row_HNF_supercells(index,max_index=32):
    """Enumerate index-n row sublattices in lower-triangular Hermite form.

    Rows generate the supercell lattice: A_super=H@A_reference. For diagonal
    entries a,d,f with adf=n, below-pivot entries obey0<=b,c<a and0<=e<d.
    Index2 has exactly seven possibilities; this is not unrestricted global
    optimization over arbitrary atom counts or strains.
    """
    if isinstance(index,(bool,np.bool_)) or not isinstance(index,(int,np.integer)) or not 1<=index<=max_index:
        raise ValueError('Small positive integer superlattice index required')
    matrices=[]
    for a in range(1,int(index)+1):
        if index%a:continue
        for d in range(1,int(index//a)+1):
            if (index//a)%d:continue
            f=index//(a*d)
            for b,c,e in product(range(a),range(a),range(d)):
                matrices.append(np.array([[a,0,0],[b,d,0],[c,e,f]],int))
    return tuple(matrices)


def shortest_periodic_translation(cell_A,max_images=2000000):
    """Certify the shortest NONZERO lattice vector using an SVD image bound.

    A basis row supplies incumbent d. Every shorter vector n@A satisfies
    ||n||<=d/sigma_min(A); the complete bounded integer box is enumerated.
    A fixed+/-1 search or minimum basis-row length is insufficient for skew cells.
    This is the same-defect self-image distance, not all distinct vacancy pairs.
    """
    if np.iscomplexobj(cell_A):raise ValueError('Real lattice required')
    A=np.asarray(cell_A,float)
    if A.shape!=(3,3) or not np.isfinite(A).all():raise ValueError('Finite3x3 lattice required')
    sigma=float(np.linalg.svd(A,compute_uv=False)[-1])
    if sigma<1e-8:raise ValueError('Nonsingular lattice required')
    incumbent=float(np.linalg.norm(A,axis=1).min());radius=incumbent/sigma+1e-12
    shell=int(np.ceil(radius));count=(2*shell+1)**3-1
    if count>max_images:raise ValueError('Certified shortest-vector enumeration exceeds explicit work bound')
    integer=np.array([n for n in product(range(-shell,shell+1),repeat=3) if any(n)],int)
    vectors=integer@A;norm2=np.einsum('ni,ni->n',vectors,vectors);best=int(np.argmin(norm2))
    distance=float(np.sqrt(norm2[best]))
    if distance>incumbent+1e-8:raise AssertionError('Shortest-vector search violates its incumbent')
    return dict(shortest_translation_A=distance,integer_image=integer[best].tolist(),
        Cartesian_translation_A=vectors[best].tolist(),certified_complete=True,
        singular_value_bound_radius=radius,enumerated_nonzero_images=len(integer),
        geometric_scope='same-site periodic self-image only; no vacancy-pair, electrostatic, kinetic or convergence certification')
