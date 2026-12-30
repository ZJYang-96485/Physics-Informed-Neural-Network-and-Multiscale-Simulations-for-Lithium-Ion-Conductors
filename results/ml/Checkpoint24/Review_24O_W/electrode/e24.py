"""2327 native forcing gate and sealed predictor replay. Run with Python -B."""
from pathlib import Path
import csv, json, hashlib
import numpy as np
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
LOCK = {'PLAN.md':'a2a6673821b7c5126eaa16eb2dfdcda341edfbb56a1592681f38bdcc1811eb7f',
        'ledger.json':'0e3bbe6545504af1dda018eac7861213d1547de8f75429a6c83ffa15e37ef951'}
TIME, CURRENT, VOLT, TEMP = 'timepoints [s]', 'currents [A]', 'voltages [V]', 'T [°C]'
REST = np.r_[np.arange(0., 2., .25), np.arange(2., 121.)]
TAUS = np.array([1.,3.,10.,30.,100.,300.])
VA = np.pi*.009**2*74e-6*.77*.92
M = 96485.33212 * 63104 * VA / 3.6   # mAh per unit fraction
X0 = .7949617296261753

def require(test, why):
    if not test:
        raise ValueError(why)

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def check(directory, hashes):
    for path, expected in hashes.items():
        require(sha(Path(directory)/path)==expected, 'digest '+path)

def encoded(x):
    if isinstance(x,np.ndarray): return x.tolist()
    if isinstance(x,np.generic): return x.item()
    raise TypeError(str(type(x)))

def packed(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False,default=encoded).encode()

def save(path,obj):
    b=packed(obj)+b'\n'
    require(len(b)<1024*1024,'write budget')
    with Path(path).open('xb') as stream: stream.write(b)

def hash_payload(obj):
    """Stable hash of nested named binary arrays including types and shapes."""
    h=hashlib.sha256()
    def visit(x):
        if isinstance(x,dict):
            h.update(b'{')
            for k,v in sorted(x.items()):
                visit(k)
                visit(v)
            h.update(b'}')
        elif isinstance(x,(list,tuple)):
            h.update(b'[')
            for el in x:visit(el)
            h.update(b']')
        elif isinstance(x,np.ndarray):
            y=np.ascontiguousarray(x)
            require(not y.dtype.hasobject,'object array')
            h.update(b'a'+packed([y.dtype.str,y.shape]))
            h.update(memoryview(y).cast('B'))
        else:h.update(b'j'+packed(x)+b'\n')
    visit(obj)
    return h.hexdigest()

def open_source(parquet):
    check(HERE,LOCK)
    spec=json.loads((HERE/'ledger.json').read_bytes())
    path=Path(parquet)
    require(sha(path)==spec['sha256']['charge.parquet'],'member')
    meta=path.with_suffix('.json')
    require(sha(meta)==spec['sha256']['charge.json'],'metadata')
    commands=json.loads(meta.read_bytes())
    f=pq.ParquetFile(path)
    require(f.schema.names==['indices',TIME,CURRENT,VOLT,TEMP,'Command'],'schema')
    require(f.num_row_groups==len(commands)==76 and f.metadata.num_rows==1375794,'row count')
    return f,commands

def cols(f,g,names):
    b=f.read_row_group(g,columns=names,use_threads=False)
    return tuple(b[name].to_numpy(zero_copy_only=False) for name in names)

def preanchor(t,temperature,volts=None):
    include=t>=t[-1]-5.
    require(t[-1]-t[0]>=5. and include.sum()>=2,'incomplete pre-pulse window')
    out={'temp':float(np.median(temperature[include]))}
    if volts is not None:
        y=volts[include]
        require(np.isfinite(y).all(),'missing anchor')
        out['anchor']=float(np.median(y)*1000.)
    return out

def native_charge(prev,t,i,zero,pre):
    """Every trapezoid ending at a sample uses exactly that sample and its predecessor."""
    times=np.r_[prev,t,zero]
    drive=np.r_[0.,i,0.]
    dq=np.diff(times)*(drive[1:]+drive[:-1])*.5/3.6
    q=float(pre)+np.cumsum(dq)
    return q[:-1],float(q[-1])

def inputs(parquet,anchors=False,audit=None,*,stop=36,reader=cols):
    """No charge potential is requested. Optional anchor exposes only last 5 s median.
    Arrays t (absolute s), i (+extraction A) and q (net mAh) include reversal.
    prev is prior Pause final time. zero and final are absolute Pause endpoints.
    Never use final for estimating this pulse. r is prescribed rest delay in seconds.
    """
    f,commands=open_source(parquet)
    rec=[]; prev_t=None; cumulative=0.; net_ref=0.; intervals=0
    require(1<=stop<=36, "stop range")
    for g in range(4+2*stop):
        expected='CalcOnce' if g in (0,2) else 'Pause' if g%2 else 'Charge'
        require(commands[g].startswith(f'{g} {expected}:'),'command metadata '+str(g))
        s=f.metadata.row_group(g).column(0).statistics
        require(s.min==g==s.max,'indices')
        t,amps,cmd=reader(f,g,[TIME,CURRENT,'Command'])
        require(np.isfinite(t).all() and np.isfinite(amps).all() and (cmd==expected).all(),
                f'command {g} data or tag')
        i=-amps
        if prev_t is None:tx,ix=t,i
        else:tx,ix=np.r_[prev_t,t],np.r_[prev_i,i]
        dt=np.diff(tx)
        require((dt>0.).all(),f'nonmonotone {g}')
        intervals+=len(dt)
        net_ref+=float(dt@(.5*(ix[:-1]+ix[1:]))/3.6)
        if expected!='Charge':
            require((amps==0).all(),f'nonzero rest {g}')
        if audit is not None:
            audit['groups'].append(dict(group=g,command=expected,n=len(t),start_s=t[0],end_s=t[-1],
                                 max_dt_s=dt.max(initial=0.),boundary_s=None if prev_t is None else t[0]-prev_t))
        if g>=4 and expected=='Charge':
            require(i[0]<0. and len(t)>=3 and np.all(i[1:]>0.),'polarity')
            load_t,load_i,previous=t,i,prev_t
        if g>=5 and expected=='Pause':
            require(t[-1]-t[0]>300,'short rest')
            net,cumulative=native_charge(previous,load_t,load_i,t[0],cumulative)
            require(abs(net_ref-cumulative)<1e-10,'prefix integral')
            p=(g-3)//2
            x=dict(pulse=p,t=load_t,i=load_i,q=net,prev=float(previous),pre=pre,zero=float(t[0]),
                   final=float(t[-1]),qzero=cumulative,r=REST.copy(),**anchor)
            rec.append(x)
            if audit is not None:
                audit['events'].append(event(x,t,i))
        if g>=3 and expected=='Pause' and g<3+2*stop:
            # PyArrow decodes this one row group. Restrict use to the pre-window.
            v=reader(f,g,[VOLT])[0] if anchors else None
            anchor=preanchor(t,reader(f,g,[TEMP])[0],v)
            pre=cumulative
        prev_t,prev_i=t[-1],i[-1]
    require(len(rec)==stop and (stop<36 or intervals==1375793),'history length')
    if audit is not None:
        audit.update(intervals=intervals,net_mAh=cumulative,signed_check_mAh=net_ref,
                     native_loaded_points=sum(len(x['t']) for x in rec),inputs=hash_payload(rec))
    return rec

def event(x,t,pause_i):
    """24N drive digest from first positive row through last Pause row."""
    a=x['t'];i=x['i']
    tx=np.r_[a[1:],t]-a[1]
    j=np.r_[i[1:],pause_i]
    h=hashlib.sha256(b't0_s,t1_s,I_A\n')
    for l,r,m in zip(tx[:-1],tx[1:],.5*(j[:-1]+j[1:]),strict=True):
        h.update(f'{l:.12g},{r:.12g},{m:.12g}\n'.encode('ascii'))
    return dict(pulse=x['pulse'],drive_sha256=h.hexdigest(),prior_net_mAh=x['pre'],
        current_mA=1000.*np.median(i[a>=a[-1]-5.]),pre_temp_C=x['temp'],start_instrument_A=-i[0],
        pre_end_s=x['prev'],reversal_at_s=a[0],reversal_s=a[1]-a[0],onset_s=a[1],
        last_loaded_s=a[-1],first_zero_s=x['zero'],gap_s=x['zero']-a[-1],active_s=x['zero']-a[1],
        rest_s=x['final']-x['zero'],q_absolute_end_net_mAh=x['qzero'],reversal_mAh=x['q'][0]-x['pre'],
        sustained_mAh=x['q'][-1]-x['q'][1],zero_gap_mAh=x['qzero']-x['q'][-1],
        transition_i_A=np.r_[0.,i[:3],i[-3:],0.],transition_t_s=np.r_[x['prev'],a[:3],a[-3:],t[0]])


def rc_one(x,state):
    """Prefix-valid lower bidiagonal forward substitution, one native interval per row."""
    from scipy.linalg import solve_banded
    t=np.r_[x['prev'],x['t'],x['zero']]
    i=np.r_[0.,x['i'],0.]
    avg=(i[:-1]+i[1:])*500.
    dt=np.diff(t)
    m=len(x['t'])
    n=m+1
    z=np.empty((1+m+len(x['r']),len(TAUS)))
    z[0]=state
    for a,tau in enumerate(TAUS):
        v=-np.expm1(-dt/tau)
        L=np.ones((2,n))
        L[1,:-1]=v[1:]-1.
        b=v*avg
        b[0]+=(1.-v[0])*state[a]
        z[1:n+1,a]=solve_banded((1,0),L,b)
    z[n+1:]=np.exp(-x['r'][1:,None]/TAUS)*z[n]
    return z

def rc_all(records):
    z=np.zeros(len(TAUS))
    out=[]
    for x in records:
        a=rc_one(x,z)
        out.append(a)
        # Only now does the elapsed pause advance the next pulse's initial state.
        z=a[1+len(x['t'])]*np.exp(-(x['final']-x['zero'])/TAUS)
    return out

def audit_inputs(parquet,previous,dst):
    hashes=json.loads((HERE/'ledger.json').read_bytes())['sha256']
    check(previous,{p:h for p,h in hashes.items() if not p.startswith('charge.')})
    ref=list(csv.DictReader((previous/'chronology/forcing.csv').read_text('utf-8-sig').splitlines()))
    proof=json.loads((previous/'causal_regression.json').read_bytes())
    out=dict(groups=[],events=[],outcome_columns_decoded=0)
    data=inputs(parquet,False,out)
    print('Charge samples',out['native_loaded_points'],'all intervals',out['intervals'],'mAh',out['net_mAh'],flush=True)
    states=rc_all(data)
    diff=[]
    for evt,x,z,a,b in zip(out['events'],data,states,ref,proof['first_zero_states_mA'],strict=True):
        p=x['pulse']
        require((int(a['pulse']),int(a['command']),int(a['rest']))==(p,2+2*p,3+2*p),'event order')
        require(evt['drive_sha256']==a['drive_sha256'],'drive hash')
        checks={k:abs(evt[k]-float(a[k])) for k in evt.keys()&a.keys()-{'drive_sha256'}}
        require(max(checks.values())<1e-9,'event clock drift')
        e=np.max(abs(z[1+len(x['t'])]-b))
        require(e<1e-10,'RC replay')
        diff.append(dict(pulse=p,max_rc_mA=e,max_prior_mAh=checks['prior_net_mAh'],
                         end_net_mAh=checks['q_absolute_end_net_mAh'],max_any_in_column_units=max(checks.values())))
    out.update(differences=diff,rc_sha256=hash_payload(states))
    print('36 native drives, exact event IDs, max RC absolute error mA',max(s['max_rc_mA'] for s in diff))
    save(dst,out)


def replay(bundle,parquet):
    from epredict import replay_locked
    return replay_locked(Path(bundle),Path(parquet))
