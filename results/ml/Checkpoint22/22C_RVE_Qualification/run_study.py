"""Sequential,resumable octant study with live memory/time enforcement.

Every physical solve imports CP22B's original solver,unchanged,in one child.
Accepted and failed attempts persist;normal resume never repeats either.
"""
import sys,os,json,time,subprocess
from pathlib import Path
from datetime import datetime,timezone
sys.dont_write_bytecode=True
import pandas as pd,numpy as np,psutil
from preflight import OUT,ROOT,B,verify,sha,log

def budget_allows(used,limit=1800,reserve=92):return limit-used>=reserve

def memory_allows(estimate,available):return estimate<=.5*available

def main():
    verify();protocol=json.loads((OUT/'RVE_protocol_v1.json').read_text());assert sha(B/'pore_fvm.py')==protocol['existing_solver_sha256']
    for name,digest in protocol['preregistration_file_hashes'].items():assert sha(OUT/name)==digest
    if not protocol['largest_ROI_vox']:
        (OUT/'run_state.json').write_text(json.dumps(dict(status='stopped_no_safe_larger_ROI',charged_wall_seconds=0),indent=2)+'\n');return
    assert json.loads((OUT/'analytical_test_results.json').read_text())['successful']
    manifest=pd.read_csv(OUT/'case_manifest.csv');(OUT/'attempts').mkdir(exist_ok=True);records=[];resources=[]
    resultfile=OUT/'per_ROI_transport_results.csv';resourcefile=OUT/'resource_memory_log.csv';statefile=OUT/'run_state.json'
    if resultfile.exists():records=pd.read_csv(resultfile).replace({np.nan:None}).to_dict('records')
    if resourcefile.exists():resources=pd.read_csv(resourcefile).replace({np.nan:None}).to_dict('records')
    state=json.loads(statefile.read_text()) if statefile.exists() else dict(charged_wall_seconds=0.,status='not_started')
    used=float(state.get('charged_wall_seconds',0));segmentation_gate=state.get('segmentation_gate','not_reached');stop_reason=None
    if set(manifest.case_id).issubset({v['case_id'] for v in records}):
        verify();print('Registered study already complete;no cases rerun,no results or time charges changed.');return
    # An interrupted in-flight case is recovered from its output if possible;
    # its entire90s allowance is charged when elapsed time cannot be established.
    if state.get('in_flight_case') and state['in_flight_case'] not in {v['case_id'] for v in records}:
        cid=state['in_flight_case'];f=OUT/'attempts'/(cid+'.json');r=json.loads(f.read_text()) if f.exists() else dict(case_id=cid,status='interrupted_no_result',accepted=False)
        row=manifest[manifest.case_id==cid].iloc[0].to_dict();records.append({**row,**r,'charged_attempt_seconds':90.,'time_charge_basis':'conservative full allowance after interruption;not measured runtime'});used+=90
    def persist(status,in_flight=None):
        pd.DataFrame(records,columns=None if records else ['case_id','status','accepted','charged_attempt_seconds']).to_csv(resultfile,index=False)
        pd.DataFrame(resources,columns=None if resources else ['case_id','event','available_at_start_bytes','estimated_solver_peak_bytes']).to_csv(resourcefile,index=False)
        s=dict(status=status,charged_wall_seconds=used,solver_wall_budget_seconds=1800,in_flight_case=in_flight,attempted=len(records),accepted=sum(bool(v.get('accepted')) for v in records),segmentation_gate=segmentation_gate,stop_reason=stop_reason,updated_UTC=datetime.now(timezone.utc).isoformat())
        temp=statefile.with_suffix('.tmp');temp.write_text(json.dumps(s,indent=2)+'\n');temp.replace(statefile)
    done={v['case_id'] for v in records};env=os.environ.copy();env.update(PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
    for row in manifest.to_dict('records'):
        cid=row['case_id']
        if cid in done:continue
        if row['stage']=='segmentation' and segmentation_gate=='not_reached':
            primary_ids=set(manifest[manifest.stage=='primary'].case_id);valid={v['case_id'] for v in records if v.get('accepted')};main_ids=set(manifest[manifest.stage!='segmentation'].case_id)
            durations=[float(v.get('charged_attempt_seconds',90)) for v in records if v.get('accepted') and int(v['size_vox'])==protocol['largest_ROI_vox']];projection=12*max(durations,default=90)*1.5
            if not primary_ids.issubset(valid):segmentation_gate='skipped_primary_numerical_gate_failed_or_incomplete'
            elif not main_ids.issubset(done):segmentation_gate='skipped_required_study_incomplete'
            elif not budget_allows(used) or used+projection>1800:segmentation_gate='skipped_insufficient_time_budget'
            else:segmentation_gate='permitted_primary_passed_and_budget_remaining'
            log('segmentation_gate',decision=segmentation_gate,projected12case_wall_seconds=projection,remaining_seconds=1800-used)
        if row['stage']=='segmentation' and not segmentation_gate.startswith('permitted'):continue
        if not budget_allows(used):stop_reason='insufficient_reserved_time_for_next_case';break
        available=psutil.virtual_memory().available;estimate=int(row['estimated_solver_peak_bytes'])
        if not memory_allows(estimate,available):
            stop_reason='live_memory_prelaunch_limit';resources.append(dict(case_id=cid,event='not_launched_memory_guard',available_at_start_bytes=available,estimated_solver_peak_bytes=estimate,limit_fraction=.5,UTC=datetime.now(timezone.utc).isoformat()));break
        if int(row['accessible_voxels_upper_bound'])>1_500_000:stop_reason='unknown_count_prelaunch_limit';break
        out=OUT/'attempts'/(cid+'.json');persist('running',cid);started_utc=datetime.now(timezone.utc).isoformat();begin=time.monotonic();p=subprocess.Popen([sys.executable,str(OUT/'solver_worker.py'),cid,str(out)],cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);child=psutil.Process(p.pid);peak=0;min_available=available;max_fraction=estimate/available;kill=None;samples=0
        while p.poll() is None:
            now_available=psutil.virtual_memory().available;min_available=min(min_available,now_available)
            try:rss=child.memory_info().rss
            except psutil.NoSuchProcess:rss=0
            peak=max(peak,rss);max_fraction=max(max_fraction,max(estimate,rss)/now_available);samples+=1
            if max(estimate,rss)>.5*now_available:kill='live_memory_limit';p.terminate();break
            if time.monotonic()-begin>=90:kill='parent90second_wall_limit';p.terminate();break
            time.sleep(.05)
        try:stdout,stderr=p.communicate(timeout=5)
        except subprocess.TimeoutExpired:p.kill();stdout,stderr=p.communicate()
        elapsed=time.monotonic()-begin;used+=elapsed
        if out.exists():result=json.loads(out.read_text())
        else:result={**row,'status':kill or 'worker_failed_without_result','accepted':False,'error':stderr[-3000:]}
        if kill:result.update(status=kill,accepted=False)
        peak=max(peak,int(result.get('worker_peak_RSS_bytes',0)));max_fraction=max(max_fraction,max(estimate,peak)/min_available)
        if max_fraction>.5 and not kill:kill='postrun_memory_acceptance_limit';result.update(status=kill,accepted=False)
        result.update(charged_attempt_seconds=elapsed,time_charge_basis='measured child-process wall including startup/source reading',resource_available_at_start_bytes=available,resource_min_available_bytes=min_available,resource_peak_worker_RSS_bytes=peak,resource_max_estimated_or_sampled_fraction=max_fraction,resource_poll_samples=samples,attempt_started_UTC=started_utc,parent_return_code=p.returncode)
        if stderr:(OUT/'attempts'/(cid+'_stderr.txt')).write_text(stderr)
        records.append(result);done.add(cid);resources.append(dict(case_id=cid,event='attempt_finished',UTC=started_utc,available_at_start_bytes=available,min_available_bytes=min_available,estimated_solver_peak_bytes=estimate,peak_worker_RSS_bytes=peak,peak_over_estimate=peak/estimate,max_estimated_or_sampled_fraction=max_fraction,limit_fraction=.5,samples=samples,elapsed_wall_seconds=elapsed,stop_reason=kill))
        persist('running');log('ROI_attempt',case_id=cid,status=result.get('status'),accepted=result.get('accepted'),factor=result.get('factor'),charged_wall_seconds=elapsed,budget_used_seconds=used);print(f"{len(records)}/{len(manifest)} {cid} f={result.get('factor')} {result.get('status')} {elapsed:.1f}s budget={used:.1f}/1800",flush=True)
        if kill or result.get('status')=='worker_exception':stop_reason=kill or 'worker_exception';break
    persist('stopped_resource_or_time_guard' if stop_reason else 'completed_registered_study')
    final=pd.DataFrame(records);acceptance=manifest.merge(final[['case_id','status','accepted','charged_attempt_seconds']] if len(final) else pd.DataFrame(columns=['case_id','status','accepted','charged_attempt_seconds']),on='case_id',how='left');acceptance['status']=acceptance.status.fillna('not_run_'+segmentation_gate if not stop_reason else 'not_run_'+stop_reason);acceptance['accepted']=acceptance.accepted.fillna(False).astype(bool);acceptance.to_csv(OUT/'solver_acceptance_log.csv',index=False)
    verify();print(json.dumps(json.loads(statefile.read_text()),indent=2))
if __name__=='__main__':main()
