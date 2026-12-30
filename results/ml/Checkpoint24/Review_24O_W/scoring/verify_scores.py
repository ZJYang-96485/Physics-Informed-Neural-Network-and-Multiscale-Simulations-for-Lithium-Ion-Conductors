"""Read-only table audit and independent all-pulse quadrature. No scoring-module imports."""
import argparse
import bisect
import csv
import gzip
import hashlib
import io
import json
import math
import statistics
import sys
from pathlib import Path

def check(ok,what):
    if not ok:
        raise ValueError(what)

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def close(a,b):
    check(math.isclose(float(a),float(b),abs_tol=2e-9,rel_tol=3e-11),f'values disagree {a} vs {b}')

def rows(path):
    fn = gzip.open if path.suffix=='.gz' else open
    with fn(path,'rt',encoding='utf8') as f:
        return list(csv.DictReader(f))

def verify_tables(folder):
    receipt = json.loads((folder/'receipt.json').read_bytes())
    check(receipt['plan']==digest(Path(__file__).with_name('PLAN.md')),'plan hash')
    for target,h in receipt['payload'].items():
        check(Path(target).name==target and digest(folder/target)==h,'score hash '+target)
    actual = {(int(r['pulse']),r['model']):r for r in rows(folder/'errors.csv')}
    groups = dict(fit=range(1,19),diagnostic=range(19,25),evaluation=range(25,37),
                  higher=range(25,27),lower=range(27,37),all=range(1,37))
    for r in rows(folder/'summary.csv.gz'):
        m = r['metric']
        part = [actual[p,r['model']] for p in groups[r['block']] if actual.get((p,r['model']),{}).get(m)]
        check(len(part)==int(r['n']) and len(groups[r['block']])==int(r['total']),'summary coverage')
        if part:
            losses = [float(x[m]) for x in part]
            close(r['mean'],statistics.fmean(losses))
            close(r['median'],statistics.median(losses))
            close(r['worst'],max(losses))
            close(r['bias'],statistics.fmean(float(x[m+'_bias']) for x in part))
    paired = {}
    for r in rows(folder/'paired.csv.gz'):
        p = int(r['pulse'])
        for m,v in r.items():
            if not v or m in ('pulse','model','control'):
                continue
            close(v,float(actual[p,r['control']][m])-float(actual[p,r['model']][m]))
            paired[p,r['model'],r['control'],m] = float(v)
    for r in rows(folder/'gains.csv.gz'):
        ids = groups[r['block']]
        vals = [paired.get((p,r['model'],r['control'],r['metric'])) for p in ids]
        gains = [x for x in vals if x is not None]
        check(len(gains)==int(r['n']) and len(ids)==int(r['total']),'gain coverage')
        if gains:
            close(r['mean'],statistics.fmean(gains))
            close(r['median'],statistics.median(gains))
            close(r['worst'],min(gains))
    scores = {}
    for r in rows(folder/'stresses.csv.gz'):
        scores.setdefault((int(r['pulse']),r['model']),{})[r['source'],r['variant']] = r
    nominal = 'nominal','nominal'
    for r in rows(folder/'guards.csv'):
        model,control,m = r['model'],r['control'],r['metric']
        gains,bands = [],[]
        for p in groups[r['block']]:
            k = p,model,control,m
            if k not in paired:
                continue
            gains.append(paired[k])
            c,x = scores[p,control],scores[p,model]
            shifts = {}
            for src,alt in set(c)|set(x):
                trial = float(c.get((src,alt),c[nominal])[m])-float(x.get((src,alt),x[nominal])[m])
                if src=='nominal':
                    close(gains[-1],trial)
                    continue
                shifts[src] = max(shifts.get(src,0.),abs(trial-gains[-1]))
            bands.append(math.fsum(v for k,v in shifts.items() if k not in
                                    ('exchange','diffusion','loading','slope','state_D','state_i0')))
        check(len(gains)==int(r['n']),'guard coverage')
        if gains:
            close(r['gain'],statistics.fmean(gains))
            close(r['guard'],statistics.fmean(bands))
    print('Tables pass',len(actual),'predictions',len(paired),'paired gains and all guard summaries')
    return actual,receipt

def lin(t,y,x):
    j = bisect.bisect_left(t,x)
    check(j<len(t) and x>=t[0],'unsupported interpolation')
    if t[j]==x:
        return y[j]
    a = (x-t[j-1])/(t[j]-t[j-1])
    return (1-a)*y[j-1]+a*y[j]

def exact(t,e):
    parts,signs = [],[]
    previous = t[0]
    left = e[0]
    for right_time,right in zip(t[1:],e[1:],strict=True):
        h = right_time-previous
        check(h>0.,'invalid clock')
        if left*right<0.:
            # Split the trapezoid explicitly at the zero of the linear interpolant.
            cross = h*left/(left-right)
            parts.extend([cross*abs(left)/2.,(h-cross)*abs(right)/2.])
        else:
            parts.append(h*abs(left+right)/2.)
        signs.append(h*(left+right)/2.)
        previous,left = right_time,right
    span = t[-1]-t[0]
    return math.fsum(parts)/span,math.fsum(signs)/span

def native(folder,bundle,parquet):
    import pyarrow.parquet as pq
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'electrode'))
    import e24
    records = e24.replay(bundle,parquet)
    table,receipt = verify_tables(folder)
    check(digest(bundle/'metadata.json')==receipt['metadata'] and digest(parquet)==receipt['source'],'source lock')
    f = pq.ParquetFile(parquet)
    budget = {'Q':0.,'T':0.,'Y':0.,'D':0.}
    seen = set()
    for rec in records:
        p = rec['pulse']
        cols = ['timepoints [s]','currents [A]','voltages [V]']
        load,rest = (f.read_row_group(2*p+j,columns=cols,use_threads=False).to_pydict() for j in [2,3])
        tx = load[cols[0]][1:]
        amps = [-x for x in load[cols[1]][1:]]
        u = [x*1000. for x in load[cols[2]][1:]]
        check(min(amps)>0. and load[cols[1]][0]>0. and set(rest[cols[1]])=={0.},'native sign')
        q = [0.]
        for j in range(1,len(tx)):
            q.append(q[-1]+(tx[j]-tx[j-1])*(amps[j]+amps[j-1])*.5/3.6)
        st = [v-rest[cols[0]][0] for v in rest[cols[0]]]
        rv = [x*1000. for x in rest[cols[2]]]
        rt = rec['r'].tolist()
        knots = sorted(set(t for t in st+rt if 2<=t<=120))
        two = lin(st,rv,2.)
        obs = [two-lin(st,rv,t) for t in knots]
        for model,(vv,rest_v) in rec['predictions'].items():
            row = table[p,model]
            seen.add((p,model))
            def compare(m,val,bias):
                close(row[m],val)
                close(row[m+'_bias'],bias)
                budget[m] = max(budget[m],abs(float(row[m])-val),abs(float(row[m+'_bias'])-bias))
            pred = rest_v.tolist()
            anchor = lin(rt,pred,2.)
            err = [anchor-lin(rt,pred,t)-o for t,o in zip(knots,obs,strict=True)]
            compare('D',abs(err[-1]),err[-1])
            compare('Y',*exact(knots,err))
            if vv is not None:
                delta = [a-b for a,b in zip(vv[1:].tolist(),u,strict=True)]
                compare('Q',*exact(q,delta))
                compare('T',*exact(tx,delta))
                close(row['jump_bias'],delta[-1]-(pred[0]-rv[0]))
                close(row['terminal_bias'],delta[-1])
                close(row['reversal_bias'],vv[0]-1000.*load[cols[2]][0])
    check(seen==set(table) and len(records)==36,'native denominator')
    print('Native replay pass',len(seen),'pulse-model rows, all four scores and biases. Max difference mV',budget)

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--bundle',type=Path)
    parser.add_argument('--parquet',type=Path)
    args = parser.parse_args()
    if args.bundle or args.parquet:
        check(args.bundle and args.parquet,'need both bundle and parquet')
        native(args.out,args.bundle,args.parquet)
    else:
        verify_tables(args.out)
