"""Ingest returned metadata and update existing environment artifacts only.

Input is data,never shell code. Does not probe the local Mac,connect remotely,
run QE,launch a benchmark or grant execution approval. Missing evidence stays
pending. A complete-looking record is still static evidence,not runtime proof.
"""
import argparse,json,re,hashlib
from pathlib import Path
from common import OUT,now,dump,sha

def evaluate(data):
    checks=[]
    def add(name,status,evidence):checks.append(dict(check=name,status=status,evidence=evidence))
    if data is None:
        for name in ['WSL2 OS/kernel','QE executable path/hash','QE version7.6','build options and source/binary linkage',
           'RTX5080/CUDA architecture','GPU memory','hostmemory','MPI implementation','available storage','GPU nativecode/PTX','linked libraries']:
            add(name,'PENDING','Diagnostic postponed by user;no Mac substitute or remote probe.')
        return dict(status='PENDING',received=False,checks=checks,static_environment_qualified=False,
          actual_QE_verified=False,GPU_runtime_verified=False,physical_execution_authorized=False)
    if not isinstance(data,dict):raise ValueError('Diagnostic must be a JSON object')
    if data.get('schema')!='CP22H_WSL_metadata_v1':raise ValueError('Unrecognized diagnostic schema;do not infer fields')
    def obj(key):
        v=data.get(key,{})
        if isinstance(v,dict):return v
        add(key,'INCONSISTENT','Expected a metadata object;received '+type(v).__name__)
        return {}
    if data.get('physical_calculations',0)!=0 or data.get('QE_executable_invoked',False):
        add('collection scope','INCONSISTENT','Record indicates engine/physical invocation;manual review required,not retrospectively authorized.')
    osok=data.get('OS')=='Linux' and data.get('WSL_detected') is True and bool(re.search('WSL2|microsoft-standard',str(data.get('kernel','')),re.I))
    add('WSL2 OS/kernel','PASS_STATIC' if osok else 'INCONSISTENT','Reported Linux/WSL kernel fields;no host substitution.')
    binary=obj('QE_binary');digest=str(binary.get('sha256',''))
    exeok=bool(re.fullmatch('[0-9a-fA-F]{64}',digest) and binary.get('ELF_magic')=='7f454c46' and binary.get('executable_bit') is True and str(binary.get('path','')).startswith('/'))
    add('QE executable path/hash','PASS_STATIC' if exeok else 'PENDING','Need actual absolute path,executableELF and fullSHA256;binary not invoked.')
    builds=data.get('build_metadata',[])
    if not isinstance(builds,list):add('build_metadata','INCONSISTENT','Expected list of bounded build-file records');builds=[]
    lines=[line for row in builds if isinstance(row,dict) for line in row.get('metadata_lines',[]) if isinstance(line,str)]
    text='\n'.join(lines)
    versionlines=[s for s in lines if re.search(r'(?i)(qe_version|version_number|define\s+VERSION|version\s*=)',s)]
    versions=set(re.findall(r'(?<!\d)(7\.\d+(?:\.\d+)?)(?!\d)','\n'.join(versionlines)))
    versionok=bool(versions) and all(v=='7.6' or v.startswith('7.6.') for v in versions)
    add('QE version7.6','PASS_STATIC' if versionok else ('INCONSISTENT' if versions else 'PENDING'),
      'Versionstrings: '+str(sorted(versions))+';source/build strings alone do not prove binary linkage.')
    flags=bool(re.search(r'__CUDA|QE_ENABLE_CUDA\s*[:=].*ON|--with-gpu.*cuda|-cuda|__OPENACC',text,re.I))
    add('GPU build options','PASS_STATIC' if flags else 'PENDING','Relevant bounded build lines;absence or ambiguity requires original build evidence.')
    gpu=obj('NVIDIA_GPU_metadata');stdout=str(gpu.get('stdout',''))
    parsed=[]
    for line in stdout.splitlines():
        parts=[x.strip() for x in line.split(',')]
        if len(parts)>=5:
            try:parsed.append(dict(name=parts[0],driver=parts[1],total_MiB=float(parts[2]),free_MiB=float(parts[3]),compute_capability=parts[4]))
            except ValueError:pass
    matching=[x for x in parsed if '5080' in x['name']]
    archok=bool(matching and all(x['compute_capability']=='12.0' for x in matching))
    add('RTX5080 architecture','PASS_STATIC' if archok else ('INCONSISTENT' if parsed else 'PENDING'),
        'Official NVIDIA table assigns RTX5080 compute12.0;actual returned model/capability required.')
    add('GPU memory','PASS_STATIC' if matching and all(x['total_MiB']>0 and 0<=x['free_MiB']<=x['total_MiB'] for x in matching) else 'PENDING',
        str(matching)+';inventory does not establish127atom fit.')
    compiler=str(obj('NVHPC_compiler').get('stdout',''))+str(obj('NVHPC_compiler').get('stderr',''))
    cuda=str(obj('CUDA_compiler').get('stdout',''))+str(obj('CUDA_compiler').get('stderr',''))
    add('CUDA/NVHPC versions','PASS_STATIC' if compiler.strip() and cuda.strip() and obj('NVHPC_compiler').get('returncode')==0 and obj('CUDA_compiler').get('returncode')==0 else 'PENDING',
        'Review actual compiler/runtime/driver compatibility against NVIDIA release notes;version presence is not full compatibility.')
    native=str(obj('GPU_native_code_inventory').get('stdout',''))
    ptx=str(obj('GPU_PTX_inventory').get('stdout',''))
    native120=bool(re.search(r'sm_?120|cc120',native))
    add('GPU nativecode/PTX','PASS_STATIC' if native120 else 'PENDING',
        'Nativecc120 present' if native120 else ('PTX present;forwardJIT/driver compatibility needs review' if ptx.strip() else 'Embedded GPU code evidence missing;may also reside in linked libraries.'))
    mem=obj('host_memory')
    memok=all(re.fullmatch(r'\d+\s+kB',str(mem.get(k,''))) for k in ['MemTotal','MemAvailable'])
    add('hostmemory','PASS_STATIC' if memok else 'PENDING',str(mem)+';do not substitute Mac memory.')
    mpi=obj('MPI_version');add('MPI implementation','PASS_STATIC' if mpi.get('returncode')==0 and str(mpi.get('stdout','')).strip() else 'PENDING','Actual MPI metadata required;not a parallel-runtime benchmark.')
    disk=obj('working_storage');add('available storage','PASS_STATIC' if isinstance(disk.get('free_bytes'),(int,float)) and disk['free_bytes']>0 else 'PENDING',str(disk))
    linked=str(obj('ELF_metadata').get('stdout',''));add('linked libraries','PASS_STATIC' if 'NEEDED' in linked else 'PENDING','readelf dependency names only;runtime resolution not executed.')
    add('source-to-binary build correspondence','PENDING','Sourceheader/configflags and binaryhash are recorded separately;review matching build record/buildID,not assumed identical.')
    return dict(status='REVIEW_REQUIRED',received=True,checks=checks,GPU_devices=parsed,version_strings=sorted(versions),
      static_environment_qualified=False,actual_QE_verified=False,GPU_runtime_verified=False,
      physical_execution_authorized=False,manual_review_required=True,
      note='No automatic GO or authorization. A returned diagnostic closes only evidenced metadata checks.')

def render(result):
    lines=['# Checkpoint 22H — QE environment verification','',
      '**WSL2 verification remains pending/requires review. No QE or GPU benchmark is authorized.**',
      '', 'The user postponed the diagnostic until tomorrow. This checkpoint continues independent PP qualification without using macOS hardware as a WSL substitute. No remote connections,credential inspection,installation or engine invocation occur.',
      '', '| Check | Status | Evidence |','|---|---|---|']
    for r in result['checks']:lines.append('| '+r['check']+' | '+r['status']+' | '+r['evidence'].replace('|','/').replace('\n',' ')+' |')
    lines += ['', 'Use [the collector](collect_wsl_diagnostics.py) and [exact return instructions](WSL_DIAGNOSTIC_INSTRUCTIONS.md). After receiving the full JSON, run:', '',
      '```sh','python3 integrate_wsl_diagnostics.py --diagnostic /actual/path/to/cp22h_wsl_diagnostics.json','```','',
      'The importer treats JSON as data,stores its checksum,and updates this same report and `QE_build_manifest.json`. Missing/inconsistent fields are retained. It never executes embedded commands or authorizes calculations. Refresh the review notebook and artifact manifests after integration using the README commands.', '',
      'Official [NVIDIA GPU metadata](https://developer.nvidia.com/cuda/gpus) lists RTX5080 as compute12.0. [NVHPC25.3 release notes](https://docs.nvidia.com/hpc-sdk/archive/25.3/hpc-sdk-release-notes/index.html) introduced cc100/cc120 with CUDA12.8. Actual binary nativecode/PTX,compiler/runtime/driver and dependencies must be matched. A CUDA-enabled banner or successful carbon workload alone does not verify the intended spin/PAW/Hubbard build or127atom feasibility.', '',
      'QE version,source/build-to-binary correspondence,actual GPU memory,hostmemory,MPI and storage must be supplied from WSL. Static metadata is distinct from runtime correctness. No SCF is permitted to fill those gaps in22H.']
    (OUT/'Checkpoint22H_QE_Environment_Verification.md').write_text('\n'.join(lines)+'\n')

def main():
    p=argparse.ArgumentParser();p.add_argument('--diagnostic',type=Path);args=p.parse_args()
    if args.diagnostic:
        assert args.diagnostic.is_file() and args.diagnostic.stat().st_size<=3000000
        data=json.loads(args.diagnostic.read_text())
        result=evaluate(data)
        dump('sources/received_wsl_diagnostics.json',data)
        result.update(input_path=str(args.diagnostic.resolve()),input_sha256=sha(args.diagnostic),integrated_UTC=now())
    else:
        existing=OUT/'sources/received_wsl_diagnostics.json'
        result=evaluate(json.loads(existing.read_text())) if existing.exists() else evaluate(None)
        result['updated_UTC']=now()
    dump('QE_build_manifest.json',result);render(result)
    print(json.dumps(dict(received=result['received'],status=result['status'],physical_execution_authorized=False)))
if __name__=='__main__':main()
