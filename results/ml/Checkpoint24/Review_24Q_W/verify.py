"""Local-only verification. Use ordinary Python, no -O. No archive paths by default."""
from pathlib import Path
import argparse,os,sys,hashlib,subprocess as sp,json,time,csv,gzip,io
ROOT=Path(__file__).resolve().parent
def digest(b):return hashlib.sha256(b).hexdigest()
def read(name):return json.loads((ROOT/name).read_bytes())
def manifest():
    lines=(ROOT/'SHA256SUMS.txt').read_text('utf8').splitlines()
    seen=set()
    for row in lines:
        h,name=row.split('  ',1)
        f=ROOT/name
        assert (f.resolve().is_relative_to(ROOT) and name not in seen and not f.is_symlink() and
                digest(f.read_bytes())==h),name
        seen.add(name)
    assert 'verify.py'in seen and 'DECISION.md'in seen
    print('Verified',len(seen),'listed files')
def registered():
    plan=read('registration.json');pins=plan['simulation'].copy()
    assert plan['initial_plan_sha256']==pins['plan.json']==digest((ROOT/'plan.json').read_bytes())
    assert plan['pin']==read('sources.json')['commit']
    pins.update({'detection/'+k:v for k,v in read('detection/implementation.json')['pins'].items()})
    for p in read('parser_update.json')['patches']:
        data=(ROOT/p['path']).read_bytes()
        assert digest(data)==p['after'] and data.count(p['by'].encode())==1
        assert digest(data.replace(p['by'].encode(),p['replace'].encode()))==pins[p['path']]==p['before']
        pins[p['path']]=p['after']
    for k,v in pins.items():assert digest((ROOT/k).read_bytes())==v,k
    print('Restored original parser hashes in memory. Frozen solver, protocol, observer and plan passed.')
def census():
    z=ROOT/'simulation'
    jobs=list(csv.DictReader(io.StringIO(gzip.decompress((ROOT/'provenance/jobs.csv.gz').read_bytes()).decode())))
    cases=json.loads(gzip.decompress((z/'cases.json.gz').read_bytes()))
    cross=json.loads(gzip.decompress((z/'cross.json.gz').read_bytes()))
    actual={k for k,r in cases.items() if r['source']=='new'}|set(cross)
    assert {r['name'][2:] for r in jobs if r['name'].startswith('q_') and r['result']=='pass'}==actual
    blocks=json.loads(gzip.decompress((ROOT/'provenance/blocks.json.gz').read_bytes()))
    for row in blocks:
        keys=set(row['keys'])
        assert keys&actual==set(row['finished'])
        if row['status']=='verified':assert keys<=actual
        else:assert row['reason']
    sig={};lst=csv.DictReader(io.StringIO(gzip.decompress((ROOT/'detection/signals.csv.gz').read_bytes()).decode()))
    for r in lst:
        p,h,d=r['parent'],r['history'],r['placement']
        g=tuple(float(cases[f'{p}_{m}{o}_{h}_64_{d}_1_base']['events'][2]['mV']) for m in 'BS' for o in 'FR')
        expected=(abs(g[0]-g[1])-abs(g[2]-g[3]))*1000*(-1 if int(r['reverse'])else 1)
        assert abs(expected-float(r['truth_uV']))<1.e-6
        assert int(r['call'])+int(r['opposite'])+int(r['abstain'])==4096
        sig[p,h,d]=sig.get((p,h,d),0)+1
    targets={tuple(k.split('_')[i] for i in (0,2,4)) for k in cases if '_SF_' in k and '_64_' in k}
    assert set(sig)==targets and set(sig.values())=={13*3*2}
    print('Matched job ledger, scheduled omissions and all',len(sig),'physical detector inputs')
def run(*args):
    print('+',' '.join(map(str,args)),flush=True)
    sp.run([sys.executable,'-B',*args],check=True,cwd=ROOT)
def main():
    if not __debug__:raise SystemExit('Do not use -O')
    parser=argparse.ArgumentParser()
    parser.add_argument('--sample',action='store_true',help='also recompute a four-arm pulse, a second solver and two EBSD demonstrations')
    parser.add_argument('--archive24p',type=Path,help='also verify the original 24P release and rerun retrospective pulse and MJ1 analysis')
    parser.add_argument('--hash-only',action='store_true')
    opt=parser.parse_args();t=time.monotonic()
    for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','BLIS_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS']:os.environ[k]='1'
    os.environ.update(PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',PYTHONIOENCODING='utf8')
    manifest();registered()
    if opt.hash_only:return
    census()
    for f in ['simulation/assessment.py','simulation/audit.py','simulation/geometry.py','simulation/planes.py','simulation/surface.py','simulation/budget.py',
              'experiment/verify.py','materials/verify.py','ebsd/verify.py','ebsd/verify_halves.py','detection/exact.py','detection/study.py','synthesis.py']:
        run(f)
    if opt.sample:
        for a in ['BF','BR','SF','SR']:run('simulation/location.py',f'48_{a}_A_32_0_1_base')
        run('simulation/location.py','48_SF_A_32_0_1_base','--independent')
        run('ebsd/demo.py')
        run('ebsd/halves.py','--paired')
    if opt.archive24p:
        p=opt.archive24p.resolve()
        run('simulation/audit.py',p)
        run('experiment/evidence.py',p)
    manifest()
    print('All requested checks passed in %.1f s'%(time.monotonic()-t))
if __name__=='__main__':main()
