"""Prespecified interacting-ion SSA validation; no material rates or targets.

Six complete synthetic canonical ensembles,64 fresh seeds each. A lookup table
exhaustively evaluates the stated pair Hamiltonian, preserving every exact rate.
Independent configuration-Poisson and finite-time spectral references are kept.
"""
import argparse,json,sys,time
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t as student_t

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify,sha
from src.transport.checkpoint18_kmc import cubic_exclusion_network,block_displacements
from src.transport.checkpoint18_kmc_clock_v2 import simulate
from src.transport.checkpoint18_configuration_kmc import SyntheticPairKRA
from src.transport.checkpoint18_configuration_table import EnumeratedSyntheticRates
from src.transport.checkpoint18_markov_validation import exact_exclusion_diffusion
from src.transport.checkpoint18_reversible_moments import reversible_finite_time
from src.transport.checkpoint18_tst import KB_EV


def prepare_case(c,expected_events):
    network=cubic_exclusion_network(tuple(c['shape']),(1.,2.,4.));M=len(network.fractional_sites);T=400.
    pair=np.zeros((M,M));source,target,_=network.arrays()
    pair[source,target]=c['pair_J_kBT']*KB_EV*T
    # Ring staggering exercises unequal configuration weights without selecting
    # an initial transient. Cubic complements keep zero site energies.
    site=(np.arange(M)%2-.5)*KB_EV*T if c['shape'][1]==1 else np.zeros(M)
    model=SyntheticPairKRA(network,site,pair,4*KB_EV*T,np.exp(4.)*network.rates_s,T)
    lookup=EnumeratedSyntheticRates(model,c['ion_count'])
    graph=lookup.configuration_graph()
    horizon=float(expected_events/(lookup.probability@lookup.rate_table.sum(axis=1)))
    exact=exact_exclusion_diffusion(network,c['ion_count'],configuration_model=model)
    block_times=horizon/np.array([20,100,500])
    moments=reversible_finite_time(graph,lookup.probability,block_times,normalization_count=c['ion_count'])
    if not np.allclose(exact['D_tensor_m2_s'],moments['asymptotic_D_tensor_m2_s'],rtol=1e-8,atol=1e-32):
        raise AssertionError('Independent configuration-current constructions disagree')
    occupancy_mean=lookup.probability@(lookup.states>=0)
    metadata=dict(case=c['case'],configuration_states=len(lookup.states),configuration_events=len(graph.edges),
        physical_horizon_s=horizon,exact_charge_tensor_m2_s=exact['D_tensor_m2_s'].tolist(),
        finite_time_charge_tensors_by_blocks={str(b):D.tolist() for b,D in zip([20,100,500],moments['finite_time_D_tensors_m2_s'])},
        exact_mean_occupancy=occupancy_mean.tolist(),
        block_duration_relaxation_times_by_blocks={str(b):horizon/b/moments['slowest_relaxation_time_s'] for b in [20,100,500]},
        probability_min=float(lookup.probability.min()),probability_max=float(lookup.probability.max()),
        KRA_kBT=4.,synthetic_temperature_K=T,synthetic_attempt_frequency='exp(4)*base_axis_rate; no real-material prefactor',
        lookup_scope='all canonical configurations exactly evaluated, no rate interpolation or model fitting',
        exact_solver_balance_residual_s=exact['detailed_balance_residual_s'],
        synthetic_only=True,primary_material_label=False)
    return network,lookup,horizon,metadata


def summarize(path,output):
    data=pd.read_csv(path);rows=[]
    for (case,blocks),g in data.groupby(['case','blocks']):
        first=g.iloc[0];n=len(g);critical=student_t.ppf(.975,n-1) if n>1 else np.nan
        for axis in range(3):
            expected=float(first[f'exact_charge_{axis}'])
            if expected<=0:continue
            values=g[f'charge_{axis}{axis}'];mean=values.mean();se=values.std(ddof=1)/np.sqrt(n)
            finite=float(first[f'finite_time_charge_{axis}'])
            rows.append(dict(case=case,blocks=blocks,axis='xyz'[axis],independent_seeds=n,
                charge_mean_m2_s=mean,charge_SE_m2_s=se,lower95_m2_s=mean-critical*se,upper95_m2_s=mean+critical*se,
                exact_asymptotic_m2_s=expected,exact_finite_time_m2_s=finite,
                relative_error_to_asymptote=mean/expected-1,relative_error_to_finite_time=mean/finite-1,
                finite_time_bias_fraction=finite/expected-1,
                asymptote_in_CI=bool(mean-critical*se<=expected<=mean+critical*se),
                finite_time_reference_in_CI=bool(mean-critical*se<=finite<=mean+critical*se),
                z_score_to_finite_time=(mean-finite)/se if se>0 else np.nan,
                mean_max_site_residence_absolute_error=g.maximum_site_residence_absolute_error.mean(),
                physical_horizon_s=first.physical_horizon_s,block_duration_s=first.physical_horizon_s/blocks,
                synthetic_only=True))
    pd.DataFrame(rows).to_csv(output,index=False)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--tier',choices=['probe','extended'],default='probe');args=ap.parse_args();verify()
    cases=[]
    for shape,label,counts in [((8,1,1),'ring8',[4]),((3,3,3),'cubic3',[2,25])]:
        for count in counts:
            for J in [-1.,1.]:
                cases.append(dict(case=f'{label}_ions{count}_J{int(J):+d}',shape=shape,ion_count=count,pair_J_kBT=J,
                    replicas=2 if args.tier=='probe' else 64,expected_events=10000 if args.tier=='probe' else 500000))
    base=f'checkpoint18_interacting_kmc_{args.tier}'
    path=R/(base+'_replicas.csv');summary=R/(base+'_summary.csv');specification=R/(base+'_specification.json')
    hashed=[Path(__file__)]+[ROOT/'src/transport'/n for n in ['checkpoint18_kmc.py','checkpoint18_kmc_clock_v2.py',
        'checkpoint18_configuration_kmc.py','checkpoint18_configuration_table.py','checkpoint18_markov_validation.py','checkpoint18_reversible_moments.py']]
    hashes={str(p.relative_to(ROOT)):sha(p) for p in hashed}
    if path.exists():
        previous=json.loads(specification.read_text())
        if previous['code_sha256']!=hashes:raise ValueError('Preserve prior study; code changed, do not resume')
        done=set(zip(pd.read_csv(path).case,pd.read_csv(path).seed))
    else:done=set()
    specification.write_text(json.dumps(dict(cases=cases,code_sha256=hashes,synthetic_only=True,
        seed_rule='3800000 +1000*case_index +replica; occupancy seed+500000',primary_blocks=100,
        blockings=[20,100,500],horizon_rule='fixed physical time = specified expected events / exact equilibrium mean exit',
        initial_state='exact canonical equilibrium with random ion labels; no burn-in guess',
        endpoint_energy='explicit global site+pair Hamiltonian; shared forward/reverse KRA, no barrier clipping',
        statistics='nominal Student-t intervals across independent seeds; blockings correlated, no optional stopping',
        material_targets_created=0,ML_fitting_executed=False,DFT_jobs_launched=False),indent=2)+'\n')
    references={}
    for index,c in enumerate(cases):
        network,lookup,horizon,reference=prepare_case(c,c['expected_events']);references[c['case']]=reference
        (R/(base+'_case_references.json')).write_text(json.dumps(references,indent=2)+'\n')
        for replica in range(c['replicas']):
            seed=3800000+1000*index+replica+(100000 if args.tier=='probe' else 0)
            if (c['case'],seed) in done:continue
            occ=lookup.equilibrium_occupancy(np.random.default_rng(seed+500000));start=time.monotonic()
            trajectory=simulate(network,occ,np.linspace(0,horizon,1001),seed=seed,configuration_model=lookup,max_events=10000000)
            wall=time.monotonic()-start;residence_error=float(np.max(abs(trajectory['site_residence_fraction']-reference['exact_mean_occupancy'])))
            rows=[]
            for blocks in [20,100,500]:
                result=block_displacements(trajectory,blocks)
                row=dict(case=c['case'],seed=seed,blocks=blocks,ion_count=c['ion_count'],vacancy_count=len(occ)-c['ion_count'],
                    pair_J_kBT=c['pair_J_kBT'],events=trajectory['events'],wall_seconds=wall,physical_horizon_s=horizon,
                    maximum_site_residence_absolute_error=residence_error,sub_ULP_waits_preserved=trajectory['sub_binary64_ULP_waits_preserved'],
                    synthetic_only=True,primary_material_label=False)
                for a in range(3):
                    for b in range(3):row[f'charge_{a}{b}']=result['D_charge_tensor_m2_s'][a,b]
                    row[f'exact_charge_{a}']=reference['exact_charge_tensor_m2_s'][a][a]
                    row[f'finite_time_charge_{a}']=reference['finite_time_charge_tensors_by_blocks'][str(blocks)][a][a]
                rows.append(row)
            pd.DataFrame(rows).to_csv(path,mode='a',header=not path.exists(),index=False);summarize(path,summary)
            print(c['case'],seed,'events',trajectory['events'],'wall',round(wall,2),flush=True)
    if any(sha(ROOT/name)!=value for name,value in hashes.items()):raise RuntimeError('Code changed during study')
    verify();print('Completed',args.tier,'interacting synthetic study; physical material labels0',flush=True)


if __name__=='__main__':main()
