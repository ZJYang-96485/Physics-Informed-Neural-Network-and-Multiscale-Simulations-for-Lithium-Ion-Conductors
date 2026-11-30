"""Independent-replica uncertainty and exact synthetic transport comparisons.

Different blockings of one trajectory are correlated diagnostics, never extra
independent simulations. Haven intervals resample paired tracer/charge estimates
from the same seed, retaining their covariance. No regression or model fit.
"""
import argparse,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t as student_t

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path.insert(0,str(R))
from checkpoint18_preflight import verify
from checkpoint18_kmc_validation import cases


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--allow-partial',action='store_true');ap.add_argument('--tier',choices=['extended','confirmation'],default='extended');args=ap.parse_args();verify()
    raw=pd.read_csv(R/f'checkpoint18_kmc_{args.tier}_replicas.csv')
    planned=cases(args.tier);expected={p['case']:p['replicas'] for p in planned}
    actual=raw.groupby('case').seed.nunique().to_dict()
    complete=all(actual.get(case,0)==count for case,count in expected.items())
    if not complete and not args.allow_partial:raise ValueError('The prespecified extended study is not complete; no final diagnostic summary generated')
    exact=pd.read_csv(R/'checkpoint18_vacancy_finite_size_validation.csv').set_index('case')
    rng=np.random.default_rng(180404);rows=[]
    for (case,blocks),group in raw.groupby(['case','blocks'],sort=True):
        if len(group)<2:continue
        first=group.iloc[0];M=int(first.site_count);N=int(first.ion_count)
        bootstrap=rng.integers(0,len(group),size=(2000,len(group)))
        for axis in range(3):
            charge=group[f'charge_{axis}{axis}'].to_numpy();tracer=group[f'tracer_{axis}{axis}'].to_numpy()
            target=float(first[f'exact_charge_{axis}']);qmean=charge.mean();qse=charge.std(ddof=1)/np.sqrt(len(charge))
            width=float(student_t.ppf(.975,len(charge)-1))*qse
            H=tracer.mean()/qmean if qmean>0 else np.nan
            if qmean>0:
                numerator=tracer[bootstrap].mean(axis=1);denominator=charge[bootstrap].mean(axis=1)
                Hlo,Hhi=np.quantile(numerator/denominator,[.025,.975])
            else:Hlo,Hhi=np.nan,np.nan
            theory_H=np.nan;theory_scope='no independent tracer reference for this density'
            if case.startswith('ring') and axis==0:
                theory_H=1/N;theory_scope='finite one-vacancy ring, ion-order theorem and exact tagged-state enumeration'
            elif case.startswith('cubic') and M-N==1:
                L=int(round(M**(1/3)));e=exact.loc[f'extended_KMC_match_L{L}']
                theory_H=float(e[['Haven_x','Haven_y','Haven_z'][axis]])
                theory_scope='independent finite-cell relative-vacancy Poisson corrector with matching anisotropic rates'
            rows.append(dict(case=case,blocks=int(blocks),axis='xyz'[axis],independent_replicas=len(group),
                physical_horizon_s=float(first.physical_horizon_s),block_duration_s=float(first.block_duration_s),
                total_sites=M,ion_count=N,vacancy_count=M-N,vacancy_fraction=(M-N)/M,
                Dcharge_mean_m2_s=qmean,Dcharge_theory_m2_s=target,
                Dcharge_SE_m2_s=qse,Dcharge_95CI_lower_m2_s=qmean-width,Dcharge_95CI_upper_m2_s=qmean+width,
                charge_ratio_to_exact=qmean/target if target>0 else np.nan,
                charge_z_score=(qmean-target)/qse if qse>0 else np.nan,
                exact_charge_inside_95CI=(qmean-width<=target<=qmean+width),
                Haven_ratio_of_means=H,Haven_paired_bootstrap_95CI_lower=Hlo,Haven_paired_bootstrap_95CI_upper=Hhi,
                independent_exact_Haven=theory_H,Haven_theory_scope=theory_scope,
                synthetic_only=True,study_complete=complete,
                interpretation='correlated block-length diagnostics; independent-seed uncertainty; not real-material mobility labels'))
    prefix='checkpoint18_kmc' if args.tier=='extended' else 'checkpoint18_kmc_confirmation'
    diagnostics=pd.DataFrame(rows);diagnostics.to_csv(R/f'{prefix}_validation_diagnostics.csv',index=False)
    unique=raw.drop_duplicates(['case','seed'])
    primary=diagnostics[(diagnostics.blocks==100)&diagnostics.Dcharge_theory_m2_s.gt(0)]
    summary=dict(study_complete=complete,planned_independent_replicas=sum(expected.values()),
        completed_independent_replicas=len(unique),planned_cases=len(expected),completed_case_counts=actual,
        unique_simulated_events=int(unique.events.sum()),
        simulation_wall_seconds_sum=float(unique.wall_seconds.sum()),
        distinct_trajectories_not_raw_CSV_rows=True,blockings_per_trajectory=5,
        primary_blocks=100,primary_nonzero_charge_axis_checks=len(primary),
        primary_largest_absolute_charge_relative_error=float(abs(primary.charge_ratio_to_exact-1).max()),
        primary_largest_absolute_charge_z_score=float(abs(primary.charge_z_score).max()),
        primary_exact_charge_CI_coverage_fraction=float(primary.exact_charge_inside_95CI.mean()),
        CI_caveat='nominal95percent intervals across many correlated diagnostics; not a simultaneous coverage guarantee or binary correctness test',
        Haven_uncertainty='2000 paired independent-replica percentile bootstrap resamples; randomseed180404',
        real_material_labels_created=0)
    (R/f'{prefix}_uncertainty_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
