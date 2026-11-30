"""Post-process the complete fresh v2 trapping study; no new stochastic runs."""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t as student_t

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify,sha
from checkpoint18_heterogeneous_kmc_validation import prepare_case
from src.transport.checkpoint18_kmc import ExplicitNetwork
from src.transport.checkpoint18_reversible_moments import reversible_finite_time


def main():
    verify();base='checkpoint18_heterogeneous_kmc_clock_v2'
    specification=json.loads((R/(base+'_specification.json')).read_text());data=pd.read_csv(R/(base+'_replicas.csv'))
    unique=data.drop_duplicates(['case','seed']);expected={c['case']:c['replicas'] for c in specification['cases']}
    actual=unique.groupby('case').size().to_dict()
    if actual!=expected:raise ValueError('Study incomplete; do not claim final diagnostics: '+str(actual))
    for name,digest in specification['code_sha256'].items():
        if sha(ROOT/name)!=digest:raise ValueError('Study implementation no longer matches launch hashes')
    if data.groupby(['case','seed']).blocks.apply(lambda s:tuple(sorted(s))!=(5,20,100,500)).any():
        raise ValueError('Prespecified blocking views missing or duplicated')
    rows=[];residence=[]
    for c in specification['cases']:
        network,pi,horizon,gap,exact=prepare_case(tuple(c['shape']),c['depth_kBT'],c['expected_events'])
        # Vacancy moves opposite the modeled ion; square collective current is
        # identical, while the charge normalization remains the number of ions.
        vacancy=ExplicitNetwork(network.fractional_sites,network.cell_A,tuple(e.reverse() for e in network.edges),
            network.rates_s.copy(),'synthetic one-vacancy current graph; no material rates').validate()
        blocks=np.array([5,20,100,500]);moments=reversible_finite_time(vacancy,pi,horizon/blocks,normalization_count=len(pi)-1)
        if not np.allclose(moments['asymptotic_D_tensor_m2_s'],exact['D_tensor_m2_s'],rtol=1e-8,atol=1e-32):
            raise AssertionError('Independent finite-state current constructions disagree')
        g=unique[unique.case==c['case']];n=len(g);critical=student_t.ppf(.975,n-1)
        mean=float(g.measured_trap_residence.mean());se=float(g.measured_trap_residence.std(ddof=1)/np.sqrt(n))
        residence.append(dict(case=c['case'],independent_seeds=n,exact_probability=pi[0],measured_mean=mean,
            measured_SE=se,lower95=mean-critical*se,upper95=mean+critical*se,
            exact_inside_CI=bool(mean-critical*se<=pi[0]<=mean+critical*se),absolute_error=mean-pi[0],synthetic_only=True))
        for index,b in enumerate(blocks):
            group=data[(data.case==c['case'])&(data.blocks==b)]
            for a in range(3):
                Dinf=float(exact['D_tensor_m2_s'][a,a])
                if Dinf<=0:continue
                finite=float(moments['finite_time_D_tensors_m2_s'][index,a,a])
                values=group[f'charge_{a}{a}'];mean=float(values.mean());se=float(values.std(ddof=1)/np.sqrt(n))
                rows.append(dict(case=c['case'],blocks=int(b),axis='xyz'[a],independent_seeds=n,
                    charge_mean_m2_s=mean,charge_SE_m2_s=se,lower95_m2_s=mean-critical*se,upper95_m2_s=mean+critical*se,
                    exact_asymptotic_m2_s=Dinf,exact_finite_time_m2_s=finite,
                    finite_time_bias_fraction=finite/Dinf-1,relative_error_to_asymptote=mean/Dinf-1,
                    relative_error_to_finite_time=mean/finite-1,
                    z_score_to_finite_time=(mean-finite)/se if se else np.nan,
                    asymptote_inside_CI=bool(mean-critical*se<=Dinf<=mean+critical*se),
                    finite_time_reference_inside_CI=bool(mean-critical*se<=finite<=mean+critical*se),
                    uncorrelated_jump_ratio_to_asymptote=float(moments['uncorrelated_jump_D_tensor_m2_s'][a,a]/Dinf),
                    block_duration_in_relaxation_times=horizon/b*gap,synthetic_only=True))
    frame=pd.DataFrame(rows);frame.to_csv(R/'checkpoint18_heterogeneous_kmc_validation_diagnostics.csv',index=False)
    pd.DataFrame(residence).to_csv(R/'checkpoint18_heterogeneous_KMC_residence_validation.csv',index=False)
    primary=frame[frame.blocks==100]
    summary=dict(status='complete',study_complete=True,clock_version='CP18_compensated_binary64_pair_v2',
        independent_seeds=len(unique),case_counts=actual,total_unique_events=int(unique.events.sum()),
        total_simulation_wall_seconds=float(unique.wall_seconds.sum()),primary_blocks=100,
        primary_nonzero_axis_checks=len(primary),primary_CI_coverage_vs_finite_time=float(primary.finite_time_reference_inside_CI.mean()),
        primary_CI_coverage_vs_asymptote=float(primary.asymptote_inside_CI.mean()),
        primary_maximum_absolute_relative_error_to_finite_time=float(primary.relative_error_to_finite_time.abs().max()),
        primary_maximum_exact_finite_time_bias_fraction=float(primary.finite_time_bias_fraction.abs().max()),
        primary_maximum_absolute_z_score_to_finite_time=float(primary.z_score_to_finite_time.abs().max()),
        maximum_uncorrelated_jump_ratio_to_asymptote=float(primary.uncorrelated_jump_ratio_to_asymptote.max()),
        sub_ULP_positive_waits_preserved=int(unique.sub_ULP_waits_preserved.sum()),
        independent_residence_checks=len(residence),residence_CI_coverage=float(np.mean([r['exact_inside_CI'] for r in residence])),
        maximum_absolute_mean_trap_residence_error=float(max(abs(r['absolute_error']) for r in residence)),
        raw_replicas_sha256=sha(R/(base+'_replicas.csv')),launch_specification_sha256=sha(R/(base+'_specification.json')),
        original_v1_partial_study='preserved53 completed seeds; not pooled with this fresh192-seed cohort',
        original_failed_seed_reproduction='separate engineering check; not counted as a fresh independent sample',
        CI_caveat='nominal95% intervals across correlated diagnostics, not simultaneous coverage or a pass/fail accuracy guarantee',
        real_material_targets_generated=0)
    (R/'checkpoint18_heterogeneous_kmc_validation_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
