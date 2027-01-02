"""Windows-only supervised 24S panel. Single child, guarded coordinator writes, no Git operations."""
import sys,os,time,subprocess,datetime as dt,json,hashlib,argparse
from pathlib import Path
from verify import manifest,check,sha,ROOT
import space_guard as sg

def now():
    return dt.datetime.now(dt.timezone.utc)

def production_deadline(s):
    end=dt.datetime.fromisoformat(s.replace('Z','+00:00'))
    check(end.utcoffset()==dt.timedelta(0),'Use UTC deadline with Z suffix')
    remaining=(end-now()).total_seconds()
    check(7200 < remaining <= 15*3600,'Check deadline. Last two hours are reserved for finishing.')
    return time.monotonic()+remaining-7200

def guard(run,token,deadline):
    check(time.monotonic()<deadline,'Production cutoff. Preserve the final two hours.')
    s=sg.system_snapshot()
    check(s['volume_token']==token,'Volume identity has changed')
    check(s['resource_ok'],'AC or available RAM hold')
    usage=sg.tree_mib(run,True)
    state=sg.assess({k:sg.free_mib(k) for k in ('C','D')},'D',usage,True,'compact',8,False,{})
    check(state['status']=='OK','Storage hold '+json.dumps(state))
    return state

def supervise(cmd,inspect,as_text=False):
    inspect()
    t=time.monotonic()
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,stdin=subprocess.DEVNULL)
    try:
        while True:
            try:
                out,err=p.communicate(timeout=5)
                break
            except subprocess.TimeoutExpired:
                inspect()
                check(time.monotonic()-t<1800,'Panel job took >30 min. Check resource use.')
        inspect()
        check(p.returncode==0,'Worker exited '+str(p.returncode)+' '+err.decode('utf8','replace')[-1100:])
        check(len(out)<2**20,'Unexpected worker output size')
        return out.decode('utf8') if as_text else json.loads(out.decode('utf8'))
    finally:
        if p.poll() is None:
            p.kill()
            p.communicate()

def commit(folder,name,data,inspect):
    inspect()
    dest=folder/name
    check(not dest.exists(),'Refusing to replace '+name)
    tmp=folder/(name+'.'+str(time.time_ns())+'.pending')
    buf=json.dumps(data,sort_keys=True,allow_nan=False,separators=(',',':')).encode('utf8')
    wire=hashlib.sha256(buf).hexdigest().encode('ascii')+b'\n'+buf
    check(len(wire)<2**20,'Large receipt')
    with tmp.open('xb') as f:
        f.write(wire)
        f.flush()
        os.fsync(f.fileno())
    inspect()
    # A .pending file is never accepted as a complete result.
    tmp.rename(dest)

def read(folder,name):
    digest,buf=(folder/name).read_bytes().split(b'\n',1)
    check(hashlib.sha256(buf).hexdigest()==digest.decode('ascii'),'Bad receipt '+name)
    return json.loads(buf.decode('utf8'))

def run_series(folder,invoke,inspect,identity):
    inspect()
    if not folder.exists():folder.mkdir()
    head='identity.rcpt'
    if not (folder/head).exists():
        check(not any(folder.iterdir()),'Expected empty uninitialized directory')
        commit(folder,head,identity,inspect)
    check(read(folder,head)==identity,'Different kit, source, runtime or deadline on resume')
    groups=invoke(['--plan'])
    def batch(stage,sets,lock=None):
        for g in sets:
            for sd in groups[g]:
                inspect()
                fname=f'{sd}_{stage}.rcpt'
                if (folder/fname).exists():
                    z=read(folder,fname)
                else:
                    print('START',g,sd,stage,now().isoformat(),flush=True)
                    z=invoke(['--seed',str(sd),'--stage',stage]+(['--expect',lock] if lock else []))
                    check((z['cohort'],z['parent'],z['stage'])==(g,str(sd),stage),'Mismatched worker')
                    if lock:z['predictions_locked']=lock
                    commit(folder,fname,z,inspect)
                check((z['cohort'],z['parent'],z['stage'])==(g,str(sd),stage),'Mismatched job')
                check(z.get('predictions_locked')==lock,'Receipt belongs to another prediction lock')
    batch('coarse',['train','blind','shift'])
    batch('fine',['train'])
    receipt=['--receipts',str(folder)]
    locked=invoke(receipt)
    if not (folder/'lock.rcpt').exists():
        check(not any((folder/f'{p}_fine.rcpt').exists() for g in ['blind','shift'] for p in groups[g]),'Prior exposure')
        commit(folder,'lock.rcpt',locked,inspect)
    check(read(folder,'lock.rcpt')==locked,'Frozen predictions changed')
    key=locked['lock_sha256']
    print('Prediction lock',key,flush=True)
    batch('fine',['blind','shift'],key)
    results=invoke(receipt+['--expect',key])
    check(results['lock_checked'],'No lock verification')
    if not (folder/'scores.rcpt').exists():commit(folder,'scores.rcpt',results,inspect)
    check(read(folder,'scores.rcpt')==results,'Score replay differs')
    print('COMPLETE',folder,flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',required=True)
    parser.add_argument('--token',required=True)
    parser.add_argument('--q',required=True,type=Path)
    parser.add_argument('--deadline',required=True,help='Original 15h deadline, UTC ISO time ending Z')
    a=parser.parse_args()
    check(os.name=='nt' and __debug__,'Windows only. Use Python without -O')
    deadline=production_deadline(a.deadline)
    raw=sg.path_spec(a.run,'')[0]
    run=Path(raw)
    inspect=lambda:guard(run,a.token,deadline)
    print('Admission',inspect(),flush=True)
    # Exclusive Windows handle, automatically released by OS on process exit.
    import msvcrt
    with (run/'panel.lock').open('a+b') as lease:
        lease.seek(0)
        msvcrt.locking(lease.fileno(),msvcrt.LK_NBLCK,1)
        inspect()
        scratch=run/'temp'
        scratch.mkdir(exist_ok=True)
        for k in ('TEMP','TMP','TMPDIR','XDG_CACHE_HOME','MPLCONFIGDIR'):
            os.environ[k]=str(scratch)
        os.environ.update(PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1')
        manifest(ROOT)
        pin=json.loads((ROOT/'inputs.json').read_text(encoding='utf8'))['manifests']['24Q']
        q=a.q.resolve()
        manifest(q,pin)
        identity=dict(kit=sha(ROOT/'SHA256SUMS.txt'),source=pin['sha256'],deadline=a.deadline,
                      token=a.token,python=sys.version)
        def invoke(extra):
            cmd=[sys.executable,'-B',str(ROOT/'tools'/'panel.py'),'--q',str(q),*extra]
            return supervise(cmd,inspect)
        run_series(run/'panel',invoke,inspect,identity)
        print('Final check',inspect())
if __name__=='__main__':
    try:main()
    except Exception as e:
        print('STOP. Keep completed receipts. '+str(e),file=sys.stderr)
        sys.exit(2)
