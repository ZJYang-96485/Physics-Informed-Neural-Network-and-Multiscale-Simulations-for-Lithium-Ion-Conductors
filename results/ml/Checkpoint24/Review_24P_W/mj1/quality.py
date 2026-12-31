"""Independent quality screens for positive charging steps. No model residuals."""
from common import *

def runlength(mask):
    runs=np.diff(np.r_[0,np.asarray(mask,dtype=int),0])
    return int(np.max(np.flatnonzero(runs==-1)-np.flatnonzero(runs==1),initial=0))

def quant(x):
    differences=np.diff(np.unique(x))
    if not len(differences):
        return None
    return float(np.min(differences))

def linear_run(x):
    # Midpoints exact to 10 nV alternating within a nonconstant channel.
    change=np.abs(x[2:]-x[:-2])>1e-8
    hit=change&(abs(x[2:]+x[:-2]-2*x[1:-1])<2e-8)
    return max(runlength(hit[::2]),runlength(hit[1::2]))

def closure(y):
    t,i,v,q,_,e=y.T
    aq=.5*(i[1:]+i[:-1])*np.diff(t)/3.6
    ae=.5*(i[1:]*v[1:]+i[:-1]*v[:-1])*np.diff(t)/3.6
    out={}
    for name,z,steps,floor in [('Q_mAh',q,aq,.010),('E_mWh',e,ae,.10)]:
        residual=1000*np.diff(z)-steps
        integrated=np.r_[0.,np.cumsum(steps)]
        out[name+'_inc_max_abs']=max(abs(residual))
        out[name+'_inc_flags']=int(np.sum(abs(residual)>np.maximum(floor,.002*abs(steps))))
        out[name+'_path_max_abs']=max(abs(1000*(z-z[0])-integrated))
        out[name+'_counter_reversals']=int(np.sum(np.diff(z)<-1e-8))
        for a,b,interval in [(0,240,'0_240'),(0,900,'0_900'),(240,900,'240_900'),(0,int(t[-1]),'end')]:
            if a not in t or b not in t:
                continue
            l,r=np.searchsorted(t,[a,b])
            amount=integrated[r]-integrated[l]
            error=1000*(z[r]-z[l])-amount
            key=name+'_'+interval
            out[key+'_integral']=amount
            out[key+'_difference']=error
            out[key+'_flag']=int(abs(error)>max(floor,.002*abs(amount)))
    return out

def screen(y,amp):
    t,i,v,q,temp,e=y.T
    dt=np.diff(t)
    flat=(np.diff(v)==0)&(abs(v[1:]-4.2)>.001)
    idle=(np.diff(temp)==0)&(i[1:]>=5)
    jumps=[int((abs(np.diff(x)[5:])>limit).sum()) for x,limit in zip((v,i,temp),(.020,.5,2.))]
    result=dict(samples=len(t),end_s=t[-1],missing=int((~np.isfinite(y)).sum()),
                nonpositive_i=int(sum(i<=0)),wrong_command=int(abs(np.median(i[5:25])-amp)>.010),
                reversed_clock=int(sum(dt<0)),gaps=int(sum(dt>1)),duplicates=int(sum(dt==0)),
                out_of_voltage_range=int(sum((v<2.49)|(v>4.21))),plateau_s=int(sum(abs(v-4.2)<=.001)),
                off_plateau_flat_V_s=runlength(flat),high_I_flat_T_s=runlength(idle),
                jumps_V=jumps[0],jumps_I=jumps[1],jumps_T=jumps[2],
                linear_midpoints_V=linear_run(v),linear_midpoints_I=linear_run(i),
                V_min=v.min(),V_max=v.max(),I_min=i.min(),I_max=i.max(),
                T_min=temp.min(),T_max=temp.max(),q_min=q.min(),q_max=q.max(),
                min_step_V=quant(v),min_step_I=quant(i),min_step_T=quant(temp),
                quantized_100uV_fraction=float(np.mean(abs(v*1.e4-np.rint(v*1.e4))<1.e-6)),
                quantized_10mK_fraction=float(np.mean(abs(temp*100-np.rint(temp*100))<1.e-6)))
    if np.all(dt>0) and np.isfinite(y).all():
        result.update(closure(y))
    return result

def alarms(s):
    tags=[]
    for test,keys in [('clock',['gaps','duplicates','reversed_clock']),('polarity',['nonpositive_i']),
                      ('command',['wrong_command']),('voltage_range',['out_of_voltage_range']),
                      ('jump',['jumps_V','jumps_I','jumps_T']),('missing',['missing'])]:
        if any(s[k]>0 for k in keys):
            tags.append(test)
    if s['off_plateau_flat_V_s']>=60:
        tags.append('frozen_voltage')
    if s['high_I_flat_T_s']>=180:
        tags.append('frozen_T')
    if max(s['linear_midpoints_V'],s['linear_midpoints_I'])>=12:
        tags.append('resampled')
    for counter in ('Q_mAh','E_mWh'):
        if any(v for k,v in s.items() if k.startswith(counter) and k.endswith(('_flag','_counter_reversals'))):
            tags.append(counter)
    return sorted(tags)

def copied(data):
    # Aligned windows only. Any affine pair with <=1 uV maximum residual must have
    # highly correlated normalized shapes. The final LS and sup error tests are exact.
    windows,tests=[],[]
    for key,y in data.items():
        for start in range(0,len(y)-60,60):
            w=y[start:start+61,2]
            if np.ptp(w)<.002 or len(np.unique(w))<10:
                continue
            windows.append((key,start,w))
    if not windows:
        return [],0,0
    v=np.array([r[2] for r in windows])
    centered=v-v.mean(1,keepdims=True)
    norms=np.linalg.norm(centered,axis=1)
    z=centered/norms[:,None]
    total=0
    for start in range(0,len(z),128):
        corr=z[start:start+128]@z.T
        limit=1.-61*1e-12/np.min(norms)**2
        for l,k in zip(*np.where(corr>=limit)):
            j=l+start
            if k<=j or windows[j][0]==windows[k][0]:
                continue
            scale=(centered[j]@centered[k])/(norms[j]**2)
            offset=np.mean(v[k]-scale*v[j])
            residual=max(abs(v[k]-scale*v[j]-offset))
            if residual<=1e-6:
                tests.append(dict(first=str(windows[j][0]),first_s=windows[j][1],second=str(windows[k][0]),
                              second_s=windows[k][1],shape='exact' if np.array_equal(v[k],v[j]) else 'affine',
                              scale=scale,offset_V=offset,max_error_V=residual))
    byid={}
    for case,_,_ in windows:
        byid[case]=byid.get(case,0)+1
    total=(len(z)**2-sum(c*c for c in byid.values()))//2
    return tests,len(z),total

def fixtures():
    # The generator uses a known current integral and analytic CC/CV shape.
    t=np.arange(901,dtype=float)
    i=np.minimum(7.,7.*np.exp((600-t)/520))
    v=np.where(t<600,3.55+.65*(t/600)**1.3,4.2)
    temp=25.+12*(1.-np.exp(-t/400))
    def make(vv,tt):
        def count(current):
            return np.r_[0.,np.cumsum((current[1:]+current[:-1])/7200.)]
        return np.column_stack([t,i,vv,count(i),tt,count(i*vv)])
    good=make(v,temp)
    quantized=make(np.round(v,4),np.round(temp,2))
    cases=[]
    def run(name,y,expected,copy=False):
        found=alarms(screen(y,7.))
        if copy:
            links,n,p=copied({'original':good,'target':y})
            found+=list({link['shape'] for link in links})
        found=sorted(set(found))
        cases.append(dict(fixture=name,target=expected,alarms='|'.join(found),miss=int(bool(expected) and expected not in found),
                         clean_false_alarm=int(not expected and bool(found))))
    run('clean_CC_CV',good,'')
    run('clean_quantized',quantized,'')
    for name,tag in [('polarity','polarity'),('reset','clock'),('gap','clock'),('repeated_time','clock'),
                     ('duplicate_export','exact'),('scaled_export','affine'),('frozen_voltage','frozen_voltage'),
                     ('frozen_T','frozen_T'),('step_offset','jump'),('constant_offset','E_mWh'),
                     ('resampled','resampled'),('Q_counter','Q_mAh'),('E_counter','E_mWh'),
                     ('small_drift','E_mWh'),('missing_voltage','missing')]:
        z=good.copy()
        if name=='polarity': z[:,1]*=-1
        if name=='reset': z[430:,0]-=430
        if name=='gap': z=np.delete(z,350,axis=0)
        if name=='repeated_time': z[400,0]=399
        if name=='scaled_export': z[:,2]=.95*z[:,2]+.17
        if name=='frozen_voltage': z[201:301,2]=z[200,2]
        if name=='frozen_T': z[100:360,4]=z[100,4]
        if name=='step_offset': z[350:,2]+=.035
        if name=='constant_offset': z[:,2]+=.012
        if name=='resampled': z[101:280:2,2]=(z[100:279:2,2]+z[102:281:2,2])/2
        if name=='Q_counter': z[:,3]*=.98
        if name=='E_counter': z[:,5]*=1.02
        if name=='small_drift': z[:,2]+=.001*t/900
        if name=='missing_voltage': z[340,2]=np.nan
        run(name,z,tag,name in ('duplicate_export','scaled_export'))
    return cases
