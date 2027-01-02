"""Recompute the retrospective tables. No disk writes, model uploads or downloads."""
import csv
import gzip
import hashlib
import io
import json
import math
import statistics as st
import sys
from collections import Counter
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
Q = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parent / 'Review_24Q_W'
PARENTS = [48, *range(240415, 240422)]
METRICS = ['B-S voltage (uV)', 'B-S surface lag (mol/m3)', 'peak change (pp)', 'F-R voltage (uV)']
MEAN = st.fmean
PIN = 'ad6801d1818251c5d26fa122af03d38a70a9f518db57ec9d5dca04bbbe64e9e0'


def check(ok, text):
    if not ok:
        raise ValueError(text)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def hashes(root):
    manifest = root / 'SHA256SUMS.txt'
    if root == Q:
        check(digest(manifest) == PIN, 'Incorrect 24Q release')
    lines = manifest.read_text(encoding='utf8').splitlines()
    for line in lines:
        h, rel = line.split('  ', 1)
        path = (root / rel).resolve()
        check(path.is_relative_to(root) and digest(path) == h, rel)
    return len(lines)


def table(path):
    fn = gzip.open if path.suffix == '.gz' else open
    with fn(path, 'rt', encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def text_table(rows):
    f = io.StringIO()
    w = csv.writer(f, lineterminator='\n')
    for row in rows:
        w.writerow([format(x, '.7f') if isinstance(x, float) else x for x in row])
    return f.getvalue()


def contrast_cases():
    with gzip.open(Q / 'simulation/cases.json.gz', 'rt', encoding='utf8') as f:
        cases = json.load(f)
    jobs = table(Q / 'provenance/jobs.csv.gz')
    success = {r['name'][2:]: float(r['wall_s']) for r in jobs
               if r['name'].startswith('q_') and r['result'] == 'pass' and r['exit'] == '0'}
    outputs = {}
    times = {}
    for p, h, o, mask in product(PARENTS, 'AB', 'FR', 'BS'):
        for j, grid in enumerate(('32_0', '64_0', '64_1')):
            name = f'{p}_{mask}{o}_{h}_{grid}_1_base'
            case = cases[name]
            t = case['events'][2]
            check(t['event'] == 240 and abs(t['qfrac'] - .00175449249771) < 1e-10, name)
            check(abs(t['particle_A'] - 1.8240790780791e-12) < 1e-20, name)
            check(abs(case['area'] - 74.8431584321) < 1e-6, name)
            check((name in success) == (case['source'] == 'new'), 'Unexpected timing ' + name)
            outputs[p,h,o,mask,j] = t
            times[p,h,o,mask,j] = success.get(name)
    contrasts = []
    timed = [['parent','history','texture','fine_placement','coarse_pair_s','fine_pair_s','fine_over_coarse']]
    for j in range(3):
        mesh = {}
        for p,h,o in product(PARENTS,'AB','FR'):
            a,b = (outputs[p,h,o,m,j] for m in 'BS')
            check(min(a['max_j'],b['max_j']) > 0, 'Nonpositive peak denominator')
            vals = ((a['mV']-b['mV'])*1000, a['lag']-b['lag'], 100*(b['max_j']/a['max_j']-1))
            for k,x in enumerate(vals):
                mesh[k,p,h,o] = x
            if j:
                a0 = sum(times[p,h,o,m,0] for m in 'BS')
                high = [times[p,h,o,m,j] for m in 'BS']
                a1 = sum(high) if all(high) else None
                timed.append([p,h,o,j-1,a0,a1,a1/a0 if a1 else None])
        for p,h,m in product(PARENTS,'AB','BS'):
            mesh[3,p,h,m] = (outputs[p,h,'F',m,j]['mV'] - outputs[p,h,'R',m,j]['mV'])*1000
        contrasts.append(mesh)
    return contrasts,timed


def predict(x, y, hold):
    train = [r for r in x if r[0] != hold]
    test = [r for r in x if r[0] == hold]
    check(len(train) == 28 and len(test) == 4, 'Broken parent split')
    mu = MEAN(x[r] for r in train)
    sigma = st.pstdev(x[r] for r in train)
    check(sigma > 0, 'No contrast variation')
    offset = MEAN(y[r]-x[r] for r in train)
    z = {r:(x[r]-mu)/sigma for r in x}
    slope = sum(z[r]*(y[r]-x[r]-offset) for r in train)/(1+sum(z[r]**2 for r in train))
    predictions = {r:(x[r],x[r]+offset,x[r]+offset+slope*z[r]) for r in test}
    return predictions, (mu,sigma,offset,slope)


def rescore(c):
    parents = [['metric','placement','parent','raw_mae','offset_mae','ridge_mae','gain_vs_offset',
                'coarse_train_mean','coarse_train_sd','mean_residual','standardized_slope']]
    summary = [['metric','placement','raw_mae','offset_mae','ridge_mae','gain_vs_offset',
                'parents_better_than_offset','mean_abs_placement_shift','max_ridge_error',
                'raw_sign_errors','ridge_sign_errors','fine_placement_sign_changes']]
    predictions = [['metric','placement','parent','history','texture_or_mask','reference','raw','offset','ridge']]
    for k, metric in enumerate(METRICS):
        x,y0,y1 = [{r[1:]:v for r,v in mesh.items() if r[0]==k} for mesh in c]
        change = MEAN(abs(y0[r]-y1[r]) for r in x)
        flips = sum(y0[r]*y1[r] <= 0 for r in x)
        for j,y in enumerate([y0,y1]):
            ae,wrong,wins = [],[0,0,0],0
            for p in PARENTS:
                pred,coeff = predict(x,y,p)
                fake = {r:(v+123 if r[0]==p else v) for r,v in y.items()}
                check((pred,coeff)==predict(x,fake,p), 'Held labels changed model')
                errors = []
                for r,v in pred.items():
                    predictions.append([metric,j,*r,y[r],*v])
                    errors.append([abs(q-y[r]) for q in v])
                    for a,q in enumerate(v):
                        wrong[a] += int(q*y[r] <= 0)
                loss = list(map(MEAN,zip(*errors)))
                parents.append([metric,j,p,*loss,loss[1]-loss[2],*coeff])
                wins += int(loss[2] < loss[1])
                ae.extend(errors)
            loss = list(map(MEAN,zip(*ae)))
            summary.append([metric,j,*loss,loss[1]-loss[2],wins,change,max(r[2] for r in ae),
                            wrong[0],wrong[2],flips])
    return summary,parents,predictions


def mesh_scores():
    rows = table(Q/'ebsd/mesh.csv.gz')
    results = [['event_s','perturbation','arms','median_vector_pct','max_vector_pct','min_z_pct',
                'median_z_pct','max_z_pct','max_z_abs_umol_m2_s','median_z_share_squared_error_pct']]
    for t,s in product(['240','242'],['fine','half_step']):
        a = [{k:float(v) for k,v in r.items() if k.startswith('J')}
             for r in rows if r['event']==t and r['setting']==s]
        check(len(a)==32, 'Unexpected number of Site 5 conditions')
        for r in a:
            for f in ('_rms','_error'):
                check(math.isclose(r['J'+f]**2,sum(r['J'+d+f]**2 for d in 'xyz'),rel_tol=1e-8),
                      'Vector identity failed')
        vec = [100*r['J_rel'] for r in a]
        z = [100*r['Jz_rel'] for r in a]
        zshare = [100*(r['Jz_error']/r['J_error'])**2 for r in a]
        results.append([t,s,len(a),st.median(vec),max(vec),min(z),st.median(z),max(z),
                        max(r['Jz_error'] for r in a),st.median(zshare)])
    return results


def engineering():
    data = json.loads((Q/'materials/register.json').read_text(encoding='utf8'))
    c, model = data['chen2020'],data['model']
    n0,n1,p1,p0 = model['stoich']
    capacity = model['model_window_Ah']
    for name,dx in [('Positive',p0-p1),('Negative',n1-n0)]:
        v = (c['Electrode height [m]']*c['Electrode width [m]']*
             c[name+' electrode thickness [m]']*c[name+' electrode active material volume fraction'])
        n = c['Maximum concentration in '+name.lower()+' electrode [mol.m-3]']
        check(abs(96485.33212*v*n*dx/3600-capacity)<1e-8,'Capacity mismatch')
    goal = .7*capacity
    limit = 10*900/3600
    rows = table(HERE/'data/m50.csv')
    check(len(rows)==3 and limit<goal, 'Charge bound')
    for row in rows:
        check(row['nominal_C']=='2' and row['start']=='0.1' and row['changes']=='{}','Wrong M50 case')
        check(abs(float(row['Qcc_Ah']) - float(row['cc_s'])*10/3600)<1e-7, 'CC charge')
        check(abs(10+100*float(row['Ah900'])/capacity-float(row['SOC900_pct']))<1e-5,'SOC arithmetic')
    return [goal,goal*4,10+limit*100/capacity,.7*(p0-p1)]


def tables():
    c,t = contrast_cases()
    s,p,f = rescore(c)
    for j in range(2):
        ratio = [v[-1] for v in t[1:] if v[3]==j and v[-1] is not None]
        print('Placement',j,'timed pairs',len(ratio),'median ratio',round(st.median(ratio),4))
    print('Required Ah, mean A, max SOC %, filling swing', *engineering())
    return {k+'.csv':text_table(v) for k,v in
            [('metrics',s),('parents',p),('predictions',f),('timing',t),('mesh',mesh_scores())]}


if __name__=='__main__':
    print('Verified SHA-256 entries',hashes(HERE),hashes(Q))
    for name,content in tables().items():
        check((HERE/'data'/name).read_text(encoding='utf8')==content, 'Difference in '+name)
    print('PASS. Retrospective arithmetic and grouped scores. No fresh simulated or experimental labels.')
