"""Bounded, read-only VASP preflight. Never starts a DFT or scheduler job."""
import os,sys,shutil,subprocess,json,platform,re
from pathlib import Path
import pandas as pd
from common import ROOT,OUT,now,dump,sha
sys.dont_write_bytecode=True
def probe(cmd):
    try:
        r=subprocess.run(cmd,capture_output=True,text=True,timeout=8)
        return dict(command=cmd,returncode=r.returncode,stdout=r.stdout.strip(),stderr=r.stderr.strip())
    except Exception as e:return dict(command=cmd,error=str(e))
def main():
    start=now();bins=['vasp_std','vasp_gam','vasp_ncl','vasp','mpirun','mpiexec','sbatch','squeue','sinfo','srun','qsub','qstat','pw.x']
    found={k:shutil.which(k) for k in bins}
    rows=[dict(executable=k,path=v,available=v is not None,role='requested engine' if k.startswith('vasp') else 'MPI/scheduler/other engine;not a method substitution') for k,v in found.items()]
    pd.DataFrame(rows).to_csv(OUT/'DFT_executable_manifest.csv',index=False)
    env={}
    for key in ['VASP_PP_PATH','VASP_COMMAND','ASE_VASP_COMMAND','VASP_SCRIPT','POTCAR_PATH','SLURM_CLUSTER_NAME','SLURM_JOB_ID','PBS_JOBID','VASP_LICENSE_FILE']:
        value=os.environ.get(key)
        env[key]=dict(present=value is not None,value=value if key in ['VASP_PP_PATH','POTCAR_PATH'] else None)
    directories=[ROOT,Path.home()/'bin',Path.home()/'.local/bin',Path.home()/'vasp',Path.home()/'VASP',
        Path.home()/'pseudopotentials',Path('/opt/homebrew/share/vasp'),Path('/usr/local/bin'),Path('/opt/homebrew/bin')]
    directory_checks=[dict(path=str(p),exists=p.exists()) for p in directories]
    # Only explicit PAW paths are inspected;no guessed PAW payloads or scans of
    # credential stores. Approval is never inferred from a filename.
    explicit=[]
    for key in ['VASP_PP_PATH','POTCAR_PATH']:
        if os.environ.get(key):explicit.append(dict(variable=key,path=os.environ[key],exists=Path(os.environ[key]).exists()))
    ssh=Path.home()/'.ssh/config'
    ssh_info=dict(config_exists=ssh.exists(),host_block_count=0,scheduler_or_cluster_alias_identified=False,
                  remote_connections_attempted=0,credentials_read=False)
    if ssh.exists():
        aliases=re.findall(r'(?mi)^\s*Host\s+([^\n]+)',ssh.read_text())
        ssh_info.update(host_block_count=len(aliases),scheduler_or_cluster_alias_identified=any(re.search(r'\b(hpc|slurm|pbs|cluster)\b',x,re.I) for x in aliases))
    memory=probe(['/usr/sbin/sysctl','-n','hw.memsize']);cores=probe(['/usr/sbin/sysctl','-n','hw.physicalcpu'])
    mpi=probe([found['mpirun'],'--version']) if found['mpirun'] else None
    disk=shutil.disk_usage(ROOT)
    # Supplied source ASE runner is evidence only:placeholder PAW path,
    # nonspin/Gamma defaults and a NEB driver are not a licensed installation.
    template=ROOT/'results/ml/checkpoint18_sources/scripts__ase_run_vasp.py'
    templates=[dict(path=str(template.relative_to(ROOT)),sha256=sha(template),
        executable_approved=False,limit='archived source script;placeholder PP path;old nonspin NEB workflow;not run or reused as a launcher')]
    dump('existing_job_template_audit.json',templates)
    vasp_paths=[v for k,v in found.items() if k.startswith('vasp') and v]
    # A valid engine/PAW/authorization record is required before any benchmark.
    # A newly supplied nonstandard environment must be reviewed explicitly.
    ready=False
    result=dict(audited_UTC=start,platform=platform.platform(),architecture=platform.machine(),
      logical_cpus=os.cpu_count(),physical_cpus=int(cores['stdout']) if cores.get('returncode')==0 else None,
      memory_bytes=int(memory['stdout']) if memory.get('returncode')==0 else None,
      storage_total_bytes=disk.total,storage_free_bytes=disk.free,memory_probe=memory,CPU_probe=cores,MPI_version_probe=mpi,
      executables=found,configuration=env,checked_directories=directory_checks,explicit_PAW_directories=explicit,
      SSH_configuration_scope=ssh_info,VASP_executable_found=bool(vasp_paths),VASP_license_verified=False,
      approved_PAW_identity_verified=False,authorized_DFT_environment=ready,
      scheduler_allocation_verified=False,existing_project_scheduler_template_found=False,
      decision='NO-GO: no verified VASP+PAW+authorization/allocation bundle available',
      engine_switch=False,software_or_PAW_installed=False,DFT_jobs_started=0,
      timing_benchmark_executed=False,resource_prediction_available=False,
      environment_query_note='Initial direct sysctl was sandbox denied;this script can run under read-only escalation to capture actual hardware;absence from bounded paths is not proof of no installation anywhere')
    dump('DFT_environment_manifest.json',result)
    pd.DataFrame([dict(element=e,identity=None,version=None,sha256=None,ZVAL=None,ENMAX_eV=None,
        approved=False,status='not located/verified;do not guess or download') for e in ['Li','Mn','Si','O']]).to_csv(OUT/'PAW_identity_hash_registry.csv',index=False)
    dump('resource_and_failure_log.json',dict(audited_UTC=now(),DFT_jobs=0,core_hours=0,DFT_wall_seconds=0,
      DFT_peak_memory_bytes=None,SCF_iterations=0,ionic_steps=0,queue_wait_seconds=0,
      failed_DFT_calculations=0,completed_DFT_calculations=0,incomplete_DFT_calculations=0,
      preflight_blockers=['VASP executable not located in bounded paths','license/use authorization not verified','approved PAW identities/ZVAL/hash absent','no identified scheduler allocation'],
      scope='not started is distinct from failed or incomplete;MPI availability does not supply VASP'))
    print(json.dumps({k:result[k] for k in ['physical_cpus','memory_bytes','storage_free_bytes','VASP_executable_found','authorized_DFT_environment','decision']}))
if __name__=='__main__':main()
