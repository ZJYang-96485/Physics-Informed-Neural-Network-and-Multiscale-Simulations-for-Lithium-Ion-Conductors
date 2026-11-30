"""Classical harmonic TST [Vineyard1957; Koettgen2017]. Frequencies explicit."""
import numpy as np
from scipy.constants import Boltzmann, elementary_charge, Planck, speed_of_light

KB_EV = Boltzmann / elementary_charge

def rate(barrier_eV, temperature_K, prefactor_s):
    if temperature_K <= 0 or prefactor_s <= 0 or barrier_eV < 0:
        raise ValueError('Positive T/prefactor and nonnegative barrier required')
    return float(prefactor_s * np.exp(-barrier_eV / (KB_EV * temperature_K)))

def frequency_hz(values, unit='THz'):
    scale = {'Hz': 1., 'THz': 1e12, 'cm-1': speed_of_light * 100., 'rad/s': 1/(2*np.pi)}
    if unit not in scale:
        raise ValueError('Unknown frequency unit')
    return np.asarray(values, float) * scale[unit]

def vineyard_prefactor(initial, saddle, unit='THz', zero_tolerance=1e-10):
    """Signed frequencies: exactly one saddle imaginary mode, matching zero modes.

    Product of cyclic frequencies has NO 1/(2*pi). For angular frequencies the
    conversion supplies exactly that factor. Negative initial modes are invalid.
    Nonreaction zero modes must be explicitly matched before exclusion.
    """
    initial, saddle = np.asarray(initial, float), np.asarray(saddle, float)
    if initial.size != saddle.size or np.any(initial < -zero_tolerance):
        raise ValueError('Equal mode counts and stable initial state required')
    if np.sum(saddle < -zero_tolerance) != 1:
        raise ValueError('Exactly one unstable saddle reaction mode required')
    if np.sum(abs(initial) <= zero_tolerance) != np.sum(abs(saddle) <= zero_tolerance):
        raise ValueError('Unmatched translational/zero modes')
    a = frequency_hz(initial[initial > zero_tolerance], unit)
    b = frequency_hz(saddle[saddle > zero_tolerance], unit)
    if len(a) != len(b) + 1:
        raise ValueError('One extra stable initial mode required')
    return float(np.exp(np.log(a).sum() - np.log(b).sum()))

def free_energy_rate(delta_G_eV, temperature_K, transmission=1.):
    """kappa kBT/h exp(-DeltaG/kBT); vibrational entropy already in DeltaG."""
    if temperature_K <= 0 or not 0 < transmission <= 1:
        raise ValueError('Invalid T or transmission coefficient')
    return float(transmission * Boltzmann*temperature_K/Planck * np.exp(-delta_G_eV/(KB_EV*temperature_K)))
