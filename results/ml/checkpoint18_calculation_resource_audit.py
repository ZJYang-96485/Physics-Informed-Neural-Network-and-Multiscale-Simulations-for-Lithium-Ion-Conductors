"""Account for proposed force evaluations, without timing or job estimates.

Counts are conditional on the manifest's unapproved state/saddle equivalences.
They are unreduced central finite differences, not completed calculations,
SCF iterations, GPU-hours, independent labels or a guaranteed final budget.
"""
import json,sys
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha


def main():
    verify();source=R/'checkpoint18_calculation_manifest.csv';frame=pd.read_csv(source)
    Hessians=frame[frame.calculation_kind.isin(['initial_state_full_hessian','transition_state_full_hessian'])].copy()
    if not Hessians.launch_status.eq('not launched').all():raise AssertionError('Preparation accounting cannot claim executed jobs')
    rows=[]
    for mid,group in Hessians.groupby('material_id',sort=False):
        if group.atom_count.nunique()!=1:raise AssertionError('Account separately for different physical cell sizes')
        N=int(group.atom_count.iloc[0]);per_size=6*N
        if not group.force_evaluations_per_displacement_size_unreduced.eq(per_size).all():
            raise AssertionError('Manifest central-difference count differs from full Cartesian grid')
        if not group.initial_two_step_force_evaluations_unreduced.eq(2*per_size).all():
            raise AssertionError('Two-displacement-size count differs')
        nIS=int(group.calculation_kind.eq('initial_state_full_hessian').sum())
        nTS=int(group.calculation_kind.eq('transition_state_full_hessian').sum())
        rows.append(dict(material_id=mid,atom_count=N,
            conditional_initial_state_Hessians=nIS,conditional_saddle_Hessians=nTS,
            conditional_total_Hessians=len(group),displacement_sizes=2,
            unreduced_displaced_force_evaluations_per_size_per_Hessian=per_size,
            conditional_full_manifest_displaced_force_evaluations=2*per_size*len(group),
            one_IS_plus_one_TS_reference_displaced_force_evaluations=4*per_size,
            completed_displaced_force_evaluations=0,
            state_or_spectrum_reuse_approved=False,hardware_hours_estimate=None,
            exclusions='reference forces; endpoint relaxations; NEB/refinement iterations; electronic and cell convergence; failures/restarts; additional basins/mechanisms',
            count_scope='conditional manifest floor assuming its state/saddle equivalences are later accepted; no symmetry/force reuse reduction',
            calculation_ids=';'.join(group.calculation_id)))
    output=pd.DataFrame(rows);output.to_csv(R/'checkpoint18_calculation_resource_accounting.csv',index=False)
    summary=dict(status='preparation_counts_only',materials=len(output),
        conditional_Hessian_requests=len(Hessians),
        conditional_displaced_force_evaluations=int(output.conditional_full_manifest_displaced_force_evaluations.sum()),
        completed_DFT_jobs=0,completed_displaced_force_evaluations=0,
        hardware_timing_available=False,force_evaluations_are_not_SCF_iterations=True,
        scientific_equivalence_and_spectrum_reuse_approved=False,
        source_manifest_sha256=sha(source),script_sha256=sha(Path(__file__)),
        warning='These are conditional unreduced force-grid counts, not an approved computational budget or number of independent mobility labels')
    (R/'checkpoint18_calculation_resource_summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    verify();print(output[['material_id','conditional_total_Hessians','conditional_full_manifest_displaced_force_evaluations']].to_string(index=False))


if __name__=='__main__':main()
