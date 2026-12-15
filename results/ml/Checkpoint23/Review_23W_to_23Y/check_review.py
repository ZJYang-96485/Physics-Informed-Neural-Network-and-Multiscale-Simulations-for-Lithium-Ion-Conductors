"""Check the published table and figure subset without invoking a solver."""
from pathlib import Path
import csv, hashlib, json, math
top = Path(__file__).resolve().parent

def read(p):
    with (top / p).open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))

def verify():
    rows=read('Review_Manifest.csv')
    assert len(rows)==len({r['path'] for r in rows})
    for row in rows:
        path=top / row['path']
        assert top in path.resolve().parents and path.stat().st_size==int(row['bytes']),path
        assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256'],path
    for name,n in [('23W',4),('23X',8),('23Y',9)]:
        pictures=list((top/name/'figures').glob('*.png'))
        assert len(pictures)==n
        for p in pictures:
            assert p.with_suffix('.pdf').is_file() and p.with_suffix('.svg').is_file()
        cells=json.loads(next((top/name/'notebooks').glob('*.ipynb')).read_text('utf8'))['cells']
        assert all(c['execution_count'] is not None and all(z['output_type']!='error' for z in c['outputs']) for c in cells if c['cell_type']=='code')
    y='23Y/data/'
    planned=read(y+'load_status.csv')
    assert len(planned)==len({r['case_id'] for r in planned})==657
    assert all(r['status']=='supported screen' for r in planned)
    pairs=read(y+'access_decision.csv')
    assert len(pairs)==27 and all(r['supported']=='True' for r in pairs)
    for size,estimate in [(4,17.3),(8,20.2),(16,23.5)]:
        s=[r for r in pairs if int(r['L'])==size]
        assert len(s)==9
        values=[100*(1-float(r['connected'])/float(r['sealed'])) for r in s]
        assert min(values)>0 and round(sum(values)/len(values),1)==estimate
    count=0
    for r in read(y+'margins.csv')+read(y+'second_margins.csv'):
        if r['decision'] in ['negative','positive']:
            assert r['qualified']=='True' and r['stable']=='True'
            gap=float(r['gap'])
            assert abs(gap)>float(r['movement']) and (gap>0)==(r['decision']=='positive')
            count+=1
    d={(r['block'],r['rn_level']):r['decision'] for r in read(y+'second_margins.csv') if r['phase']=='reserved'}
    assert len(d)==72
    assert sum(d[b,'one_third']=='negative' and d[b,'triple']=='positive' for b in {t[0] for t in d})==5
    print(f'PASS | {len(rows)} files, 21 figures, 3 notebooks, 657 loads, 27 matched access pairs, {count} supported numerical comparisons')

if __name__=='__main__':verify()

