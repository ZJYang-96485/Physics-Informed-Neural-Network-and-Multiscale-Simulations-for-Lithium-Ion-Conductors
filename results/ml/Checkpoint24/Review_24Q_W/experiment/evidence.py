"""Replay both experimental comparisons. Frozen equations and bounds are from pinned 24P."""
import argparse, csv, gzip, hashlib, io, itertools, json, lzma, os, sys
from pathlib import Path
from collections import defaultdict
import numpy as np
from extract import MODELS as PULSE_MODELS, ROOT, sha

assert __debug__
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument('review24P',type=Path)
ap.add_argument('--record',action='store_true',help='Production, coordinator required')
args = ap.parse_args()
P = args.review24P.resolve()
plan = json.loads((ROOT/'plan.json').read_bytes())
for k,h in plan['code'].items():
    assert sha(ROOT/k)==h,k
assert sha(P/'SHA256SUMS.txt')==plan['manifest_sha256']
pins = {r[66:]:r[:64] for r in (P/'SHA256SUMS.txt').read_text('utf8').splitlines()}
assert len(pins)==197
def pinned(k):
    path = P/k
    assert sha(path)==pins[k], k
    return path

for name in ['common.py','models.py','metrics.py','data/base.json','data/basis.json',
             'data/development.csv.gz','data/reference.csv.gz','data/prefix.csv.gz','data/audit.json']:
    pinned('mj1/'+name)
sys.path.insert(0,str(P/'mj1'))
from common import AMP, DATA, FULL, HELD, MODELS, REGIMES, T0, T1, TRAIN, inputs, payload, read, rows
from models import GRID, base, bases, calibrate, predict, regression
from metrics import enhanced

def export(name,table,*,exact=False):
    """Write once in production. Replay compares every field in memory."""
    buf = io.StringIO(newline='')
    w = csv.DictWriter(buf,list(table[0]),lineterminator='\n')
    w.writeheader()
    for row in table:
        for v in row.values():
            if isinstance(v,(float,np.floating)):
                assert np.isfinite(v),row
        w.writerow({k:format(v,'.12g') if isinstance(v,(float,np.floating)) else v for k,v in row.items()})
    raw = buf.getvalue().encode()
    data = gzip.compress(raw,mtime=0) if name.endswith('.gz') else raw
    dest = ROOT/name
    if args.record:
        sys.path.insert(0,os.environ['Q24_ROOT'])
        import manage
        assert ROOT==manage.W/'experiment'
        used = sum((p.stat().st_size+4095)//4096*4096 for p in ROOT.iterdir() if p.is_file())
        assert used+len(data)<970*1024, (name,used,len(data))
        manage.put(dest,data)
    else:
        old = dest.read_bytes()
        old = gzip.decompress(old) if name.endswith('.gz') else old
        if old != raw:
            assert not exact,name
            for i,(x,y) in enumerate(zip(csv.reader(io.StringIO(raw.decode())),
                                        csv.reader(io.StringIO(old.decode())),strict=True)):
                for a,b in zip(x,y,strict=True):
                    if a!=b:
                        assert i and np.isclose(float(a),float(b),atol=2e-7,rtol=1e-7),(name,i,a,b)
    print(name,len(table),'rows',len(data),'bytes',flush=True)

def average(v,w):
    return np.average(v,weights=w)

def errors(q,err):
    """Integrate a linear error, separating the two triangles at a zero crossing."""
    d = np.diff(q)
    assert min(d)>0
    a,b = err[:-1],err[1:]
    signed = (a+b)/2
    absolute = np.abs(signed)
    crossing = a*b<0
    x,y = np.abs(a[crossing]),np.abs(b[crossing])
    absolute[crossing] = (x*x+y*y)/(2*(x+y))
    def third(j):
        edges = np.linspace(q[0],q[-1],4)
        g = np.r_[edges[j],q[(q>edges[j])&(q<edges[j+1])],edges[j+1]]
        return np.trapezoid(np.interp(g,q,err),g)/(g[-1]-g[0])
    return dict(Q=average(absolute,d),Q_bias=average(signed,d),early_bias=third(0),
                middle_bias=third(1),late_bias=third(2),rise_err=err[-1])

def kuhn():
    def index(path,keys,**tags):
        out = {}
        for r in rows(pinned(path)):
            if all(r[k]==v for k,v in tags.items()):
                key = (int(r['pulse']),) + tuple(r[k] for k in keys)
                assert key not in out
                out[key] = r
        return out
    events = index('kuhn/events.csv.gz',[])
    cases = index('kuhn/case.csv.gz',['mode','model'])
    pair = index('kuhn/paired.csv.gz',['mode'],model='coupled',metric='Q',control='sphereA')
    counter = index('raw/tables/counter.csv',[],window='sustained')
    alt = index('raw/tables/reweight.csv',['mode','model'])
    sec = index('kuhn/secants.csv.gz',[])
    fixed = plan['pulse']['fixed_mV_mAh']
    detail,perpulse = [],[]
    discrepancy = 0.
    with np.load(io.BytesIO(lzma.decompress((ROOT/'2327.npz.xz').read_bytes())),allow_pickle=False) as raw:
        for p in range(24,37):
            ev = events[p,]
            pre = raw[f'pre{p}']
            assert pre.shape[1]==int(ev['anchor_n']) and pre[0,-1]-pre[0,0]<=5 and not pre[1].any()
            anchor = 1000*np.median(pre[2])
            assert abs(anchor-float(ev['anchor_mV']))<1e-8
            t,i,v = np.column_stack((pre[:,-1],raw[f'load{p}'],raw[f'zero{p}']))
            i = -i
            assert np.all(np.diff(t)>0) and i[1]<0 and min(i[2:-1])>0 and i[0]==i[-1]==0
            charge = np.cumsum(np.diff(t)*(i[:-1]+i[1:])/7.2)
            if p>24:
                slope = (anchor-last_anchor)/previous_span
                assert abs(slope-float(sec[p,]['slope_mV_mAh']))<1e-7
                q = charge[1:-1]
                mass = q[-1]-q[0]
                assert abs(mass-float(counter[p,]['integral_mAh']))<1e-9
                summary = dict(pulse=p,median_mA=1000*np.median(i[2:-1]),duration_s=t[-2]-t[2],
                    sustained_mAh=mass,counter_mAh=float(counter[p,]['counter_mAh']),
                    prior_mAh=float(ev['pre_mAh']),pre_mV=anchor,secant_mV_mAh=slope,
                    prior_span_mAh=previous_span,rise_mV=v[-2]*1000-anchor)
                for mode,change in [('fixed',0.),('secant',slope-fixed)]:
                    vals = {}
                    for m,y in zip(PULSE_MODELS,raw[f'fixed{p}'],strict=True):
                        residual = y[1:]+change*q-1000*v[2:-1]
                        z = errors(q,residual)
                        ref = cases[p,mode,m]
                        discrepancy = max(discrepancy,*(abs(x-float(ref[k])) for k,x in z.items()))
                        assert abs(z['Q']-float(alt[p,mode,m]['Q_mV']))<1e-7
                        vals[m] = dict(**z,counter_mV=float(alt[p,mode,m]['reweighted_mV']))
                        detail.append(dict(pulse=p,mode=mode,model=m,**vals[m]))
                    guard = 1000*sum(float(pair[p,mode][k]) for k in plan['pulse']['guard'])
                    hybrid = vals['coupled']
                    sphere = vals['sphereA']
                    gap = 1000*(sphere['Q']-hybrid['Q'])
                    assert abs(gap-1000*float(pair[p,mode]['gain']))<2e-4
                    summary.update({mode+'_'+k:x for k,x in dict(MAE_mV=hybrid['Q'],bias_mV=hybrid['Q_bias'],
                        end_error_mV=hybrid['rise_err'],sphere_mV=sphere['Q'],gain_uV=gap,
                        guard_uV=guard,counter_mV=hybrid['counter_mV']).items()})
                summary['change_mV'] = summary['secant_MAE_mV']-summary['fixed_MAE_mV']
                perpulse.append(summary)
            last_anchor,previous_span = anchor,charge[-1]
    assert discrepancy<2e-7 and len(detail)==168
    print('Largest loaded score difference, mV',discrepancy)
    export('pulse_models.csv.gz',detail)
    export('pulses.csv',perpulse)
    results = []
    for omitted in ['none','25-26','27-36',*range(25,37)]:
        subset = [r for r in perpulse if r['pulse']!=omitted and
                  (omitted!='25-26' or r['pulse']>=27) and (omitted!='27-36' or r['pulse']<27)]
        for label,key in [('equal',None),('charge','sustained_mAh'),('counter','counter_mAh')]:
            wt = [r[key] if key else 1. for r in subset]
            rec = dict(omit=omitted,weights=label,n=len(subset),mAh=sum(r['sustained_mAh'] for r in subset))
            for k in list(subset[0])[9:]:
                rec[k] = average([r[k] for r in subset],wt)
            rec['counter_change_mV'] = rec['secant_counter_mV']-rec['fixed_counter_mV']
            results.append(rec)
    export('pulse_omissions.csv',results)

# MJ1. A model fit never receives the evaluation suffix or the evaluation prefix.
RATE_STEPS = (32,36)
MASKS = dict(ramp={2:(265,297),3:(316,348)})
METRICS = ('Q_abs_mAh','taper_MAE_A')
def fits(reg,dev,reference,basis):
    from copy import deepcopy
    train = REGIMES[reg]['train']
    base_dev = {(c,s):dev[c,s] for c in TRAIN for s in train}
    def fit(omit=(),cutref=False):
        units = {k:a for k,a in base_dev.items() if not(k[1]==32 and k[0] in omit)}
        refs = [2,3] if cutref else list(TRAIN)
        return calibrate(units,np.median(reference[:,refs],axis=1),reg,basis,'quadratic',bool(omit))
    full = fit()
    result = {'main':full,'references':fit(cutref=True)}
    if 32 in train:
        result['trim'] = fit((2,3),True)
        for pair in itertools.combinations(TRAIN,2):
            result['joint'+''.join(map(str,pair))] = fit(pair)
        # Two full dynamic blocks. Keep reference curves, template and voltage law.
        heat = deepcopy(full)
        joint = result['joint23']
        for k in ('thermal','thermal_rows'):
            heat[1][k] = joint[1][k]
        result['thermal'] = heat
        for variant,removed in [('ramp',13),('voltage',360)]:
            cal = deepcopy(full)
            U,info,basis,_ = cal
            X = defaultdict(list)
            target = []
            for (cell,step),y in base_dev.items():
                times = np.arange(5,len(y),5)
                if cell in MASKS['ramp'] and step==32:
                    a,b = MASKS['ramp'][cell]
                    assert np.max(abs(1000*np.diff(y[a:b+1,2])-.4))<1e-8
                    times = times[(times<a)|(times>b)] if variant=='ramp' else times[:0]
                target.append((y[:,2]-np.interp(y[:,3]-y[0,3],GRID,U))[times])
                B = base(y,'quadratic')
                for model,modes in basis.items():
                    X[model].append(np.column_stack((B,modes.terms(y)))[times])
            Y = np.concatenate(target)
            assert len(Y)==info['rows']-removed
            info['rows'] = len(Y)
            for m in MODELS:
                r = regression(np.vstack(X[m]),Y,'quadratic')
                info['fits'][m]['beta'] = r.x
                if variant=='voltage':
                    assert np.allclose(r.x,joint[1]['fits'][m]['beta'],rtol=1e-7,atol=1e-10)
            result[variant] = cal
    return result

def freeze():
    assert not read(DATA/'audit.json')['quarantined']
    assert list(TRAIN)==plan['mj1']['development'] and list(HELD)==plan['mj1']['evaluation']
    assert (T0,T1)==(240,900)
    dev = inputs(DATA/'development.csv.gz')
    pre = inputs(DATA/'prefix.csv.gz')
    reference = np.loadtxt(DATA/'reference.csv.gz',delimiter=',',skiprows=1)
    assert set(dev)==set(itertools.product(TRAIN,FULL)) and np.array_equal(reference[:,0],np.arange(3001))
    assert all(np.array_equal(y[:,0],np.arange(901)) for y in dev.values())
    assert all(np.array_equal(y[:,0],np.arange(241)) for y in pre.values())
    coef,trajectories,seals = [],{},[]
    jitter = np.random.default_rng(plan['mj1']['leak_seed'])
    for reg,train in plan['mj1']['regimes'].items():
        steps = tuple(train)
        REGIMES[reg] = dict(train=steps,test=RATE_STEPS)
        for label,cal in fits(reg,dev,reference,bases()).items():
            U,info,_,templates = cal
            for m in MODELS:
                b = info['fits'][m]['beta']
                coef.append(dict(regime=reg,variant=label,model=m,training_steps=' '.join(map(str,steps)),
                         voltage_rows=info['rows'],thermal_rows=info['thermal_rows'],
                         U_hash=payload(U),thermal=' '.join(format(a,'.15g') for a in info['thermal']),
                         beta=' '.join(format(a,'.15g') for a in b)))
            for s in RATE_STEPS:
                choices = MODELS+(('rate',) if s in steps else ())
                if s in steps:
                    # Same-step mean on retained development blocks only.
                    ref = [dev[c,s][240:,1:].copy() for c in TRAIN if f'{c}_{s}' in info['training_inputs']]
                    for y in ref:
                        y[:,[2,4]] -= y[0,[2,4]]
                    templates[s] = np.mean(ref,axis=0)
                for c in HELD:
                    for m in choices:
                        settings = [(label,1.,0.)]
                        if label=='main':
                            settings += [('sensor_lo',1.,-.0001),('sensor_hi',1.,.0001)]
                            if m!='rate':
                                settings.append(('half',.5,0.))
                        for variant,h,dv in settings:
                            key = (reg,s,c,m,variant)
                            visible = pre[c,s].copy()
                            visible[:,2] += dv
                            assert key not in trajectories,key
                            try:
                                x,stats = predict(visible,s,m,h,cal)
                            except Exception:
                                print('Failed forecast',key,flush=True)
                                raise
                            assert x.shape==(661,5) and np.isfinite(x).all()
                            trajectories[key] = (x,stats,dv)
                            if variant=='main':
                                trash = jitter.normal(size=(660,6))
                                trash[:,0] = jitter.permutation(np.arange(241,901))
                                y,check = predict(np.vstack([visible,trash]),s,m,h,cal)
                                assert payload(x)==payload(y) and stats==check,key
                                rc_max = None
                                if m=='be37':
                                    rc_max = float(np.max(abs(x-predict(visible,s,m,h,cal,rc=True)[0])))
                                    assert rc_max<1e-8
                                seals.append(dict(regime=reg,step=s,cell=c,model=m,sha256=payload(x),
                                     rc_max=rc_max,**stats))
    assert len(seals)==160
    export('fits.csv.gz',coef,exact=True)
    export('forecasts.csv.gz',seals,exact=True)
    digest = hashlib.sha256(''.join(payload(x) for x,_,_ in trajectories.values()).encode()).hexdigest()
    export('freeze.csv',[dict(n=len(trajectories),sha256=digest,main=len(seals),
        leak_tests=len(seals),rc_tests=sum(z['rc_max'] is not None for z in seals))],exact=True)
    return pre,trajectories

def score(pre,trajectories):
    suffix = inputs(pinned('mj1/data/suffix.csv.gz'))
    events = {(int(r['cell']),int(r['step'])):int(r['log_s'])
              for r in rows(pinned('mj1/data/events.csv.gz')) if r['log_s']}
    prior = {r['id']:r for table in ['primary','sensitivity'] for r in rows(pinned('mj1/scores/'+table+'.csv.gz'))}
    influence = {(r['setting'],int(r['cell']),r['model']):r
                 for r in rows(pinned('source/influence/tables/cases.csv.gz'))}
    controls = {(int(r['cell']),r['model']):r for r in rows(pinned('mj1/explore/tables/cases.csv.gz'))
                if r['drop_reference']=='1' and r['drop_dynamic']=='0'}
    scores,main,sens = {},[],[]
    mismatch = {'original':[],'influence':[],'reference':[]}
    for key,(x,stats,dv) in trajectories.items():
        reg,s,c,m,v = key
        y = np.vstack((pre[c,s],suffix[c,s]))
        assert np.array_equal(y[:,0],np.arange(901)) and np.isfinite(y).all()
        y[:,2] += dv
        z = enhanced(y,x,AMP[s],events[c,s])
        assert z['taper_MAE_A'] is not None and abs(z['quadrature_observed_mAh'])<.010
        scores[key] = z
        rec = dict(regime=reg,rate_C=AMP[s]/3.5,step=s,cell=c,model=m,variant=v)
        rec.update({k:z[k] for k in ('Q_error_mAh',*METRICS,'taper_bias_A','observed_proxy_s','predicted_proxy_s')})
        def reconcile(tag,old):
            mismatch[tag].append(max(abs(z[k]-float(old[k])) for k in METRICS))
        if reg=='all' or reg=='omit3' and s==36:
            label = 'all' if reg=='all' else 'lower'
            form = 'linear' if m=='rate' else 'quadratic'
            if v in ('main','half','sensor_lo','sensor_hi','trim'):
                reconcile('original',prior[f'{label}_{form}_c{c}s{s}_{m}_{v}'])
            if reg=='omit3':
                setting = 'all' if v=='main' else v
                if (setting,c,m) in influence:
                    reconcile('influence',influence[setting,c,m])
                elif v=='references':
                    reconcile('reference',controls[c,m])
        if v=='main':
            fields = ('measured_delta_Ah','predicted_delta_Ah','missed','false_switch','timing_s',
                    'Q_integral_abs_mAh','quadrature_observed_mAh','suffix_V_MAE_mV','suffix_T_MAE_K',
                    'grid2_A','drop_taper_MAE_A','log_taper_A')
            main.append(dict(**rec,offset_mV=stats['offset_mV'],**{k:z[k] for k in fields}))
        else:
            sens.append(rec)
    counts = {k:len(v) for k,v in mismatch.items()}
    # 2 rates x (6 controllers x 5 variants + 4 template variants) x 4 cells,
    # plus lower with only 3C and no template.
    assert counts==dict(original=392,influence=240,reference=24),counts
    print('Matched prior tests',counts,'largest changes',{k:max(v) for k,v in mismatch.items()})
    assert max(max(v) for v in mismatch.values())<1e-6
    export('cells.csv',main)
    export('sensitivity.csv.gz',sens)
    return scores

def analyze(scores):
    rng = np.random.default_rng(plan['mj1']['bootstrap_seed'])
    draws = rng.integers(0,4,(10000,4))
    summary,paired,omissions,training = [],[],[],[]
    for reg,train in plan['mj1']['regimes'].items():
        for s in RATE_STEPS:
            models = MODELS+(('rate',) if s in train else ())
            settings = [v for r,j,c,m,v in scores if (r,j,c,m)==(reg,s,HELD[0],'be37')]
            row = dict(regime=reg,rate_C=AMP[s]/3.5)
            def vec(m,col,var='main'):
                if m=='rate' and var=='half':
                    var='main'
                return np.array([scores[reg,s,c,m,var][col] for c in HELD],dtype=float)
            for m in models:
                a,b = [vec(m,k) for k in METRICS]
                summary.append(dict(**row,model=m,n=4,Q_abs_mAh=a.mean(),taper_MAE_A=b.mean(),
                    Q_error_mAh=vec(m,'Q_error_mAh').mean(),taper_bias_A=vec(m,'taper_bias_A').mean(),
                    missed=vec(m,'missed').sum(),false_switch=vec(m,'false_switch').sum()))
                for exc in [(c,) for c in HELD]+([(5,6)] if s==32 else []):
                    keep = [i for i,c in enumerate(HELD) if c not in exc]
                    omissions.append(dict(**row,model=m,omit=' '.join(map(str,exc)),n=len(keep),
                        Q_abs_mAh=a[keep].mean(),taper_MAE_A=b[keep].mean()))
                for var in settings:
                    if var.startswith('sensor') or var=='half':
                        continue
                    training.append(dict(**row,model=m,variant=var,**{
                        k:vec(m,k,var).mean() for k in METRICS}))
                if m=='be37':
                    continue
                for metric in METRICS:
                    def gain(v='main',col=metric):
                        return vec(m,col,v)-vec('be37',col,v)
                    g = gain()
                    loo = (g.sum()-g)/3
                    lo,hi = np.quantile(g[draws].mean(axis=1),[.025,.975])
                    guard = max(abs(g-gain('half')))
                    alts = ['Q_integral_abs_mAh'] if metric==METRICS[0] else ['grid2_A','drop_taper_MAE_A','log_taper_A']
                    challenge = [gain(v).mean() for v in settings if v!='main']
                    challenge += [gain(col=k).mean() for k in alts]
                    assert np.isfinite(challenge).all()
                    paired.append(dict(**row,control=m,metric=metric,mean=g.mean(),lo=lo,hi=hi,
                        LOO_min=min(loo),LOO_max=max(loo),positive=int((g>0).sum()),half_allowance=guard,
                        challenge_min=min(challenge),challenge_max=max(challenge),
                        stable=int(lo>guard and min(loo)>0 and min(challenge)>0)))
    export('means.csv',summary)
    export('cell_omissions.csv',omissions)
    export('paired.csv',paired)
    export('training.csv.gz',training)

if __name__=='__main__':
    kuhn()
    # No evaluation suffix is decoded or used by freeze().
    analyze(score(*freeze()))
    print('Experimental checks passed')
