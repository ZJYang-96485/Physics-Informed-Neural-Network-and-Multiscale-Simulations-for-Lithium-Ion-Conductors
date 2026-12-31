"""Read-only 24P verification. Default uses NumPy with no production fitter, controller or scorer."""
import argparse, math, statistics
from common import *
FROZEN=HERE/'frozen'
SCORES=HERE/'scores'
DIAG=HERE/'diagnostics'
BASE=['Q_abs_mAh','taper_MAE_A']

def check(a,b,tol=1e-8):
    if a is None or a=='':
        require(b is None or b=='','Censor mismatch')
    else:
        require(abs(float(a)-float(b))<=tol,f'Expected {b}, obtained {a}')

def source():
    audit=read(DATA/'audit.json')
    freeze=read(FROZEN/'freeze.json')
    scores=read(SCORES/'receipt.json')
    diag=read(DIAG/'receipt.json')
    for folder in (DATA,FROZEN,SCORES,DIAG):
        verify_folder(folder)
    for item,key in [(audit,'method'),(freeze,'scripts'),(scores,'score_scripts'),(diag,'scripts')]:
        for name,h in item[key].items():
            require(sha(HERE/name)==h,'Method changed '+name)
    require(audit['locked_plan']==sha(HERE/'PLAN.md') and not audit['quarantined'],'Plan or quarantine')
    require(sha(DATA/'manifest.json')==freeze['source'] and sha(FROZEN/'manifest.json')==scores['freeze']
            and sha(SCORES/'manifest.json')==diag['scores'],'Stage lineage')
    data=inputs(DATA/'development.csv.gz')
    prefix=inputs(DATA/'prefix.csv.gz')
    suffix=inputs(DATA/'suffix.csv.gz')
    data.update({k:np.vstack([v,suffix[k]]) for k,v in prefix.items()})
    require(len(data)==40 and len(prefix)==12,'Coverage')
    ledger={(int(r['cell']),int(r['step'])):r for r in rows(DATA/'steps.csv.gz')}
    for key,y in data.items():
        row=ledger[key]
        require(np.array_equal(y[:,0],np.arange(901)) and payload(y)==row['used_array_sha256'],'Clock or channel change')
        for a,b in [(0,240),(0,900),(240,900)]:
            x=y[a:b+1,1]
            for label,samples,counter in [('Q_mAh',x,y[:,3]),('E_mWh',x*y[a:b+1,2],y[:,5])]:
                area=(math.fsum(samples)-(samples[0]+samples[-1])/2)/3.6
                error=1000*(counter[b]-counter[a])-area
                check(area,row[f'{label}_{a}_{b}_integral'])
                check(error,row[f'{label}_{a}_{b}_difference'])
                check(int(row[f'{label}_{a}_{b}_flag']),0)
    for r in rows(DATA/'excerpt.csv.gz'):
        if not r['processed_s'] or int(r['processed_s'])>900:
            continue
        y=data[int(r['cell']),int(r['charge_step'])]
        t=int(r['processed_s'])
        require(np.array_equal(y[t,1:],[float(r[k]) for k in COLS[1:]]),'Excerpt mapping')
        check((y[t,3]-y[240,3])*1000,r['Q_since_240_mAh'])
    from quality import fixtures
    for r,expected in zip(fixtures(),rows(DATA/'fixtures.csv.gz'),strict=True):
        require({k:str(v) for k,v in r.items()}==expected,'Artifact challenge changed')
    print('MJ1 receipts, 40 dynamic blocks, 240 endpoint checks, Cell 5 excerpts and 17 quality challenges passed.')
    return data

def ledger():
    ctrl={r['id']:r for r in rows(FROZEN/'controllers.csv.gz')}
    main={r['id']:r for r in rows(SCORES/'primary.csv.gz')}
    tests=rows(SCORES/'leakage.csv.gz')
    require(len(ctrl)==1008 and len(tests)==len(main)==204 and {r['id'] for r in tests}==set(main),'Case count')
    for r in tests:
        require(r['deleted']==r['full']==r['shuffled']==ctrl[r['id']]['prediction_sha256'],'Leak test')
    for r in main.values():
        check(sum(float(r[k]) for k in ('signed_before_mAh','signed_timing_mAh','signed_decay_mAh','residual_mAh')),
              r['Q_error_mAh'])
        require(bool(r['taper_MAE_A'])==(r['step']!='28'),'Taper eligibility')
        if r['aligned_taper_MAE_A']:
            check(sum(float(r[k]) for k in ('signed_before_mAh','aligned_timing_mAh','aligned_decay_mAh','residual_mAh')),
                  r['Q_error_mAh'])
    for r in rows(SCORES/'leave_one_out.csv.gz'):
        subset=[x for x in main.values() if x['cell']!=r['removed_cell'] and
                all(x[k]==r[k] for k in ['regime','step','form','model'])]
        require(len(subset)==3,'Missing omission')
        for k in BASE:
            check(statistics.mean(float(x[k]) for x in subset) if r[k] else None,r[k])
    draws=np.random.default_rng(240301).integers(0,4,size=(10000,4))
    for r in rows(SCORES/'pairs.csv.gz'):
        metric=r['metric']
        def sample(method):
            sub=[x for x in main.values() if x['step']==r['step'] and x['regime']==r['regime'] and
                 x['form']+'_'+x['model']==method and x[metric]]
            return np.array([float(x[metric]) for x in sorted(sub,key=lambda y:y['cell'])])
        gains=sample(r['reference'])-sample(r['candidate'])
        require(len(gains)==int(r['n']),'Paired coverage')
        if len(gains):
            check(gains.mean(),r['mean'])
            a,b=np.percentile(gains[draws].mean(1),[2.5,97.5])
            check(a,r['lo'])
            check(b,r['hi'])
    print('MJ1 leakage receipts, signed errors, censoring, leave-one-cell-out means and paired intervals passed.')
    return main,ctrl

def replay(prefix,cal,ref,mode):
    """Separate one-second BE37 update and 47 bisections. Receives exactly 241 observations."""
    require(len(prefix)==241,'Unexpected prefix')
    def voltage(coef,i,q,t):
        a,b,c,d,e,f=coef[:6]
        x=q/3.
        u=np.interp(1000*q,np.arange(3001),ref)
        r=c+(d-c)*x
        if cal['form']=='quadratic':
            r+=x*(1-x)*(2*coef[6]-c-d)
        return float(u+a+b*x+i*r+e*math.asinh(i/3.5)+f*(t-25))
    bias=statistics.median([v-voltage(cal['fits']['area']['beta'],i,q-prefix[0][2],t)
                            for i,v,q,t in prefix[180:]])
    beta=cal['fits']['be37']['beta']
    weights=np.asarray(mode['weights'][0])
    tau=np.asarray(mode['tau'])
    states=np.zeros_like(tau)
    for left,right in zip(prefix,prefix[1:]):
        states+=(.5*(left[0]+right[0])-states)/(1.+tau)
    i,v,q,t=prefix[-1]
    q-=prefix[0][2]
    start=q
    energy=0.
    a,b,k=cal['thermal']
    series=[[i,v,0.,t,0.]]
    for time in range(241,901):
        def advance(new_i):
            mid=.5*(new_i+i)
            new_states=states+(mid-states)/(1.+tau)
            new_q=q+mid/3600.
            eq=25+(a*mid*mid+b*mid)/k
            new_t=eq+(t-eq)*math.exp(-k)
            new_v=voltage(beta,new_i,new_q,new_t)+bias+beta[-1]*float(weights@new_states)
            return new_v,new_q,new_t,new_states
        low,high=0.,10.5
        if advance(high)[0]>4.2:
            require(advance(low)[0]<4.2,'Unbracketed replay')
            for _ in range(47):
                mid=.5*(low+high)
                if advance(mid)[0]>4.2:
                    high=mid
                else:
                    low=mid
        new_v,q,t,states=advance(high)
        require(high>.175,'Unexpected early stop')
        energy+=(i*v+high*new_v)/7200
        i,v=high,new_v
        series.append([i,v,q-start,t,energy])
    return np.array(series),bias

def independent(data,main,ctrl,cal):
    U=np.median(np.loadtxt(DATA/'reference.csv.gz',delimiter=',',skiprows=1)[:,1:],axis=1)
    g=np.exp(-.5*(np.arange(-12,13)/3.)**2)
    ref=np.maximum.accumulate(np.convolve(np.pad(U,12,mode='symmetric'),g/g.sum(),mode='valid'))
    mode=read(DATA/'basis.json')['be37']
    points=rows(SCORES/'plot.csv.gz')
    for reg in REGIMES:
        for law in FORMS:
            for c in HELD:
                key=f'{reg}_{law}_c{c}s36_be37_main'
                y=data[c,36][:,1:5]
                pred,bias=replay(y[:241],cal[reg+'_'+law],ref,mode)
                saved=main[key]
                check(bias*1000,ctrl[key]['offset_mV'])
                onset=next(t for t,row in enumerate(y) if row[1]>=4.1995)
                check(onset,saved['observed_proxy_s'])
                check(next(t+240 for t,row in enumerate(pred) if row[1]>=4.1995),saved['predicted_proxy_s'])
                errors=[abs(pred[t-240,0]-y[t,0]) for t in range(onset,901)]
                taper=(math.fsum(errors)-.5*(errors[0]+errors[-1]))/(900-onset)
                check(1000*abs(pred[-1,2]-y[-1,2]+y[240,2]),saved['Q_abs_mAh'],1e-7)
                check(taper,saved['taper_MAE_A'])
                check(pred[-1,4]-(data[c,36][900,5]-data[c,36][240,5]),saved['energy_error_Wh'])
                coords=[r for r in points if r['form']==law and r['regime']==reg and int(r['cell'])==c and r['model']=='be37']
                require(len(coords)>=67,'Plot coverage')
                for p in coords:
                    z=pred[int(p['t_s'])-240]
                    for j,k in enumerate(['I_A','V_V','added_mAh','T1_C']):
                        check(z[j]*([1,1,1e3,1][j]),p[k],1e-6)
    print('MJ1 independent 3C replay passed for 16 BE37 forecasts across both laws and training sets.')

def full(data,main,ctrl,cal):
    from forecast import cases,calibrations,forecast
    from metrics import enhanced
    fits,pre=calibrations()
    for name,(_,info,_,_) in fits.items():
        for method,val in info['fits'].items():
            require(np.max(abs(val['beta']-cal[name]['fits'][method]['beta']))<=1e-6,name+' coefficient drift')
        require(np.max(abs(info['thermal']-cal[name]['thermal']))<=1e-7,'Thermal drift')
    source={**main,**{r['id']:r for r in rows(SCORES/'sensitivity.csv.gz')}}
    require(len(source)==len(ctrl)==1008,'Forecast count')
    exact=0
    forecasts={}
    for r in cases():
        key=(r['cell'],r['step'])
        z,meta=forecast(r,fits,pre[key])
        forecasts[r['id']]=z
        exact+=int(payload(z)==ctrl[r['id']]['prediction_sha256'])
        if r['variant']=='main':
            suffix=data[key][241:].copy()
            for col in suffix.T:
                col[:]=col[::-1]
            changed=forecast(r,fits,np.vstack([pre[key],suffix]))[0]
            require(payload(changed)==payload(z),'Leakage')
    events={(int(r['cell']),int(r['step'])):r for r in rows(DATA/'events.csv.gz')}
    for r in cases():
        key=(r['cell'],r['step'])
        y=data[key].copy()
        y[:,2]+={'sensor_hi':.0001,'sensor_lo':-.0001}.get(r['variant'],0.)
        log=events[key]['log_s']
        outcome=enhanced(y,forecasts[r['id']],AMP[key[1]],int(log) if log else None)
        for k,v in outcome.items():
            if k in source[r['id']]:
                check(v,source[r['id']][k],1e-4 if 'mV' in k or 'mAh' in k else 1e-5)
    print('MJ1 full refit, forecast, suffix tests and score replay passed within tolerance.',
          exact,'/ 1008 trajectories bitwise identical.')

def originals(books,data):
    from audit import stream,book,audit_one
    pins={r['file']:r['sha256'] for r in rows(DATA/'books.csv.gz')}
    ref=np.loadtxt(DATA/'reference.csv.gz',delimiter=',',skiprows=1)
    for c in TRAIN+HELD:
        with book(books,c,pins) as z:
            targets,_,info,logs,stages=stream(z,c)
        for s,raw in targets.items():
            y,events,screen=audit_one(c,s,raw,logs,stages)
            require(not screen['quarantine'],'Acquisition failure')
            if s>=12:
                require(np.array_equal(y[:901],data[c,s]),'Acquisition conflict')
            if s==4:
                q=y[:,3]-y[0,3]
                vv=np.interp(ref[:,0]/1000.,q,y[:,2])
                require(np.max(abs(vv-ref[:,c]))<=1e-9,'C/20 mismatch')
        del targets
    print('MJ1 eight external workbooks match acquisition pins and reproduce all analysis clocks and C/20 curves.')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--books',type=Path)
    p.add_argument('--full',action='store_true')
    args=p.parse_args()
    data=source()
    main,ctrl=ledger()
    cal=json.loads(gzip.decompress((FROZEN/'fit.json.gz').read_bytes()))
    independent(data,main,ctrl,cal)
    if args.full:
        full(data,main,ctrl,cal)
    if args.books:
        originals(args.books,data)
