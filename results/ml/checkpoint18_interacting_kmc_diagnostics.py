"""Summarize the full fixed-horizon interacting cohort, retaining all cases."""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify,sha
from checkpoint18_interacting_kmc_validation import summarize


def main():
    verify();base='checkpoint18_interacting_kmc_extended';spec=json.loads((R/(base+'_specification.json')).read_text())
    path=R/(base+'_replicas.csv');data=pd.read_csv(path);unique=data.drop_duplicates(['case','seed'])
    expected={c['case']:c['replicas'] for c in spec['cases']};counts=unique.groupby('case').size().to_dict()
    if counts!=expected:raise ValueError('Interacting study incomplete, no final summary: '+str(counts))
    if data.groupby(['case','seed']).blocks.apply(lambda s:tuple(sorted(s))!=(20,100,500)).any():
        raise ValueError('Blocking views missing or duplicated')
    for name,digest in spec['code_sha256'].items():
        if sha(ROOT/name)!=digest:raise ValueError('Implementation differs from prespecified launch')
    summarize(path,R/(base+'_summary.csv'));diagnostics=pd.read_csv(R/(base+'_summary.csv'))
    refs=json.loads((R/(base+'_case_references.json')).read_text());complements=[]
    for J in [-1,1]:
        a=f'cubic3_ions2_J{J:+d}';b=f'cubic3_ions25_J{J:+d}'
        A=np.array(refs[a]['exact_charge_tensor_m2_s'])*2
        B=np.array(refs[b]['exact_charge_tensor_m2_s'])*25
        error=float(np.max(abs(A-B))/np.max(abs(A)))
        if error>1e-8:raise AssertionError('Exact ion/vacancy complementary-current normalization failed')
        complements.append(dict(pair_J_kBT=J,ion_count_A=2,ion_count_B=25,
            exact_current_tensor_relative_disagreement=error,
            equality='N_A*Dcharge_A=N_B*Dcharge_B for uniform-pair,zero-site-energy complementary ensembles; not tracer equality'))
    pd.DataFrame(complements).to_csv(R/'checkpoint18_interacting_particle_hole_reference_audit.csv',index=False)
    primary=diagnostics[diagnostics.blocks==100]
    summary=dict(status='complete',study_complete=True,synthetic_only=True,
        independent_seeds=len(unique),case_counts=counts,primary_blocks=100,
        total_unique_events=int(unique.events.sum()),simulation_wall_seconds_sum=float(unique.wall_seconds.sum()),
        primary_nonzero_axis_checks=len(primary),primary_CI_coverage_vs_finite_time=float(primary.finite_time_reference_in_CI.mean()),
        primary_CI_coverage_vs_asymptote=float(primary.asymptote_in_CI.mean()),
        primary_largest_absolute_relative_error_vs_finite_time=float(primary.relative_error_to_finite_time.abs().max()),
        primary_largest_absolute_relative_error_vs_asymptote=float(primary.relative_error_to_asymptote.abs().max()),
        primary_largest_exact_finite_time_bias_fraction=float(primary.finite_time_bias_fraction.abs().max()),
        primary_largest_absolute_z_score_vs_finite_time=float(primary.z_score_to_finite_time.abs().max()),
        primary_mean_maximum_site_residence_absolute_error=float(primary.mean_max_site_residence_absolute_error.max()),
        exact_particle_hole_current_checks=complements,sub_ULP_positive_waits_preserved=int(unique.sub_ULP_waits_preserved.sum()),
        configurations_per_case={case:r['configuration_states'] for case,r in refs.items()},
        raw_replicas_sha256=sha(path),specification_sha256=sha(R/(base+'_specification.json')),
        method='exact global-Hamiltonian canonical state rates, fixed physical horizon, independent equilibrium initial states, compensated SSA clock',
        confidence_scope='nominal95% independent-seed intervals across correlated diagnostics, not simultaneous coverage or selected favorable cases',
        real_material_targets_created=0,ML_fitting_executed=False,DFT_jobs_launched=False)
    (R/'checkpoint18_interacting_kmc_validation_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
