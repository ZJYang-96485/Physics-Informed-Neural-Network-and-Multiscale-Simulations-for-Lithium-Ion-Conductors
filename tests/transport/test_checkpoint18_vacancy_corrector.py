"""Relative-coordinate transport compared to full configuration enumeration."""
import unittest
import numpy as np
from src.transport.checkpoint18_kmc import cubic_exclusion_network
from src.transport.checkpoint18_markov_validation import exact_exclusion_diffusion
from src.transport.checkpoint18_vacancy_corrector import single_vacancy_relative_diffusion


class RelativeVacancy(unittest.TestCase):
    def test_matches_unreduced_markov_process_in_one_two_and_three_dimensions(self):
        for shape in [(5,1,1),(3,3,1),(3,3,3)]:
            with self.subTest(shape=shape):
                rates=(1.,2.,4.);net=cubic_exclusion_network(shape,rates,spacing_A=2.)
                N=int(np.prod(shape))-1
                full=exact_exclusion_diffusion(net,N,tagged=True)['D_tensor_m2_s']
                reduced=single_vacancy_relative_diffusion(shape,rates,spacing_A=2.)
                np.testing.assert_allclose(reduced['D_tracer_tensor_m2_s'],full,atol=1e-32,rtol=1e-10)
                self.assertLess(reduced['Poisson_residual_m_s'],1e-20)

    def test_ring_haven_factor_and_unit_scaling(self):
        for L in [3,4,8,16,32]:
            value=single_vacancy_relative_diffusion((L,1,1))
            self.assertAlmostEqual(value['Haven_ratio_by_axis'][0],1/(L-1),places=10)
        first=single_vacancy_relative_diffusion((4,4,4))
        scaled=single_vacancy_relative_diffusion((4,4,4),(3.,3.,3.),spacing_A=2.)
        np.testing.assert_allclose(scaled['D_tracer_tensor_m2_s'],first['D_tracer_tensor_m2_s']*12,atol=1e-33,rtol=1e-11)
        np.testing.assert_allclose(scaled['Haven_ratio_by_axis'],first['Haven_ratio_by_axis'],atol=1e-12,rtol=0)

    def test_cubic_symmetry_and_solver_failure_guards(self):
        value=single_vacancy_relative_diffusion((8,8,8))
        np.testing.assert_allclose(np.diag(value['D_tracer_tensor_m2_s']),np.diag(value['D_tracer_tensor_m2_s'])[0],atol=1e-33,rtol=1e-11)
        self.assertFalse(value['material_prediction'])
        for shape in [(2,3,3),(1,1,1),(100,100,100)]:
            with self.assertRaises(ValueError):single_vacancy_relative_diffusion(shape)


if __name__=='__main__':unittest.main()
