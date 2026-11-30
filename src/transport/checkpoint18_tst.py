"""Explicit classical harmonic-TST conventions; no assumed material prefactors.

This is a new version. Checkpoint 17 functions remain frozen. Spectra must
describe the same atoms, masses, constraints and cell; convergence is a separate
scientific decision, never inferred merely from array dimensions.
"""
from dataclasses import dataclass
import numpy as np
from scipy.constants import Boltzmann, elementary_charge, Planck, speed_of_light, atomic_mass

KB_EV = Boltzmann/elementary_charge


def mass_weighted_modes(hessian_eV_A2, masses_amu):
    """Signed ordinary Hz and eigenvectors from a real Cartesian Hessian.

    H is d²E/dx² (not dF/dx). D=M^-1/2 H M^-1/2; eigenvalues are angular
    frequency squared after SI conversion. This helper is not a phonon solver
    and does not supply force constants or enforce an acoustic sum rule.
    """
    if np.iscomplexobj(hessian_eV_A2) or np.iscomplexobj(masses_amu):
        raise ValueError('Real Cartesian finite-cell Hessian and masses required; general complex-q dynamical matrices are unsupported')
    H = np.asarray(hessian_eV_A2, float); masses = np.asarray(masses_amu, float)
    if masses.ndim != 1 or not len(masses) or np.any(masses <= 0) or not np.isfinite(masses).all():
        raise ValueError('Positive finite atomic masses required')
    if H.shape != (3*len(masses), 3*len(masses)) or not np.isfinite(H).all():
        raise ValueError('Finite 3N-by-3N Cartesian Hessian required')
    if not np.allclose(H, H.T, atol=1e-10, rtol=1e-8):
        raise ValueError('Asymmetric Hessian: review force constants before diagonalization')
    inverse_sqrt = 1/np.sqrt(np.repeat(masses, 3))
    dynamical = H*inverse_sqrt[:, None]*inverse_sqrt[None, :]
    eigenvalues, eigenvectors = np.linalg.eigh(dynamical)
    angular_squared = eigenvalues*elementary_charge/(1e-20*atomic_mass)
    signed_hz = np.sign(angular_squared)*np.sqrt(abs(angular_squared))/(2*np.pi)
    return signed_hz, eigenvectors


def translation_subspace_overlap(eigenvectors, masses_amu):
    """Projection of each mass-weighted eigenmode onto rigid translations.

    Low frequency alone does not identify translation. For degenerate zero
    modes individual eigenvectors can rotate; inspect the whole subspace.
    Frozen-atom constraints break this free-cell translation argument.
    """
    masses = np.asarray(masses_amu, float); V = np.asarray(eigenvectors, float)
    if masses.ndim != 1 or not len(masses) or np.any(masses <= 0) or not np.isfinite(masses).all():
        raise ValueError('Positive finite masses required')
    if V.shape != (3*len(masses), 3*len(masses)) or not np.isfinite(V).all():
        raise ValueError('Full mass-weighted mode matrix required')
    if not np.allclose(V.T@V, np.eye(len(V)), atol=1e-8, rtol=0):
        raise ValueError('Mode vectors must be orthonormal in mass-weighted space')
    translations = np.zeros((len(V), 3))
    for axis in range(3):
        translations[axis::3, axis] = np.sqrt(masses/masses.sum())
    return np.sum((V.T@translations)**2, axis=1)


def finite_scalar(value, name):
    if np.ndim(value) != 0 or not np.isfinite(value):
        raise ValueError(name+' must be a finite scalar')
    return float(value)


def signed_frequency_hz(values, unit):
    scale = {'Hz': 1., 'THz': 1e12, 'cm-1': speed_of_light*100., 'rad/s': 1/(2*np.pi)}
    if unit not in scale:
        raise ValueError('Frequency unit must be explicit: Hz, THz, cm-1 or rad/s')
    if np.iscomplexobj(values):
        raise ValueError('Use explicitly audited signed real frequencies; do not silently discard imaginary ASE modes')
    f = np.asarray(values, float)
    if f.ndim != 1 or len(f) == 0 or not np.isfinite(f).all():
        raise ValueError('Finite nonempty one-dimensional signed frequencies required')
    return f*scale[unit]


@dataclass(frozen=True)
class HarmonicSpectrum:
    frequencies: tuple
    unit: str
    mode_space_id: str
    mass_weighted: bool
    excluded_modes: tuple = ()  # tuple of (mode index, physical reason)
    convergence_status: str = 'not established'
    q_mesh: tuple = (1, 1, 1)
    force_displacement_A: float = float('nan')

    def active(self):
        f = signed_frequency_hz(self.frequencies, self.unit)
        if tuple(self.q_mesh) != (1,1,1):
            raise NotImplementedError('This version accepts a full finite-supercell Gamma spectrum only; weighted general-q log determinants are not implemented')
        if not isinstance(self.mass_weighted,(bool,np.bool_)) or not self.mass_weighted or not isinstance(self.mode_space_id,str) or not self.mode_space_id.strip():
            raise ValueError('Mass weighting and atom/mass/constraint mode-space identity required')
        if any(not np.isscalar(i) or not np.isfinite(i) or int(i)!=i for i,reason in self.excluded_modes):
            raise ValueError('Excluded mode indices must be exact finite integers')
        indices = [int(i) for i, reason in self.excluded_modes]
        if len(set(indices)) != len(indices) or any(i < 0 or i >= len(f) for i in indices):
            raise ValueError('Invalid/duplicate excluded mode indices')
        if any(not isinstance(reason,str) or not reason.strip() for i, reason in self.excluded_modes):
            raise ValueError('Every excluded mode requires a physical reason')
        mask = np.ones(len(f), bool); mask[indices] = False
        # No numerical zero mode is silently removed. Explicit eigenvector
        # identification is required, particularly in frozen-atom calculations.
        return f[mask]


def compatible(initial, saddle):
    a, b = initial.active(), saddle.active()
    reasons_a = sorted(reason for i, reason in initial.excluded_modes)
    reasons_b = sorted(reason for i, reason in saddle.excluded_modes)
    if (initial.mode_space_id != saddle.mode_space_id or len(initial.frequencies) != len(saddle.frequencies)
            or reasons_a != reasons_b or initial.q_mesh != saddle.q_mesh):
        raise ValueError('Mismatched atom/mass/constraint, zero-mode or q-mesh definitions')
    return a, b


def log_vineyard_prefactor(initial, saddle, min_positive_hz=0.):
    """log(s^-1), product of ordinary frequencies; conversion handles 2*pi.

    min_positive_hz is an explicit numerical review threshold, not a claim of
    phonon convergence. Initial has no active unstable/zero modes; saddle has
    exactly one negative mode. Mode labels should be verified from eigenvectors.
    """
    threshold = finite_scalar(min_positive_hz, 'frequency review threshold')
    if threshold < 0:
        raise ValueError('Nonnegative frequency threshold required')
    a, b = compatible(initial, saddle)
    if np.any(a <= threshold) or np.sum(b < -threshold) != 1 or np.any(abs(b) <= threshold):
        raise ValueError('Stable minimum and exactly one saddle imaginary mode required; review soft modes explicitly')
    stable_b = b[b > threshold]
    if len(a) != len(stable_b)+1:
        raise ValueError('One reaction-coordinate mode must be removed at the saddle')
    return float(np.log(a).sum()-np.log(stable_b).sum())


def vineyard_prefactor(initial, saddle, min_positive_hz=0.):
    log_nu = log_vineyard_prefactor(initial, saddle, min_positive_hz)
    if log_nu > np.log(np.finfo(float).max) or log_nu < np.log(np.finfo(float).tiny):
        raise ValueError('Prefactor outside representable float range; retain logarithm')
    return float(np.exp(log_nu))


def log_rate(barrier_eV, temperature_K, log_prefactor_s):
    E = finite_scalar(barrier_eV, 'barrier'); T = finite_scalar(temperature_K, 'temperature')
    nu = finite_scalar(log_prefactor_s, 'log prefactor')
    if E < 0 or T <= 0:
        raise ValueError('Nonnegative barrier and positive temperature required')
    return nu-E/(KB_EV*T)


def rate_from_log(value):
    value = finite_scalar(value, 'log rate')
    if value < np.log(np.finfo(float).tiny) or value > np.log(np.finfo(float).max):
        raise ValueError('Rate outside representable range; rescale time explicitly, do not invent an absorbing state')
    return float(np.exp(value))


def barriers_from_kra(kra_eV, delta_E_eV):
    kra = finite_scalar(kra_eV, 'KRA'); delta = finite_scalar(delta_E_eV, 'endpoint difference')
    forward, reverse = kra+delta/2, kra-delta/2
    if min(forward, reverse) < -1e-12:
        raise ValueError('Saddle below endpoint: not an activated stable-basin pair')
    return max(0., forward), max(0., reverse)


def classical_vibrational_delta_G(initial, final, temperature_K):
    """Classical harmonic free-energy difference, excluding explicitly matched modes.

    Equal active mode counts cancel h/(kBT). This is not a quantum vibrational
    free energy and does not include configurational degeneracy.
    """
    a, b = compatible(initial, final)
    T = finite_scalar(temperature_K, 'temperature')
    if T <= 0 or len(a) != len(b) or np.any(a <= 0) or np.any(b <= 0):
        raise ValueError('Two stable compatible minima and positive T required')
    return float(KB_EV*T*(np.log(b).sum()-np.log(a).sum()))


def quantum_log_partition_stable(frequencies_hz,temperature_K):
    """log Q_vib for independent harmonic modes, including zero-point energy.

    Q=product exp(-h*nu/2kBT)/(1-exp(-h*nu/kBT)). Stable expm1 evaluation
    avoids overflow from directly computing sinh at low temperature.
    """
    T=finite_scalar(temperature_K,'temperature');f=np.asarray(frequencies_hz,float)
    if T<=0 or f.ndim!=1 or not np.isfinite(f).all() or np.any(f<=0):
        raise ValueError('Positive finite T and stable mode frequencies required')
    x=Planck*f/(Boltzmann*T)
    if not np.isfinite(x).all() or np.any(x<=0):raise ValueError('Mode/temperature ratio outside representable range')
    return float(np.sum(-x/2-np.log(-np.expm1(-x))))


def quantum_harmonic_log_rate(barrier_eV,temperature_K,initial,saddle,transmission=1.):
    """Quantum harmonic TST, without tunneling or anharmonic corrections.

    k=kappa*(kBT/h)*exp(-DeltaE_electronic/kBT)*Q_TS_stable/Q_IS.
    Do not add zero-point energy to barrier_eV again: Q already includes it.
    Full finite-supercell spectra and explicit matched excluded modes required.
    Classical high-T limit is exactly the ordinary-Hz Vineyard expression.
    """
    E=finite_scalar(barrier_eV,'electronic barrier');T=finite_scalar(temperature_K,'temperature')
    kappa=finite_scalar(transmission,'recrossing transmission')
    if E<0 or T<=0 or not 0<kappa<=1:raise ValueError('Nonnegative barrier, positive T and 0<kappa<=1 required')
    a,b=compatible(initial,saddle)
    log_vineyard_prefactor(initial,saddle)  # verify the single unstable mode
    return float(np.log(kappa)+np.log(Boltzmann*T/Planck)-E/(KB_EV*T)
        +quantum_log_partition_stable(b[b>0],T)-quantum_log_partition_stable(a,T))


def quantum_vibrational_delta_G(initial,final,temperature_K):
    a,b=compatible(initial,final);T=finite_scalar(temperature_K,'temperature')
    if T<=0 or len(a)!=len(b) or np.any(a<=0) or np.any(b<=0):
        raise ValueError('Compatible stable minima and positive temperature required')
    return float(-KB_EV*T*(quantum_log_partition_stable(b,T)-quantum_log_partition_stable(a,T)))


def detailed_balance_residual(log_forward, log_reverse, delta_G_micro_eV, temperature_K,
                              degeneracy_initial=1, degeneracy_final=1):
    """Log residual for microstates or correctly lumped state classes.

    For classes, G_class=G_micro-kBT*log(g). g is NOT an extra multiplier
    applied to each explicit microscopic edge. Count the actual outgoing edges
    once, then verify class multiplicities with check_lumped_multiplicities.
    """
    kf, kr, dG, T = [finite_scalar(v, n) for v, n in zip(
        [log_forward, log_reverse, delta_G_micro_eV, temperature_K],
        ['forward log rate', 'reverse log rate', 'free-energy difference', 'temperature'])]
    gi = finite_scalar(degeneracy_initial, 'initial degeneracy'); gj = finite_scalar(degeneracy_final, 'final degeneracy')
    if T <= 0 or min(gi, gj) <= 0:
        raise ValueError('Positive temperature and degeneracies required')
    return float(kf-kr+dG/(KB_EV*T)-np.log(gj/gi))


def check_lumped_multiplicities(g_initial, g_final, outgoing_initial, outgoing_final):
    """Undirected-edge reciprocity g_i*m_ij=g_j*m_ji; lumpability also needed.

    The caller must independently establish that states within each class have
    identical rates toward each other class. Degeneracy alone does not prove it.
    """
    values = [finite_scalar(v, 'multiplicity') for v in [g_initial, g_final, outgoing_initial, outgoing_final]]
    if any(v <= 0 or v != round(v) for v in values):
        raise ValueError('Positive integer state/path multiplicities required')
    if values[0]*values[2] != values[1]*values[3]:
        raise ValueError('Coarse state/path multiplicities violate edge reciprocity')
    return True


def mode_convergence_review(initial, saddle):
    """Metadata checks only. Never promotes a single Gamma calculation to converged."""
    compatible(initial, saddle)
    return {'frequency_convention': 'ordinary Hz after explicit conversion; no extra 2*pi',
            'mass_weighted': initial.mass_weighted and saddle.mass_weighted,
            'q_mesh': initial.q_mesh, 'supercell_and_frequency_convergence_accepted':
            initial.convergence_status == saddle.convergence_status == 'independently demonstrated',
            'remaining_evidence': 'eigenvectors, displacement-size, supercell and q-mesh convergence; residual-force/imaginary-mode review'}
