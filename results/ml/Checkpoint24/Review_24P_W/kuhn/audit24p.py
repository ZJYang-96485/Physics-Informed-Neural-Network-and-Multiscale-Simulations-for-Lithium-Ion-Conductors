"""Native-group quality screens, independent integrals and excerpt extraction."""
import re,math,itertools
from collections import Counter
import numpy as np
import pyarrow.parquet as pq
from common24p import *

def streak(mask):
    changes=np.diff(np.r_[0,np.asarray(mask,dtype=int),0])
    return int((np.flatnonzero(changes<0)-np.flatnonzero(changes>0)).max(initial=0))

def skeleton(t,v):
    # 129 normalized phase coordinates. This screen never supplies outcomes to a forecast.
    return np.interp(np.linspace(t[0],t[-1],129),t,v)

def affine(a,b):
    if min(np.ptp(a),np.ptp(b))<.001:return False
    x=a-a.mean()
    m=x@(b-b.mean())/(x@x)
    return bool(np.max(abs(b-b.mean()-x*m))<=1e-6)

def signatures(t,v):
    return h(v.astype('<f8').tobytes()),h(np.rint((v-v[0])*1e6).astype('<i8').tobytes()),skeleton(t,v)

def flags(t,i,v,temp,mode,setpoint=None):
    bad=[]
    if not np.isfinite([t,i,v,temp]).all():return ['nonfinite']
    d=np.diff(t)
    if (d<=0).any():return ['clock']
    if d.max(initial=0.)>(1.5 if mode=='Charge' else 6.):bad.append('gap')
    if mode=='Charge':
        if i[0]>=0. or (i[1:]<=0.).any():bad.append('polarity')
        if np.any(abs(i[t>t[0]+2.]-setpoint)>.05*setpoint):bad.append('level')
    elif np.any(i!=0.):bad.append('pause_forcing')
    if mode in ('Charge','Pause') and len(t)>16:
        after=t[:-1]>t[0]+2.
        if np.any(abs(np.diff(v)[after])>.005):bad.append('voltage_step')
        if np.any(abs(np.diff(temp)[after])>1.):bad.append('temperature_step')
        for name,u in [('voltage',v),('temperature',temp)]:
            if np.ptp(u)==0:bad.append('frozen_'+name)
            slope=np.diff(u)/d
            if streak((abs(np.diff(slope))<1e-10)&(abs(slope[:-1])>1e-9))>=15:bad.append('linear_'+name)
    return bad

def fixtures():
    # Deliberate fixtures in memory only. All voltage and temperature traces are artificial.
    rng=np.random.default_rng(240416)
    n=130
    t=np.r_[0.,.002+np.arange(n-1)]
    i=np.r_[-2.6e-6,np.full(n-1,.0005)]
    v=3.7+.0001*t+.002*(1.-np.exp(-t/16))+rng.normal(0,.00006,n)
    T=25+rng.normal(0,.01,n)
    all_rows=[]
    def one(name,want=(),**kw):
        a,j,y,u=(kw.get(k,z) for k,z in zip('tivT',(t,i,v,T)))
        got=set(flags(a,j,y,u,'Charge',.0005))
        if 'reference' in kw:
            r,s,b=signatures(t,kw['reference'])
            q,x,c=signatures(a,y)
            if r==q:got.add('exact')
            if s==x:got.add('offset')
            if affine(b,c):got.add('affine')
        miss=sorted(set(want)-got)
        extra=sorted(got-set(want))
        all_rows.append(dict(synthetic_fixture=name,target='|'.join(want),observed='|'.join(sorted(got)),
                        missed='|'.join(miss),extra='|'.join(extra),clean_false_alarm=int(not want and bool(got))))
    one('clean_constant_current')
    one('clean_quantized',v=np.round(v/.000191)*.000191,T=np.round(T,2))
    one('sign_flip',['polarity','level'],i=-i)
    one('duplicate',['exact','offset','affine'],reference=v)
    one('rescaled',['affine'],v=1.2*v-.7,reference=v)
    one('shifted_copy',['offset','affine'],v=v+.025,reference=v)
    one('unreferenced_constant_offset',['offset'],v=v+.025)
    one('broken_clock',['clock'],t=np.r_[t[:70],t[69],t[71:]])
    one('missing_rows',['gap'],t=t+3*(t>60))
    one('missing_temperature',['nonfinite'],T=np.where(t>90,np.nan,T))
    one('frozen_temperature',['frozen_temperature'],T=T*0+25.)
    one('frozen_voltage',['frozen_voltage'],v=v*0+3.7)
    one('step',['voltage_step'],v=v+.015*(t>42))
    y=v.copy();y[40:80]=np.interp(t[40:80],t[[39,80]],v[[39,80]])
    one('piecewise_interpolation',['linear_voltage'],v=y)
    one('requantized_interpolation',['linear_voltage'],v=np.round(y/.000191)*.000191)
    return all_rows

def integral(t,i,v,prev):
    # Assign a boundary interval to the command containing its right endpoint.
    if prev is not None:
        t=np.r_[prev[0],t];i=np.r_[prev[1],i];v=np.r_[prev[2],v]
    dt=np.diff(t)
    a=.5*(i[1:]+i[:-1])
    b=.5*(v[1:]+v[:-1])
    dq=dt*a/3.6
    watts=i*v
    e=dt*(watts[:-1]+4*a*b+watts[1:])/21600.
    # Independent nonuniform quadrature via endpoint weights and a closed cross term.
    weights=.5*(np.r_[0.,dt]+np.r_[dt,0.])
    q_check=math.fsum(weights*i)/3.6
    e_check=math.fsum(dt*(a*b+np.diff(i)*np.diff(v)/12.))/3600.
    trap=np.trapezoid(watts,t)/3600.
    qerr=abs(q_check-dq.sum()); eerr=abs(e_check-e.sum())
    require(qerr<1e-8 and eerr<1e-10,'charge or energy calculation')
    return np.cumsum(dq),np.cumsum(e),dict(Q_mAh=dq.sum(),Wh=e.sum(),Q_check_mAh=q_check,
              energy_check_Wh=e_check,power_trapezoid_Wh=trap,energy_diff_Wh=trap-e.sum(),
              max_Q_mismatch_mAh=qerr,max_E_mismatch_Wh=eerr)

def excerpts(g,t,amps,v,temp,q,e,base):
    rows=[]
    for p in PICKS:
        group=2*p+2
        if g==group-1:
            ids=np.flatnonzero(t>=t[-1]-5.)
            kind='pre';s=t[-1]
        elif g==group:
            ids=np.arange(len(t))
            kind='load';s=t[1]
        elif g==group+1:
            s=t[0];kind='pause'
            ids=np.unique(np.r_[0:10,(np.searchsorted(t-s,[2.,10.,30.,60.,120.])[:,None]+np.arange(-3,4)).ravel(),
                np.linspace(0,np.searchsorted(t-s,120),129,dtype=int),np.flatnonzero(t>=t[-1]-5.)])
        else:continue
        for j in ids:
            rows.append(dict(pulse=p,phase=kind,indices=g,row_in_group=j,row_index=base+j,Command='Charge' if kind=='load' else 'Pause',
              native_s=t[j],instrument_A=amps[j],potential_V=v[j],T_degC=temp[j],local_s=t[j]-s,
              extraction_mA=-1000*amps[j],U_mV=1000*v[j],net_mAh=q[j],integral_Wh=e[j]))
    return rows

def analyze(file):
    meta=read(file.with_suffix('.json'))
    f=pq.ParquetFile(file)
    require(f.num_row_groups==len(meta)==76 and tuple(f.schema.names)==FIELDS,'schema')
    groups=[];pairs=[];views=[];bins=[];review=[];seen=[];pre=None;offset=0
    net=0.;work=0.;prev=None
    for g in range(76):
        z=f.read_row_group(g,use_threads=False)
        ind,t,amps,v,T,command=(z[k].to_numpy(zero_copy_only=False) for k in FIELDS)
        mode='Charge' if g>=4 and g%2==0 else ('Pause' if g%2 else 'CalcOnce')
        require((ind==g).all() and (command==mode).all() and meta[g].startswith(f'{g} {mode}:'),'command '+str(g))
        i=-amps
        nominal=float(re.search('at ([0-9.]+) A',meta[g])[1]) if mode=='Charge' else 0.
        checks=flags(t,i,v,T,mode,nominal)
        failures=set(checks)&{'clock','polarity','pause_forcing','nonfinite'}
        require(not failures,f'group {g} failed {failures}')
        dt=0. if prev is None else t[0]-prev[0]
        if prev is not None:require(dt>0,'clock reset')
        q,e,integ=integral(t,i,v,prev)
        if prev is None:q=np.r_[0.,q];e=np.r_[0.,e]
        q+=net;e+=work
        views.extend(excerpts(g,t,amps,v,T,q,e,offset))
        dv=abs(np.diff(v))*1e6
        tv=abs(np.diff(T))
        nz=dv[dv>0.]
        levels=Counter(np.rint(nz).astype(int).tolist())
        current=np.diff(i)*1e6
        for channel,s,units in [('U',nz,'uV'),('I',abs(current[current!=0])*1000,'nA'),('T',tv[tv>0]*1000000,'microdegC')]:
            count=Counter(np.rint(s).astype(int).tolist())
            for a,b in count.most_common(4):
                bins.append(dict(group=g,sensor=channel,unit=units,magnitude=a,n=b,total_changes=len(s)))
        if mode=='Charge' or (mode=='Pause' and g>=5):
            take=slice(1,None) if mode=='Charge' else slice(None)
            sig=signatures(t[take],v[take])
            for k,m,(exact,scaled,sample) in seen:
                if m!=mode:continue
                pairs.append(dict(group_a=k,group_b=g,mode=mode,exact=int(exact==sig[0]),
                                  offset_uV=int(scaled==sig[1]),affine=int(affine(sample,sig[2]))))
            seen.append((g,mode,sig))
        boundary_uv=0. if prev is None else (v[0]-prev[2])*1e6
        after=t[:-1]-t[0]>2.
        row=dict(group=g,metadata=meta[g],n=len(t),first_index=offset,t0_s=t[0],end_s=t[-1],
                 prior_gap_s=dt,duration_s=t[-1]-t[0],min_dt_s=np.diff(t).min(),median_dt_s=np.median(np.diff(t)),
                 max_dt_s=np.diff(t).max(),native_step_mode_uV=levels.most_common(1)[0][0] if nz.size else None,
                 v_repeats=int((dv==0.).sum()),longest_v_constant_rows=1+streak(dv==0),
                 temp_repeats=int((tv==0).sum()),longest_T_constant_rows=1+streak(tv==0),
                 U_min_V=v.min(),U_max_V=v.max(),T_min_C=T.min(),T_max_C=T.max(),I_min_A=i.min(),I_max_A=i.max(),
                 n_U_low=int((v==v.min()).sum()),n_U_high=int((v==v.max()).sum()),
                 prior_jump_uV=boundary_uv,late_max_jump_uV=dv[after].max(initial=0),
                 late_max_temp_C=tv[after].max(initial=0),flags='|'.join(checks),**integ)
        groups.append(row)
        if mode=='Charge':
            require(pre is not None,'no prefix window')
            event=dict(pulse=(g-2)//2,charge_group=g,pre_mAh=net,anchor_mV=pre[0],pre_C=pre[1],anchor_n=pre[2],
                       reverse_A=i[0],reverse_s=t[1]-t[0],reverse_area_mAh=q[0]-net,q_onset_mAh=q[1],
                       loaded_mAh=q[-1],sustained_mAh=q[-1]-q[1],sustained_s=t[-1]-t[1],
                       nominal_A=nominal,median_A=np.median(i[1:]),last_loaded_s=t[-1],last_loaded_mV=v[-1]*1000)
        elif mode=='Pause':
            anchor=t>=t[-1]-5.
            require(t[-1]-t[0]>300.,'incomplete Pause')
            if 3<=g<75:require(anchor.sum()>=2,'incomplete prefix '+str(g))
            pre=[np.median(v[anchor])*1000.,np.median(T[anchor]),int(anchor.sum())]
            if g>=5:
                t2,t120=np.interp([2.,120.],t-t[0],v)*1000.
                event.update(gap_s=dt,first_zero_s=t[0],first_zero_mV=v[0]*1000.,zero_mAh=q[0],rest_s=t[-1]-t[0],
                             plus2_mV=t2,plus120_mV=t120,next_pre_mV=pre[0],after120_to_last5_mV=t120-pre[0],
                             loaded_rise_mV=event['last_loaded_mV']-event['anchor_mV'],
                             remaining_mV=t120-event['anchor_mV'],lost_mV=event['last_loaded_mV']-t120)
                review.append(event)
        offset+=len(t);prev=t[-1],i[-1],v[-1];net=float(q[-1]);work=float(e[-1])
    require(len(review)==36 and offset==1375794 and len(pairs)==1260,'coverage')
    require(abs(net-sum(r['Q_check_mAh'] for r in groups))<1e-8 and abs(work-sum(r['energy_check_Wh'] for r in groups))<1e-10,'whole integrals')
    tests=fixtures()
    stats=dict(groups=len(groups),pulses=len(review),rows=offset,net_mAh=net,energy_Wh=work,
      mismatch_mAh=max(r['max_Q_mismatch_mAh'] for r in groups),mismatch_Wh=max(r['max_E_mismatch_Wh'] for r in groups),
      warning_groups=[g['group'] for g in groups if g['flags']],confirmed_hard_failures=0,eligible=36,
      uniqueness={key:sum(d[key] for d in pairs) for key in ('exact','offset_uV','affine')},
      fixture_misses=[r['synthetic_fixture']for r in tests if r['missed']],fixture_false_alarms=sum(r['clean_false_alarm'] for r in tests),
      excerpt_rows=len(views),repeatability='Unknown. No matched independent specimen.',
      native_sha256=NATIVE,command_sha256=META)
    return {'groups.csv.gz':table(groups),'pairs.csv.gz':table(pairs),'increments.csv.gz':table(bins),
            'events.csv.gz':table(review,'.17g'),'excerpts.csv.gz':table(views,'.17g'),
            'fixtures.csv':table(tests,compress=False)},stats

