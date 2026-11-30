import tempfile,unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch
import numpy as np
from scipy.constants import elementary_charge,Planck
from src.transport.checkpoint18_force_constants import DisplacedForceRecord,central_cartesian_hessian
from src.transport.checkpoint18_tst import mass_weighted_modes,translation_subspace_overlap


def synthetic_records(H,delta=.01,residual=None,perturb=None):
    n=len(H)//3;result=[];residual=np.zeros(3*n) if residual is None else np.asarray(residual)
    for i in range(n):
        for a in range(3):
            for sign in [-1,1]:
                displacement=np.zeros(3*n);displacement[3*i+a]=sign*delta
                forces=residual-H@displacement
                if perturb is not None:forces+=perturb(i,a,sign)
                result.append(DisplacedForceRecord(i,a,sign,delta,forces.reshape(n,3),
                    'SYNTHETIC_ONE_PROTOCOL','SYNTHETIC_ONE_BRANCH',f'synthetic force{i}_{a}_{sign}',
                    'SYNTHETIC_ONE_REFERENCE_GEOMETRY',f'SYNTHETIC_ORDERED_{n}_ATOM_MODE_SPACE'))
    return result


class FullForceConstants(unittest.TestCase):
    def test_force_sign_mass_weighting_and_translation_subspace(self):
        # Two equal atoms with a translationally invariant anisotropic bond.
        K=np.diag([2.,3.,5.]);H=np.block([[K,-K],[-K,K]])
        out=central_cartesian_hessian(2,synthetic_records(H,residual=[.1,.2,.3,-.1,-.2,-.3]),.01,
            force_noise_and_antisymmetry_review_accepted=True)
        np.testing.assert_allclose(out['raw_Hessian_eV_A2'],H,atol=1e-14)
        f,V=mass_weighted_modes(out['symmetric_Hessian_eV_A2'],[7.,7.])
        # Finite force subtraction leaves roundoff in exact null modes. Identify
        # translations from eigenvectors, not a universal absolute-Hz cutoff.
        overlap=translation_subspace_overlap(V,[7.,7.]);translations=overlap>.99
        self.assertEqual(sum(translations),3);self.assertEqual(sum(~translations),3)
        self.assertLess(float(np.max(abs(f[translations]))/np.min(f[~translations])),1e-6)
        self.assertFalse(out['phonon_convergence_established'])

    def test_missing_duplicate_mixed_size_and_electronic_branch_rejected(self):
        H=np.eye(6);records=synthetic_records(H)
        alternatives=[records[:-1],records[:-1]+[records[0]],
            [replace(records[0],displacement_A=.02),*records[1:]],
            [replace(records[0],electronic_branch_id='OTHER_POLARON_OR_SPIN_BRANCH'),*records[1:]],
            [replace(records[0],reference_geometry_id='OTHER_REFERENCE_MINIMUM'),*records[1:]],
            [replace(records[0],mode_space_id='OTHER_ATOM_ORDER_OR_MASSES'),*records[1:]],
            [replace(records[0],protocol_id='OTHER_PROTOCOL'),*records[1:]]]
        for supplied in alternatives:
            with self.assertRaises(ValueError):central_cartesian_hessian(2,supplied,.01)

    def test_antisymmetry_never_hidden_without_explicit_review(self):
        def perturb(i,a,sign):
            error=np.zeros(6)
            if i==0 and a==1:error[0]=sign*.001
            return error
        out=central_cartesian_hessian(2,synthetic_records(np.eye(6),perturb=perturb),.01)
        self.assertGreater(out['antisymmetric_to_symmetric_Frobenius_ratio'],.01)
        self.assertIsNone(out['symmetric_Hessian_eV_A2'])
        for flag in ['False','True',1,np.nan]:
            with self.assertRaises(ValueError):central_cartesian_hessian(2,synthetic_records(np.eye(6)),.01,
                force_noise_and_antisymmetry_review_accepted=flag)

    def test_conditional_force_noise_bound_has_inverse_displacement_scaling(self):
        H=np.eye(6);epsilon=1e-5
        for delta in [.01,.02]:
            def error(i,a,sign):return np.full(6,sign*epsilon)
            out=central_cartesian_hessian(2,synthetic_records(H,delta=delta,perturb=error),delta,
                force_component_error_bound_eV_A=epsilon)
            bound=epsilon/delta
            self.assertAlmostEqual(out['conditional_per_entry_force_noise_bound_eV_A2'],bound)
            self.assertAlmostEqual(out['conditional_Hessian_operator_norm_noise_bound_eV_A2'],6*bound)
            self.assertLessEqual(float(np.max(abs(out['raw_Hessian_eV_A2']-H))),bound*(1+1e-10))
        self.assertIsNone(central_cartesian_hessian(2,synthetic_records(H),.01)['conditional_per_entry_force_noise_bound_eV_A2'])

    def test_anharmonic_truncation_and_force_noise_have_different_delta_dependence(self):
        # U=1/2*k*x²+beta*x⁴/4 gives central force derivative k+beta*delta².
        k=2.;beta=3.
        for delta in [.01,.02]:
            def quartic(i,a,sign):
                error=np.zeros(3);error[a]=-beta*(sign*delta)**3;return error
            out=central_cartesian_hessian(1,synthetic_records(np.eye(3)*k,delta=delta,perturb=quartic),delta)
            np.testing.assert_allclose(np.diag(out['raw_Hessian_eV_A2']),k+beta*delta**2,atol=1e-14)

    def test_complex_force_array_and_noninteger_displacement_index_rejected(self):
        records=synthetic_records(np.eye(6))
        for first in [replace(records[0],forces_eV_A=np.ones((2,3),complex)),replace(records[0],atom_index=True)]:
            with self.assertRaises(ValueError):central_cartesian_hessian(2,[first,*records[1:]],.01)

    def test_independent_ASE_cached_force_reader_for_minimum_and_saddle_without_calculator(self):
        from ase import Atoms
        from ase.vibrations import Vibrations
        for curvature in [[2.,3.,5.],[-2.,3.,5.]]:
            K=np.diag(curvature);H=np.block([[K,-K],[-K,K]])
            records=synthetic_records(H);lookup={(r.atom_index,r.Cartesian_axis,r.sign):r.forces_eV_A for r in records}
            out=central_cartesian_hessian(2,records,.01,force_noise_and_antisymmetry_review_accepted=True)
            atoms=Atoms('Li2',positions=[[0,0,0],[1,0,0]],cell=np.eye(3)*10,pbc=True);atoms.set_masses([7.,7.])
            with tempfile.TemporaryDirectory(prefix='CP18_SYNTHETIC_PHONON_') as directory:
                vibrations=Vibrations(atoms,name=str(Path(directory)/'SYNTHETIC_FORCE_CACHE'),delta=.01,nfree=2)
                self.assertIsNone(atoms.calc)
                for displacement in vibrations.displacements():
                    forces=np.zeros((2,3)) if displacement.sign==0 else lookup[displacement.a,displacement.i,int(displacement.sign)]
                    vibrations.cache[displacement.name]={'forces':forces.copy()}
                with patch.object(vibrations,'run',side_effect=AssertionError('No calculator run allowed')),\
                     patch.object(vibrations,'calculate',side_effect=AssertionError('No force calculation allowed')):
                    vibrations.read(method='standard',direction='central')
                    energies=vibrations.get_energies()
                np.testing.assert_allclose(vibrations.H,out['symmetric_Hessian_eV_A2'],atol=1e-13)
                # Explicitly retain the synthetic saddle's imaginary branch.
                signed=np.where(abs(energies.imag)>abs(energies.real),-abs(energies.imag),energies.real)*elementary_charge/Planck
                ours,_=mass_weighted_modes(out['symmetric_Hessian_eV_A2'],[7.,7.])
                # This fixture has exactly three known optical modes at THz
                # scale. The cutoff is fixture-specific, not a mode classifier.
                np.testing.assert_allclose(np.sort(signed[abs(signed)>1e10]),np.sort(ours[abs(ours)>1e10]),rtol=1e-6)


if __name__=='__main__':unittest.main()
