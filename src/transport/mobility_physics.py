"""Collective diffusion and SI conversions [Carvalho2022 Eqs. 1-4]."""
import numpy as np
from scipy.constants import elementary_charge, Boltzmann

def validate_diffusion_tensor(tensor):
    tensor = np.asarray(tensor,float)
    if tensor.shape != (3,3) or not np.isfinite(tensor).all():
        raise ValueError('Finite 3x3 tensor required')
    if not np.allclose(tensor,tensor.T,rtol=1e-9,atol=1e-30):
        raise ValueError('Diffusion tensor must be symmetric')
    if np.linalg.eigvalsh(tensor).min() < -1e-10*max(np.linalg.norm(tensor),1e-30):
        raise ValueError('Diffusion tensor is not positive semidefinite')
    return tensor

def mobility_tensor_cm2_Vs(D_m2_s, temperature_K, charge_number=1):
    if temperature_K <= 0 or charge_number == 0:
        raise ValueError('Positive temperature and nonzero formal carrier charge required')
    return validate_diffusion_tensor(D_m2_s)*abs(charge_number)*elementary_charge/(Boltzmann*temperature_K)*1e4

def conductivity_S_cm(mu_cm2_Vs, number_density_cm3, charge_number=1):
    if number_density_cm3 <= 0:
        raise ValueError('Explicit positive carrier density required')
    return np.asarray(mu_cm2_Vs)*number_density_cm3*abs(charge_number)*elementary_charge

def isotropic(tensor):
    return float(np.trace(np.asarray(tensor))/3)

def haven_ratio(D_tracer, D_charge):
    if D_charge <= 0 or D_tracer < 0:
        raise ValueError('Invalid diffusion coefficients')
    return D_tracer/D_charge
