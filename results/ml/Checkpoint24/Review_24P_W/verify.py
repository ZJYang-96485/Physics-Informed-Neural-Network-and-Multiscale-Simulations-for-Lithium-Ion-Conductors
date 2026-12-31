"""Offline review verifier. All inputs must be beneath this review folder."""
import sys,os,subprocess,hashlib,json,csv,gzip,io,re,argparse
from pathlib import Path
if not __debug__:
    raise RuntimeError("Use an interpreter with assertions enabled.")
base=Path(__file__).resolve().parent
for name in ('OMP','OPENBLAS','MKL','NUMEXPR','VECLIB','BLIS'):
    os.environ[name+'_NUM_THREADS']='1'
os.environ['VECLIB_MAXIMUM_THREADS']='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
os.environ['PYTHONIOENCODING']='utf-8'
os.environ.pop('PYTHONOPTIMIZE',None)
def sha(file):
    with file.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify_files():
    manifest=(base/'SHA256SUMS.txt').read_text('utf8').splitlines()
    names=set()
    for line in manifest:
        tag,s=line.split('  ',1)
        p=base/s
        assert p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(base)
        assert tag==sha(p) and s not in names,s
        names.add(s)
    plan=json.loads((base/'prespecification.json').read_bytes())
    assert all(sha(base/p)==v for p,v in plan['published'].items())
    print('SHA-256 and six plan checks passed for',len(names),'listed files',flush=True)
def records(s):
    p=base/s
    raw=gzip.decompress(p.read_bytes()) if s.endswith('.gz') else p.read_bytes()
    return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
def check_sources():
    # Link the citation register to the pre-outcome register and the separate raw CSV evidence.
    register=records('DATA_PROVENANCE.csv')
    assert len(register)==len({r['filename'] for r in register})==12
    fixed=json.loads((base/'exposure.json').read_bytes())['fixed_inputs']
    sparse=json.loads((base/'raw/tables/source.json').read_bytes())
    books={q['file']:q for q in records('mj1/data/books.csv.gz')}
    assert len(books)==8 and sum(int(x['raw_rows']) for x in books.values())==2375352
    verified=set()
    for row in register:
        kind=row['stage']
        evidence=base/row['local_evidence']
        assert evidence.is_file() and evidence.resolve().is_relative_to(base)
        assert row['license']=='CC BY 4.0' and row['authors'] and row['doi'] and row['version']
        if kind=='original CSV':
            assert sparse['member']==row['filename'] and sparse['declared_md5']==row['declared_member_md5']
            if row['sha256_scope']=='entire member':
                receipt=json.loads(evidence.read_bytes())
                assert receipt['verified_md5'] and receipt['md5']==sparse['declared_md5']
                assert receipt['size']==int(row['declared_or_member_bytes'])==272569809
                assert receipt['n']==receipt['structured']['compared']==1375794
                assert not any(receipt[k] for k in ['invalid','repeated','nonsequential'])
                s=receipt['structured']
                assert s['unequal']==[0]*4 and s['command_disagreement']==0 and not any(s['nonfinite_by_col'].values())
                assert s['DataSet_nonunit_steps']==1 and s['DataSet_first_gaps_row_group_stride_s'][0][:3]==[1444,2,2]
                for key in ['Ah_Ah','Wh_Wh']:
                    assert s[key]['decreases']==receipt['downward_counter_steps_at_charge_start']==36
                    assert s[key]['changes_within_pause']==0
                assert receipt['counters_match_sparse']
                assert receipt['excerpt_sha256']==sha(base/'raw/tables/instrument.csv.gz')
            else:
                receipt=max(sparse['prefixes'],key=lambda s:s['size'])
                assert receipt['size']==166199296 and row['sha256_scope'].startswith('prefix only')
            assert receipt['sha256']==row['sha256']
        elif kind=='published workflow':
            assert sha(evidence)==row['sha256']==sparse['workflow']
        else:
            if kind=='initial test workbook':
                key=row['filename']
                assert books[key]['sha256']==row['sha256']
            elif kind=='structured measurements':
                key='charge.parquet'
                assert row['sha256']==sparse['parquet']
            else:
                assert kind=='published commands'
                key='charge.json'
            assert fixed[key]==row['sha256']
            verified.add(key)
    assert len(verified)==10
    print('Checked 12 source identities and digest scopes against source receipts',flush=True)

def reconcile():
    sys.path.insert(0,str(base/'physics'))
    from sphere import predict
    from experiment import load
    z=load()
    data=records('detection/tables/signals.csv')
    for row in data:
        mesh,shift,arm,history=[row[k]for k in ('mesh','placement','arm','hist')]
        sub=round(.5/float(row['h_s']))
        key='_'.join((row['parent'],arm,'coupled',mesh,shift,str(sub),history,'0'))
        r=z[key]['events'] if row['law']=='coupled' else predict(arm[-1],history,.5/sub)
        assert float(row['pre_mV'])==4000
        for k,j in zip(('load_mV','r2_mV','r10_mV','r120_mV'),(2,4,5,8)):
            assert abs(float(row[k])-r[j]['mV'])<1e-6,key
    cases=records('mj1/scores/primary.csv.gz')
    assert len(cases)==204 and {int(r['cell']) for r in cases}=={5,6,7,8}
    for r in cases:
        err=1000*(float(r['predicted_delta_Ah'])-float(r['measured_delta_Ah']))
        assert abs(float(r['Q_error_mAh'])-err)<1.e-6
    kuhn=records('kuhn/case.csv.gz')
    for m in ('fixed','secant'):
        for candidate in ('coupled','sphereA'):
            use=[r for r in kuhn if r['mode']==m and r['model']==candidate and int(r['pulse'])>24]
            assert len(use)==12
            print(m,candidate,'pulse-average Q MAE in mV',round(sum(float(r['Q'])for r in use)/12,6))
    print('Verified',len(data),'detector inputs against event predictions and',len(cases),'charge residuals',flush=True)
def run(script,*args):
    print('Checking',script,*args,flush=True)
    subprocess.run([sys.executable,'-B',str(base/script),*args],cwd=base,check=True)
if __name__=='__main__':
    opt=argparse.ArgumentParser()
    opt.add_argument('--quick',action='store_true',help='tables and audit only, no direct solver or extra fits')
    opt.add_argument('--extended',action='store_true',help='four arms and independent bath elimination')
    args=opt.parse_args()
    verify_files()
    run('physics/reduce.py')
    run('physics/grains.py')
    reconcile()
    check_sources()
    run('raw/verify.py')
    run('source/mj1/verify.py')
    run('kuhn/verify.py')
    run('withdraw.py')
    run('mj1/verify.py',*(['--full'] if not args.quick else []))
    if not args.quick:
        run('mj1/explore/run.py')
        run('source/influence/diagnose.py')
    run('detection/challenge.py')
    if not args.quick:
        run('physics/experiment.py',*(['--all-arms'] if args.extended else []))
        if args.extended:run('physics/experiment.py','--independent','--all-arms')
    verify_files()
    print('PASS 24P', 'limited' if args.quick else 'extended' if args.extended else 'standard','offline verification')
