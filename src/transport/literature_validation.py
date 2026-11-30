"""Conversion eligibility keeps tracer, chemical, and charge transport distinct."""
from scipy.constants import elementary_charge

def conductivity_to_mobility(sigma_S_cm, carrier_density_cm3, charge_number=1):
    if sigma_S_cm <= 0 or carrier_density_cm3 <= 0 or charge_number == 0:
        raise ValueError('Positive conductivity and explicit carrier density required')
    return sigma_S_cm/(carrier_density_cm3*abs(charge_number)*elementary_charge)

def tracer_to_charge(D_tracer, haven):
    if haven is None or haven <= 0: raise ValueError('Verified Haven ratio required')
    return D_tracer/haven

def chemical_to_charge(D_chem, thermodynamic_factor):
    if thermodynamic_factor is None or thermodynamic_factor <= 0:
        raise ValueError('Verified thermodynamic factor and compatible transport convention required')
    return D_chem/thermodynamic_factor
