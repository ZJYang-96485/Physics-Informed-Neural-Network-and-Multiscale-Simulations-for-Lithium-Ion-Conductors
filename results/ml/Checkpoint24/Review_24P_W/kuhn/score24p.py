"""Score locked waveforms on their native support. Upstream 24O supplies phase readers and stresses."""
from common24p import *
from predict24p import offsets,shifted

CONTROLS=('B','RC','sphereA','sphereV')
CANDIDATES=('coupled','robin','m37')
PRIMARY=('Q','T','D','Y')
SUBGROUPS={'higher':(25,26),'lower':(27,36)}
OBS=('timing','step','jitter','drift')
NUM=('time','mesh','placement')
ALT=('slope','exchange','diffusion','loading','state_D','state_i0')
# The estimate under an anchor perturbation is separate from the preserved 24O rule.
SOURCES=(*OBS,*NUM,'temperature',*ALT,'anchor')
FIELDS=('Q','Q_bias','T','T_bias','early_bias','middle_bias','late_bias','D','D_bias','Y','Y_bias',
        'rise','remaining','lost','rise_err','remaining_err','lost_err','D_hat','origin_Q')

def reports(cases):
    partitions={s:list(range(a,b+1)) for s,(a,b) in BLOCKS.items()}
    partitions.update(all=list(range(1,37)),omit_1_10=list(range(11,37)),
                      omit_11_26=[*range(1,11),*range(27,37)],omit_27_36=list(range(1,27)))
    out=[]
    for mode,m in sorted({(x['mode'],x['model']) for x in cases}):
        part={z['pulse']:z for z in cases if z['mode']==mode and z['model']==m}
        for block,pulses in partitions.items():
            sub=[part[k] for k in pulses]
            row=dict(mode=mode,model=m,block=block,n=len(sub))
            for key in FIELDS:
                if key in sub[0]:row[key]=np.mean([v[key] for v in sub])
            out.append(row)
    return out

def scored(x,d,mode,name,values):
    import signals
    z=signals.prepare(d,values)
    raw=signals.errors(d,name,z)
    row=dict(pulse=x['pulse'],mode=mode,model=name)
    row.update({k:raw[k] for k in FIELDS if k in raw})
    if values[0] is None:return row
    ee=d['event']
    rise=raw['terminal_hat']-x['anchor']
    remain=raw['end_rest_hat']-x['anchor']
    nr=ee['loaded_mV']-ee['anchor_mV']
    nz=ee['end_rest_mV']-ee['anchor_mV']
    row.update(rise=rise,remaining=remain,lost=rise-remain,rise_err=rise-nr,
               remaining_err=remain-nz,lost_err=rise-remain-(nr-nz))
    if mode=='secant':
        err=(values[0]-d['v'])[1:]-x['secant']['plot_origin_mV']
        row['origin_Q']=signals.norm(d['q'][1:],err)[0]
    return row

def stresses(x,d,mode,md):
    """For each paired forecast apply the same nuisance scenario to both models."""
    import signals
    sec=mode=='secant'
    nom=x['corrected' if sec else 'predictions']
    alt=x['adjusted_scenarios' if sec else 'scenarios']
    truth=(d['v'],d['Y'])
    nuisance=signals.measured_scenarios(d)
    methods={}
    for m in MATCHED:
        scenarios={}
        def put(tag,z,observed):
            v=signals.primary(d,z,observed)
            scenarios[tag]=np.array([v[key][0] for key in PRIMARY])
        z=signals.prepare(d,nom[m])
        put(('base','base'),z,truth)
        for key,obs in nuisance.items():put(key,z,obs)
        for tag,y in alt.get(m,{}).items():
            put((md['scenarios'][tag],tag),signals.prepare(d,y),truth)
        # Secondary diagnostic. Independent ±half-step on each of the two last prefix medians.
        for a in (-1,1):
            for b in (-1,1):
                err=.0955*a
                dq=x['secant']['span_mAh']
                ds=.0955*(a-b)/dq if sec and dq>0 else 0.
                l,r=offsets(x,ds)
                adj=shifted(nom[m],(l+err,r+err))
                put(('anchor',f'{a}_{b}'),signals.prepare(d,adj),truth)
        methods[m]=scenarios
    return methods

def compare(x,mode,methods):
    result=[]
    base=('base','base')
    for m in CANDIDATES:
        for c in CONTROLS:
            a,b=methods[m],methods[c]
            delta=b[base]-a[base]
            shifts={}
            for key in sorted((set(a)|set(b))-{base}):
                tag=key[0]
                change=b.get(key,b[base])-a.get(key,a[base])-delta
                old=shifts.get(tag,np.zeros(len(delta)))
                shifts[tag]=np.where(abs(change)>abs(old),change,old)
            for j,name in enumerate(PRIMARY):
                result.append(dict(pulse=x['pulse'],mode=mode,model=m,control=c,metric=name,gain=delta[j],
                               **{k:abs(v[j]) for k,v in shifts.items()}))
    return result

def summarize(detail):
    out=[]
    for mode,candidate,control,metric in sorted({(r['mode'],r['model'],r['control'],r['metric']) for r in detail}):
        z={v['pulse']:v for v in detail if (v['mode'],v['model'],v['control'],v['metric'])==(mode,candidate,control,metric)}
        require(len(z)==36,'paired missing')
        for block,(a,b) in BLOCKS.items():
            vs=[z[p] for p in range(a,b+1)]
            sums={k:np.mean([r[k] for r in vs]) for k in SOURCES if all(k in r for r in vs)}
            imp=np.array([r['gain'] for r in vs])
            total=lambda group:sum(sums.get(k,0) for k in group)
            obs=total(OBS);num=total(NUM);thermal=total(['temperature'])
            guard=obs+num+thermal
            extra=total(ALT)
            need=('time','temperature') if candidate=='m37' else (*NUM,'temperature')
            full=all(k in sums for k in need)
            out.append(dict(mode=mode,model=candidate,control=control,metric=metric,block=block,n=len(vs),
                         gain=imp.mean(),positive=int((imp>0).sum()),median=np.median(imp),worst=imp.min(),
                         observation=obs,numerical=num,thermal=thermal,guard=guard,physical_other=extra,
                         expanded=guard+extra,anchor_expanded=guard+sums['anchor'],
                         margin=imp.mean()-guard,complete=int(full),**sums))
    return out

def decisions(guards):
    out=[]
    for mode in ['fixed','secant']:
        for model in CANDIDATES:
            for control in CONTROLS:
                g={(r['block'],r['metric']):r for r in guards if (r['mode'],r['model'],r['control'])==(mode,model,control)}
                old={r['metric']:r for r in guards if r['mode']=='fixed' and r['model']==model
                     and r['control']==control and r['block']=='evaluation'}
                for branch,main,other in [('load',('Q',),('D','Y','T')),('rest',('D','Y'),('Q','T'))]:
                    groups=('evaluation','higher','lower')
                    full=all(g[b,k]['complete'] for b in groups for k in PRIMARY)
                    lost=lambda b,k:g[b,k]['gain'] < -g[b,k]['guard']
                    reverse=any(lost(b,k) for b in SUBGROUPS for k in main)
                    harm=any(lost('evaluation',k) for k in other)
                    win=all(g['evaluation',k]['margin']>0 for k in main)
                    out.append(dict(mode=mode,model=model,control=control,branch=branch,complete=int(full),
                                 exceeds=int(win),reversal=int(reverse),regression=int(harm),
                                 clears=int(full and win and not reverse and not harm),
                                 **{'delta_'+k:g['evaluation',k]['gain']-old[k]['gain'] for k in main}))
    return out

def baseline_check(O,cases,guards):
    old={(int(v['pulse']),v['model']):v for v in csv.DictReader((O/'scoring/final/errors.csv').read_text().splitlines())}
    fixed=[v for v in cases if v['mode']=='fixed']
    require(len(fixed)==len(old),'24O coverage')
    mismatch=max(abs(v[k]-float(old[v['pulse'],v['model']][k])) for v in fixed
                 for k in (*PRIMARY,'early_bias','middle_bias','late_bias') if k in v)
    prior={(v['block'],v['model'],v['control'],v['metric']):v
           for v in csv.DictReader((O/'scoring/final/guards.csv').read_text().splitlines())}
    err=max(abs(v[k]-float(prior[v['block'],v['model'],v['control'],v['metric']][k]))
            for v in guards if v['mode']=='fixed' for k in ('gain','guard','expanded'))
    require(max(mismatch,err)<1e-8,'24O verification failure')
    return dict(replayed_24O_rows=len(fixed),max_error_mV=mismatch,max_gain_or_guard_mV=err)

def calculate(records,parquet,O):
    import signals
    md=read(O/'electrode/metadata.json')
    cases=[];detail=[];late=[]
    for x,data in signals.labels(records,parquet):
        for mode,field in [('fixed','predictions'),('secant','corrected')]:
            for key,v in x[field].items():cases.append(scored(x,data,mode,key,v))
            detail.extend(compare(x,mode,stresses(x,data,mode,md)))
        event=data['event']
        late.append({k:event[k] for k in ('pulse','gap_s','reversal_mV','jump_mV','zero_mV','D_mV','last300_mV',
                         'mode_nonzero_uV','noise_mV','late_mV_per_s','n_union')})
    summary=reports(cases)
    guards=summarize(detail)
    screen=decisions(guards)
    ok=baseline_check(O,cases,guards)
    wins=[dict(branch=branch,model=m,mode=s,clears=sum(z['clears'] for z in screen
        if (z['branch'],z['model'],z['mode'])==(branch,m,s))) for branch in ('load','rest')
        for m in CANDIDATES for s in ('fixed','secant')]
    payload={'case.csv.gz':table(cases,'.11g'),'late.csv.gz':table(late),
             'summary.csv.gz':table(summary,'.11g'),'paired.csv.gz':table(detail,'.10g'),
             'sensitivity.csv.gz':table(guards,'.11g'),'decision.csv':table(screen,compress=False)}
    stats=dict(**ok,comparison_count=len(cases),paired=len(detail),screen=wins,required_controls=4,
               withheld_independent_transfer=True,observations=OBS,numerical=NUM,other_physical=ALT)
    return payload,stats
