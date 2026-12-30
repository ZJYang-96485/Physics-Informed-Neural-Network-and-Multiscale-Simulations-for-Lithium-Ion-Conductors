"""Score only verified locked predictions. No training or model selection here."""
import argparse
import csv
import hashlib
import io
import json
import sys
from pathlib import Path
import gzip
import numpy as np
from signals import (digest, require, labels, brackets, prepare, errors, measured_scenarios,
                     primary, interpolate, PRIMARY, METRICS, METHODS, SOURCE)

HERE = Path(__file__).resolve().parent
BLOCKS = dict(fit=(1,18), diagnostic=(19,24), evaluation=(25,36), higher=(25,26), lower=(27,36), all=(1,36))
LOCK = '93234be4f58a8b3917a8c217f1bb041942343dc8bb6c8fecb908842e991ef2ed'
NONE = 'nominal'
ALT = {'slope','exchange','loading','diffusion','state_D','state_i0'}

def keys(rows):
    return list(dict.fromkeys(k for row in rows for k in row))

def scalar(x, digits):
    if isinstance(x,(float,np.floating)):
        require(np.isfinite(x),'nonfinite table value')
        return format(float(x),digits)
    return x

def encode(rows, zipped=False, digits='.13g'):
    stream = io.StringIO()
    table = csv.DictWriter(stream,fieldnames=keys(rows),lineterminator='\n')
    table.writeheader()
    for row in rows:
        table.writerow({k:scalar(v,digits) for k,v in row.items()})
    data = stream.getvalue().encode('utf8')
    return gzip.compress(data,compresslevel=6,mtime=0) if zipped else data

def plot(rec, data, load, rest):
    p = rec['pulse']
    methods = {m:rec['predictions'][m] for m in METHODS if m in rec['predictions']}
    n = len(data['x'])
    ix = np.unique(np.r_[np.arange(min(15,n)),np.linspace(0,n-1,min(151,n),dtype=int),
                         np.arange(max(n-15,0),n)])
    for j in ix:
        row = dict(pulse=p,t_s=data['x'][j],Q_mAh=data['q'][j],I_mA=data['i'][j]*1000,obs_mV=data['v'][j])
        for m,(v,_) in methods.items():
            if v is not None:
                row['pred_'+m+'_mV'] = v[j]
                row['err_'+m+'_mV'] = v[j]-data['v'][j]
            if m in rec['excess']:
                row['excess_'+m+'_mV'] = rec['excess'][m][0][j]
        load.append(row)
    r = data['r']
    u = interpolate(data['rt'],data['rv'],r)
    j2 = np.searchsorted(r,2.)
    for j,z in enumerate(r):
        row = dict(pulse=p,t_s=z,obs_mV=u[j],Y_obs_mV=u[j2]-u[j])
        for m,(_,v) in methods.items():
            row['pred_'+m+'_mV'] = v[j]
            row['Y_'+m+'_mV'] = v[j2]-v[j]
            if m in rec['excess']:
                row['excess_'+m+'_mV'] = rec['excess'][m][1][j]
        rest.append(row)

def summarize(rows, group, paired=False):
    output = []
    for block,(a,b) in BLOCKS.items():
        sub = {row['pulse']:row for row in rows if a<=row['pulse']<=b}
        for met in METRICS:
            got = [row for row in sub.values() if met in row]
            n = len(got)
            out = dict(block=block,**group,metric=met,n=n,total=b-a+1)
            if n:
                v = np.array([row[met] for row in got])
                worst = np.argmin(v) if paired else np.argmax(v)
                out.update(mean=np.mean(v),median=np.median(v),worst=v[worst],worst_pulse=got[worst]['pulse'])
                if paired:
                    out['positive'] = (v>0).sum()
                else:
                    out['bias'] = np.mean([row[met+'_bias'] for row in got])
            output.append(out)
    return output

def contrast(rows, md):
    by_model = {m:{r['pulse']:r for r in rows if r['model']==m} for m in md['models']}
    summaries,paired,delta_summary = [],[],[]
    for model,part in by_model.items():
        summaries.extend(summarize(part.values(),dict(model=model)))
        for control in dict.fromkeys(['B','RC','sphereA','sphereV']):
            if model==control or control not in by_model:
                continue
            delta = []
            for p,r in part.items():
                c = by_model[control].get(p,{})
                gains = {k:c[k]-r[k] for k in METRICS if k in c and k in r}
                if gains:
                    delta.append(dict(pulse=p,model=model,control=control,**gains))
            paired.extend(delta)
            delta_summary.extend(summarize(delta,dict(model=model,control=control),True))
    return summaries, paired, delta_summary

def stress(rec,data,md,nominal):
    """Paired model-vs-control changes. Unchanged channels share the nominal realization."""
    p = rec['pulse']
    truth = data['v'],data['Y']
    perturb = measured_scenarios(data)
    out = []
    for model,prepared in nominal.items():
        if model not in METHODS and not rec['scenarios'].get(model):
            continue
        def append(source, variant, prepared, y):
            scores = primary(data,prepared,y)
            out.append(dict(pulse=p,model=model,source=source,variant=variant,
                            **{k:v[0] for k,v in scores.items()}))
        append(NONE,NONE,prepared,truth)
        if model in METHODS:
            for (source,variant), y in perturb.items():
                append(source,variant,prepared,y)
        for variant,forecast in rec['scenarios'].get(model,{}).items():
            append(md['scenarios'][variant],variant,prepare(data,forecast),truth)
    return out

def screen(stresses,md):
    all_scores = {}
    for row in stresses:
        versions = all_scores.setdefault(row['model'],{}).setdefault(row['pulse'],{})
        key = row['source'],row['variant']
        require(key not in versions,'duplicate scenario')
        versions[key] = row
    outputs,guards,detail = [],[],[]
    chosen = set(md['controls'].values())
    for model in md['candidates']:
        for control in ('B','RC','sphereA','sphereV'):
            if control not in md['models']:
                continue
            forecast = all_scores.get(model,{})
            compare = all_scores.get(control,{})
            vals = {}
            for p in sorted(set(forecast)&set(compare)):
                a,b = forecast[p],compare[p]
                base = NONE,NONE
                for m in PRIMARY:
                    if m not in a[base] or m not in b[base]:
                        continue
                    nominal = b[base][m]-a[base][m]
                    shifts = {}
                    for k in sorted((set(a)|set(b))-{base}):
                        diff = b.get(k,b[base])[m]-a.get(k,a[base])[m]-nominal
                        if k[0] not in shifts or abs(diff)>abs(shifts[k[0]][0]):
                            shifts[k[0]] = (diff,k[1])
                    radius = sum(abs(v[0]) for k,v in shifts.items() if k not in ALT)
                    vals[p,m] = (nominal,shifts,radius)
                    detail.append(dict(pulse=p,model=model,control=control,metric=m,gain=nominal,
                                       guard=radius,expanded=sum(abs(v[0]) for v in shifts.values()),**{k:v[0] for k,v in shifts.items()},
                                       **{k+'_at':v[1] for k,v in shifts.items()}))
            by_block = {}
            for block,(a,b) in BLOCKS.items():
                for m in PRIMARY:
                    vs = [vals[p,m] for p in range(a,b+1) if (p,m) in vals]
                    n = len(vs)
                    row = dict(block=block,model=model,control=control,selected=int(control in chosen),metric=m,n=n,total=b-a+1)
                    if n:
                        delta = np.array([z[0] for z in vs])
                        gain = delta.mean()
                        guard = np.mean([z[2] for z in vs])
                        expanded = np.mean([sum(abs(v[0]) for v in z[1].values()) for z in vs])
                        row.update(gain=gain,guard=guard,expanded=expanded,lower=gain-guard,upper=gain+guard,
                                   median=np.median(delta),worst=delta.min(),positive=(delta>0).sum())
                        for k in sorted(set().union(*(set(z[1]) for z in vs))):
                            sources = [abs(z[1][k][0]) for z in vs if k in z[1]]
                            row[k] = np.mean(sources)
                            row[k+'_n'] = len(sources)
                    by_block[block,m] = row
                    guards.append(row)
            def sign(block,m):
                r = by_block[block,m]
                if r['n']!=r['total']:
                    return None
                return 1 if r['lower']>0 else (-1 if r['upper']<0 else 0)
            for branch,main,companion in [('loaded',('Q',),('T','D','Y')),('rest',('D','Y'),('Q','T'))]:
                required = main+companion
                signs = {(block,m):sign(block,m) for block in ('evaluation','higher','lower') for m in required}
                full = None not in signs.values()
                gain = all(signs['evaluation',m]==1 for m in main)
                regression = any(signs['evaluation',m]==-1 for m in companion)
                reversal = any(signs[g,m]==-1 for g in ('higher','lower') for m in main)
                # Mark coverage of numerical and temperature checks apart from the available-scenario screen.
                needed = ('temperature','time','mesh','placement') if model in ('robin','coupled') else ('temperature','time')
                missing = [k for k in needed if any(not any(src==k for src,name in forecast.get(p,{}))
                                                    for p in range(25,37))]
                for tag in ['temperature_lo','temperature_hi']:
                    if any(('temperature',tag) not in forecast.get(p,{}) for p in range(25,37)):
                        missing.append(tag)
                    if control.startswith('sphere') and any(('temperature',tag) not in compare.get(p,{}) for p in range(25,37)):
                        missing.append(control+'_'+tag)
                outputs.append(dict(model=model,control=control,selected=int(control in chosen),branch=branch,
                                    complete=int(full),beyond_guard=int(gain),companion_loss=int(regression),
                                    resolved_group_loss=int(reversal),missing_checks='|'.join(missing),
                                    clears=int(full and gain and not regression and not reversal and not missing)))
    return outputs,guards,detail

def timing(bounds):
    results = []
    for block,(a,b) in BLOCKS.items():
        for z in (2,10,30,60,120):
            rows = [r for r in bounds if a<=r['pulse']<=b and r['s']==z]
            for key in ('bracket','secant_1s'):
                slopes = [abs(r[key+'_uV_s']) for r in rows]
                worst = int(np.argmax(slopes))
                peak = slopes[worst]
                results.append(dict(block=block,s=z,method=key,n=len(slopes),zero=sum(s==0 for s in slopes),
                                    median_abs_uV_s=np.median(slopes),peak_abs_uV_s=peak,
                                    worst_pulse=rows[worst]['pulse'] if peak else '',
                                    tightest_5uV_s=5./peak if peak else None))
    return results

def calculate(records,parquet,md):
    events,bounds,load,rest,errs,stresses = [],[],[],[],[],[]
    counts = {m:[] for m in md['models']}
    for rec,data in labels(records,parquet):
        events.append(data['event'])
        bounds.extend(brackets(data))
        plot(rec,data,load,rest)
        nominal = {}
        for model,forecast in sorted(rec['predictions'].items()):
            counts[model].append(rec['pulse'])
            prepared = prepare(data,forecast)
            nominal[model] = prepared
            row = errors(data,model,prepared)
            if model in ('RC1_24N','RC2_24N'):
                row = {k:v for k,v in row.items() if k in ('pulse','model','D_obs','D_hat','D','D_bias','Y','Y_bias')}
            errs.append(row)
        stresses.extend(stress(rec,data,md,nominal))
    coverage = []
    for model,reported in md['models'].items():
        require(counts[model]==reported['coverage'],'coverage mismatch '+model)
        missing = sorted(set(range(1,37))-set(counts[model]))
        coverage.append(dict(model=model,n=len(counts[model]),total=36,first_missing=missing[0] if missing else '',
                             missing='|'.join(map(str,missing))))
    summaries,paired,delta = contrast(errs,md)
    decisions,guards,detail = screen(stresses,md)
    decisions_all = []
    for method in ('m37','robin','coupled'):
        for branch in ('loaded','rest'):
            rows = [r for r in decisions if r['model']==method and r['branch']==branch and r['selected']]
            decisions_all.append(dict(model=method,branch=branch,controls=len(rows),required=3,
                                      compared='|'.join(r['control'] for r in rows),available=int(method in md['candidates']),
                                      wins=sum(r['clears'] for r in rows),
                                      promote=int(len(rows)==3 and all(r['clears'] for r in rows))))
    tables = {'decision.csv':decisions_all,'events.csv':events,'brackets.csv':bounds,'timing.csv':timing(bounds),'coverage.csv':coverage,
              'load.csv.gz':load,'rest.csv.gz':rest,'errors.csv':errs,
              'summary.csv.gz':summaries,'paired.csv.gz':paired,'gains.csv.gz':delta,
              'stresses.csv.gz':stresses,'worst_shifts.csv.gz':detail,'guards.csv':guards,'screen.csv':decisions}
    return {name:encode(rows,name.endswith('.gz'),'.10g' if name in ('load.csv.gz','rest.csv.gz') else '.13g')
            for name,rows in tables.items()}

def execute(args):
    require(digest(HERE/'PLAN.md')==LOCK,'scoring plan changed')
    sys.path.insert(0,str(HERE.parent/'electrode'))
    import e24
    records = e24.replay(args.bundle,args.parquet)
    md = json.loads((args.bundle/'metadata.json').read_bytes())
    files = calculate(records,args.parquet,md)
    receipt = dict(source=SOURCE,plan=LOCK,metadata=digest(args.bundle/'metadata.json'),
                   payload={k:hashlib.sha256(v).hexdigest() for k,v in sorted(files.items())})
    files['receipt.json'] = (json.dumps(receipt,sort_keys=True,indent=2)+'\n').encode('ascii')
    n = sum((len(b)+4095)//4096*4096 for b in files.values())
    print('Scoring',len(records),'pulses',len(md['models']),'models',n,'allocated bytes')
    if args.check:
        for k,v in files.items():
            require((args.out/k).read_bytes()==v,'score replay differs '+k)
        print('Independent label and scoring replay matches all output bytes')
        return
    require(args.run and n<=6.8*2**20,'missing monitored run or score output budget exceeded')
    sys.path.insert(0,str(args.run))
    import manage
    require(manage.P==args.run.resolve() and args.out.resolve().parent in (HERE,manage.S/'scoring'),'output root')
    with manage.mutex():
        manage.check()
        args.out.mkdir(exist_ok=False)
        for k,v in files.items():
            with open(args.out/k,'xb') as f:
                f.write(v)
    print('Recorded',len(files),'files')

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle',required=True,type=Path)
    parser.add_argument('--parquet',required=True,type=Path)
    parser.add_argument('--out',required=True,type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--run',type=Path)
    execute(parser.parse_args())
