"""Counterexamples prevent silently promoting partial Hessians to full HTST."""
import unittest
import numpy as np
from src.transport.checkpoint18_tst import HarmonicSpectrum,mass_weighted_modes,vineyard_prefactor


def modes(H,space):
    freq,_=mass_weighted_modes(H,np.ones(len(H)//3))
    return HarmonicSpectrum(tuple(freq),'Hz',space,True)


class LocalHessianLimitations(unittest.TestCase):
    def test_freezing_the_host_can_remove_the_unstable_reaction_mode(self):
        initial=np.diag([2.,3.,4.,2.,3.,4.]);saddle=initial.copy();saddle[0,3]=saddle[3,0]=3.
        full_is=modes(initial,'synthetic_two_constrained_atoms');full_ts=modes(saddle,'synthetic_two_constrained_atoms')
        self.assertEqual(sum(np.array(full_ts.frequencies)<0),1)
        self.assertGreater(vineyard_prefactor(full_is,full_ts),0.)
        local_is=modes(initial[:3,:3],'synthetic_mobile_only_frozen_host')
        local_ts=modes(saddle[:3,:3],'synthetic_mobile_only_frozen_host')
        with self.assertRaisesRegex(ValueError,'one saddle imaginary mode'):
            vineyard_prefactor(local_is,local_ts)

    def test_spectator_frequencies_do_not_automatically_cancel(self):
        initial=np.diag([2.,3.,4.,5.,6.,7.]);saddle=np.diag([-1.,2.5,4.2,8.,9.,10.])
        full=vineyard_prefactor(modes(initial,'full'),modes(saddle,'full'))
        local=vineyard_prefactor(modes(initial[:3,:3],'local'),modes(saddle[:3,:3],'local'))
        self.assertAlmostEqual(full/local,np.sqrt(5*6*7/(8*9*10)),places=12)

    def test_frozen_cluster_has_no_automatic_three_translation_exclusions(self):
        initial=modes(np.diag([2.,3.,4.]),'frozen_frame')
        saddle=modes(np.diag([-1.,2.5,4.2]),'frozen_frame')
        self.assertGreater(vineyard_prefactor(initial,saddle),0.)
        bad=HarmonicSpectrum(initial.frequencies,'Hz','frozen_frame',True,
            ((0,'translation_x'),(1,'translation_y'),(2,'translation_z')))
        with self.assertRaises(ValueError):vineyard_prefactor(bad,saddle)


if __name__=='__main__':unittest.main()
