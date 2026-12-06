"""Source/artifact manifests, actual timing, persisted-fit catalog, preservation."""
import platform
from zoneinfo import ZoneInfo
import numpy as np,pandas as pd
from common import *
def run():
    rows=[]
    for p in OUT.rglob('model.json'):
        s=js(p)
        if s.get('version')!='CP22N_v1':continue
        rows.append(dict(path=str(p.relative_to(OUT)),family=s['family'],context=s['context'],seed=s['seed'],training_records=len(s['training_ids']),training_groups=len(s['training_groups']),seconds=s['seconds'],config=json.dumps(s['config']),warnings=json.dumps(s.get('warnings',[])),fitted_kernel=s.get('fitted_kernel')))
    reg=pd.DataFrame(rows);reg.to_csv(OUT/'model_fit_registry.csv',index=False)
    gp=reg[reg.family=='GP'];gp.to_csv(OUT/'GP_posterior_registry.csv',index=False)
    d=pd.read_csv(OUT/'data/Dataset_P_Qualified_Profile_Ranges_v1.csv');blocks=js(OUT/'refinement_feature_blocks.json');features=[]
    for f in blocks['BVSE']:
        units='eV' if f=='BVSE_input_eV' else '1e22 cm^-3' if 'density' in f else 'A^3' if 'A3' in f else 'A' if f.endswith('_A') or 'radius_A_' in f else 'dimensionless'
        features.append(dict(feature=f,block='BVSE' if f=='BVSE_input_eV' else next(k for k in ['chemistry','structure','pathway'] if f in blocks[k]),valid_percent=100*np.isfinite(d[f]).mean(),unique_values=d[f].nunique(),units=units,provenance='Unchanged CP22M/CP21 descriptor; source code/member hashes preserved',target_DFT_transition_structure_required=False,unseen_candidate_requirement='Exact independently generated preconditioner path' if f=='BVSE_input_eV' else 'Qualified composition, exact crystal/endpoints and specified periodic edge as required by descriptor',eligibility='independent low-fidelity assistance' if f=='BVSE_input_eV' else 'pre-target geometry/composition'))
    pd.DataFrame(features).to_csv(OUT/'feature_availability_and_leakage.csv',index=False)
    gptext='# GP optimization and hyperparameter stability\n\n'+gp.groupby('config').agg(fits=('path','size'),mean_seconds=('seconds','mean')).to_markdown()+'\n\nAll 651 posteriors are persisted, including inner searches. Kernel bounds, fitted theta and warnings are stored in each model.json. The 18-iteration L-BFGS budget is deliberately bounded; optimizer convergence is not asserted. ARD uses many trainable lengths and is not a guaranteed small-data improvement. Main models mostly choose isotropic Matérn or additive covariances by inner error; exact per-fold choices are in jobs/*/selections.csv. Acquisition uses a fixed Matérn recipe, so counts across all studies must not be interpreted as independent votes for a kernel. Observation noise and target normalization are retained for every state. See GP_posterior_registry.csv and training model.json for warnings and parameters.\n'
    (OUT/'GP_Optimization_and_Stability.md').write_text(gptext)
    b=baseline();stamp=datetime.now(timezone.utc);elapsed=(stamp-datetime.fromisoformat(b['started_UTC'])).total_seconds();counts=reg.groupby('family').size().to_dict()
    summary=dict(checkpoint='22N',status='completed; stop for review' if (OUT/'notebook_execution.json').exists() else 'review execution pending',started_UTC=b['started_UTC'],completed_UTC=stamp.isoformat(),completed_local=stamp.astimezone(ZoneInfo('America/Chicago')).isoformat(),actual_elapsed_wall_seconds=elapsed,persisted_standard_fit_bundles=len(reg),persisted_backbone_pilot_fits=8,standard_fit_families={k:int(v) for k,v in counts.items()},GP_posteriors=len(gp),model_stage_seconds_sum=float(reg.seconds.sum()),timing_scope='elapsed includes investigation, authoring, training, verification and review; concurrent stage/model durations are not additive productive time',training_operation_definition='One persisted bundle per Fitted.fit; neural and XGB fits each include internal stopping and fresh refit. Constants counted separately; no historical model retrained.',hardware=dict(platform=platform.platform(),machine=platform.machine(),CPU='pending verified readout',physical_RAM_bytes=None,logical_CPUs=None,device='CPU',threads_per_process=1,training_peak_RSS='not captured; no measured peak claimed'),training_seeds=SEEDS,physical_simulations=0,new_installs=0,commits=0,pushes=0,figures=15,presentation_pages=7,external_profile_validation=False,strict_directional_training=False,earlier_preserved_files=len(b['files']))
    # Hardware is independently recorded in hardware_readout.json, not guessed.
    if (OUT/'hardware_readout.json').exists():summary['hardware'].update(js(OUT/'hardware_readout.json'))
    else:summary['hardware'].update(CPU='not independently recorded in this output',physical_RAM_bytes=None,logical_CPUs=None)
    dump('execution_summary.json',summary)
    (OUT/'Execution_Time.md').write_text(f"# Actual execution time\n\nStart: {b['started_UTC']}. Finalization: {stamp.isoformat()}. Actual elapsed: {elapsed/60:.2f} minutes ({elapsed/3600:.3f} hours), including coding, source reading, training and review. Concurrent process times are not summed as productive effort. Persisted standard fit bundles: {len(reg)}; GP posteriors: {len(gp)}; separate backbone pilot fits: 8. No multi-day/overnight duration is claimed. Per-stage attempt history is in stage_state.json and per-fit times in model_fit_registry.csv. The first figure verification caught a rasterized colorbar; the correction and successful rerun are retained. Training peak RSS was not instrumented and is not inferred from other checkpoints.\n")
    preserve()
    excluded={'artifact_provenance_manifest.csv','execution_summary.json','preservation_verification.json','stage_state.json','verification_tests.json','notebook_execution.json','figure_review.json'}
    files=[]
    for p in sorted(OUT.rglob('*')):
        rel=p.relative_to(OUT)
        if not p.is_file() or rel.parts[0] in ['runtime','__pycache__','.ipynb_checkpoints'] or str(rel) in excluded or p.suffix=='.tmp':continue
        files.append(dict(path=str(rel),bytes=p.stat().st_size,sha256=sha(p)))
    pd.DataFrame(files).to_csv(OUT/'artifact_provenance_manifest.csv',index=False)
    summary['artifact_count']=len(files);summary['artifact_manifest_sha256']=sha(OUT/'artifact_provenance_manifest.csv');summary['verification']=js(OUT/'verification_tests.json');summary['notebook']=js(OUT/'notebook_execution.json') if (OUT/'notebook_execution.json').exists() else 'pending';dump('execution_summary.json',summary)
    print(json.dumps({k:v for k,v in summary.items() if k not in ['verification','notebook']},indent=2))
if __name__=='__main__':run()
