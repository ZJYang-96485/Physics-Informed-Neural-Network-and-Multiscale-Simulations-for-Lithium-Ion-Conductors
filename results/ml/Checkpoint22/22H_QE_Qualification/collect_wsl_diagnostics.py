#!/usr/bin/env python3
"""Read-only WSL2/QE build diagnostics. Standard library only.

Never invokes pw.x,ld1.x,hp.x or any physical engine. No SCF,network,SSH,
credential inspection,software installation or arbitrary environment dump.
Only the requested JSON output is written. Metadata commands are time-bounded.
"""
import argparse,hashlib,json,os,platform,re,shutil,stat,subprocess,time
from pathlib import Path
from datetime import datetime,timezone

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()

def command(argv,timeout=15,max_chars=64000):
    if not argv or not argv[0]:return dict(status='unavailable',argv=argv)
    # Defense in depth:the collector never executes QE or a solver,even if a
    # caller changes a metadata command by accident.
    if Path(argv[0]).name in ['pw.x','ld1.x','hp.x','ph.x','neb.x','cp.x','vasp_std']:
        raise ValueError('Physical executable invocation is prohibited')
    try:
        r=subprocess.run(argv,capture_output=True,text=True,timeout=timeout,stdin=subprocess.DEVNULL,errors='replace')
        return dict(argv=argv,returncode=r.returncode,stdout=r.stdout[:max_chars],stderr=r.stderr[:4000],
          output_truncated=len(r.stdout)>max_chars,status='collected')
    except Exception as ex:return dict(argv=argv,status='failed',error_type=type(ex).__name__,error=str(ex))

def build_metadata(root):
    files=[]
    candidates=['make.inc','config.log','CMakeCache.txt','build/CMakeCache.txt',
      'include/qe_version.h','include/qe_git.h','include/configure.h','install/config.log']
    patterns=r'(?i)(version|nvfortran|nvhpc|cuda|cudart|cublas|cusolver|cufft|openacc|gpu|cc[0-9]{2,3}|compute_[0-9]+|sm_[0-9]+|__cuda|fflags|f90flags|ldflags|mpif90|blas_libs|lapack_libs|scalapack|cmake_cuda_architectures)'
    for rel in candidates:
        p=root/rel
        if not p.is_file():continue
        # Never retain whole build logs or unfiltered environment sections.
        with p.open('r',errors='replace') as f:text=f.read(2000000)
        selected=[line[:1000] for line in text.splitlines() if re.search(patterns,line) and not re.search(r'(?i)(password|secret|token|credential)',line)]
        files.append(dict(path=str(p),sha256=digest(p),size=p.stat().st_size,
           metadata_lines=selected[:200],input_truncated=p.stat().st_size>2000000,
           qualification_limit='Source/build-tree metadata;not proof this exact binary was produced by these logs'))
    return files

def pp_inventory(dirs):
    rows=[]
    for root in dirs:
        root=Path(root).expanduser()
        if not root.is_dir():rows.append(dict(path=str(root),exists=False));continue
        files=sorted(p for p in root.iterdir() if p.is_file() and p.suffix.lower()=='.upf')
        rows.append(dict(path=str(root.resolve()),exists=True,UPF_count=len(files),
            files=[dict(filename=p.name,bytes=p.stat().st_size,sha256=digest(p)) for p in files[:40]],
            listing_truncated=len(files)>40,payloads_copied=False))
    return rows

def collect(qe,pp_dirs):
    start=time.monotonic();kernel=platform.release()
    proc=Path('/proc/version');proc_text=proc.read_text() if proc.exists() else ''
    iswsl=platform.system()=='Linux' and bool(re.search('microsoft|wsl',kernel+' '+proc_text,re.I))
    result=dict(schema='CP22H_WSL_metadata_v1',collected_UTC=datetime.now(timezone.utc).isoformat(),
      OS=platform.system(),kernel=kernel,architecture=platform.machine(),WSL_detected=iswsl,
      physical_calculations=0,network_connections=0,QE_executable_invoked=False,
      credential_files_read=False,environment_dumped=False,installed_software=False)
    if not iswsl:
        result.update(status='wrong machine;WSL2 checks remain pending',elapsed_seconds=time.monotonic()-start)
        return result
    osrelease=Path('/etc/os-release');result['os_release']=osrelease.read_text() if osrelease.exists() else None
    memory=Path('/proc/meminfo');result['host_memory']=dict(re.findall(r'^(MemTotal|MemAvailable|SwapTotal|SwapFree):\s+(\d+\s+kB)',memory.read_text(),re.M)) if memory.exists() else {}
    result['logical_CPU_count']=os.cpu_count();result['CPU_metadata']=command([shutil.which('lscpu')])
    free=shutil.disk_usage(Path.cwd());result['working_storage']=dict(path=str(Path.cwd()),free_bytes=free.free,total_bytes=free.total)
    q=Path(qe).expanduser();result['requested_QE_path']=str(q)
    if q.is_file():
        q=q.resolve();root=q.parent.parent
        result['QE_binary']=dict(path=str(q),sha256=digest(q),bytes=q.stat().st_size,executable_bit=os.access(q,os.X_OK),
           ELF_magic=q.open('rb').read(4).hex(),runtime_execution_verified=False)
        result['binary_format']=command([shutil.which('file'),str(q)])
        result['ELF_metadata']=command([shutil.which('readelf'),'-h','-d','-p','.comment',str(q)])
        # ldd is intentionally omitted:readelf lists dependencies without invoking
        # a dynamic loader for a binary whose provenance is still being audited.
        result['linked_libraries_scope']='DT_NEEDED and RPATH/RUNPATH from readelf;runtime resolution remains pending'
        result['build_metadata']=build_metadata(root)
        result['GPU_native_code_inventory']=command([shutil.which('cuobjdump'),'--list-elf',str(q)])
        result['GPU_PTX_inventory']=command([shutil.which('cuobjdump'),'--list-ptx',str(q)])
        # Only explicitly supplied or existing installation-related PP locations.
        dirs=list(pp_dirs)
        if (root/'pseudo').is_dir():dirs.append(str(root/'pseudo'))
        if os.environ.get('ESPRESSO_PSEUDO'):dirs.append(os.environ['ESPRESSO_PSEUDO'])
        result['UPF_directories']=pp_inventory(dict.fromkeys(dirs))
    else:result['QE_binary']=dict(path=str(q),exists=False,status='reported path not present;provide actual path explicitly')
    result['NVIDIA_GPU_metadata']=command([shutil.which('nvidia-smi'),'--query-gpu=name,driver_version,memory.total,memory.free,compute_cap','--format=csv,noheader,nounits'])
    result['NVIDIA_driver_summary']=command([shutil.which('nvidia-smi')])
    result['NVHPC_compiler']=command([shutil.which('nvfortran'),'--version'])
    result['CUDA_compiler']=command([shutil.which('nvcc'),'--version'])
    result['NVHPC_accelerator_info']=command([shutil.which('nvaccelinfo')])
    result['MPI_version']=command([shutil.which('mpirun'),'--version'])
    result['status']='metadata collected;not a GPU runtime or SCF validation'
    result['elapsed_seconds']=time.monotonic()-start
    result['required_review']=['QE version/source/build-to-binary correspondence',
      'GPU architecture versus nativecode/PTX and driver/runtime/toolchain',
      'PAW/USPP+spin+Hubbard build support;no physical benchmark authorized',
      'actual runtime linking/memory and performance remain untested']
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--qe',required=True,help='Actual QE executable path;do not invent a path')
    p.add_argument('--pp-dir',action='append',default=[],help='Existing UPF directory;repeat as needed')
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--print-summary',action='store_true')
    args=p.parse_args();result=collect(args.qe,args.pp_dir)
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    if args.print_summary:
        print(json.dumps({k:result.get(k) for k in ['schema','OS','kernel','WSL_detected','status','QE_binary','NVIDIA_GPU_metadata','physical_calculations','QE_executable_invoked']},indent=2))
    print('Diagnostic JSON:',args.output.resolve())
    return 0 if result['WSL_detected'] else 2
if __name__=='__main__':raise SystemExit(main())
