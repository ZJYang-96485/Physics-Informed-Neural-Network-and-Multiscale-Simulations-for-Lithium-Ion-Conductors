"""Full central finite-difference force constants from supplied force records.

No calculator, force field or DFT job is instantiated. Incomplete NEB image
forces cannot substitute for the required independent Cartesian displacements.
The raw Hessian/antisymmetric part is retained; symmetrization needs explicit
review. This helper never accepts a material minimum, saddle or phonon cohort.
"""
from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class DisplacedForceRecord:
    atom_index:int
    Cartesian_axis:int
    sign:int
    displacement_A:float
    forces_eV_A:object
    protocol_id:str
    electronic_branch_id:str
    evidence_reference:str
    reference_geometry_id:str
    mode_space_id:str


def central_cartesian_hessian(n_atoms,records,displacement_A,*,
        force_component_error_bound_eV_A=None,
        force_noise_and_antisymmetry_review_accepted=False):
    """H[q,p]=-[Fq(+delta_p)-Fq(-delta_p)]/(2delta), eV/angstrom².

    Exactly6N full-N-atom force arrays are required at ONE displacement size.
    All must use the same electronic protocol and independently verified
    electronic branch; the identifier check cannot establish that physics.
    A nonzero residual force at the reference is not itself the SCF force error.

    If every supplied force component has an independently justified absolute
    error bound epsilon_F, each Hessian entry has error at most epsilon_F/delta.
    This bound is not inferred from EDIFF or an endpoint's maximum force. It is
    a conditional numerical bound, not a statistical or DFT systematic interval.
    """
    if isinstance(n_atoms,(bool,np.bool_)) or not isinstance(n_atoms,(int,np.integer)) or n_atoms<1:
        raise ValueError('Positive integer full atom count required')
    if np.iscomplexobj(displacement_A) or not np.isscalar(displacement_A) or not np.isfinite(displacement_A) or displacement_A<=0:
        raise ValueError('One explicit positive real displacement size required')
    delta=float(displacement_A);records=tuple(records)
    if len(records)!=6*n_atoms or any(not isinstance(r,DisplacedForceRecord) for r in records):
        raise ValueError('Exactly6N independently paired Cartesian displaced-force records required; no NEB substitution')
    lookup={};protocols=set();branches=set();references=set();mode_spaces=set()
    for record in records:
        values=[record.atom_index,record.Cartesian_axis,record.sign]
        if any(isinstance(x,(bool,np.bool_)) or not isinstance(x,(int,np.integer)) for x in values):
            raise ValueError('Exact integer atom, Cartesian axis and plus/minus sign required')
        if not 0<=record.atom_index<n_atoms or record.Cartesian_axis not in [0,1,2] or record.sign not in [-1,1]:
            raise ValueError('Displacement coordinate/sign outside full Cartesian sampling')
        if not np.isfinite(record.displacement_A) or not np.isclose(record.displacement_A,delta,rtol=0,atol=1e-14):
            raise ValueError('Mixed displacement sizes cannot form one finite-difference Hessian')
        for value in [record.protocol_id,record.electronic_branch_id,record.evidence_reference,record.reference_geometry_id,record.mode_space_id]:
            if not isinstance(value,str) or not value.strip():raise ValueError('Protocol, electronic branch, reference geometry, ordered atom/mass/cell/constraint basis and raw-force evidence required')
        protocols.add(record.protocol_id);branches.add(record.electronic_branch_id)
        references.add(record.reference_geometry_id);mode_spaces.add(record.mode_space_id)
        forces=np.asarray(record.forces_eV_A)
        if np.iscomplexobj(forces):raise ValueError('Real Cartesian forces required')
        forces=np.asarray(forces,float)
        if forces.shape!=(n_atoms,3) or not np.isfinite(forces).all():raise ValueError('One finite full-N-atom force array per displacement required')
        key=(record.atom_index,record.Cartesian_axis,record.sign)
        if key in lookup:raise ValueError('Duplicate displaced-force record; no missing coordinate may be filled silently')
        lookup[key]=forces
    if len(protocols)!=1 or len(branches)!=1:raise ValueError('Mixed electronic protocol or branch: not a derivative of one accepted surface')
    if len(references)!=1 or len(mode_spaces)!=1:
        raise ValueError('Mixed reference geometry or ordered atom/mass/cell/constraint basis')
    required={(i,a,s) for i in range(n_atoms) for a in range(3) for s in [-1,1]}
    if set(lookup)!=required:raise ValueError('Cartesian force grid is incomplete')
    H=np.empty((3*n_atoms,3*n_atoms))
    for i in range(n_atoms):
        for a in range(3):H[:,3*i+a]=-(lookup[i,a,1]-lookup[i,a,-1]).ravel()/(2*delta)
    if not np.isfinite(H).all():raise FloatingPointError('Finite differences exceed representable Hessian range')
    symmetric=(H+H.T)/2;antisymmetric=(H-H.T)/2
    relative=float(np.linalg.norm(antisymmetric)/max(np.linalg.norm(symmetric),np.finfo(float).tiny))
    if not isinstance(force_noise_and_antisymmetry_review_accepted,(bool,np.bool_)):
        raise ValueError('Symmetrization approval must be an actual boolean')
    bound=None
    if force_component_error_bound_eV_A is not None:
        error=force_component_error_bound_eV_A
        if np.iscomplexobj(error) or not np.isscalar(error) or not np.isfinite(error) or error<0:
            raise ValueError('Independently justified finite nonnegative force-error bound required')
        bound=float(error/delta)
    return dict(raw_Hessian_eV_A2=H,antisymmetric_Hessian_eV_A2=antisymmetric,
        symmetric_Hessian_eV_A2=symmetric if force_noise_and_antisymmetry_review_accepted else None,
        antisymmetric_to_symmetric_Frobenius_ratio=relative,
        symmetrization_correction_Frobenius_eV_A2=float(np.linalg.norm(antisymmetric)),
        symmetrization_explicitly_reviewed=bool(force_noise_and_antisymmetry_review_accepted),
        conditional_per_entry_force_noise_bound_eV_A2=bound,
        conditional_Hessian_operator_norm_noise_bound_eV_A2=3*n_atoms*bound if bound is not None else None,
        displacement_A=delta,independent_displaced_force_records=len(records),
        protocol_id=next(iter(protocols)),electronic_branch_id=next(iter(branches)),
        reference_geometry_id=next(iter(references)),mode_space_id=next(iter(mode_spaces)),
        raw_force_evidence=[r.evidence_reference for r in records],
        stable_or_saddle_modes_accepted=False,phonon_convergence_established=False,
        material_target_created=False,
        limitation='full force-grid algebra only; inspect reference relaxation, mode vectors, branch continuity, displacement and supercell convergence before any TST use')
