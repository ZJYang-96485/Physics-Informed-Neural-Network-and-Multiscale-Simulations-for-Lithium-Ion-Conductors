import unittest
import numpy as np
from src.transport.checkpoint18_tst import signed_frequency_hz,mass_weighted_modes,HarmonicSpectrum


class SpectrumIntegrity(unittest.TestCase):
    def test_complex_ASE_mode_must_not_lose_its_instability(self):
        with self.assertRaises(ValueError):signed_frequency_hz(np.array([1+0j,0+2j]),'THz')
        with self.assertRaises(ValueError):mass_weighted_modes(np.eye(3,dtype=complex),[7.])
        np.testing.assert_allclose(signed_frequency_hz([-2.,1.],'THz'),[-2e12,1e12])

    def test_mode_deletions_require_exact_indices_and_explicit_metadata(self):
        for exclusions in [((.9,'translation'),),((0,''),),((0,2),)]:
            with self.assertRaises(ValueError):HarmonicSpectrum((0.,1.,2.),'THz','same basis',True,exclusions).active()
        with self.assertRaises(ValueError):HarmonicSpectrum((1.,2.),'THz','same basis','False').active()


if __name__=='__main__':unittest.main()
