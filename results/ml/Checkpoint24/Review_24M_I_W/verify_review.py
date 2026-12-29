"""Integrity and arithmetic checks for the compact 24M-I Windows review."""
from pathlib import Path
import csv, hashlib, math
root = Path(__file__).resolve().parent

def require(ok, label):
    if not ok:
        raise ValueError(label)

def read(name):
    with (root / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def verify():
    manifest = (root/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines()
    for entry in manifest:
        path = (root / entry[66:]).resolve()
        require(path.is_relative_to(root), 'unsafe path')
        require(hashlib.sha256(path.read_bytes()).hexdigest() == entry[:64], entry[66:])
    for n in [48, 64]:
        rows = read(f'results/scores{n}.csv')
        keys = {(w, a, s) for w in ['Pulse25','Loop25'] for a in ['FB','FO','RB','RO'] for s in [0.,.5]}
        require(len(rows) == 16, 'missing tests')
        guards = []
        for row in rows:
            keys.remove((row['wave'],row['arm'],float(row['shift'])))
            R, e, m, h = (float(row[k]) for k in ('R','e','mesh','step'))
            u = m+h+.01
            score = (e+u)/(R-u)
            require(math.isclose(score,float(row['guarded']),abs_tol=1e-10),'RMS arithmetic')
            require(R > 11*u and score < .10 and float(row['worst_endpoint']) < 631.04,'surface gate')
            guards.append(score)
        print(f'{n} cubed, 8 of 8 passed both placements, maximum guarded error {max(guards):.2%}')
    rows = read('results/contrasts64.csv')
    for s in [0.,.5]:
        d = {r['contrast']:r for r in rows if r['wave']=='Pulse25' and r['axis']=='t'
             and float(r['clock'])==900 and float(r['shift'])==s}
        for field in ('lag','pred_lag'):
            delta = float(d['FO-RO'][field])-float(d['FB-RB'][field])
            require(abs(delta-float(d['wet_did'][field])) < 1e-6,'joint effect')
            print(f'Placement {s}, {field} difference on opening {delta:+.3f} mol/m3')
    for model in ('v1','FAST1'):
        items = [x for x in read('FAST1/scores.csv') if x['test']=='doublet' and x['model']==model]
        require(len(items)==8 and all(r['decision']!='pass' for r in items),'short pulse')
    items = [r for r in read('spatial/summary.csv') if r['ladder']=='Pulse25_64_96'
             and r['region']=='solid' and r['definition']=='native']
    require(len(items)==1 and int(items[0]['events'])==24 and int(items[0]['resolved'])==0,'native resolution')
    g = read('eligibility/GITT_support.csv')
    d = read('eligibility/historical.csv')
    require(len(g)==144 and len({r['target'] for r in g})==36 and all(r['status']=='excluded' for r in g),'pulse eligibility')
    require(len(d)==96 and len({r['target'] for r in d})==12 and all(float(r['I_margin_A'])<0 for r in d),'historical ceiling')
    print(f'{len(manifest)} hashes and review calculations passed. No experimental validation inferred.')

if __name__ == '__main__':
    verify()
