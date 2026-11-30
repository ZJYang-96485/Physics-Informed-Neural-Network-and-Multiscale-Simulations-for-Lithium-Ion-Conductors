"""Protocol and label gates. Missing values never imply calculation completion."""
import numpy as np
REQUIRED_PROTOCOL = ['xc','hubbard_u','pseudopotential','cutoff_eV','kpoint_mesh',
                     'magnetic_configuration','supercell','relaxation_convergence',
                     'neb_settings','phonon_settings','force_convergence','calculation_version']

def validate_protocol_cohort(frame):
    if frame.empty or 'protocol_id' not in frame or frame.protocol_id.isna().any() or frame.protocol_id.nunique()!=1:
        raise ValueError('One explicitly identified DFT protocol cohort required')
    if 'fidelity' not in frame or not frame.fidelity.eq('DFT').all():
        raise ValueError('Primary cohort must contain only DFT records')
    return True

def target_gate(frame, minimum_families=10):
    required=['log10_mu_charge_cm2_Vs','structural_family','protocol_id','fidelity',
              'network_complete','attempt_frequency_verified','kmc_converged','phase_verified',
              'structural_family_verified','protocol_verified','detailed_balance_verified','physical_tests_passed']
    missing=[c for c in required if c not in frame]
    if missing: return False, 'Missing target/provenance fields: '+', '.join(missing)
    if frame.empty: return False, 'No verified collective mobility labels available'
    if frame[required].isna().any().any(): return False, 'Incomplete target/provenance values'
    if not np.isfinite(frame.log10_mu_charge_cm2_Vs.to_numpy(float)).all(): return False, 'Nonfinite mobility target'
    if 'temperature_K' not in frame or not np.isfinite(frame.temperature_K.to_numpy(float)).all() or (frame.temperature_K<=0).any():
        return False, 'Explicit positive temperature required'
    if 'soc' not in frame or not np.isfinite(frame.soc.to_numpy(float)).all(): return False, 'Explicit normalized SOC required'
    for c in ['network_complete','attempt_frequency_verified','kmc_converged','phase_verified',
              'structural_family_verified','protocol_verified','detailed_balance_verified','physical_tests_passed']:
        if not frame[c].eq(True).all(): return False, 'Gate failed: '+c
    try: validate_protocol_cohort(frame)
    except ValueError as e: return False, str(e)
    if frame.structural_family.nunique()<minimum_families:
        return False, f'Fewer than {minimum_families} independent verified structural families'
    return True, 'Exploratory fixed-configuration grouped modeling permitted'
