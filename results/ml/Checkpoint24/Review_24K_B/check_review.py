"""Check the review offline with Python 3.11+ and NumPy."""
from pathlib import Path
import csv, hashlib, json, math
import numpy as np

ROOT = Path(__file__).resolve().parent

def table(name):
    with (ROOT / 'results' / (name + '.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def verify():
    assert __debug__, 'Run without -O'
    for line in (ROOT / 'SHA256SUMS.txt').read_text('utf8').splitlines():
        item = ROOT / line[66:]
        assert item.resolve().is_relative_to(ROOT.resolve()) and digest(item) == line[:64], item
    receipt=json.loads((ROOT/'predictions/both_issued.json').read_text('utf8'))
    assert receipt['files']['lock.json']==digest(ROOT/'predictions/lock.json')
    assert receipt['utc'] < json.loads((ROOT/'predictions/provenance.json').read_text('utf8'))['first_prospective_fine_utc']
    solves=table('Solves')
    assert len(solves)==168 and sum(int(z['steps']) for z in solves)==39048
    assert max(float(z[k]) for z in solves for k in ('local','sheet','jump','law','external_law','inventory'))<1e-6
    assert len(table('Failed_references'))==26
    for z in table('Benchmark'):
        r,e,mesh,step,floor=[float(z[k]) for k in ['R','e','mesh','step','floor']]
        a=mesh+step+floor
        room=.1*r-1.1*a
        status='inadmissible' if z['admitted']!='True' else 'unresolved' if room<=0 else 'pass' if e<room else 'miss'
        assert status==z['decision'] and math.isclose((e+a)/(r-a),float(z['conservative']),abs_tol=1e-11)
        assert math.isclose(room,float(z['room']),abs_tol=1e-11)
    d=[r for r in table('Decisions') if r['cohort']=='prospective']
    q=[r for r in d if r['method']=='direct64']
    assert len(q)==8 and sum(r['decision']=='miss' for r in q)==7 and sum(r['decision']=='unresolved' for r in q)==1
    checks=table('Child_checks')
    assert len(checks)==72 and all(r['qualified']=='False' for r in checks)
    print('Matched cohorts, direct checks and physical rejections verified.')
    for m in ('coarse','direct64'):
        whole=[float(r['conservative']) for r in d if r['region']=='all' and r['method']==m]
        assert len(whole)==4
        print(m,'prospective whole-particle median',f'{np.median(whole):.2%}')
    count=0
    for n in (128,160):
        with np.load(ROOT/'data'/f'bins{n}.npz',allow_pickle=False) as z:
            xyz=(np.stack(np.unravel_index(z['id'],(32,)*3),axis=1)+.5)/8-2.
            distance=np.linalg.norm(np.maximum(0,np.abs(xyz-[0,.875,0])-[1.5,1.125,.125]),axis=1)
            for row in table('Benchmark'):
                if row['p']!='D48F' or int(row['upper'])!=n or row['method'] not in ('coarse','direct64'):continue
                keep=distance<=.25 if row['region']=='near' else np.ones(len(xyz),bool)
                def rms(x):
                    return np.sqrt(np.average((x[keep]**2).sum(1),weights=z['vol'][keep]))
                ref=rms(z['high'])
                err=rms(z[row['method']]-z['high'])
                a=rms(z['high']-z['low'])+rms(z['half']-z['low'])+.0063104
                assert np.allclose([ref,err,a], [float(row[k]) for k in ('R','e','a')],rtol=1e-10,atol=1e-12)
                count+=1
    assert count==8
    print('Eight D48F comparisons verified independently from signed bin vectors.')

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Run without -O')
    verify()
