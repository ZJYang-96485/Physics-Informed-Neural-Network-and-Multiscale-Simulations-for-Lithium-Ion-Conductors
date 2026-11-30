"""Prespecified heterogeneous-rate synthetic validation, NEVER material labels.

The homogeneous study cannot check drift-corrector effects or trapping. Here
one artificial deep vacancy site produces nonzero configuration-dependent
local drift. Independent finite-state Poisson solutions provide charge-D
references; each SSA run stops at a fixed, prespecified PHYSICAL time.
"""
import argparse,json,sys,time
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix,diags
from scipy.stats import t as student_t

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha
from src.transport.checkpoint18_geometry import PeriodicEdge
from src.transport.checkpoint18_kmc import cubic_exclusion_network,ExplicitNetwork,simulate,block_displacements
from src.transport.checkpoint18_markov_validation import exact_exclusion_diffusion
from src.transport.checkpoint18_tst import KB_EV

TEMPERATURE=400. # Arbitrary SYNTHETIC rate parameter, no material prefactor.


def prepare_case(shape,depth_kBT,expected_events):
    base=cubic_exclusion_network(shape,(1.,2.,4.));M=len(base.fractional_sites)
    # E_ion=-G_vacancy up to a constant, exactly for ONE vacancy.
    g=np.zeros(M);g[0]=-depth_kBT;Eion=-g*KB_EV*TEMPERATURE
    source,target,_=base.arrays()
    rates=base.rates_s*np.exp(-(Eion[target]-Eion[source])/(2*KB_EV*TEMPERATURE))
    network=ExplicitNetwork(base.fractional_sites,base.cell_A,base.edges,rates,
        'synthetic deep-site single-vacancy exclusion benchmark; no material observations').validate()
    probability=np.exp(-(g-g.min()));probability/=probability.sum()
    # An ion event source->target moves the vacancy target->source.
    outgoing=np.bincount(target,weights=rates,minlength=M)
    mean_exit=float(probability@outgoing)
    Q=coo_matrix((rates,(target,source)),shape=(M,M)).toarray();Q-=np.diag(Q.sum(axis=1))
    root=np.sqrt(probability);symmetric=Q*root[:,None]/root[None,:]
    if np.max(abs(symmetric-symmetric.T))>1e-10*max(rates):raise AssertionError('Vacancy detailed balance failed')
    eigen=np.linalg.eigvalsh(symmetric);gap=float(-eigen[-2])
    exact=exact_exclusion_diffusion(network,M-1,site_energies_eV=Eion,temperature_K=TEMPERATURE)
    return network,probability,float(expected_events/mean_exit),gap,exact


def summarize(path,output):
    frame=pd.read_csv(path);rows=[]
    for (case,blocks),group in frame.groupby(['case','blocks']):
        first=group.iloc[0];n=len(group);critical=student_t.ppf(.975,n-1) if n>1 else np.nan
        row=dict(case=case,blocks=blocks,independent_seeds=n,synthetic_only=True,
            vacancy_depth_kBT=first.vacancy_depth_kBT,site_count=first.site_count,
            physical_horizon_s=first.physical_horizon_s,block_duration_s=first.block_duration_s,
            block_duration_in_relaxation_times=first.block_duration_in_relaxation_times,
            equilibrium_trap_probability=first.equilibrium_trap_probability,
            mean_measured_trap_residence=group.measured_trap_residence.mean())
        for axis in range(3):
            values=group[f'charge_{axis}{axis}'];mean=float(values.mean());se=float(values.std(ddof=1)/np.sqrt(n)) if n>1 else np.nan
            expected=float(first[f'exact_charge_{axis}'])
            row.update({f'charge_mean_{axis}_m2_s':mean,f'charge_SE_{axis}_m2_s':se,
                f'charge_CI_lower_{axis}_m2_s':mean-critical*se,f'charge_CI_upper_{axis}_m2_s':mean+critical*se,
                f'exact_charge_{axis}_m2_s':expected,
                f'charge_relative_error_{axis}':mean/expected-1 if expected>0 else np.nan})
        rows.append(row)
    pd.DataFrame(rows).to_csv(output,index=False)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--tier',choices=['smoke','extended'],default='smoke');args=ap.parse_args();verify()
    specs=[]
    for shape,label in [((12,1,1),'ring12'),((3,3,3),'cubic3')]:
        for depth in ([2.,8.] if args.tier=='smoke' else [2.,4.,6.,8.]):
            specs.append(dict(case=f'{label}_trap{int(depth)}kBT',shape=shape,depth_kBT=depth,
                replicas=2 if args.tier=='smoke' else 24,expected_events=20000 if args.tier=='smoke' else 5000000))
    output=R/f'checkpoint18_heterogeneous_kmc_{args.tier}_replicas.csv'
    summary=R/f'checkpoint18_heterogeneous_kmc_{args.tier}_summary.csv'
    specification=R/f'checkpoint18_heterogeneous_kmc_{args.tier}_specification.json'
    hashes={str(p.relative_to(ROOT)):sha(p) for p in [Path(__file__),ROOT/'src/transport/checkpoint18_kmc.py',ROOT/'src/transport/checkpoint18_markov_validation.py']}
    if output.exists():
        previous=json.loads(specification.read_text())
        if previous['code_sha256']!=hashes:raise RuntimeError('Do not resume a study after changing its implementation')
        prior=pd.read_csv(output);done=set(zip(prior.case,prior.seed))
    else:done=set()
    specification.write_text(json.dumps(dict(tier=args.tier,synthetic_only=True,cases=specs,
        code_sha256=hashes,seed_rule='1800000 + 1000*case_index + replica; occupancy seed + 400000',
        initial_state='exact equilibrium one-vacancy distribution; no guessed burn-in',
        stopping='fixed physical time = prespecified expected event count / exact equilibrium mean exit rate; NOT event-count stopping',
        blockings=[5,20,100,500],primary_blocking=100,
        uncertainty='Student-t intervals across independent seed estimates; do not count blocks as independent replicas',
        purpose='heterogeneous drift and trap residence checks missing from homogeneous-only validation',
        material_labels_generated=0),indent=2)+'\n')
    for case_index,c in enumerate(specs):
        network,pi,horizon,gap,exact=prepare_case(c['shape'],c['depth_kBT'],c['expected_events'])
        M=len(pi)
        for replica in range(c['replicas']):
            seed=1800000+1000*case_index+replica
            if (c['case'],seed) in done:continue
            rng=np.random.default_rng(seed+400000);vacancy=int(rng.choice(M,p=pi));occupancy=np.full(M,-1,int)
            occupied=[i for i in range(M) if i!=vacancy];occupancy[occupied]=np.arange(M-1)
            started=time.monotonic();trajectory=simulate(network,occupancy,np.linspace(0,horizon,1001),seed=seed,max_events=20000000)
            wall=time.monotonic()-started;rows=[]
            for blocks in [5,20,100,500]:
                result=block_displacements(trajectory,blocks)
                row=dict(case=c['case'],seed=seed,blocks=blocks,vacancy_depth_kBT=c['depth_kBT'],
                    site_count=M,ion_count=M-1,events=trajectory['events'],wall_seconds=wall,
                    physical_horizon_s=horizon,block_duration_s=result['block_duration_s'],
                    spectral_gap_s=gap,block_duration_in_relaxation_times=result['block_duration_s']*gap,
                    equilibrium_trap_probability=pi[0],measured_trap_residence=1-trajectory['site_residence_fraction'][0],
                    synthetic_only=True,initial_vacancy_site=vacancy,stopping_rule=trajectory['stopping_rule'])
                for a in range(3):
                    for b in range(3):row[f'charge_{a}{b}']=result['D_charge_tensor_m2_s'][a,b]
                    row[f'exact_charge_{a}']=exact['D_tensor_m2_s'][a,a]
                rows.append(row)
            pd.DataFrame(rows).to_csv(output,mode='a',header=not output.exists(),index=False)
            summarize(output,summary)
            print(c['case'],seed,'events',trajectory['events'],'wall',round(wall,2),'block_tau',round(horizon*gap/100,1),flush=True)
    verify();print('Completed',args.tier,'heterogeneous synthetic validation; real targets=0',flush=True)


if __name__=='__main__':main()
