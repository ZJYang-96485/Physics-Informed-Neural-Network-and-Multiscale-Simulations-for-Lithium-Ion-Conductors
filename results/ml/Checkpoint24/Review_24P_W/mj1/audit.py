"""Stream eight Kim initial workbooks. Audit all required charge intervals before calibration."""
import re
from collections import Counter
from datetime import datetime
from itertools import chain
from quality import *
from workbook import xmlrows, labels, strings, manifest, book

def seconds(x):
    h,m,s=map(int,x.split(':'))
    return 3600*h+60*m+s

def tabular(data):
    stream=io.StringIO(newline='')
    w=csv.writer(stream,lineterminator='\n')
    w.writerow(['cell','step',*COLS])
    for (c,s),y in sorted(data.items()):
        for t,i,v,q,temp,e in y:
            w.writerow([c,s,int(t),float(i),float(v),float(q),float(temp),float(e)])
    return gzip.compress(stream.getvalue().encode(),compresslevel=8,mtime=0)

def chronology(raw):
    time=np.array([seconds(r[2]) for r in raw])
    origin=datetime.fromisoformat(raw[0][8])
    date=np.array([(datetime.fromisoformat(r[8])-origin).total_seconds() for r in raw])
    total=np.array([seconds(r[3]) for r in raw])
    dt=np.diff(time)
    return dict(first_point=raw[0][0],last_point=raw[-1][0],first_date=raw[0][8],last_date=raw[-1][8],
        raw_rows=len(raw),duplicate_seconds=int(sum(dt==0)),interior_duplicate_seconds=int(sum((dt==0)&(time[:-1]!=time[-1]))),
        raw_step_gaps=int(sum(dt>1)),raw_step_reversals=int(sum(dt<0)),date_repeats=int(sum(np.diff(date)==0)),
        date_reversals=int(sum(np.diff(date)<0)),date_gaps=int(sum(np.diff(date)>1)),
        wall_minus_step_end_s=date[-1]-time[-1],max_wall_step_abs_s=max(abs(date-time)),
        max_total_step_abs_s=max(abs(total-total[0]-time)))

def excerpt(c,s,raw,y,adjacent,onset,log_t,issues):
    ticks={0,240,300,580,900,3599,3600}
    ticks.update(k for k in (onset,log_t) if k is not None)
    ticks.update(r['t_s'] for r in issues)
    output=[]
    for group,items in [('before',adjacent[s-1][-11:]),('charge',raw),('after',adjacent[s+1][:11])]:
        for idx,r in enumerate(items):
            t=seconds(r[2])
            if group=='charge' and min(abs(t-k) for k in ticks)>10:
                continue
            output.append(dict(cell=c,charge_step=s,region=group,DataPoint=r[0],step_type=r[1],step_clock=r[2],
                total_clock=r[3],date=r[8],I_A=r[4],V_V=r[5],Q_Ah=r[6],E_Wh=r[7],P_W=r[9],T1_C=r[10],
                processed_s=t if group=='charge' else '',
                Q_since_start_Ah=float(r[6])-y[0,3] if group=='charge' else '',
                Q_since_240_mAh=1000*(float(r[6])-y[T0,3]) if group=='charge' else '',
                model_input=int(group=='charge' and t<=T0),score_window=int(group=='charge' and T0<=t<=T1)))
    return output

def stream(z,c):
    ss=strings(z)
    def sheet(k):
        return [labels(r,ss) for r in xmlrows(z,k)]
    unit,test,step,events=map(sheet,[1,2,4,6])
    require(unit[6][:6]==['hh:mm:ss','A','V','Ah','Wh','W'] and '℃' in unit[6],'Unit worksheet conflict')
    event_types=Counter(r[4] for r in events[1:] if len(r)>=5)
    schedule={int(r[0]):r for r in test if len(r)>1 and r[0].isdecimal() and r[1] in ('Rest','CCCV Chg','CC DChg')}
    require([k for k,v in schedule.items() if v[1]=='CCCV Chg']==list(AMP),'CCCV steps')
    for s,command in AMP.items():
        v,i,cut=map(float,schedule[s][3:6])
        require(abs(i-command)<1e-5 and abs(v-4.2)<1e-6 and abs(cut-(.174 if s==4 else .175))<1e-6,'Command')
        if s in STEPS:
            require(schedule[s][2]=='01:00:00.000' and schedule[s-1][1:3]==['Rest','00:30:00.000'] and
                    schedule[s-2][1]=='CC DChg' and list(map(float,schedule[s-2][3:5]))==[1.75,2.5],'Prehistory')
    rec,aux=xmlrows(z,5),xmlrows(z,9)
    rh=labels(next(rec),ss)
    next(aux)
    th=labels(next(aux),ss)
    require(rh==['DataPoint','Step Type','Time','Total Time','Current(A)','Voltage(V)','Capacity(Ah)','Energy(Wh)','Date','Power(W)']
            and th[:3]==['DataPoint','Date','T1'],'Bad record schema')
    target={s:[] for s in (list(AMP) if c in TRAIN else STEPS)}
    rest={s+offset:[] for s in STEPS for offset in (-1,1)}
    values=re.compile(rb'<v>([^<]*)</v>').findall
    stage=0
    last=None
    for idx,r in enumerate(rec,1):
        a,b=values(r),values(next(aux))
        require(len(a)==10 and len(b)>=3 and a[0]==b[0] and a[8]==b[1] and int(a[0])==idx,'ID or channel mismatch')
        typ=ss[int(a[1])]
        if typ!=last:
            stage+=1
            last=typ
            require(typ==schedule[stage][1],'Unaligned stage labels')
        if stage not in target and not(c==5 and stage in rest):
            continue
        vals=[idx,typ,ss[int(a[2])],ss[int(a[3])],*[t.decode() for t in a[4:8]],ss[int(a[8])],a[9].decode(),b[2].decode()]
        if stage in rest:
            rest[stage].append(vals)
        elif stage in STEPS or stage==4 or seconds(vals[2])<=T1:
            target[stage].append(vals)
    require(next(aux,None) is None and stage==len(schedule),'Unmatched length')
    metadata=dict(cell=c,original_export=unit[0][0],channel=' '.join(unit[1][1:]),sheet_start=unit[2][1],
                     sheet_end=unit[2][3],test_id=test[5][-1],voltage_range=test[4][1],current_range=test[5][1],
                     plan_name=test[4][-1],record_settings=test[3][1],raw_rows=idx,
                     rtc_sync=event_types.get('Set synchronous RTC time',0),
                     range_messages=sum(n for k,n in event_types.items() if 'range' in k.lower()),
                     event_counts=json.dumps(event_types,ensure_ascii=True,sort_keys=True))
    return target,rest,metadata,events[1:],{int(r[1]):r for r in step[1:] if len(r)>3 and r[1].isdigit()}

def anomalies(c,s,raw,y,logs):
    t,i,v,q,_,e=y.T
    src=[r for j,r in enumerate(raw) if j==len(raw)-1 or raw[j+1][2]!=r[2]]
    wall=np.array([(datetime.fromisoformat(r[8])-datetime.fromisoformat(src[0][8])).total_seconds() for r in src])
    total=np.array([seconds(r[3]) for r in src])
    a=.5*(i[1:]+i[:-1])*np.diff(t)/3.6
    b=.5*(i[1:]*v[1:]+i[:-1]*v[:-1])*np.diff(t)/3.6
    dq=1000*np.diff(q)-a
    de=1000*np.diff(e)-b
    clock=np.diff(wall)-np.diff(t)
    duration=np.diff(total)-np.diff(t)
    code=(abs(dq)>np.maximum(.01,.002*abs(a))).astype(int)+2*(abs(de)>np.maximum(.1,.002*abs(b)))
    code+=4*(abs(clock)>0)+8*(abs(duration)>0)
    out=[]
    def record(j,kind,other=''):
        x=src[j]
        return dict(cell=c,step=s,flag=kind,t_s=t[j],id=x[0],date=x[8],aux=other,
                 wall_step_discrepancy_s=clock[j-1] if j else 0,
                 total_step_discrepancy_s=duration[j-1] if j else 0,
                 Q_error_mAh=dq[j-1] if j else 0,E_error_mWh=de[j-1] if j else 0,
                 I_A=i[j],V_V=v[j],Q_Ah=q[j],E_Wh=e[j],P_W=x[9],T1_C=x[10])
    for j in np.flatnonzero(code)+1:
        out.append(record(j,str(code[j-1])))
    for j,r in enumerate(raw[:-1]):
        if r[2]==raw[j+1][2]:
            out.append(record(int(np.searchsorted(t,seconds(r[2]))),'terminal_duplicate' if r[2]==raw[-1][2] else 'duplicate',
                          ' '.join([str(r[0]),r[8],r[4],r[5],r[6],r[7],r[10]])))
    for l in logs:
        if len(l)>4 and 'RTC' in l[4] and l[1].isdecimal() and src[0][0]<=int(l[1])<=src[-1][0]:
            j=next(j for j,r in enumerate(src) if r[0]>=int(l[1]))
            out.append(record(j,'RTC',l[2]))
    return out

def audit_one(c,s,raw,logs,stages):
    time=chronology(raw)
    full=np.array([(seconds(r[2]),*map(float,[r[4],r[5],r[6],r[10],r[7]])) for r in raw])
    selected=np.r_[np.diff(full[:,0])>0,True]
    y=full[selected]
    power=np.array([float(r[9]) for r in raw])[selected]
    d=screen(y,AMP[s])
    flags=alarms(d)
    if s in STEPS:
        require(len(y)==3601 and y[-1,0]==3600,'High-rate time limit')
    if s>=12:
        require(np.array_equal(y[:901,0],np.arange(901)),'Incomplete score clock')
    if s==4:
        require(y[-1,3]-y[0,3]>=3,'C/20 range')
    relevant=[r for r in logs if len(r)>=5 and r[1].isdecimal() and raw[0][0]<=int(r[1])<=raw[-1][0]]
    cv=[r for r in relevant if r[4]=='Enter the CV stage']
    sync=[r for r in relevant if 'RTC' in r[4]]
    points={r[0]:r for r in raw}
    record=points.get(int(cv[0][1])) if cv else None
    logclock=seconds(record[2]) if record else None
    seen=np.flatnonzero(y[:,2]>=4.1995)
    onset=int(y[seen[0],0]) if len(seen) else None
    declines=np.flatnonzero((y[:,0]>5)&(y[:,1]<.99*AMP[s]))
    drop=int(y[declines[0],0]) if len(declines) else None
    ev=dict(cell=c,step=s,onset_s=onset,drop_s=drop,log_entries=len(cv),log_s=logclock,
            log_DataPoint=record[0] if record else None,log_date=cv[0][2] if cv else None,
            log_condition=cv[0][5] if cv and len(cv[0])>5 else '',
            record_date=record[8] if record else None,V_log_V=record[5] if record else None,
            I_log_A=record[4] if record else None,RTC_in_window=len(sync))
    dt=np.diff(full[:,0])
    interior=(dt==0)&(full[1:,0]!=full[-1,0])
    affected=bool(np.any(interior & np.any(np.diff(full[:,1:],axis=0)!=0,axis=1)))
    hard=[key for key in ('clock','missing','polarity','command','Q_mAh','E_mWh') if key in flags]
    if affected:
        hard.append('interior_conflict')
    if time['raw_step_reversals']:
        hard.append('reversal')
    # Soft flags on the actual scoring or calibration clock are distinct from later audit flags.
    window=screen(y[:901],AMP[s]) if s>=12 else d
    role='reference' if s==4 else 'unused' if s==8 else 'development' if c in TRAIN else 'evaluation'
    envelope=stages[s]
    audit=dict(cell=c,step=s,role=role,command_A=AMP[s],**time,**d,
               measured_power_closure_max_W=float(np.max(abs(y[:,1]*y[:,2]-power))),
               power_counter_mWh=1000*(y[-1,5]-y[0,5])-np.trapezoid(power,y[:,0])/3.6,
               sheet_duration=envelope[4],step_Q_Ah=envelope[7],step_E_Wh=envelope[8],
               step_matches_covered_end=int(seconds(envelope[4])==y[-1,0]),
               flags='|'.join(flags),window_flags='|'.join(alarms(window)),quarantine='|'.join(hard),
               used_array_sha256=payload(y if s==4 else y[:901]))
    return y,ev,audit

def prepare(books,legacy):
    pins=manifest(legacy)
    ref,rows_dev,rows_pre,labels_out={},{},{},{}
    sheets,trace,events,rawout=[],[],[],[]
    high={}
    alert=[]
    for c in TRAIN+HELD:
        with book(books,c,pins) as z:
            target,rests,meta,logs,stages=stream(z,c)
        sheets.append(dict(file=f'Cell{c}_Initial.xlsx',sha256=pins[f'Cell{c}_Initial.xlsx'],**meta))
        for s,raw in target.items():
            y,ev,audit=audit_one(c,s,raw,logs,stages)
            issues=anomalies(c,s,raw,y,logs)
            alert.extend(issues)
            audit['window_increment_alerts']=sum(r['flag'].isdigit() and int(r['flag'])%4>0 and r['t_s']<=900 for r in issues)
            audit['window_clock_alerts']=sum(r['flag'].isdigit() and int(r['flag'])>=4 and r['t_s']<=900 for r in issues)
            if c==5 and s in STEPS:
                rawout.extend(excerpt(c,s,raw,y,rests,ev['onset_s'],ev['log_s'],issues))
            events.append(ev)
            trace.append(audit)
            if s==4:
                q=y[:,3]-y[0,3]
                keep=np.r_[np.diff(q)>0,True]
                ref[c]=np.interp(np.arange(3001)*.001,q[keep],y[keep,2])
            elif s>=12:
                high[c,s]=y
                if c in TRAIN:
                    rows_dev[c,s]=y[:901]
                else:
                    rows_pre[c,s]=y[:241]
                    labels_out[c,s]=y[241:901]
        print('Read',c,'matched rows',meta['raw_rows'],'flags',[(r['step'],r['window_flags'],r['quarantine'])
              for r in trace if r['cell']==c and (r['window_flags'] or r['quarantine'])],flush=True)
        del target,rests
    matches,nwindows,npairs=copied(high)
    ref_grid=[dict(mAh=k,**{f'V_cell{c}':float(ref[c][k]) for c in TRAIN}) for k in range(3001)]
    bad=[(r['cell'],r['step'],r['quarantine']) for r in trace if r['quarantine'] and r['role']!='unused']
    for r in trace:
        for k in sorted(set(chain.from_iterable(v.keys() for v in trace))):
            r.setdefault(k,'')
    check_results=fixtures()
    status=dict(trigger='audit before fit',quarantined=bad,steps=len(trace),evaluations=len(rows_pre),
        tested_60s_windows=nwindows,cross_step_pairs=npairs,positive_affine_or_exact_pairs=len(matches),
        defects=len(check_results)-2,missed=sum(r['miss'] for r in check_results),
        clean=2,clean_false_alerts=sum(r['clean_false_alarm'] for r in check_results),
        locked_plan=sha(HERE/'PLAN.md'),legacy_pins=PIN,method={k:sha(HERE/k) for k in ['common.py','quality.py','workbook.py','audit.py']})
    files={'alerts.csv.gz':table(alert),'books.csv.gz':table(sheets),'steps.csv.gz':table(trace),'events.csv.gz':table(events),
           'excerpt.csv.gz':table(rawout),'reference.csv.gz':table(ref_grid),'fixtures.csv.gz':table(check_results),
           'development.csv.gz':tabular(rows_dev),'prefix.csv.gz':tabular(rows_pre),'suffix.csv.gz':tabular(labels_out),
           'basis.json':checked_legacy(legacy,'forecast/basis.json').read_bytes(),
           'base.json':checked_legacy(legacy,'plan.json').read_bytes(),'audit.json':encoded(status)}
    if matches:
        files['matches.csv.gz']=table(matches)
    print('Payload sizes',{k:len(v) for k,v in files.items()})
    return files

if __name__=='__main__':
    books,legacy,dest=map(Path,sys.argv[1:])
    files=prepare(books,legacy)
    commit(dest,files)
