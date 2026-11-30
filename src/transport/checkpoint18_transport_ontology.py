"""Explicit transport quantities, units and conversion eligibility for CP18."""
from dataclasses import dataclass
import numpy as np
from scipy.constants import Boltzmann,elementary_charge


def nonnegative_tensor(value):
    raw=np.asarray(value)
    if np.iscomplexobj(raw):raise ValueError('Complex transport tensors are not physical real diffusion inputs')
    D=np.asarray(raw,float)
    if D.shape!=(3,3) or not np.isfinite(D).all():raise ValueError('Finite 3x3 tensor required')
    scale=max(float(abs(D).max()),np.finfo(float).tiny)
    if np.max(abs(D-D.T))>1e-12*scale:raise ValueError('Diffusion tensor must be symmetric')
    if np.linalg.eigvalsh(D).min() < -1e-12*scale:raise ValueError('Diffusion tensor must be positive semidefinite; do not silently project it')
    return D


def charge_diffusion_to_mobility(D_charge_m2_s,temperature_K,charge_number=1):
    """Effective per-modeled-ion charge mobility tensor, cm²/(V s)."""
    D=nonnegative_tensor(D_charge_m2_s)
    if not np.isfinite(temperature_K) or temperature_K<=0 or not np.isfinite(charge_number) or charge_number==0:
        raise ValueError('Positive finite temperature and nonzero charge number required')
    return abs(charge_number)*elementary_charge/(Boltzmann*temperature_K)*D*1e4


def scalarize_full_space(mobility_cm2_Vs):
    """3D orientation average; preserve blocked directions as zero eigenvalues."""
    tensor=nonnegative_tensor(mobility_cm2_Vs)
    scalar=float(np.trace(tensor)/3)
    return {'mobility_cm2_Vs':scalar,'log10_mobility_cm2_Vs':float(np.log10(scalar)) if scalar>0 else None,
        'scalarization':'trace(mu)/3 over full Cartesian space; directional tensor retained',
        'zero_status':'positive' if scalar>0 else 'zero/blocked; no arbitrary logarithm floor'}


@dataclass(frozen=True)
class ConversionEvidence:
    phase_and_composition_match:bool
    SOC_match:bool
    temperature_match:bool
    quantity_definition_verified:bool
    carrier_basis_match:bool
    source_reference:str
    thermodynamic_factor:float|None=None
    thermodynamic_factor_definition:str=''
    haven_ratio:float|None=None
    electronic_ambipolar_conditions_verified:bool=False

    def common(self):
        flags=[self.phase_and_composition_match,self.SOC_match,self.temperature_match,
               self.quantity_definition_verified,self.carrier_basis_match]
        return (_verified_flags(*flags) and isinstance(self.source_reference,str)
                and bool(self.source_reference.strip()))


def _verified_flags(*values):
    """CSV strings, integers and NaN cannot substitute for scientific approval."""
    return all(isinstance(x,(bool,np.bool_)) and bool(x) for x in values)


def tracer_to_charge(D_tracer,evidence):
    if not evidence.common() or evidence.haven_ratio is None or not np.isfinite(evidence.haven_ratio) or evidence.haven_ratio<=0:
        raise ValueError('Matched phase/SOC/T/carrier convention and independently supported Haven ratio required')
    if not np.isfinite(D_tracer) or D_tracer<0:raise ValueError('Finite nonnegative tracer D required')
    return D_tracer/evidence.haven_ratio


def chemical_to_charge(D_chemical,evidence):
    """Allowed only when a specific D_chem=Theta*D_charge relation is justified.

    Theta must be defined in the same concentration/carrier convention. A
    thermodynamic factor alone does not establish ambipolar/electronic transport
    conditions or single-phase, Fickian validity of a GITT analysis.
    """
    theta=evidence.thermodynamic_factor
    if (not evidence.common() or theta is None or not np.isfinite(theta) or theta<=0
            or not evidence.thermodynamic_factor_definition or not _verified_flags(evidence.electronic_ambipolar_conditions_verified)):
        raise ValueError('Matched quantity convention, positive verified thermodynamic factor and electronic/ambipolar conditions required')
    if not np.isfinite(D_chemical) or D_chemical<0:raise ValueError('Finite nonnegative chemical D required')
    return D_chemical/theta


def ionic_conductivity_to_mobility(sigma_ionic_S_cm,carrier_density_cm3,evidence,charge_number=1):
    if not evidence.common():raise ValueError('Phase/SOC/T and conductivity/carrier definitions must match')
    if (not np.isfinite(sigma_ionic_S_cm) or sigma_ionic_S_cm<0 or not np.isfinite(carrier_density_cm3)
            or carrier_density_cm3<=0 or not np.isfinite(charge_number) or charge_number==0):
        raise ValueError('Finite ionic conductivity and explicit positive density in matching carrier basis required')
    return sigma_ionic_S_cm/(carrier_density_cm3*abs(charge_number)*elementary_charge)


def ideal_lattice_gas_thermodynamic_factor(occupancy):
    """Synthetic thermodynamic-limit example: mu=mu0+kBT ln[x/(1-x)]."""
    if not np.isfinite(occupancy) or not 0<occupancy<1:raise ValueError('Occupancy must lie strictly between zero and one')
    return 1/(1-occupancy)


def rebase_equivalent_carrier_mobility(mobility_cm2_Vs,from_density_cm3,to_density_cm3,
                                      shared_current_verified=False,
                                      same_phase_SOC_temperature_verified=False):
    """Change the normalization of ONE proven monovalent transport current.

    sigma=n*e*mu is invariant. For vacancy and ion descriptions of an exact
    fixed-site exclusion process, sum(dr_ions)=-sum(dr_vacancies), and therefore
    n_ion*Dcharge_ion=n_vacancy*Dcharge_vacancy. This does not turn a tracer
    vacancy diffusivity into collective diffusivity, infer defect densities,
    separate electronic current, or establish that experimental vacancy and
    ion descriptions share the same current. Those are external evidence.
    """
    if not _verified_flags(shared_current_verified,same_phase_SOC_temperature_verified):
        raise ValueError('Proven identical monovalent current and matched phase/SOC/T required')
    values=np.asarray([mobility_cm2_Vs,from_density_cm3,to_density_cm3],float)
    if not np.isfinite(values).all() or mobility_cm2_Vs<0 or min(from_density_cm3,to_density_cm3)<=0:
        raise ValueError('Finite nonnegative mobility and two independently known positive densities required')
    result=float(mobility_cm2_Vs*from_density_cm3/to_density_cm3)
    if not np.isfinite(result):raise ValueError('Carrier normalization outside representable range')
    return result
