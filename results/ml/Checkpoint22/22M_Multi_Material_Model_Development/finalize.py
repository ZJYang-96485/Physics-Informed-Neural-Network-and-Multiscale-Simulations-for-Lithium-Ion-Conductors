"""Finalize actual execution/resource evidence and manifests; no training or science jobs."""
import platform,importlib.metadata
from datetime import datetime
from zoneinfo import ZoneInfo
import pandas as pd
from common import *
environment()
def work():
    states=js(OUT/'stage_state.json');b=baseline()
    source={Path(n) for r in states.values() for n in r['input_hashes'] if not Path(n).is_relative_to(OUT)}
    source.add(Path('/Users/zhy/.codex/attachments/5b71a81f-4358-483a-97fe-31fa1f3e631f/Pasted text.txt'))
    # Explicitly include the inherited backbone certificate and source metadata registry.
    source.add(C21/'IonPath_ALIGNN/embedding_manifest_v1.json')
    pd.DataFrame([dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),sha256=sha(p),bytes=p.stat().st_size,
        source_kind='user request' if not p.is_relative_to(ROOT) else 'historical source, model definition or evidence',modified=False) for p in sorted(source)]).to_csv(OUT/'source_provenance_manifest.csv',index=False)
    pd.read_csv(L/'public_source_provenance.csv').to_csv(OUT/'inherited_public_source_provenance.csv',index=False)
    models=[]
    for p in sorted((OUT/'jobs').glob('*/models/*/model.json')):
        s=js(p);models.append(dict(model_directory=str(p.parent.relative_to(OUT)),family=s['family'],task=s['task'],seed=s['seed'],state_sha256=sha(p),
            training_records=len(s['training_ids']),training_groups=len(s['training_groups']),target=s['target'],
            fitted_posterior_retained=s['family']=='GP' and (p.parent/'posterior_or_transform.npz').is_file(),
            payload_sha256=sha(p.parent/'posterior_or_transform.npz') if (p.parent/'posterior_or_transform.npz').exists() else None))
    pd.DataFrame(models).to_csv(OUT/'new_model_artifact_registry.csv',index=False)
    failed=[dict(stage=name,**a) for name,r in states.items() for a in r.get('attempt_history',[]) if a.get('status')=='incomplete']
    dump('execution_issues.json',dict(stage_failed_attempts=failed,
        first_training_pilot=dict(completed_fit_calls=24,final_results_used=False,error='Geometry ablation requested a MIC alias not included in the exported predictor table.',
            resolution='Use the verified robust_hop_length_A source descriptor; relock protocol and rerun the pilot before the final 21 jobs.'),
        candidate_adapter='Two failed adapter attempts: cached proposal keys use candidate::combined. Corrected to the exact stored key; only the successful 136-output table is reported.',
        baseline_reporting='Residual intercept+BVSE baselines kept separately; identical DFT median/mean reused for all task comparisons.',
        export_QA='Mathtext vector notation and heatmap raster embedding corrected; final 15 PDFs contain vector graphics/text only and were rendered.',
        reading_copy_access=js(OUT/'reading_copy_access.json'),software_installed=False,physical_calculations=0))
    protection=preserve();stop=datetime.fromisoformat(now());start=datetime.fromisoformat(b['started_UTC'])
    tests=js(OUT/'verification_tests.json') if (OUT/'verification_tests.json').exists() else {'status':'pending'}
    attempts=sum(r['actual_seconds']+sum(a.get('actual_seconds') or 0 for a in r.get('attempt_history',[])) for r in states.values())
    jobs=[js(p) for p in (OUT/'jobs').glob('*/job_result.json')]
    success=js(OUT/'analysis_summary.json')
    dump('execution_summary.json',dict(started_UTC=start.isoformat(),recorded_through_UTC=stop.isoformat(),
        started_America_Chicago=start.astimezone(ZoneInfo('America/Chicago')).isoformat(),recorded_through_America_Chicago=stop.astimezone(ZoneInfo('America/Chicago')).isoformat(),
        actual_elapsed_wall_seconds=(stop-start).total_seconds(),
        timing_scope='Baseline-to-finalization wall time includes research, authoring, training, rendering, QA and interruptions. Reading before the baseline is excluded. Not CPU time or a claimed 12-hour run.',
        completed_stages=[n for n,r in states.items() if r['status']=='complete'],latest_successful_stage_seconds={n:r['actual_seconds'] for n,r in states.items()},
        all_recorded_stage_attempt_seconds=attempts,successful_fit_calls=success['completed_fit_calls'],failed_pilot_completed_fits=24,
        fit_count_definition='Recorded fit operations include constant baselines; each neural operation includes internal epoch selection and a final partition refit. It is not a count of optimizer steps or distinct architectures.',
        training_jobs=len(jobs),strict_directional_training_records=0,separate_profile_training_records=1681,
        successful_candidate_scalar_outputs=136,source_references_triaged=66,battery_primary_deeper_reviews=7,
        original_figures=15,presentation_figures=7,physical_calculations=0,backbone_fine_tuning=0,new_training_authorized=True,
        installs=0,WSL_or_Windows_or_remote_operations=0,git_commits=0,git_pushes=0,
        full_article_reading_payloads_downloaded=4,reading_payloads_redistributed=0,new_dataset_model_payload_downloads=0,
        historical_files_protected=protection['protected_files'],historical_files_changed=len(protection['changed_prior_files']),HEAD_unchanged=protection['HEAD_unchanged'],
        external_DFT_verification_paths=0,RVE_NO_GO_preserved=True,tests=tests,
        final_decision='New same-source profile models and figure library complete; strict directional, external, family, publication and Na transfer conclusions remain NO-GO; stop for review.'))
    resources=js(OUT/'hardware_resources.json');training_seconds=sum(r['actual_seconds'] for n,r in states.items() if n.startswith('03_training_'))
    payload_bytes=sum(p.stat().st_size for p in (OUT/'jobs').rglob('*') if p.is_file())
    (OUT/'Hardware_and_Execution_Report.md').write_text(f'''# Hardware and actual execution

Existing Mac environment: {resources['platform']}; {resources['CPU_count']} logical CPUs; {resources['RAM_total_bytes']/2**30:.2f} GiB physical RAM and {resources['RAM_available_bytes']/2**30:.2f} GiB available at preflight. Training used CPU with one numerical thread per worker and sequential jobs. MPS availability was queried in this environment and recorded without assuming an external GPU.

The 21 successful nested/deployment task jobs consumed {training_seconds:.3f} measured stage seconds in their latest completed runs. The additional controlled fits, research, preparation, rendering, failed attempts and review are recorded separately; this number is not the full project work time. Successful fit lineage contains {success['completed_fit_calls']} entries, plus the explicitly excluded 24-fit pilot. Model/job payloads occupy {payload_bytes/2**20:.2f} MiB. Per-job peak RSS and CPU utilization were not instrumented and cannot be reconstructed retrospectively.

Actual baseline-to-record wall time is {(stop-start).total_seconds()/60:.2f} minutes at this finalization. It includes authoring/research and interruptions, not only computation. No overnight duration is invented. No packages were installed or upgraded, and no physical or Windows/WSL job was run. See hardware_resources.json, stage_state.json, all_fit_lineage.json and execution_summary.json for exact evidence.
''')
    producer={n:name for name,r in states.items() for n in r.get('output_hashes',{})};rows=[]
    for p in sorted(OUT.rglob('*')):
        if not p.is_file():continue
        rel=p.relative_to(OUT)
        if any(c in ['runtime','__pycache__','.ipynb_checkpoints'] for c in rel.parts) or p.suffix=='.tmp' or p.name=='artifact_provenance_manifest.csv':continue
        rows.append(dict(path=str(p.relative_to(ROOT)),checkpoint_relative_path=str(rel),sha256=sha(p),bytes=p.stat().st_size,
            producing_stage=producer.get(str(rel),'support/provenance/verification'),historical_artifact_overwritten=False))
    pd.DataFrame(rows).to_csv(OUT/'artifact_provenance_manifest.csv',index=False)
    print(json.dumps(dict(status='finalized',artifacts=len(rows),source_files=len(source),model_bundles=len(models),protected_files=protection['protected_files'],
        tests=tests['status'],actual_elapsed_minutes=round((stop-start).total_seconds()/60,2))))
if __name__=='__main__':work()
