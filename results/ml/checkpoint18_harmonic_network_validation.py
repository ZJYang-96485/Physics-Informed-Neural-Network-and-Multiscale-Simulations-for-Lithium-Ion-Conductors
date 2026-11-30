"""Prespecified SYNTHETIC validation of the new full harmonic-rate assembly.

Hypothetical spectra are supplied, not calculated or inferred from materials.
No real structure, barrier, prefactor, label or regression model is involved.
Checks different state Vineyard prefactors, shared saddles, quantum/classical
node free energies, vacancy/ion direction, finite-time moments and field response.
"""
import argparse,json,sys,time
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t as student_t

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path[:0]=[str(ROOT),str(R)]
from checkpoint18_preflight import verify,sha
from src.transport.checkpoint18_tst import HarmonicSpectrum,KB_EV
from src.transport.checkpoint18_harmonic_network import HarmonicNode,CommonSaddle,harmonic_configuration_rates,one_vacancy_ion_exchange_network
from src.transport.checkpoint18_kmc import ExplicitNetwork,cubic_exclusion_network,block_displacements
from src.transport.checkpoint18_kmc_numeric_v3 import simulate,audit_event_selection_rates
from src.transport.checkpoint18_periodic_corrector import reversible_periodic_diffusion
from src.transport.checkpoint18_reversible_moments import reversible_finite_time
from src.transport.checkpoint18_linear_response import synthetic_response_diffusion


def prepare(approximation,T,expected_events=2000000):
    geometry=cubic_exclusion_network((3,3,3),(1.,1.,1.),spacing_A=2.)
    N=26;positive=np.linspace(1.5,5.,3*N-3)
    exclusions=((0,'translation_x'),(1,'translation_y'),(2,'translation_z'))
    def spectrum(f):return HarmonicSpectrum(tuple(f),'THz','synthetic same26-ion78-DOF mode space',True,exclusions)
    nodes={};saddles={};coords=np.array(list(np.ndindex((3,3,3))))
    for i,(x,y,z) in enumerate(coords):
        frequencies=positive.copy();frequencies[0]*=np.exp(.1*np.cos(2*np.pi*z/3))
        energy=.008*np.sin(2*np.pi*x/3)+.005*np.cos(2*np.pi*y/3)
        if i==0:energy-=.04;frequencies[0]*=np.exp(-2.5)
        nodes[i]=HarmonicNode(float(energy),spectrum([0,0,0,*frequencies]),'synthetic harmonic cohort',f'hypothetical stable spectrum/state{i}')
    s,t,displacement=geometry.arrays()
    for e in geometry.edges:
        key=e.canonical_undirected()
        if key in saddles:continue
        j=geometry.edges.index(e);axis=int(np.argmax(abs(displacement[j])))
        frequencies=positive[1:].copy();frequencies[0]*=1+.025*axis
        saddles[key]=CommonSaddle(.20+.015*axis,spectrum([0,0,0,-1.,*frequencies]),
            'synthetic harmonic cohort',f'hypothetical common saddle{key}')
    assembled=harmonic_configuration_rates(27,geometry.edges,nodes,saddles,T,approximation,'synthetic harmonic27-site one-vacancy verification')
    ion=one_vacancy_ion_exchange_network(geometry.fractional_sites,geometry.cell_A,assembled,
        modeled_ion_count=N,full_physical_site_quotient_verified=True)
    certificate=audit_event_selection_rates(ion.rates_s)
    if not certificate['representable']:raise ValueError('Prespecified synthetic rates exceed current sampler precision')
    vacancy=ExplicitNetwork(geometry.fractional_sites,geometry.cell_A,assembled['edges'],assembled['rates_s'],
        'synthetic harmonic vacancy-current configuration graph').validate()
    pi=np.exp(-(assembled['node_G_relative_eV']-assembled['node_G_relative_eV'].min())/(KB_EV*T));pi/=pi.sum()
    source=np.array([e.source for e in assembled['edges']]);mean_exit=float(pi@np.bincount(source,weights=assembled['rates_s'],minlength=27))
    horizon=expected_events/mean_exit;blocks=[20,100,500]
    exact=reversible_periodic_diffusion(geometry.fractional_sites,geometry.cell_A,assembled['edges'],assembled['rates_s'],assembled['provenance'])
    finite=reversible_finite_time(vacancy,pi,horizon/np.array(blocks),normalization_count=N)
    field=synthetic_response_diffusion(geometry.fractional_sites,geometry.cell_A,assembled['edges'],assembled['rates_s'],epsilon=1e-4,reference_length_A=2.)/N
    D=exact['D_tensor_m2_s']/N
    field_error=float(np.max(abs(field-D))/np.max(abs(D)))
    if field_error>1e-6 or not np.allclose(finite['asymptotic_D_tensor_m2_s'],D,rtol=1e-9,atol=1e-30):
        raise AssertionError('Independent exact, finite-time and linear-response references disagree')
    reference=dict(approximation=approximation,temperature_K=T,modeled_ions=N,sites=27,
        supplied_modes_per_state=3*N,physical_horizon_s=horizon,expected_events=expected_events,
        equilibrium_vacancy_probability=pi.tolist(),exact_charge_tensor_m2_s=D.tolist(),
        finite_time_charge_tensors_m2_s=finite['finite_time_D_tensors_m2_s'].tolist(),
        blockings=blocks,field_response_charge_tensor_m2_s=field.tolist(),field_response_relative_disagreement=field_error,
        full_state_balance=assembled['global_balance_audit'],event_resolution_certificate=certificate,
        hypothesis='supplied mathematical spectra, common saddles and electronic energies; not physical Hessians or material rates',
        synthetic_only=True,material_labels_created=0)
    return ion,pi,horizon,reference


def summarize(path,refs):
    data=pd.read_csv(path);rows=[]
    for (case,blocks),group in data.groupby(['case','blocks']):
        r=refs[case];index=r['blockings'].index(int(blocks));n=len(group)
        for axis in range(3):
            actual=float(r['finite_time_charge_tensors_m2_s'][index][axis][axis]);asymptote=float(r['exact_charge_tensor_m2_s'][axis][axis])
            values=group[f'charge_{axis}{axis}'];mean=float(values.mean());se=float(values.std(ddof=1)/np.sqrt(n)) if n>1 else np.nan
            radius=student_t.ppf(.975,n-1)*se if n>1 else np.nan
            rows.append(dict(case=case,blocks=int(blocks),axis='xyz'[axis],independent_seeds=n,
                charge_mean_m2_s=mean,charge_SE_m2_s=se,lower95_m2_s=mean-radius,upper95_m2_s=mean+radius,
                exact_finite_time_m2_s=actual,exact_asymptotic_m2_s=asymptote,
                relative_error_to_finite_time=mean/actual-1,relative_error_to_asymptote=mean/asymptote-1,
                finite_time_bias_fraction=actual/asymptote-1,
                exact_finite_time_inside_CI=bool(mean-radius<=actual<=mean+radius),
                exact_asymptote_inside_CI=bool(mean-radius<=asymptote<=mean+radius),
                z_score_to_finite_time=(mean-actual)/se if se else np.nan,
                synthetic_only=True))
    return pd.DataFrame(rows)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--tier',choices=['check','extended'],default='check');args=ap.parse_args();verify()
    specs=[dict(case=f'{approximation}_{T:g}K',approximation=approximation,temperature_K=T,
        replicas=32,expected_events=2000000) for approximation in ['classical','quantum_harmonic'] for T in [300.,500.]]
    paths=[Path(__file__)]+[ROOT/'src/transport'/name for name in ['checkpoint18_tst.py','checkpoint18_harmonic_network.py',
        'checkpoint18_kmc.py','checkpoint18_kmc_clock_v2.py','checkpoint18_kmc_numeric_v3.py','checkpoint18_configuration_table.py',
        'checkpoint18_configuration_kmc.py','checkpoint18_periodic_corrector.py','checkpoint18_balance_graph.py',
        'checkpoint18_geometry.py','checkpoint18_reversible_moments.py','checkpoint18_linear_response.py']]
    hashes={str(p.relative_to(ROOT)):sha(p) for p in paths};refs={};prepared={}
    for spec in specs:
        ion,pi,horizon,reference=prepare(spec['approximation'],spec['temperature_K'],spec['expected_events'])
        refs[spec['case']]=reference;prepared[spec['case']]=(ion,pi,horizon)
    (R/'checkpoint18_harmonic_network_case_references.json').write_text(json.dumps(refs,indent=2)+'\n')
    if args.tier=='check':
        print('4synthetic harmonic cases: exact field/Poisson/finite-time and probability checks passed; no stochastic runs',flush=True);return
    specification=dict(synthetic_only=True,cases=specs,code_sha256=hashes,primary_blocks=100,blockings=[20,100,500],
        seed_rule='4800000+1000*case_index+replica; equilibrium vacancy RNG seed+600000',
        stopping_rule='fixed physical horizon=2million expected events/exact stationary mean exit, not event-count stopping',
        cohort_reason='new coherent harmonic network assembly has unequal Vineyard prefactors and classical/quantum state free energies; independently check its direction and collective normalization',
        no_optional_stopping_or_favorable_case_selection=True,real_material_labels_created=0)
    path=R/'checkpoint18_harmonic_network_replicas.csv';spec_path=R/'checkpoint18_harmonic_network_specification.json'
    if path.exists():
        previous=json.loads(spec_path.read_text())
        if previous!=specification:raise RuntimeError('Do not resume changed harmonic cohort')
        old=pd.read_csv(path);done=set(zip(old.case,old.seed))
    else:done=set()
    spec_path.write_text(json.dumps(specification,indent=2)+'\n')
    for case_index,spec in enumerate(specs):
        ion,pi,horizon=prepared[spec['case']]
        for replica in range(spec['replicas']):
            seed=4800000+1000*case_index+replica
            if (spec['case'],seed) in done:continue
            vacancy=int(np.random.default_rng(seed+600000).choice(27,p=pi));occ=np.full(27,-1,int)
            occupied=np.flatnonzero(np.arange(27)!=vacancy);occ[occupied]=np.arange(26)
            started=time.monotonic();trajectory=simulate(ion,occ,np.linspace(0,horizon,1001),seed=seed,max_events=10000000)
            wall=time.monotonic()-started;rows=[]
            for blocks in [20,100,500]:
                result=block_displacements(trajectory,blocks)
                row=dict(case=spec['case'],seed=seed,initial_vacancy=vacancy,blocks=blocks,events=trajectory['events'],
                    wall_seconds=wall,physical_horizon_s=horizon,synthetic_only=True,
                    sub_ULP_waits_preserved=trajectory['sub_binary64_ULP_waits_preserved'],
                    event_guard_version=trajectory['event_selection_audit_version'],
                    maximum_site_residence_absolute_error=float(np.max(abs(1-trajectory['site_residence_fraction']-pi))))
                row.update({f'charge_{a}{b}':result['D_charge_tensor_m2_s'][a,b] for a in range(3) for b in range(3)})
                rows.append(row)
            pd.DataFrame(rows).to_csv(path,mode='a',header=not path.exists(),index=False)
            print(spec['case'],seed,'events',trajectory['events'],'wall',round(wall,2),flush=True)
    if any(sha(ROOT/name)!=digest for name,digest in hashes.items()):raise RuntimeError('Implementation changed during cohort')
    data=pd.read_csv(path);unique=data.drop_duplicates(['case','seed']);counts=unique.groupby('case').size().to_dict()
    if counts!={s['case']:s['replicas'] for s in specs}:raise RuntimeError('Incomplete cohort; no final numerical summary')
    diagnostics=summarize(path,refs);diagnostics.to_csv(R/'checkpoint18_harmonic_network_diagnostics.csv',index=False)
    primary=diagnostics[diagnostics.blocks==100]
    summary=dict(status='complete',study_complete=True,synthetic_only=True,independent_seeds=len(unique),case_counts=counts,
        total_unique_events=int(unique.events.sum()),primary_blocks=100,primary_axis_checks=len(primary),
        primary_CI_coverage_vs_finite_time=float(primary.exact_finite_time_inside_CI.mean()),
        primary_CI_coverage_vs_asymptote=float(primary.exact_asymptote_inside_CI.mean()),
        primary_maximum_absolute_relative_error_to_finite_time=float(primary.relative_error_to_finite_time.abs().max()),
        primary_maximum_exact_finite_time_bias_fraction=float(primary.finite_time_bias_fraction.abs().max()),
        primary_maximum_absolute_z_score_to_finite_time=float(primary.z_score_to_finite_time.abs().max()),
        maximum_field_response_reference_disagreement=float(max(r['field_response_relative_disagreement'] for r in refs.values())),
        mean_maximum_site_residence_absolute_error=float(unique.groupby('case').maximum_site_residence_absolute_error.mean().max()),
        raw_replicas_sha256=sha(path),specification_sha256=sha(spec_path),
        statistical_scope='nominal95% independent-seed intervals, correlated diagnostics; retain all unfavorable outcomes',
        material_targets_created=0,ML_fitting=False,DFT_jobs=0)
    (R/'checkpoint18_harmonic_network_validation_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2),flush=True)


if __name__=='__main__':main()
