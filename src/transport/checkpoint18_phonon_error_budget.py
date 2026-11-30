"""Conditional classical prefactor bounds from independently bounded matrices.

Rayleigh/min-max eigenvalue ordering gives |delta lambda_i|<=||delta A||2
for real symmetric mass-weighted projected dynamical matrices. Applying this
to log products gives the interval below. This is a project derivation, not an
estimate of unknown force errors or proof of a material's harmonic accuracy.
Quantum-harmonic error propagation is deliberately not implemented here.
"""
import numpy as np
from scipy.constants import atomic_mass,elementary_charge

ANGULAR_SQUARED_CONVENTION='mass-weighted angular-frequency squared, s^-2'


def dynamical_operator_error_bound(Hessian_operator_error_eV_A2,masses_amu):
    """||M^-1/2 delta H M^-1/2|| <= ||delta H||/min(mass), in s^-2.

    The supplied Cartesian-Hessian bound must cover the intended numerical
    errors. A force-grid noise bound alone omits displacement truncation and
    does not become a total Hessian bound automatically. No material error
    bound is inferred from masses, EDIFF, optimizer residuals or this algebra.
    """
    if np.iscomplexobj(Hessian_operator_error_eV_A2) or not np.isscalar(Hessian_operator_error_eV_A2):
        raise ValueError('One real Cartesian-Hessian operator error bound required')
    epsilon=float(Hessian_operator_error_eV_A2);raw=np.asarray(masses_amu)
    if np.iscomplexobj(raw):raise ValueError('Real atomic masses required')
    masses=np.asarray(raw,float)
    if not np.isfinite(epsilon) or epsilon<0 or masses.ndim!=1 or not len(masses) or not np.isfinite(masses).all() or np.any(masses<=0):
        raise ValueError('Finite nonnegative Hessian bound and positive masses required')
    bound=epsilon/float(masses.min())*elementary_charge/(1e-20*atomic_mass)
    if not np.isfinite(bound):raise ValueError('Dynamical error bound exceeds representable range')
    return float(bound)


def classical_prefactor_log_interval(initial_angular_squared,saddle_angular_squared,
        initial_operator_error_s2,saddle_operator_error_s2,*,
        eigenvalue_convention,mode_space_and_projection_verified=False,
        total_operator_bounds_independently_verified=False,provenance=''):
    """Return a conditional interval for ln(Vineyard prefactor in s^-1).

    Supply eigenvalues AFTER the same justified physical zero-mode projection,
    for equal-dimensional IS/TS spaces. IS must be positive and TS must have
    exactly one negative eigenvalue. Independent TOTAL projected-matrix error
    bounds must keep every retained eigenvalue's sign fixed. No frequency
    threshold or deleted extra soft/imaginary mode is inferred here.

    nu*=sqrt(prod(lambda_IS)/prod(lambda_TS_positive))/(2*pi).
    The 2*pi belongs here because lambda=omega^2, not ordinary-frequency^2.
    """
    flags=[mode_space_and_projection_verified,total_operator_bounds_independently_verified]
    if any(not isinstance(v,(bool,np.bool_)) or not v for v in flags):
        raise ValueError('Explicit physical projection and independently supported total operator bounds required')
    if eigenvalue_convention!=ANGULAR_SQUARED_CONVENTION or not isinstance(provenance,str) or not provenance.strip():
        raise ValueError('Explicit angular-squared convention and bound provenance required')
    arrays=[]
    for values in [initial_angular_squared,saddle_angular_squared]:
        raw=np.asarray(values)
        if np.iscomplexobj(raw):raise ValueError('Real symmetric-matrix eigenvalues required')
        values=np.asarray(raw,float)
        if values.ndim!=1 or not len(values) or not np.isfinite(values).all():raise ValueError('Finite nonempty signed eigenvalue arrays required')
        arrays.append(np.sort(values))
    initial,saddle=arrays
    if len(initial)!=len(saddle) or np.any(initial<=0) or np.count_nonzero(saddle<0)!=1 or np.any(saddle==0):
        raise ValueError('Equal projected spaces, positive IS and exactly one unstable TS mode required')
    errors=[]
    for error in [initial_operator_error_s2,saddle_operator_error_s2]:
        if np.iscomplexobj(error) or not np.isscalar(error) or not np.isfinite(error) or error<0:
            raise ValueError('Finite nonnegative independently justified operator bounds required')
        errors.append(float(error))
    etaI,etaS=errors;stable=saddle[saddle>0]
    if initial.min()<=etaI or np.min(abs(saddle))<=etaS:
        raise ValueError('Uncertainty can change a retained mode sign; refine forces/displacements rather than deleting the mode')
    conversion=np.log(2*np.pi)
    nominal=.5*(np.log(initial).sum()-np.log(stable).sum())-conversion
    lower=.5*(np.log(initial-etaI).sum()-np.log(stable+etaS).sum())-conversion
    upper=.5*(np.log(initial+etaI).sum()-np.log(stable-etaS).sum())-conversion
    return dict(log_prefactor_nominal_s=float(nominal),log_prefactor_lower_s=float(lower),
        log_prefactor_upper_s=float(upper),maximum_absolute_log_prefactor_error=float(max(nominal-lower,upper-nominal)),
        initial_projected_modes=len(initial),saddle_stable_modes=len(stable),
        eigenvalue_convention=eigenvalue_convention,provenance=provenance,
        numerical_scope='conditional analytic perturbation bounds evaluated in floating point; not interval arithmetic',
        actual_material_bound_established_by_this_function=False,
        physical_saddle_or_harmonic_convergence_established=False,
        quantum_harmonic_error_bound=False,predictive_feature_eligible_for_same_target=False)
