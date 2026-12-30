"""Independent native 2327 label reader and exact piecewise scores. Units are s, mAh and mV."""
import hashlib
import numpy as np
import pyarrow.parquet as pq

SOURCE = '8692c4acc8cd7235ae3138f85622356866cddaa85bd352e9b10fc747444ad190'
TIME, CURRENT, VOLT, TEMP = 'timepoints [s]', 'currents [A]', 'voltages [V]', 'T [°C]'
PRIMARY = ('Q','T','D','Y')
METRICS = PRIMARY + ('early','middle','late','terminal','reversal','jump','raw_rest','zero','two','end_rest','drop0')
METHODS = ('B','RC','sphereA','sphereV','m37','robin','coupled')
KNOTS = (2,10,30,60,120)

def require(condition, text):
    if not condition:
        raise ValueError(text)

def digest(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def interpolate(x, y, z):
    require(x[0] <= np.min(z) and np.max(z) <= x[-1], 'unsupported clock')
    return np.interp(z, x, y)

def norm(x, e):
    """Exact (absolute, signed) means of a linear interpolant on each interval."""
    d = np.diff(x)
    require(len(d) and np.all(d>0) and len(x)==len(e) and np.isfinite(e).all(), 'invalid segment')
    a,b = e[:-1],e[1:]
    m = (abs(a)+abs(b))/2
    z = a*b < 0
    m[z] = (a[z]**2+b[z]**2)/(4*m[z])
    return (d@m/d.sum(), d@((a+b)*.5)/d.sum())

def window(x, e, low, high):
    inside = (low<x) & (x<high)
    knots = np.r_[low,x[inside],high]
    return norm(knots, interpolate(x,e,knots))

def labels(records, parquet):
    require(digest(parquet)==SOURCE,'charge member')
    f = pq.ParquetFile(parquet)
    require(f.num_row_groups==76 and len(records)==36,'native coverage')
    previous = None
    prior = 0.
    n = 0
    for g in range(76):
        raw = f.read_row_group(g,use_threads=False)
        names = ('indices',TIME,CURRENT,VOLT,TEMP,'Command')
        group,tm,current,u,temp,command = (raw[k].to_numpy(zero_copy_only=False) for k in names)
        n += len(tm)
        require((group==g).all() and np.isfinite([tm,current,u,temp]).all() and (np.diff(tm)>0).all(),'native group')
        i = -current
        v = 1000.*u
        if previous is not None:
            require(tm[0]>p_t[-1],'boundary time')
            tx = np.r_[p_t[-1],tm]
            ix = np.r_[p_i[-1],i]
        else:
            tx,ix = tm,i
        dq = np.diff(tx)*(ix[1:]+ix[:-1])/7.2
        if g<4:
            require((i==0).all(),'initial current')
        elif g%2==0:
            pulse = (g-2)//2
            rec = records[pulse-1]
            require(pulse==rec['pulse'] and (command=='Charge').all() and i[0]<0 and (i[1:]>0).all(),'charge')
            require(np.array_equal(tm,rec['t']) and np.array_equal(i,rec['i']), 'forecast load clock or sign')
            require(abs(rec['pre']-prior)<1e-8, 'history')
            q = prior + np.cumsum(dq)
            require(np.max(abs(np.asarray(rec['q'])-q))<1e-8,'charge progress')
            anchor = np.median(p_v[p_t>=p_t[-1]-5.])
            require(abs(rec['temp']-np.median(p_temp[p_t>=p_t[-1]-5.]))<1e-8,'temperature prefix')
            require(abs(anchor-rec['anchor'])<1e-8,'prefix mismatch')
            # One sustained segment per eligible pulse. A pause or second reversal invalidates this schedule.
            usable = dq[2:]
            require((usable>0).all() and len(usable)==len(v)-2,'nonpositive charge')
            data = dict(v=v, x=tm-tm[1], i=i, q=np.r_[-dq[1],0.,np.cumsum(usable)],t0=tm[1])
            event = dict(pulse=pulse,prior_mAh=prior,anchor_mV=anchor,n_charge=len(tm),n_positive=len(tm)-1,
                         segments=1,coverage=1.,sustained_s=tm[-1]-tm[1],sustained_mAh=usable.sum(),
                         reversal_mA=1000*i[0],reversal_s=tm[0]-tm[1],reversal_mV=v[0],
                         gap_to_reversal_s=tm[0]-p_t[-1],start_s=tm[1],loaded_s=tm[-1],loaded_mV=v[-1],
                         median_last5_mA=1000*np.median(i[tm>=tm[-1]-5]),pre_T_C=rec['temp'])
        else:
            require((command=='Pause').all() and (i==0).all() and tm[0]==rec['zero'],'rest')
            t = tm-tm[0]
            require(t[-1]>300,'short rest')
            late = t>=t[-1]-300
            dr = np.diff(v[late])
            noise = 1.4826*np.median(abs(dr-np.median(dr)))/np.sqrt(2.)
            ix = np.flatnonzero(late)
            sample = ix[np.unique(np.linspace(0,len(ix)-1,min(101,len(ix)),dtype=int))]
            a,b = np.triu_indices(len(sample),1)
            j,k = sample[a],sample[b]
            slope = np.median((v[k]-v[j])/(t[k]-t[j]))
            gap = tm[0]-p_t[-1]
            r = np.asarray(rec['r'])
            require(r[0]==0 and r[-1]==120 and np.all(np.diff(r)>0) and all(k in r for k in KNOTS),'forecast rest clock')
            grid = np.union1d(t[(t>=2)&(t<=120)],r[r>=2])
            raw_mV = interpolate(t,v,grid)
            Y = raw_mV[0]-raw_mV
            steps = 1000.*abs(np.diff(v))
            nz = steps[steps>0]
            if len(nz):
                amounts,counts = np.unique(np.round(nz,0),return_counts=True)
                event.update(min_nonzero_uV=nz.min(),median_nonzero_uV=np.median(nz),
                             mode_nonzero_uV=amounts[np.argmax(counts)],
                             repeats=(steps==0).sum(),n_nonzero=len(nz))
            event.update(first_zero_s=tm[0],gap_s=gap,n_pause=len(v),pause_s=t[-1],n_union=len(grid),
                         zero_mV=v[0],jump_mV=p_v[-1]-v[0],two_mV=raw_mV[0],end_rest_mV=raw_mV[-1],
                         D_mV=Y[-1],after120_mV=raw_mV[-1]-v[-1],last300_mV=interpolate(t,v,t[-1]-300)-v[-1],
                         noise_mV=noise,late_mV_per_s=slope,detrended_D_mV=Y[-1]+118*slope)
            data.update(rt=t,rv=v,r=r,g=grid,raw=raw_mV,Y=Y,event=event)
            yield rec,data
        prior += dq.sum()
        previous = g
        p_t,p_i,p_v,p_temp = tm,i,v,temp
    require(n==1375794,'lost rows')

def bracket(t,u,z):
    right = np.searchsorted(t,z)
    left = right-(t[right]!=z)
    idx = np.where(z-t[left]<=t[right]-z,left,right)
    return left,right,idx

def brackets(data):
    t,u,event = data['rt'],data['rv'],data['event']
    for z in KNOTS:
        j,k,near = bracket(t,u,z)
        val = interpolate(t,u,z)
        # Timing design only. Use two-sided neighbors at an exact knot.
        a,b = (j,k) if j<k else (j-1,k+1)
        local = 1000.*(u[b]-u[a])/(t[b]-t[a])
        one = 500.*(interpolate(t,u,z+1.)-interpolate(t,u,z-1.))
        def tol(slope):
            return 5./abs(slope) if slope!=0 else None
        yield dict(pulse=event['pulse'],s=z,left_s=t[j],right_s=t[k],left_mV=u[j],right_mV=u[k],
                   nearest_s=t[near],nearest_mV=u[near],obs_mV=val,Y_mV=event['two_mV']-val,
                   bracket_uV_s=local,secant_1s_uV_s=one,
                   timing_5uV_bracket_s=tol(local),timing_5uV_secant_s=tol(one))

def measured_scenarios(data):
    """Measured changes at fixed forcing, lead/lag limited to the same command."""
    x,v,t,u,g,Y = (data[k] for k in ('x','v','rt','rv','g','Y'))
    e = data['event']
    out = {}
    def put(source, name, load, rest):
        out[source,name] = (load,rest)
    for name,indices in zip(('left','right','nearest'),bracket(t,u,g)):
        vals = u[indices]
        # Loaded forecast is on native samples, where interpolation and nearest coincide.
        put('timing',name,v,vals[0]-vals)
    h = np.zeros(len(v))
    h[2:-1] = np.minimum(np.diff(x[1:-1]),np.diff(x[2:]))/2
    z = np.searchsorted(t,[2,120])
    h2,h120 = np.minimum(t[z]-t[z-1],t[z+1]-t[z])/2
    for a in (-1,1):
        for b in (-1,1):
            shift = np.interp(g,[2.,120.],[a*h2,b*h120])
            vals = interpolate(t,u,g+shift)
            put('timing',f'half{a}_{b}',interpolate(x,v,x+a*h),vals[0]-vals)
    vals = interpolate(t,u,g-e['gap_s'])
    put('timing','stop',v,vals[0]-vals)
    # Full differential stresses apply after +2. Y(+2) itself is zero by definition.
    for a in (-1,1):
        put('jitter',str(a),v+a*2*e['noise_mV'],Y+a*2*np.sqrt(2)*e['noise_mV']*(g>2))
        put('step',str(a),v+a*.0955,Y+a*.191*(g>2))
    put('drift','late',v-e['late_mV_per_s']*x,Y+e['late_mV_per_s']*(g-2.))
    return out

def prepare(data, forecast):
    v,r = forecast
    if v is not None:
        v = np.asarray(v)
        require(v.shape==data['v'].shape and np.isfinite(v).all(),'invalid loaded forecast')
    r = np.asarray(r)
    require(r.shape==data['r'].shape and np.isfinite(r).all(),'invalid rest forecast')
    raw = interpolate(data['r'],r,data['g'])
    return (v,raw[0]-raw,raw,r[0])

def primary(data, prepared, truth):
    v,y,raw,zero = prepared
    measured,relative = truth
    e = y-relative
    results = dict(D=(abs(e[-1]),e[-1]),Y=norm(data['g'],e))
    if v is not None:
        l = (v-measured)[1:]
        results.update(Q=norm(data['q'][1:],l),T=norm(data['x'][1:],l))
    return results

def errors(data, model, prepared):
    v,y,raw,zero = prepared
    event = data['event']
    row = dict(pulse=event['pulse'],model=model,D_obs=event['D_mV'],D_hat=y[-1])
    scores = primary(data,prepared,(data['v'],data['Y']))
    def scalar(name, value):
        scores[name] = (abs(value),value)
    if v is not None:
        q = data['q'][1:]
        err = v-data['v']
        for i,name in enumerate(('early','middle','late')):
            scores[name] = window(q,err[1:],q[-1]*i/3,q[-1]*(i+1)/3 if i<2 else q[-1])
        scalar('terminal',err[-1])
        scalar('reversal',err[0])
        scalar('jump',v[-1]-zero-event['jump_mV'])
        row.update(terminal_hat=v[-1],jump_hat=v[-1]-zero)
    scores['raw_rest'] = norm(data['g'],raw-data['raw'])
    scalar('zero',zero-event['zero_mV'])
    scalar('two',raw[0]-event['two_mV'])
    scalar('end_rest',raw[-1]-event['end_rest_mV'])
    scalar('drop0',zero-raw[-1]-event['zero_mV']+event['end_rest_mV'])
    row.update(zero_hat=zero,two_hat=raw[0],end_rest_hat=raw[-1])
    for key,(loss,bias) in scores.items():
        row[key] = loss
        row[key+'_bias'] = bias
    return row
