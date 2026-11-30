import unittest
import numpy as np
from scipy.constants import Planck,Boltzmann
from src.transport.checkpoint18_tst import (
    HarmonicSpectrum as S,quantum_harmonic_log_rate,quantum_vibrational_delta_G,
    log_rate,log_vineyard_prefactor,detailed_balance_residual,barriers_from_kra)


class QuantumHarmonicTST(unittest.TestCase):
    def spectrum(self,values):return S(tuple(values),'THz','synthetic same mass-weighted 3DOF space',True)

    def test_high_temperature_limit_is_classical_vineyard(self):
        i=self.spectrum([2,3,4]);s=self.spectrum([-1,2,3]);T=1e10
        classic=log_rate(.3,T,log_vineyard_prefactor(i,s))
        quantum=quantum_harmonic_log_rate(.3,T,i,s)
        self.assertAlmostEqual(quantum,classic,places=10)

    def test_single_non_canceling_mode_has_exact_quantum_factor(self):
        i=self.spectrum([2,3,12]);s=self.spectrum([-1,2,3]);T=300.
        classic=log_rate(.3,T,log_vineyard_prefactor(i,s))
        quantum=quantum_harmonic_log_rate(.3,T,i,s)
        x=Planck*12e12/(2*Boltzmann*T)
        self.assertAlmostEqual(np.exp(quantum-classic),np.sinh(x)/x,places=12)

    def test_quantum_free_energies_satisfy_detailed_balance(self):
        i=self.spectrum([2,3,4]);j=self.spectrum([1.5,2.5,3.5]);ts=self.spectrum([-1,2,3]);T=300.
        kf,kr=barriers_from_kra(.4,.08)
        forward=quantum_harmonic_log_rate(kf,T,i,ts);reverse=quantum_harmonic_log_rate(kr,T,j,ts)
        dG=.08+quantum_vibrational_delta_G(i,j,T)
        self.assertAlmostEqual(detailed_balance_residual(forward,reverse,dG,T),0.,places=12)

    def test_low_temperature_logarithm_stays_finite(self):
        i=self.spectrum([20,30,40]);s=self.spectrum([-1,20,30])
        self.assertTrue(np.isfinite(quantum_harmonic_log_rate(.5,.01,i,s)))


if __name__=='__main__':unittest.main()
