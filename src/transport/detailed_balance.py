"""KRA is symmetric; direction barriers depend on endpoint free energies."""
import numpy as np
from .transition_state_theory import KB_EV

def barriers_from_kra(kra_eV, final_minus_initial_eV):
    forward = kra_eV + final_minus_initial_eV/2
    reverse = kra_eV - final_minus_initial_eV/2
    if min(forward, reverse) < 0:
        raise ValueError('Negative directional barrier: inspect saddle convention')
    return forward, reverse

def kra_from_energies(initial, final, saddle):
    if saddle < max(initial, final):
        raise ValueError('Saddle below an endpoint')
    return saddle - (initial + final)/2

def detailed_balance_error(forward_rate, reverse_rate, delta_G_eV, T):
    if min(forward_rate, reverse_rate, T) <= 0:
        raise ValueError('Positive rates/T required')
    return float(np.log(forward_rate/reverse_rate) + delta_G_eV/(KB_EV*T))

def assert_detailed_balance(forward_rate, reverse_rate, delta_G_eV, T, atol=1e-9):
    if abs(detailed_balance_error(forward_rate, reverse_rate, delta_G_eV, T)) > atol:
        raise ValueError('Detailed balance violated: prefactors/free energies inconsistent')
