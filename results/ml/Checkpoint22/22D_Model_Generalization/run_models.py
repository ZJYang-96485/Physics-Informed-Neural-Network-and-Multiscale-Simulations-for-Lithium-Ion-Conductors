"""Sequential,resumable model jobs with persisted wall/fit/RAM accounting."""
import sys,os,json,time,subprocess
from datetime import datetime,timezone
sys.dont_write_bytecode=True
import psutil,pandas as pd
from preflight import OUT,ROOT,sha,dump,verify,log

def main():
    verify();p=json.loads((OUT/'experimental_protocol_v1.json').read_text());budget=p['resource_budget'];statepath=OUT/'run_state.json'
    state=json.loads(statepath.read_text()) if statepath.exists() else dict(charged_worker_wall_seconds=0.,completed_jobs=[],estimator_fit_calls=0,attempts=[])
    assert not state.get('in_flight_job'),'Interrupted worker must be audited and conservatively charged before resume'
    jobs=[]
    for fold in range(5):
        for task in ['B','C']:
            legacy=f'{task}_outer{fold}'
            if legacy in state['completed_jobs']:jobs.append((legacy,task,['--fold',str(fold)]))
            else:
                for seed in p['seeds']:jobs.append((f'{task}_outer{fold}_seed{seed}',task,['--fold',str(fold),'--seed',str(seed)]))
    for r in pd.read_csv(OUT/'generalization_split_manifest.csv').itertuples():
        for task in ['B','C']:jobs.append((task+'_'+r.split_id,task,['--sensitivity',r.split_id]))
    if 'all_data_inference' in state['completed_jobs']:jobs.append(('all_data_inference','ALL',['--deployment']))
    else:
        for task in ['B','C']:jobs.append((task+'_all_data_inference',task,['--deployment']))
    stop=None
    for name,task,args in jobs:
        if name in state['completed_jobs']:continue
        if state['charged_worker_wall_seconds']>=budget['total_worker_wall_seconds']-60:stop='total_worker_wall_budget';break
        if state['estimator_fit_calls']>=budget['max_fit_calls']-300:stop='fit_call_budget_reserve';break
        available=psutil.virtual_memory().available;estimate=1024**3
        if estimate>.5*available:stop='prelaunch_memory_limit';break
        folder=OUT/'jobs'/name;folder.mkdir(parents=True,exist_ok=True)
        assert not (folder/'job_result.json').exists(),'Unregistered prior job needs review'
        state['in_flight_job']=name;dump(statepath,state);start=time.monotonic();minavail=available;peak=0;cpu=0.;samples=0;maximum=estimate/available;kill=None
        env=os.environ.copy();env.update(PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
        with (folder/'stdout.txt').open('w') as stdout,(folder/'stderr.txt').open('w') as stderr:
            worker=subprocess.Popen([sys.executable,str(OUT/'model_worker.py'),'--task',task,*args,'--folder',str(folder.relative_to(OUT))],cwd=ROOT,env=env,stdout=stdout,stderr=stderr);child=psutil.Process(worker.pid)
            while worker.poll() is None:
                av=psutil.virtual_memory().available;minavail=min(av,minavail)
                try:rss=child.memory_info().rss;ct=child.cpu_times();cpu=max(cpu,ct.user+ct.system)
                except psutil.NoSuchProcess:rss=0
                peak=max(peak,rss);maximum=max(maximum,max(estimate,rss)/av);samples+=1
                elapsed=time.monotonic()-start
                if rss>budget['max_worker_RSS_bytes'] or max(estimate,rss)>.5*av:kill='live_memory_guard'
                if elapsed>budget['per_job_wall_seconds'] or elapsed+state['charged_worker_wall_seconds']>=budget['total_worker_wall_seconds']:kill='worker_wall_guard'
                progress=folder/'progress.json'
                if progress.exists():
                    try:count=json.loads(progress.read_text())['fit_calls']
                    except (json.JSONDecodeError,KeyError):count=0
                    if count+state['estimator_fit_calls']>budget['max_fit_calls']:kill='fit_call_guard'
                if kill:worker.terminate();break
                time.sleep(.2)
            try:worker.wait(timeout=5)
            except subprocess.TimeoutExpired:worker.kill();worker.wait()
        elapsed=time.monotonic()-start;state['charged_worker_wall_seconds']+=elapsed
        result=json.loads((folder/'job_result.json').read_text()) if (folder/'job_result.json').exists() else {}
        peak=max(peak,result.get('peak_RSS_bytes',0));maximum=max(maximum,max(peak,estimate)/minavail)
        progress=json.loads((folder/'progress.json').read_text()) if (folder/'progress.json').exists() else {}
        count=result.get('estimator_fit_calls',progress.get('fit_calls',0));state['estimator_fit_calls']+=count
        ok=worker.returncode==0 and result.get('status')=='completed' and not kill and maximum<=.5
        record=dict(job_id=name,task=task,completed=ok,exit_code=worker.returncode,status=kill or ('completed' if ok else 'worker_error'),charged_wall_seconds=elapsed,estimator_fit_calls=count,peak_RSS_bytes=peak,available_at_start_bytes=available,minimum_available_bytes=minavail,planning_estimate_bytes=estimate,maximum_memory_fraction=maximum,CPU_seconds=cpu,poll_samples=samples,UTC=datetime.now(timezone.utc).isoformat())
        state['attempts'].append(record);state['in_flight_job']=None
        if ok:state['completed_jobs'].append(name)
        state['status']='running' if ok else 'stopped_worker_issue';dump(statepath,state);pd.DataFrame(state['attempts']).to_csv(OUT/'resource_and_fit_log.csv',index=False);log('model_job',**record)
        print(name,record['status'],f'{elapsed:.1f}s',f"fits={count},budget={state['charged_worker_wall_seconds']:.1f}/7200",flush=True)
        if not ok:stop=record['status'];break
    state['status']='completed_registered_study' if len(state['completed_jobs'])==len(jobs) else 'stopped_with_incomplete_tasks';state['stop_reason']=stop;state['planned_jobs']=len(jobs);state['not_completed_jobs']=[j[0] for j in jobs if j[0] not in state['completed_jobs']];dump(statepath,state);verify()
    print(json.dumps({k:v for k,v in state.items() if k not in ['attempts','completed_jobs']},indent=2))
if __name__=='__main__':main()
