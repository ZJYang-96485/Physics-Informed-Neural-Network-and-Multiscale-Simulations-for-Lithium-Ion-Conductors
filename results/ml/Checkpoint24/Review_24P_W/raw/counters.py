"""Compare counters to signed trapezoids. No model fitting or forecast modification."""
from source import *

NOM='50b3ee441c9d1e89dd67a064cc9f5943fb6a647f06e48c0d4dcb4cef235af55b'
MODELS=('B','RC','sphereA','sphereV','coupled','m37','robin')
BLOCKS={'fit':(1,18),'diagnostic':(19,24),'evaluation':(25,36),'higher':(25,26),'lower':(27,36)}

def charges(f,g):
    out=[]
    for n,s in [(g-1,slice(-1,None)),(g,slice(None)),(g+1,slice(None,1))]:
        tab=f.read_row_group(n,columns=list(NAMES[:3]),use_threads=False)
        out.append(np.array([tab[k].to_numpy(zero_copy_only=False)[s] for k in NAMES[:3]]))
    t,j,v=np.hstack(out)
    i=-j # Raw I_A on Charge, zero in Pause.
    need(i[0]==i[-1]==0 and i[1]<0 and min(i[2:-1])>0 and min(np.diff(t))>0,'sign/clock')
    return t,i,v

def metrics(p,start,t,i,v,c):
    q,h,step,aset=c.T*np.array([[1e3],[1.],[1e3],[1e3]])
    dt=np.diff(t)
    dq=dt*(i[1:]+i[:-1])/7.2
    pw=i*v
    de=dt*(pw[:-1]+pw[1:])/7200
    exact=de-dt*np.diff(i)*np.diff(v)/21600
    rows=[]
    for phase,a,b in [('transition',0,len(q)-1),('sustained',2,len(q)-2)]:
        z=slice(a,b)
        da=np.diff(q)[z]
        dw=np.diff(h)[z]
        ip=dq[z]
        wp=exact[z]
        rows.append(dict(pulse=p,window=phase,start=start+a,end=start+b,n=b-a+1,
                  from_mAh=q[a],to_mAh=q[b],from_Wh=h[a],to_Wh=h[b],
                  counter_mAh=q[b]-q[a],integral_mAh=sum(ip),resid_mAh=q[b]-q[a]-sum(ip),
                  equivalent_s=(q[b]-q[a]-sum(ip))*(t[b]-t[a])/sum(ip),
                  integral_min_mAh=sum((np.minimum(i[1:],i[:-1])*dt/3.6)[z]),
                  integral_max_mAh=sum((np.maximum(i[1:],i[:-1])*dt/3.6)[z]),
                  counter_Wh=h[b]-h[a],linear_Wh=sum(wp),power_trap_Wh=sum(de[z]),resid_Wh=h[b]-h[a]-sum(wp),
                  decreases_mAh=int(np.sum(da<0)),flat_mAh=int(np.sum(da==0)),
                  decreases_Wh=int(np.sum(dw<0)),flat_Wh=int(np.sum(dw==0)),
                  max_interval_diff_mAh=max(abs(da-ip)),max_interval_diff_Wh=max(abs(dw-wp)),
                  max_cumulative_diff_mAh=max(abs(np.cumsum(da-ip))),max_cumulative_diff_Wh=max(abs(np.cumsum(dw-wp))),
                  step_from_mAh=step[a],step_to_mAh=step[b],set_from_mAh=aset[a],set_to_mAh=aset[b],
                  max_incr_diff_set_mAh=max(abs(np.diff(aset)[z]-da)),max_incr_diff_step_mAh=max(abs(np.diff(step)[z]-da))))
    switch=dict(pulse=p,pre_id=start,zero_id=start+len(q)-1)
    for label,j in (('pre',0),('on',1),('off',len(q)-2)):
        switch.update({label+'_'+k:x for k,x in dict(dt_s=dt[j],counter_mAh=q[j+1]-q[j],integral_mAh=dq[j],
                counter_Wh=h[j+1]-h[j],linear_Wh=exact[j]).items()})
    return rows,dq,np.diff(q[2:-1]),switch

def mae(d,e):
    a,b=e[:-1],e[1:]
    both=(abs(a)+abs(b))*.5
    hit=(a*b<0)
    both[hit]=(a[hit]**2+b[hit]**2)/(4*both[hit])
    return np.sum(both*d)/np.sum(d)

def forecast(nominal):
    need(sha(nominal.read_bytes())==NOM,'24O identity')
    with np.load(nominal,allow_pickle=False) as rf:
        return {m:(rf[m],rf[m+'_offsets']) for m in MODELS}

def calculate(edges,ix,counters,f,nominal):
    data=forecast(nominal)
    sec={int(r['pulse']):float(r['delta_mV_mAh']) for r in readgz(STRUCT/'secants.csv.gz')}
    ref={(int(r['pulse']),r['mode'],r['model']):float(r['Q']) for r in readgz(STRUCT/'case.csv.gz') if r['model'] in MODELS}
    need(ix[0]==0 and ix[-1]==N-1 and np.isfinite(counters).all(),'coverage')
    cases=[]; rows=[]; diffs=[]; switches=[]
    for p in range(1,37):
        g=2*p+2
        a,b=edges[g]-1,edges[g+1]
        r,s=np.searchsorted(ix,[a,b])
        need(np.array_equal(ix[r:s+1],np.arange(a,b+1)),'counter ids')
        t,i,v=charges(f,g)
        pair,dq,wt,switch=metrics(p,a,t,i,v,counters[r:s+1])
        rows.extend(pair)
        switches.append(switch)
        sustained=dq[2:-1]
        can=min(wt)>=0 and sum(wt)>0
        legacy=np.cumsum(dq[:-1])
        for mode,ds in [('fixed',0.),('secant',sec[p])]:
            for m,(y,z) in data.items():
                err=(y[z[p-1]:z[p-1]+len(legacy)]+ds*legacy-1e3*v[1:-1])[1:]
                q0=mae(sustained,err)
                q1=mae(wt,err) if can else None
                diffs.append(abs(q0-ref[p,mode,m]))
                cases.append(dict(pulse=p,mode=mode,model=m,Q_mV=q0,reweighted_mV=q1,
                                  effect_mV=q1-q0 if can else None))
    need(max(diffs)<1e-8,'baseline Q mismatch')
    groups=[]
    for block,(a,b) in BLOCKS.items():
        for mode in ('fixed','secant'):
            for m in MODELS:
                partition=[v for v in cases if a<=v['pulse']<=b and v['mode']==mode and v['model']==m]
                ok=[v for v in partition if v['effect_mV'] is not None]
                def average(k):return sum(v[k] for v in ok)/len(ok) if ok else None
                groups.append(dict(block=block,mode=mode,model=m,n=len(partition),supported=len(ok),
                    Q_mV=average('Q_mV'),reweighted_mV=average('reweighted_mV'),effect_mV=average('effect_mV')))
    stats=dict(nominal=NOM,max_Q_reproduction_mV=max(diffs),counter_excluded_pulses=
        sorted(set(v['pulse'] for v in cases if v['effect_mV'] is None)),
        max_abs_Q_effect_mV=max((abs(v['effect_mV']) for v in cases if v['effect_mV'] is not None),default=None))
    for window in ('transition','sustained'):
        arr=[r for r in rows if r['window']==window]
        sub={k:sum(r[k] for r in arr) for k in ('counter_mAh','integral_mAh','resid_mAh','counter_Wh',
            'linear_Wh','power_trap_Wh','resid_Wh','decreases_mAh','flat_mAh','decreases_Wh','flat_Wh')}
        for key in ('resid_mAh','resid_Wh','max_incr_diff_set_mAh','max_incr_diff_step_mAh'):
            worst=max(arr,key=lambda v:abs(v[key]))
            sub['worst_'+key]=[worst['pulse'],worst[key]]
        sub['outside_sample_bounds']=[r['pulse'] for r in arr if not r['integral_min_mAh']<=r['counter_mAh']<=r['integral_max_mAh']]
        sub['equivalent_seconds_min_max']=[min(r['equivalent_s'] for r in arr),max(r['equivalent_s'] for r in arr)]
        stats[window]=sub
    netq=(counters[-1,0]-counters[0,0])*1e3
    netw=counters[-1,1]-counters[0,1]
    net=stats['transition']
    stats['whole']=dict(counter_mAh=netq,resid_mAh=netq-net['integral_mAh'],counter_Wh=netw,resid_Wh=netw-net['linear_Wh'],
                       outside_mAh=netq-net['counter_mAh'],outside_Wh=netw-net['counter_Wh'])
    stats['boundaries']={k:sum(s[k] for s in switches) for k in switches[0] if k.endswith(('_mAh','_Wh'))}
    return {'switch.csv':table(switches),'counter.csv':table(rows),'stats.json':dump(stats),'reweight.csv':table(cases),'blocks.csv':table(groups)}

def main():
    src=Path(os.environ['P24_LIVE'])/'work'/'raw'/'sparse'
    info=json.loads((src/'source.json').read_bytes())
    need(not info['full_md5_verified'] and info['structured']['compared']<N,'scope')
    import ast
    info['prefixes']=[]
    for key in ('rCSV','rRecover'):
        p,=(src.parents[2]/'log').glob(key+'_*.txt')
        r,=[ast.literal_eval(line) for line in p.read_text('utf8').splitlines() if line.startswith("{'origin':")]
        info['prefixes'].append(r)
    info.update(declared_md5=MD5,declared_bytes=BYTES,expected_rows=N,
                transfer_bytes=sum(r['size'] for r in info['transfers']),header_sha256=HEAD)
    need(info['selected_rows']==info['requested_rows'],'excerpt missing')
    need(not any(info['structured']['outside_tolerance']) and not info['structured']['command_disagreement'],'fields differ')
    f,edges=ranges(Path(sys.argv[1]))
    with np.load(src/'counters.npz',allow_pickle=False) as q:
        need(np.array_equal(q['edges'],edges),'changed groups')
        need(len(q['ids'])==48458,'charge and boundary rows')
        payload=calculate(edges,q['ids'],q['counters'],f,Path(sys.argv[2]))
    payload.update({k:(src/k).read_bytes() for k in ('source.json','instrument.csv.gz')})
    info.update(unique_raw_rows=info['structured']['compared'],complete_charge_coverage=48384,
                check_window_rows=48456,scope='Charge and adjacent readings, record endpoints, selected rests and range probes')
    payload['source.json']=dump(info)
    payload['digests.json']=dump({k:sha(v) for k,v in payload.items()})
    print('sizes',{k:len(v) for k,v in payload.items()})
    print(payload['stats.json'].decode())
    if '--release' in sys.argv:emit(HERE/'tables',payload,585*1024)

if __name__=='__main__':main()
