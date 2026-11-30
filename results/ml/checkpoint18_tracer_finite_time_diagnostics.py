"""Compare saved tracer estimates to BOTH finite-time and asymptotic theory.

All prespecified blockings are retained. No chosen blocking hides an unfavorable
comparison, and these are synthetic implementation/convergence diagnostics.
"""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t as student_t

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(R))
from checkpoint18_preflight import verify
from src.transport.checkpoint18_finite_time import single_vacancy_finite_time


def main():
    verify();rows=[]
    for tier in ['extended','confirmation']:
        raw=pd.read_csv(R/f'checkpoint18_kmc_{tier}_replicas.csv')
        for L in [3,4,5]:
            selected=raw[raw.case==f'cubic{L}_vac1']
            times=sorted(selected.block_duration_s.unique())
            exact=single_vacancy_finite_time((L,L,L),(1.,2.,4.),times)
            for t,D in zip(times,exact['D_tracer_finite_time_tensors_m2_s']):
                group=selected[selected.block_duration_s==t];n=len(group)
                for axis,label in enumerate('xyz'):
                    values=group[f'tracer_{axis}{axis}'];mean=float(values.mean());SE=float(values.std(ddof=1)/np.sqrt(n));width=float(student_t.ppf(.975,n-1)*SE)
                    asymptotic=float(exact['D_tracer_asymptotic_tensor_m2_s'][axis,axis]);finite=float(D[axis,axis]);charge=float(exact['D_charge_tensor_m2_s'][axis,axis])
                    rows.append(dict(study=tier,case=f'cubic{L}_vac1',L=L,blocks=int(group.iloc[0].blocks),block_duration_s=t,
                        axis=label,independent_seeds=n,MC_Dtracer_m2_s=mean,MC_Dtracer_SE_m2_s=SE,
                        MC_Dtracer_CI_lower_m2_s=mean-width,MC_Dtracer_CI_upper_m2_s=mean+width,
                        exact_finite_time_Dtracer_m2_s=finite,exact_asymptotic_Dtracer_m2_s=asymptotic,
                        exact_Dcharge_m2_s=charge,exact_finite_time_Haven=finite/charge,exact_asymptotic_Haven=asymptotic/charge,
                        theoretical_relative_finite_block_bias=finite/asymptotic-1,
                        MC_relative_error_to_finite_time_reference=mean/finite-1,
                        finite_time_reference_inside_nominal95CI=mean-width<=finite<=mean+width,
                        asymptotic_reference_inside_nominal95CI=mean-width<=asymptotic<=mean+width,
                        slowest_relative_chain_relaxation_time_s=exact['slowest_relaxation_time_s'],
                        synthetic_only=True,material_label=False))
    table=pd.DataFrame(rows);table.to_csv(R/'checkpoint18_tracer_finite_time_diagnostics.csv',index=False)
    primary=table[(table.study=='confirmation')&(table.blocks==100)]
    summary=dict(synthetic_only=True,all_diagnostic_rows=len(table),primary_confirmation_checks=len(primary),
        maximum_theoretical_relative_tracer_block_bias=float(primary.theoretical_relative_finite_block_bias.max()),
        maximum_MC_absolute_relative_error_to_finite_time_reference=float(abs(primary.MC_relative_error_to_finite_time_reference).max()),
        finite_time_nominal_CI_coverage=float(primary.finite_time_reference_inside_nominal95CI.mean()),
        asymptotic_nominal_CI_coverage=float(primary.asymptotic_reference_inside_nominal95CI.mean()),
        caveat='fixed-time block MSD/(2t) estimates a finite-time coefficient; asymptotic tracer targets require explicit time-convergence assessment',
        derivation='backward moment equations plus spectral reversible relative generator; independently checked against3-site ring closed form and block-matrix exponential',
        material_labels_created=0)
    (R/'checkpoint18_tracer_finite_time_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
