import unittest
import numpy as np
from scipy.constants import atomic_mass,elementary_charge
from src.transport.checkpoint18_phonon_error_budget import (ANGULAR_SQUARED_CONVENTION,
    classical_prefactor_log_interval,dynamical_operator_error_bound)


def interval(initial,saddle,etaI=0.,etaS=0.,**kwargs):
    defaults=dict(eigenvalue_convention=ANGULAR_SQUARED_CONVENTION,
        mode_space_and_projection_verified=True,total_operator_bounds_independently_verified=True,
        provenance='synthetic independently specified matrix bounds')
    defaults.update(kwargs)
    return classical_prefactor_log_interval(initial,saddle,etaI,etaS,**defaults)


class PhononBudgets(unittest.TestCase):
    def test_zero_error_recovers_ordinary_Hz_vineyard_with_single_2pi(self):
        fI=np.array([2.,3.,4.])*1e12;fS=np.array([-1.,1.5,2.5])*1e12
        lamI=(2*np.pi*fI)**2;lamS=np.sign(fS)*(2*np.pi*fS)**2
        out=interval(lamI,lamS)
        expected=np.log(fI).sum()-np.log(fS[fS>0]).sum()
        self.assertAlmostEqual(out['log_prefactor_nominal_s'],expected,places=12)
        self.assertEqual(out['log_prefactor_lower_s'],out['log_prefactor_upper_s'])

    def test_dense_symmetric_bounded_perturbations_and_tight_diagonal_limits(self):
        scale=(2*np.pi*1e12)**2;I=np.array([4.,9.,16.])*scale;S=np.array([-1.,2.25,6.25])*scale
        eI=.2*scale;eS=.1*scale;out=interval(I,S,eI,eS)
        Q,_=np.linalg.qr(np.array([[1.,2.,3.],[2.,-1.,1.],[3.,1.,-2.]]))
        for signI in [-1,1]:
            for signS in [-1,1]:
                AI=Q@np.diag(I)@Q.T+signI*eI*np.array([[.5,.5,0],[.5,.5,0],[0,0,-1.]])
                AS=Q@np.diag(S)@Q.T+signS*eS*np.diag([1.,-.4,.7])
                actual=interval(np.linalg.eigvalsh(AI),np.linalg.eigvalsh(AS))['log_prefactor_nominal_s']
                self.assertLessEqual(out['log_prefactor_lower_s']-1e-12,actual)
                self.assertLessEqual(actual,out['log_prefactor_upper_s']+1e-12)
        low=interval(I-eI,S+eS)['log_prefactor_nominal_s']
        high=interval(I+eI,S-eS)['log_prefactor_nominal_s']
        self.assertAlmostEqual(low,out['log_prefactor_lower_s'],places=12)
        self.assertAlmostEqual(high,out['log_prefactor_upper_s'],places=12)

    def test_mass_weighting_bound_is_attained_on_lightest_mass_coordinate(self):
        masses=np.array([7.,16.]);epsilon=.02
        expected=epsilon/7*elementary_charge/(1e-20*atomic_mass)
        self.assertAlmostEqual(dynamical_operator_error_bound(epsilon,masses)/expected,1.,places=14)
        self.assertEqual(dynamical_operator_error_bound(0.,masses),0.)
        self.assertLess(dynamical_operator_error_bound(epsilon,[14.,32.]),expected)

    def test_refuses_uncertain_soft_or_unstable_signs_and_extra_modes(self):
        for I,S,eI,eS in [([4,9,16],[-1,2,6],4,0),([4,9,16],[-1,2,6],0,1),
            ([4,9,16],[-1,.01,6],0,.01),([4,9,16],[-1,-2,6],0,0),
            ([0,9,16],[-1,2,6],0,0),([4,9],[-1,2,6],0,0)]:
            with self.assertRaises(ValueError):interval(I,S,eI,eS)

    def test_unknown_total_errors_projection_or_unit_conventions_do_not_pass(self):
        for name in ['mode_space_and_projection_verified','total_operator_bounds_independently_verified']:
            for value in [False,'True',1,np.nan]:
                with self.assertRaises(ValueError):interval([4,9,16],[-1,2,6],**{name:value})
        with self.assertRaises(ValueError):interval([4,9,16],[-1,2,6],eigenvalue_convention='ordinary Hz squared')
        with self.assertRaises(ValueError):interval([4,9,16],[-1,2,6],provenance='')

    def test_global_frequency_scaling_changes_prefactor_once_not_once_per_mode(self):
        I=np.array([4.,9.,16.])*1e26;S=np.array([-1.,2.,6.])*1e26
        base=interval(I,S,.1e26,.1e26);a=7.
        scaled=interval(a*a*I,a*a*S,a*a*.1e26,a*a*.1e26)
        for key in ['log_prefactor_lower_s','log_prefactor_nominal_s','log_prefactor_upper_s']:
            self.assertAlmostEqual(scaled[key]-base[key],np.log(a),places=12)

    def test_no_physical_bound_inferred_and_invalid_complex_or_negative_inputs_rejected(self):
        out=interval([4,9,16],[-1,2,6])
        self.assertFalse(out['actual_material_bound_established_by_this_function'])
        self.assertFalse(out['quantum_harmonic_error_bound'])
        self.assertFalse(out['predictive_feature_eligible_for_same_target'])
        for I,S,eI,eS in [([4+1j,9,16],[-1,2,6],0,0),([4,9,16],[-1,2,6],-1,0),
                           ([4,9,16],[-1,2,6],np.nan,0)]:
            with self.assertRaises(ValueError):interval(I,S,eI,eS)
        for epsilon,masses in [(-1,[7,16]),(.1,[0,16]),(.1,[7+1j,16])]:
            with self.assertRaises(ValueError):dynamical_operator_error_bound(epsilon,masses)


if __name__=='__main__':unittest.main()
