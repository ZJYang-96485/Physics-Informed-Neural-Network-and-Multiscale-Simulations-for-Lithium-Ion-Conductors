import unittest,numpy as np
from src.transport.kmc import block_diffusion
from src.transport.mobility_physics import validate_diffusion_tensor
class TestDiffusion(unittest.TestCase):
    def test_collective_tracer_distinct(self):
        # Two opposite ions move, so tracer nonzero and net charge displacement zero.
        r=np.zeros((5,2,3)); r[:,0,0]=np.arange(5); r[:,1,0]=-np.arange(5)
        result=block_diffusion({'times_s':np.arange(5.),'unwrapped_m':r},blocks=2)
        self.assertGreater(result['D_tracer_tensor_m2_s'][0,0],0)
        self.assertEqual(result['D_charge_tensor_m2_s'][0,0],0)
    def test_symmetry_psd(self):
        a=np.array([[2,1,0],[1,2,0],[0,0,1]])*1e-12; validate_diffusion_tensor(a)
        with self.assertRaises(ValueError): validate_diffusion_tensor(np.diag([-1,1,1])*1e-12)
