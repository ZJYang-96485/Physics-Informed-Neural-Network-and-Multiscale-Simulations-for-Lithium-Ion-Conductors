"""Demonstrate conditional spectral bounds; retain missing material inputs."""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify,sha
from src.transport.checkpoint18_phonon_error_budget import classical_prefactor_log_interval,ANGULAR_SQUARED_CONVENTION


def main():
    verify();scale=(2*np.pi*1e12)**2
    example=classical_prefactor_log_interval(np.array([4.,9.,16.])*scale,
        np.array([-1.,2.25,6.25])*scale,.2*scale,.1*scale,
        eigenvalue_convention=ANGULAR_SQUARED_CONVENTION,
        mode_space_and_projection_verified=True,total_operator_bounds_independently_verified=True,
        provenance='hypothetical supplied projected-matrix operator bounds; synthetic algebra only')
    path=R/'checkpoint18_calculation_manifest.csv';calcs=pd.read_csv(path)
    Hessians=calcs[calcs.calculation_kind.isin(['initial_state_full_hessian','transition_state_full_hessian'])]
    if not Hessians.force_component_error_bound_eV_A.isna().all():
        raise ValueError('New physical error evidence exists; review before reusing all-missing readiness classification')
    rows=[]
    for row in Hessians.itertuples():
        rows.append(dict(material_id=row.material_id,calculation_id=row.calculation_id,
            calculation_kind=row.calculation_kind,atom_count=int(row.atom_count),
            accepted_mode_spectrum_available=False,physical_zero_projection_verified=False,
            total_projected_operator_error_bound_available=False,
            numerical_force_component_error_bound_eV_A=np.nan,
            total_projected_operator_error_bound_s2=np.nan,
            material_prefactor_interval_available=False,
            reason='accepted displaced forces, branch/projection and total matrix-error convergence evidence missing; residual force or EDIFF is not an error bound'))
    pd.DataFrame(rows).to_csv(R/'checkpoint18_phonon_error_readiness.csv',index=False)
    files=['src/transport/checkpoint18_phonon_error_budget.py','results/ml/checkpoint18_phonon_error_readiness.py']
    record=dict(status='conditional_classical_budget_prepared',synthetic_demonstration=example,
        synthetic_only=True,conditional_Hessian_requests=len(rows),
        accepted_material_spectral_intervals=0,material_mobility_labels_created=0,
        physical_matrix_error_bounds_inferred=0,quantum_error_budget_implemented=False,
        source_calculation_manifest_sha256=sha(path),
        code_sha256={name:sha(ROOT/name) for name in files},
        caution='force-noise-only bound excludes displacement truncation; a supplied total bound and physical projection must be independently justified; no actual uncertainty number assigned')
    (R/'checkpoint18_phonon_error_summary.json').write_text(json.dumps(record,indent=2,allow_nan=False)+'\n')
    verify();print('Conditional spectral bounds demonstrated;21material Hessian requests remain without accepted spectra/error bounds')


if __name__=='__main__':main()
