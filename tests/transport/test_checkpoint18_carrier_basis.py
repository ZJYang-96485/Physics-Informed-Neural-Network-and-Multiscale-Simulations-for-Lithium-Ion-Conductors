import unittest
import numpy as np
from scipy.constants import elementary_charge,Boltzmann
from src.transport.checkpoint18_transport_ontology import rebase_equivalent_carrier_mobility,charge_diffusion_to_mobility


class CarrierNormalization(unittest.TestCase):
    def test_one_vacancy_and_all_ion_currents_give_same_conductivity(self):
        N=31;volume_cm3=1e-21;T=300.;Dvac=1e-12
        muvac=charge_diffusion_to_mobility(np.eye(3)*Dvac,T)[0,0]
        muion=rebase_equivalent_carrier_mobility(muvac,1/volume_cm3,N/volume_cm3,True,True)
        direct=charge_diffusion_to_mobility(np.eye(3)*Dvac/N,T)[0,0]
        self.assertAlmostEqual(muion/direct,1.,places=13)
        self.assertAlmostEqual((N/volume_cm3*elementary_charge*muion)/(1/volume_cm3*elementary_charge*muvac),1.,places=13)
        self.assertAlmostEqual(muvac/muion,31.,places=12)

    def test_no_conversion_from_guessed_carrier_basis(self):
        for kwargs in [dict(),dict(shared_current_verified=True),dict(same_phase_SOC_temperature_verified=True)]:
            with self.assertRaises(ValueError):rebase_equivalent_carrier_mobility(1e-8,1e19,1e22,**kwargs)
        with self.assertRaises(ValueError):rebase_equivalent_carrier_mobility(1e-8,0.,1e22,True,True)


if __name__=='__main__':unittest.main()
