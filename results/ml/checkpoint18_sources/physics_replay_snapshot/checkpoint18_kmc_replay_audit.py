"""Deterministic replay of the initial synthetic study with hashed current code.

The initial specification predates code-hash fields. Do not invent its historical
hash. Instead, preserve its files and demonstrate whether the present version
reproduces every saved numerical result. Replays are NOT independent samples.
"""
import json,sys,time
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha
from src.transport.checkpoint18_kmc import cubic_exclusion_network,canonical_occupancy,simulate,block_displacements


def main():
    verify();spec_path=R/'checkpoint18_kmc_extended_specification.json';data_path=R/'checkpoint18_kmc_extended_replicas.csv'
    spec=json.loads(spec_path.read_text());old=pd.read_csv(data_path)
    if old.duplicated(['case','seed','blocks']).any():raise AssertionError('Duplicate original observations')
    output=R/'checkpoint18_kmc_deterministic_replay.csv';meta_path=R/'checkpoint18_kmc_replay_provenance.json'
    source_paths=[ROOT/'src/transport/checkpoint18_kmc.py',Path(__file__)]
    hashes={str(p.relative_to(ROOT)):sha(p) for p in source_paths}
    source_hashes={str(p.relative_to(ROOT)):sha(p) for p in [spec_path,data_path]}
    if output.exists():
        previous=json.loads(meta_path.read_text())
        if previous['current_code_sha256']!=hashes or previous['original_study_input_sha256']!=source_hashes:
            raise RuntimeError('Replay cannot resume against changed source or original results')
        prior=pd.read_csv(output);done=set(zip(prior.case,prior.seed))
    else:done=set()
    snapshot=R/'checkpoint18_sources/physics_replay_snapshot';snapshot.mkdir(parents=True,exist_ok=True)
    for p in source_paths:
        target=snapshot/p.name
        if target.exists() and sha(target)!=sha(p):raise RuntimeError('Preserve the previous implementation snapshot')
        target.write_bytes(p.read_bytes())
    metadata=dict(original_study='checkpoint18_kmc_extended_specification.json',
        original_specification_included_code_hashes='source_code_sha256' in spec,
        original_study_input_sha256=source_hashes,current_code_sha256=hashes,
        initial_implementation_hash='not recorded at that initial launch; not inferred retroactively',
        frozen_current_implementation_snapshot=str(snapshot.relative_to(ROOT)),
        proof_scope='deterministic reproduction of saved event counts and all charge/tracer tensor block estimates under the specified current implementation',
        new_independent_samples_created=0,synthetic_only=True,
        numerical_comparison='relative2e-12, absolute2e-32m2/s to allow CSV round-trip representation; exact integer event-count equality',
        status='running')
    meta_path.write_text(json.dumps(metadata,indent=2)+'\n')
    for c in spec['cases']:
        network=cubic_exclusion_network(tuple(c['shape']),tuple(c['rates']));M=len(network.fractional_sites)
        seeds=sorted(old.loc[old.case==c['case'],'seed'].unique())
        for seed in seeds:
            seed=int(seed)
            if (c['case'],seed) in done:continue
            occupied=canonical_occupancy(M,c['N'],np.random.default_rng(seed+900000))
            start=time.monotonic();trajectory=simulate(network,occupied,np.linspace(0,c['T'],1001),seed=seed,max_events=50000000)
            elapsed=time.monotonic()-start
            reference=old[(old.case==c['case'])&(old.seed==seed)];matches=[];maximum_relative=0.;maximum_absolute=0.
            for blocks in spec['blocks']:
                result=block_displacements(trajectory,blocks);row=reference[reference.blocks==blocks].iloc[0]
                for quantity,key in [('charge','D_charge_tensor_m2_s'),('tracer','D_tracer_tensor_m2_s')]:
                    expected=np.array([[row[f'{quantity}_{a}{b}'] for b in range(3)] for a in range(3)])
                    actual=result[key];absolute=float(np.max(abs(expected-actual)))
                    scale=max(float(np.max(abs(expected))),1e-300)
                    maximum_absolute=max(maximum_absolute,absolute);maximum_relative=max(maximum_relative,absolute/scale)
                    matches.append(np.allclose(actual,expected,rtol=2e-12,atol=2e-32))
            record=dict(case=c['case'],seed=seed,original_events=int(reference.iloc[0].events),replayed_events=trajectory['events'],
                event_count_exact_match=int(reference.iloc[0].events)==trajectory['events'],
                all_tensor_blockings_match=bool(all(matches)),maximum_absolute_tensor_difference_m2_s=maximum_absolute,
                maximum_tensor_scaled_relative_difference=maximum_relative,wall_seconds=elapsed,
                synthetic_only=True,new_independent_sample=False)
            pd.DataFrame([record]).to_csv(output,mode='a',header=not output.exists(),index=False)
            print(c['case'],seed,'events_match',record['event_count_exact_match'],'all_tensors_match',record['all_tensor_blockings_match'],
                'wall',round(elapsed,2),flush=True)
            if not record['event_count_exact_match'] or not record['all_tensor_blockings_match']:
                raise AssertionError('Replay differs; preserve originals and investigate before continuing')
    final=pd.read_csv(output);expected=len(old[['case','seed']].drop_duplicates())
    if len(final)!=expected:raise AssertionError('Not every original seed was replayed')
    metadata.update(status='complete',original_independent_replicas=expected,replayed_replicas=len(final),
        all_event_counts_match=bool(final.event_count_exact_match.all()),all_saved_tensor_estimates_match=bool(final.all_tensor_blockings_match.all()),
        replay_event_count=int(final.replayed_events.sum()),new_independent_samples_created=0,
        original_study_files_unchanged=all(sha(ROOT/name)==digest for name,digest in source_hashes.items()))
    if any(sha(ROOT/name)!=digest for name,digest in hashes.items()):raise RuntimeError('Implementation changed during replay')
    meta_path.write_text(json.dumps(metadata,indent=2)+'\n');verify();print(json.dumps(metadata,indent=2),flush=True)


if __name__=='__main__':main()
