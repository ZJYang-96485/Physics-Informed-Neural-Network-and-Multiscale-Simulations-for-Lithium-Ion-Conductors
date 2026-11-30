"""Prespecified synthetic convergence study, no real-material rates or labels.

The extended tier is intentionally a sustained numerical validation workload.
Independent seed-level estimates, block-duration sensitivity and finite-size
limits test physics, not predictive performance. Resume avoids repeating work.
"""
import argparse, json, sys, time
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha
from src.transport.checkpoint18_kmc import (
    cubic_exclusion_network, canonical_occupancy, simulate, block_displacements,
    exact_canonical_charge_diagonal, independent_replica_summary)


def cases(tier):
    if tier=='smoke':
        return [dict(case='ring4_one_vacancy',shape=(4,1,1),N=3,T=5000.,rates=(1.,1.,1.),replicas=8),
                dict(case='cubic_single_particle',shape=(3,3,3),N=1,T=500.,rates=(1.,2.,4.),replicas=8)]
    result=[]
    if tier!='confirmation':
        for M in [4,8,12,16]:
            result.append(dict(case=f'ring{M}_one_vacancy',shape=(M,1,1),N=M-1,T=250000.*(M/4)**2,
                rates=(1.,1.,1.),replicas=32))
    for L in [3,4,5]:
        M=L**3
        for vacancy_count in [1,max(2,round(M*.1)),M//2]:
            result.append(dict(case=f'cubic{L}_vac{vacancy_count}',shape=(L,L,L),N=M-vacancy_count,
                T=5000.,rates=(1.,2.,4.),replicas=64 if tier=='confirmation' else 24))
    return result


def summarize(frame, output):
    rows=[]
    for (case,blocks),group in frame.groupby(['case','blocks']):
        if len(group)<2:continue
        first=group.iloc[0];M=int(first.site_count);N=int(first.ion_count)
        row=dict(case=case,blocks=int(blocks),independent_replicas=len(group),
            physical_horizon_s=first.physical_horizon_s,block_duration_s=first.block_duration_s,
            site_count=M,ion_count=N,vacancy_count=M-N,synthetic_only=True,
            total_simulated_events=int(group.events.sum()))
        for quantity in ['charge','tracer']:
            tensors=np.stack([np.array([[record[f'{quantity}_{a}{b}'] for b in range(3)] for a in range(3)]) for record in group.to_dict('records')])
            stats=independent_replica_summary(tensors)
            for axis in range(3):
                for label,key in [('mean','mean_tensor_m2_s'),('SE','standard_error_tensor_m2_s'),
                                  ('CI_lower','confidence_lower_tensor_m2_s'),('CI_upper','confidence_upper_tensor_m2_s')]:
                    row[f'{quantity}_{label}_{axis}_m2_s']=stats[key][axis,axis]
        for axis in range(3):
            expected=first[f'exact_charge_{axis}'];mean=row[f'charge_mean_{axis}_m2_s'];se=row[f'charge_SE_{axis}_m2_s']
            row[f'exact_charge_{axis}_m2_s']=expected
            row[f'charge_relative_error_{axis}']=mean/expected-1 if expected>0 else None
            row[f'charge_z_score_{axis}']=(mean-expected)/se if se>0 else None
        row['Haven_x_ratio_of_ensemble_means']=row['tracer_mean_0_m2_s']/row['charge_mean_0_m2_s']
        row['exact_asymptotic_Haven_x']=1/N if str(case).startswith('ring') and M-N==1 else None
        row['interpretation']='equilibrium exclusion-process implementation benchmark; not a material prediction'
        rows.append(row)
    summary=pd.DataFrame(rows);summary.to_csv(output,index=False)
    return summary


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--tier',choices=['smoke','extended','confirmation'],default='smoke');args=ap.parse_args()
    verify();path=R/f'checkpoint18_kmc_{args.tier}_replicas.csv';summary_path=R/f'checkpoint18_kmc_{args.tier}_summary.csv'
    frame=pd.read_csv(path) if path.exists() else pd.DataFrame()
    completed=set(zip(frame.case,frame.seed)) if len(frame) else set()
    specifications=cases(args.tier)
    seed_base=700000 if args.tier=='confirmation' else 200000
    (R/f'checkpoint18_kmc_{args.tier}_specification.json').write_text(json.dumps({'tier':args.tier,'synthetic_only':True,
        'seed_rule':f'{seed_base} + 1000*case_index + replica_index; independent occupancy generator seed + 900000',
        'source_code_sha256':{'script':sha(Path(__file__)),'KMC':sha(ROOT/'src/transport/checkpoint18_kmc.py')},
        'confirmation_rationale':'prespecified independent64-seed batch for ALL nine3D cases after initial nominal-interval diagnostics; no optional stopping or case selection' if args.tier=='confirmation' else 'initial prespecified validation study',
        'observation_grid':'1001 equally spaced physical times; fixed terminal horizon',
        'blocks':[5,10,20,50,100], 'cases':specifications},indent=2)+'\n')
    for case_index,c in enumerate(specifications):
        network=cubic_exclusion_network(c['shape'],c['rates']);M=len(network.fractional_sites)
        for replica in range(c['replicas']):
            seed=seed_base+1000*case_index+replica
            if (c['case'],seed) in completed:continue
            began=time.monotonic();occ=canonical_occupancy(M,c['N'],np.random.default_rng(seed+900000))
            trajectory=simulate(network,occ,np.linspace(0,c['T'],1001),seed=seed,max_events=50000000)
            elapsed=time.monotonic()-began;rows=[]
            exact=exact_canonical_charge_diagonal(c['shape'],c['N'],c['rates'])
            for blocks in [5,10,20,50,100]:
                stats=block_displacements(trajectory,blocks)
                row=dict(case=c['case'],seed=seed,blocks=blocks,site_count=M,ion_count=c['N'],
                    physical_horizon_s=c['T'],block_duration_s=stats['block_duration_s'],events=trajectory['events'],
                    wall_seconds=elapsed,synthetic_only=True,stopping_rule=trajectory['stopping_rule'])
                for quantity,key in [('charge','D_charge_tensor_m2_s'),('tracer','D_tracer_tensor_m2_s')]:
                    for a in range(3):
                        for b in range(3):row[f'{quantity}_{a}{b}']=stats[key][a,b]
                for axis in range(3):row[f'exact_charge_{axis}']=exact[axis]
                rows.append(row)
            pd.DataFrame(rows).to_csv(path,mode='a',header=not path.exists(),index=False)
            frame=pd.read_csv(path);summarize(frame,summary_path)
            print(f"{c['case']} seed={seed} events={trajectory['events']} wall={elapsed:.2f}s saved",flush=True)
    final=summarize(pd.read_csv(path),summary_path);verify()
    print('Completed synthetic tier:',args.tier,'summaries',len(final),flush=True)


if __name__=='__main__':main()
