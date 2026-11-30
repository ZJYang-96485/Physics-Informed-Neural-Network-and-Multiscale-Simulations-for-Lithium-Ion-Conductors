"""Fresh prespecified trapping validation after the v1 clock-resolution failure.

Preserves the incomplete v1 study. Uses ALL eight cases with24 fresh seeds each
and one fixed horizon rule, not favorable-case selection or optional stopping.
The engineering reproduction of the old failing seed is recorded separately.
"""
import argparse,json,sys,time
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha
from checkpoint18_heterogeneous_kmc_validation import prepare_case,summarize
from src.transport.checkpoint18_kmc import block_displacements
from src.transport.checkpoint18_kmc_clock_v2 import simulate


def trajectory_for(network,pi,horizon,seed):
    M=len(pi);rng=np.random.default_rng(seed+400000);vacancy=int(rng.choice(M,p=pi));occ=np.full(M,-1,int)
    occupied=[i for i in range(M) if i!=vacancy];occ[occupied]=np.arange(M-1)
    started=time.monotonic();trajectory=simulate(network,occ,np.linspace(0,horizon,1001),seed=seed,max_events=20000000)
    return trajectory,time.monotonic()-started,vacancy


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--reproduce-failure-seed',action='store_true');args=ap.parse_args();verify()
    hashes={str(p.relative_to(ROOT)):sha(p) for p in [Path(__file__),ROOT/'src/transport/checkpoint18_kmc_clock_v2.py',
        ROOT/'src/transport/checkpoint18_kmc.py',R/'checkpoint18_heterogeneous_kmc_validation.py',
        ROOT/'src/transport/checkpoint18_markov_validation.py']}
    if args.reproduce_failure_seed:
        network,pi,horizon,gap,exact=prepare_case((12,1,1),6.,5000000)
        result,wall,vacancy=trajectory_for(network,pi,horizon,1802005)
        output=dict(original_failed_case='ring12_trap6kBT',original_failed_seed=1802005,
            original_prespecified_expected_events=5000000,events=result['events'],wall_seconds=wall,
            physical_horizon_s=horizon,stopping_rule=result['stopping_rule'],clock_version=result['clock_version'],
            sub_binary64_ULP_waits_preserved=result['sub_binary64_ULP_waits_preserved'],
            first_sub_binary64_ULP_wait=result['first_sub_binary64_ULP_wait'],
            completed_without_event_dropping=True,initial_vacancy=vacancy,new_independent_replica=False,
            primary_fresh_study_sample=False,code_sha256=hashes,material_labels_created=0)
        (R/'checkpoint18_clock_failure_seed_reproduction.json').write_text(json.dumps(output,indent=2)+'\n')
        verify();print(json.dumps(output,indent=2),flush=True);return
    specs=[dict(case=f'{label}_trap{int(depth)}kBT',shape=shape,depth_kBT=depth,replicas=24,expected_events=3000000)
        for shape,label in [((12,1,1),'ring12'),((3,3,3),'cubic3')] for depth in [2.,4.,6.,8.]]
    path=R/'checkpoint18_heterogeneous_kmc_clock_v2_replicas.csv';summary=R/'checkpoint18_heterogeneous_kmc_clock_v2_summary.csv'
    specification=R/'checkpoint18_heterogeneous_kmc_clock_v2_specification.json'
    if path.exists():
        previous=json.loads(specification.read_text())
        if previous['code_sha256']!=hashes:raise RuntimeError('Do not resume after changing the implementation')
        data=pd.read_csv(path);done=set(zip(data.case,data.seed))
    else:done=set()
    specification.write_text(json.dumps(dict(synthetic_only=True,cases=specs,code_sha256=hashes,
        seed_rule='2800000 +1000*case_index +replica; occupancy seed+400000, fresh independent cohort',
        initial_state='exact equilibrium one-vacancy distribution',primary_blocks=100,blockings=[5,20,100,500],
        horizon_rule='fixed physical time =3million expected events / exact equilibrium mean exit rate, NOT event-count stopping',
        revision_reason='v1 stopped on a positive wait below accumulated binary64 clock resolution; retain all prior outputs and use a versioned compensated clock',
        horizon_revision='prespecified3million expected events uniformly for all8cases within remaining sprint resources; not selected against errors or intervals',
        original_partial_cohort='53 completed v1 seeds; not pooled with this fresh192-seed cohort',
        original_failure_seed_engineering_check='1802005 at original5million-event-expectation horizon; separate, not an independent fresh-study sample',
        material_labels_created=0),indent=2)+'\n')
    for case_index,c in enumerate(specs):
        network,pi,horizon,gap,exact=prepare_case(tuple(c['shape']),c['depth_kBT'],c['expected_events']);M=len(pi)
        for replica in range(c['replicas']):
            seed=2800000+1000*case_index+replica
            if (c['case'],seed) in done:continue
            trajectory,wall,vacancy=trajectory_for(network,pi,horizon,seed);rows=[]
            for blocks in [5,20,100,500]:
                result=block_displacements(trajectory,blocks)
                row=dict(case=c['case'],seed=seed,blocks=blocks,vacancy_depth_kBT=c['depth_kBT'],site_count=M,ion_count=M-1,
                    events=trajectory['events'],wall_seconds=wall,physical_horizon_s=horizon,block_duration_s=result['block_duration_s'],
                    spectral_gap_s=gap,block_duration_in_relaxation_times=result['block_duration_s']*gap,
                    equilibrium_trap_probability=pi[0],measured_trap_residence=1-trajectory['site_residence_fraction'][0],
                    synthetic_only=True,initial_vacancy_site=vacancy,stopping_rule=trajectory['stopping_rule'],
                    clock_version=trajectory['clock_version'],sub_ULP_waits_preserved=trajectory['sub_binary64_ULP_waits_preserved'])
                for a in range(3):
                    for b in range(3):row[f'charge_{a}{b}']=result['D_charge_tensor_m2_s'][a,b]
                    row[f'exact_charge_{a}']=exact['D_tensor_m2_s'][a,a]
                rows.append(row)
            pd.DataFrame(rows).to_csv(path,mode='a',header=not path.exists(),index=False);summarize(path,summary)
            print(c['case'],seed,'events',trajectory['events'],'wall',round(wall,2),'subULP',trajectory['sub_binary64_ULP_waits_preserved'],flush=True)
    if any(sha(ROOT/name)!=digest for name,digest in hashes.items()):raise RuntimeError('Implementation changed during validation')
    verify();print('Completed fresh192-seed compensated-clock heterogeneous study; material labels0',flush=True)


if __name__=='__main__':main()
