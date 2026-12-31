"""24P synthetic challenge. No arguments replays the compact package in memory."""
from pathlib import Path
import argparse
import csv
import gzip
import hashlib
import io
import json
import os
import sys
import numpy as np
from blind import score,calibrate
from inject import SEED,N,LABELS,TESTS,SCENARIOS,LEVELS,ARMS,paired,levels_for
from study import check,table,simulate,CI

HERE = Path(__file__).resolve().parent
LOCK = 'f669233d7f41fbd09ea325e2da5f8f9c288b446892ee006d3889ac6adba65e19'
HEADER = ['parent','mesh','placement','h_s','law','hist','arm',*LEVELS]
PROGRAMS = ('challenge.py','blind.py','inject.py','study.py')
def digest(x):
    return hashlib.sha256(x).hexdigest()

def readtable(data):
    return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))

def select(data,mode):
    source = readtable(data)
    check(source and all(k in source[0] for k in HEADER),'input header')
    grouped = {}
    for r in source:
        parent,m,p = (int(r[x]) for x in HEADER[:3])
        t = float(r['h_s'])
        if r['law'] not in ('coupled','sphereA'):
            continue
        if parent not in (48,240415):
            continue
        check(p in (0,1),'unexpected placement')
        if mode=='interim':
            ok = parent==48 and m==32 and ((p==1 and t==.5) or (p==0 and t==.25))
        else:
            ok = (m==64 and t==.5) or (m==48 and t==.25) or (m==32 and parent==48 and ((p==1 and t==.5) or (p==0 and t==.25)))
        if ok:
            grouped.setdefault((parent,m,p,t),[]).append({k:r[k] for k in HEADER})
    if mode=='final' and any(k[0]==48 and k[1]>32 for k in grouped):
        grouped = {k:v for k,v in grouped.items() if k[1]>32}
    check(grouped and len(grouped)<=10 and any(k[0]==48 for k in grouped),'missing or oversized D48 input')
    result = {}
    for (parent,m,p,t),rows in sorted(grouped.items()):
        case = f'D{parent}_{m}_p{p}_h{int(t*100)}'
        for law in ('sphereA','coupled'):
            values = levels_for(rows,law)
            if law=='sphereA':
                check(np.max(abs(values[:,0:2]-values[:,2:4]))<1e-5,'sphere changed with orientation')
        check(len(rows)==16 and set(r['hist'] for r in rows)=={'A','B'},'incomplete pulse block')
        result[case] = sorted(rows,key=lambda r:(r['law'],r['hist'],ARMS.index(r['arm'])))
    return result

def unit_tests():
    x = np.zeros((2,4,5))
    x[0,:,1] = [3.,2.,6.,4.]
    x[0,:,2] = 3.
    x[1,:,4] = 2.
    check(np.array_equal(paired(x),[-3.,-2.,-1.,-2.,1.,0.,0.,0.,0.,0.,3.75,5.,2.]),'signs')
    clean = np.array([[1.],[-1.]])
    nulls = np.broadcast_to(clean[:,None,:],(2,N,1))
    errors = np.arange(N)[None,:,None]
    rule = calibrate(clean,nulls+errors)
    check(rule[2,0]==3994,'threshold rank')
    rule[2,0]=2.
    pred = score(np.array([[-4.],[-3.],[0.],[3.],[4.]]),rule)
    check(pred[:,0].tolist()==[-1,0,0,0,1],'ties, direction')
    check(CI[0,2]<.05 and CI[-1,1]>.8,'Wilson')
    print('Detector contract PASS')

def outputs(cases):
    inp,summary,allrates,audits,examples = [],[],[],[],[]
    for case,rows in cases.items():
        inp.extend(rows)
        part,rates,audit,example = simulate(case,rows)
        check(len(part)==len(TESTS)*len(SCENARIOS) and len(rates)==len(part)*len(LABELS),'denominator')
        summary.extend(part)
        allrates.extend(rates)
        audits.extend(audit)
        examples.extend(example)
        print('Evaluated',case,'across',len(SCENARIOS),'scenarios',flush=True)
    coords = [r for r in summary if r['role']=='primary']
    # Store counts with a lookup to retain exact binomial denominators and interval precision.
    lookup = [dict(count=i,n=N,rate=r[0],lo=r[1],hi=r[2]) for i,r in enumerate(CI)]
    files = {'signals.csv':table(inp),'coordinates.csv':table(coords),'summary.csv.gz':table(summary),
             'rates.csv.gz':table(allrates),'wilson.csv.gz':table(lookup),'blinding.csv':table(audits),
             'examples.csv.gz':table(examples)}
    return files,coords

def available(folder,name):
    p = folder/name
    return gzip.decompress(p.read_bytes()) if name.endswith('.gz') else p.read_bytes()

def save(folder,files,mode,parenthash):
    # Only the Windows coordinator writes. The portable review reads without this dependency.
    root = Path(os.environ['P24_LIVE'])
    check(HERE==root/'P_W'/'detection','coordinator root')
    sys.path.insert(0,str(root))
    import manage
    metadata = dict(lock=LOCK,mode=mode,parent_csv_sha256=parenthash,seed=SEED,draws=N,
                    source={n:digest((HERE/n).read_bytes()) for n in PROGRAMS},
                    decoded={n:digest(x) for n,x in files.items()})
    data = {n:(gzip.compress(x,compresslevel=6,mtime=0) if n.endswith('.gz') else x) for n,x in files.items()}
    data['receipt.json'] = (json.dumps(metadata,indent=1,sort_keys=True)+'\n').encode()
    needed = sum(max(4096,4096*((len(b)+4095)//4096)) for b in data.values())
    check(needed<=900*1024,'review budget exceeded')
    with manage.mutex():
        manage.check(int(os.environ['P24_PENDING']),bool(int(os.environ['P24_FINISH'])))
        folder.mkdir(exist_ok=True)
        for name,b in data.items():
            path = folder/name
            if path.exists():
                check(path.read_bytes()==b,'cannot replace '+name)
                continue
            tmp = folder/(name+'.'+str(os.getpid())+'.part')
            with tmp.open('xb') as f:
                f.write(b)
            tmp.rename(path)
    print('Committed',needed,'rounded bytes',len(data),'files')

def verify(folder):
    signed = json.loads((folder/'receipt.json').read_bytes())
    check(signed['lock']==LOCK and signed['seed']==SEED and signed['draws']==N,'receipt')
    for name in PROGRAMS:
        check(digest((HERE/name).read_bytes())==signed['source'][name],'source '+name)
    signal = (folder/'signals.csv').read_bytes()
    check(digest(signal)==signed['decoded']['signals.csv'],'event input')
    cases = select(signal,signed['mode'])
    regenerated,coords = outputs(cases)
    for name,x in regenerated.items():
        stored = available(folder,name)
        check(digest(stored)==signed['decoded'][name],'altered '+name)
        # Text formatting may differ in last digits across math libraries.
        if x!=stored:
            a,b = readtable(x),readtable(stored)
            for r,s in zip(a,b,strict=True):
                check(set(r)==set(s),'column set')
                for k in r:
                    if r[k]!=s[k]:
                        check(abs(float(r[k])-float(s[k]))<1e-7,'changed '+k)
    print('Replayed',len(cases),'truth blocks,',len(coords),'primary screens. PASS')

def main():
    p = argparse.ArgumentParser(description=__doc__)
    opt = p.add_mutually_exclusive_group()
    opt.add_argument('--interim',type=Path)
    opt.add_argument('--final',type=Path)
    opt.add_argument('--verify',type=Path)
    opt.add_argument('--test',action='store_true')
    a = p.parse_args()
    check(digest((HERE/'PLAN.md').read_bytes())==LOCK,'plan hash')
    unit_tests()
    if a.test:
        return
    if not (a.interim or a.final):
        verify(a.verify or HERE/'tables')
        return
    mode = 'interim' if a.interim else 'final'
    source = (a.interim or a.final).read_bytes()
    folder = HERE/'tables' if a.final else Path(os.environ['P24_LIVE'])/'work'/'detection'
    files,coords = outputs(select(source,mode))
    save(folder,files,mode,digest(source))
    for row in coords:
        if row['scenario'] in ('clean','read5','q191','combined','adversary'):
            print(row['case'],row['scenario'],'delta_uV',round(row['delta_uV'],3),'fp_hi',round(row['fp_upper_max'],4),
                  'hit_lo',round(row['hit_lo'],4),'min_abs_delta_uV',row['min_abs_delta_uV'],row['status'])

if __name__=='__main__':
    main()
