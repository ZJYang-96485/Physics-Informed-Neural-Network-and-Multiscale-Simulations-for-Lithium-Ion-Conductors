"""Portable 2327 verifier. Python 3.11+ standard library only. No external data."""
import sys,hashlib,math,csv,json,gzip
from pathlib import Path
from bisect import bisect_right
from statistics import mean,median
from collections import defaultdict

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from overview import rows

BLOCKS={'fit':(1,18),'diagnostic':(19,24),'higher':(25,26),'lower':(27,36),'evaluation':(25,36)}
PICKS=[10,25,26,27,36]
PRIMARY=['B','RC','sphereA','sphereV','m37','robin','coupled']
SOURCES=['timing','step','jitter','drift','time','mesh','placement','temperature']
ALTS=['slope','exchange','diffusion','loading','state_D','state_i0']
MAXIMA=defaultdict(float)

def require(test,msg):
    if not test:raise ValueError(msg)

def near(a,b,tol=2e-7,kind='other'):
    diff=abs(a-b)
    if not diff<=tol:raise ValueError(f'{kind} {a} vs {b}, exceeds {tol}')
    MAXIMA[kind]=max(MAXIMA[kind],diff)

def read(name):return json.loads((HERE/(name+'.json')).read_bytes())

def check_files():
    def sha(path):return hashlib.sha256((HERE/path).read_bytes()).hexdigest()
    for stage in ['audit','forecast','rest','components','scores','figure']:
        lock=read(stage)
        require(sha('PLAN.md')==lock['plan_sha256'],'plan')
        for path,expected in lock['payload'].items():
            require(sha(path)==expected,'payload '+path)
    c=rows('causality')
    require(len(c)==36 and all(x['forbidden_reads']==0 and x['delete_sha256']==x['duration_sha256']
                               for x in c),'causality results')

def interp(t,u,z):
    require(t[0]<=z<=t[-1],'extrapolation')
    j=min(len(t)-1,bisect_right(t,z))
    return u[j-1]+(u[j]-u[j-1])*((z-t[j-1])/(t[j]-t[j-1]))

def norm(x,y):
    # Independently insert every exact sign crossing, then integrate both triangular lobes.
    signed=absolute=0.
    for j in range(1,len(x)):
        a,b=y[j-1],y[j]
        dx=x[j]-x[j-1]
        require(dx>0,'unsupported interval')
        signed+=(a+b)*dx/2
        if a*b<0:
            left=dx*a/(a-b)
            absolute+=abs(a)*left/2+abs(b)*(dx-left)/2
        else:absolute+=abs(a+b)*dx/2
    return absolute/(x[-1]-x[0]), signed/(x[-1]-x[0])

def third(x,y,k):
    a=x[0]+(x[-1]-x[0])*k/3
    b=x[-1] if k==2 else x[0]+(x[-1]-x[0])*(k+1)/3
    grid=[a]+[v for v in x if a<v<b]+[b]
    return norm(grid,[interp(x,y,z)for z in grid])[1]

def group(data,key):
    result=defaultdict(list)
    for r in data:result[r[key]].append(r)
    return result

def verify_audit():
    st=read('audit')['stats']
    g=rows('groups')
    require(len(g)==76 and sum(x['n'] for x in g)==st['rows']==1375794,'archive length')
    require(all(r['group']==j and r['min_dt_s']>0 and r['flags'] is None
                for j,r in enumerate(g)),'command index or quality screen')
    n=0
    for j,r in enumerate(g):
        require(n==r['first_index'],'command offset')
        n+=r['n']
        if j:
            near(r['prior_gap_s'],r['t0_s']-g[j-1]['end_s'],2e-7,'gap_s')
            require(r['prior_gap_s']>0,'boundary clock')
        near(r['Wh'],r['energy_check_Wh'],1e-10,'energy_Wh')
        near(r['Q_mAh'],r['Q_check_mAh'],1e-8,'charge_mAh')
        if 'CalcOnce' not in r['metadata']:
            require(r['native_step_mode_uV']==191,'step')
    near(sum(r['Q_mAh'] for r in g),st['net_mAh'],1e-8,'charge_mAh')
    near(sum(r['Wh'] for r in g),st['energy_Wh'],1e-10,'energy_Wh')
    pairs=rows('pairs')
    require({(r['group_a'],r['group_b']) for r in pairs}==
            {(a,b) for a in range(4,76) for b in range(a+2,76,2)},'pair coverage')
    require(all(r['exact']==r['offset_uV']==r['affine']==0 for r in pairs),'matching traces')
    with (HERE/'fixtures.csv').open(encoding='utf8')as f:
        tests=list(csv.DictReader(f))
    require(len(tests)==15 and [r['synthetic_fixture']for r in tests if r['missed']]==st['fixture_misses']
            and sum(int(r['clean_false_alarm'])for r in tests)==st['fixture_false_alarms'],'fixture coverage')

def verify_native(case):
    fit=read('parameters')
    fixed=fit['slopes']['constant'][0]/(96485.33212*63104*math.pi*.009**2*74e-6*.77*.92/3.6)
    near(fixed,48.02116104430518,1e-12)
    ev={r['pulse']:r for r in rows('events')}
    sec={r['pulse']:r for r in rows('secants')}
    for p,r in ev.items():
        v=fixed if p==1 else (r['anchor_mV']-ev[p-1]['anchor_mV'])/(r['pre_mAh']-ev[p-1]['pre_mAh'])
        near(v,sec[p]['slope_mV_mAh'],1e-7,'secant_mV_mAh')
        near(v-fixed,sec[p]['delta_mV_mAh'],1e-7,'secant_mV_mAh')
        near(sec[p]['terminal_increment_mV'],(v-fixed)*(r['loaded_mAh']-r['pre_mAh']))
        near(sec[p]['rest_increment_mV'],(v-fixed)*(r['zero_mAh']-r['pre_mAh']))
        near(r['loaded_rise_mV'],r['remaining_mV']+r['lost_mV'])
    raw=group(rows('excerpts'),'pulse')
    fill=group(rows('rest_fill'),'pulse')
    fixed_load=group(rows('fixed_loaded'),'pulse')
    fixed_rest=group(rows('fixed_rest'),'pulse')
    extra=group(rows('components'),'pulse')
    with (HERE/'initial.csv').open(encoding='utf8')as f:
        init={int(row['pulse']):{k:float(v)for k,v in row.items()}for row in csv.DictReader(f)}
    require(sorted(raw)==PICKS,'excerpt coverage')
    for p in PICKS:
        u=ev[p]
        rec=group(raw[p],'phase')
        load=rec['load'];before=rec['pre'];first=rec['pause'][0]['native_s']
        after=sorted(rec['pause']+fill[p],key=lambda r:r['row_in_group'])
        end=read('rest')['stats']['counts'][str(p)]['last_index']
        rest=after[:end+1]
        require([r['row_in_group']for r in rest]==list(range(end+1)),'omitted rest interval')
        require(all(r['instrument_A']==0. and r['indices']==2*p+3 for r in rest),'bad pause')
        require(len(load)==len(fixed_load[p]) and [r['row_in_group']for r in load]==list(range(len(load))),'omitted load')
        require(len(before)==u['anchor_n'] and all(r['indices']==2*p+1 and r['instrument_A']==0
                and -5<=r['local_s']<=0 for r in before),'prefix coverage')
        near(median(r['T_degC'] for r in before),u['pre_C'],kind='temperature_C')
        anchor=1000.*median(r['potential_V'] for r in before)
        near(anchor,u['anchor_mV'])
        t0=before[-1]['native_s'];i0=0.;v0=before[-1]['potential_V']
        q=0.;e=before[-1]['integral_Wh']
        states={tau:init[p][f'rc{tau}_mA'] for tau in (1,3)}
        t=[];voltage=[];charge=[];rc=[]
        for j,r in enumerate(load+[rest[0]]):
            dt=r['native_s']-t0
            i=-r['instrument_A'];v=r['potential_V']
            require(dt>0 and (i<0 if j==0 else i>0 if j<len(load) else i==0),'time or sign')
            avg=(i0+i)*.5
            q+=avg*dt/3.6
            # Closed-form integral of U dQ on the linear voltage and current segment.
            e+=dt*((i*v+i0*v0)/3+(i*v0+i0*v)/6)/3600
            for k in states:
                states[k]=1000*avg+(states[k]-1000*avg)*math.exp(-dt/k)
            if j<len(load):
                near(q+u['pre_mAh'],r['net_mAh'],1e-9,'charge_mAh')
                near(e,r['integral_Wh'],1e-11,'energy_Wh')
                near(i*1000,r['extraction_mA'])
                near(v*1000,r['U_mV'])
                voltage.append(v*1000);charge.append(q);rc.append((i,dict(states)))
                t.append(r['native_s']-load[1]['native_s'])
            t0=r['native_s'];i0=i;v0=v
        near(q+u['pre_mAh'],u['zero_mAh'],1e-9,'charge_mAh')
        nx=[r['native_s']-first for r in rest]
        nv=[1000*r['potential_V'] for r in rest]
        tr=[r['seconds']for r in fixed_rest[p]]
        grid=sorted({z for z in nx+tr if 2<=z<=120})
        measured=[interp(nx,nv,z)for z in grid]
        near(measured[0],u['plus2_mV']);near(measured[-1],u['plus120_mV'])
        different=sec[p]['delta_mV_mAh']
        require(len(extra[p])==len(charge)+len(tr),'component coverage')
        for model in PRIMARY:
            c=fit['matched'][model]['coef']
            def generate(a,state,net,feature):
                value=anchor+net*fixed+c[0]*a*1000+c[1]*(state[3]-init[p]['rc3_mA'])
                if model=='RC':value+=c[2]*(state[1]-init[p]['rc1_mA'])
                if model not in ('B','RC'):value+=c[2]*feature[model]
                return value
            predicted=[generate(a,z,charge[j],extra[p][j]) for j,(a,z) in enumerate(rc)]
            pause=[generate(0.,{k:states[k]*math.exp(-delay/k)for k in states},q,extra[p][j+len(load)])
                   for j,delay in enumerate(tr)]
            for y,r in zip(predicted+pause,fixed_load[p]+fixed_rest[p],strict=True):
                near(y,r[model],2e-7,'prediction_mV')
            yhat=[interp(tr,pause,z)for z in grid]
            diff=[a-b for a,b in zip(yhat,measured,strict=True)]
            err=[diff[0]-y for y in diff]
            for mode,coef in [('fixed',0.),('secant',different)]:
                row=case[p,mode,model]
                l=[a+coef*b-c for a,b,c in zip(predicted,charge,voltage,strict=True)][1:]
                for xx,yy,m in [(charge[1:],l,'Q'),(t[1:],l,'T'),(grid,err,'Y')]:
                    score,bias=norm(xx,yy)
                    near(score,row[m],kind='score_mV');near(bias,row[m+'_bias'],kind='score_mV')
                for j,name in enumerate(('early','middle','late')):near(third(charge[1:],l,j),row[name+'_bias'],kind='score_mV')
                near(abs(err[-1]),row['D'],kind='score_mV')
                near(err[-1],row['D_bias'],kind='score_mV')
                near(yhat[0]-yhat[-1],row['D_hat'],kind='score_mV')
                for k,obs in [('rise','loaded_rise_mV'),('lost','lost_mV'),('remaining','remaining_mV')]:
                    near(row[k]-u[obs],row[k+'_err'],kind='score_mV')
                near(predicted[-1]+coef*charge[-1]-anchor,row['rise'])
                near(pause[-1]+coef*q-anchor,row['remaining'])
                near(row['lost'],row['rise']-row['remaining'])
                if mode=='secant':near(norm(charge[1:],[v-coef*charge[1]for v in l])[0],row['origin_Q'])

def verify_tables(case):
    ranges={s:list(range(a,b+1)) for s,(a,b) in BLOCKS.items()}
    ranges.update(all=list(range(1,37)),omit_1_10=list(range(11,37)),
                  omit_11_26=[*range(1,11),*range(27,37)],omit_27_36=list(range(1,27)))
    summaries=rows('summary')
    expected={(mode,m,b)for p,mode,m in case for b in ranges}
    require({(r['mode'],r['model'],r['block'])for r in summaries}==expected and len(summaries)==len(expected),'summary coverage')
    for r in summaries:
        data=[case[p,r['mode'],r['model']]for p in ranges[r['block']]]
        require(len(data)==r['n'],'summary count')
        for k,v in r.items():
            if k in ('n','mode','model','block')or v is None:continue
            near(v,mean(z[k] for z in data),kind='aggregates_mV')
    groups=defaultdict(dict)
    for row in rows('paired'):
        p,mode,a,b,m=[row[k]for k in ('pulse','mode','model','control','metric')]
        near(row['gain'],case[p,mode,b][m]-case[p,mode,a][m],kind='aggregates_mV')
        groups[mode,a,b,m][p]=row
    require(len(groups)==96 and all(len(v)==36 for v in groups.values()),'paired coverage')
    sensitivity={}
    complete={}
    for r in rows('sensitivity'):
        key=tuple(r[k] for k in ('mode','model','control','metric'))
        block=r['block']
        data=[groups[key][p] for p in ranges[block]]
        gain=mean(z['gain'] for z in data)
        obs=mean(sum(z[k] or 0. for k in SOURCES[:4])for z in data)
        num=mean(sum(z[k] or 0. for k in SOURCES[4:7])for z in data)
        thermal=mean(z['temperature']for z in data)
        other=mean(sum(z[k] or 0. for k in ALTS) for z in data)
        radius=obs+num+thermal
        needed=['time','temperature'] if r['model']=='m37' else SOURCES[4:]
        full=all(z[field] is not None for z in data for field in needed)
        require(len(data)==r['n'] and int(full)==r['complete'],'sensitivity coverage')
        complete[key+(block,)]=full
        for src in SOURCES+ALTS+['anchor']:
            if all(z[src] is not None for z in data):
                near(mean(z[src] for z in data),r[src],kind='aggregates_mV')
            else:
                require(r[src] is None,'missing source')
        near(r['anchor_expanded'],radius+mean(z['anchor']for z in data),kind='aggregates_mV')
        near(r['physical_other'],other,kind='aggregates_mV')
        near(r['median'],median(z['gain']for z in data),kind='aggregates_mV')
        near(r['worst'],min(z['gain']for z in data),kind='aggregates_mV')
        require(r['positive']==sum(z['gain']>0 for z in data),'paired directions')
        for name,value in [('gain',gain),('observation',obs),('numerical',num),('thermal',thermal),
                           ('guard',radius),('expanded',radius+other),('margin',gain-radius)]:
            near(value,r[name],kind='aggregates_mV')
        sensitivity[key+(block,)]=(gain,radius)
    with (HERE/'decision.csv').open(encoding='utf8')as f:
        screen=list(csv.DictReader(f))
    require(len(screen)==48 and len(sensitivity)==480,'decision count')
    for r in screen:
        def sign(metric,scope):
            g,u=sensitivity[r['mode'],r['model'],r['control'],metric,scope]
            return 1 if g>u else -1 if g < -u else 0
        main,other=(['Q'],['T','D','Y'])if r['branch']=='load'else (['D','Y'],['Q','T'])
        win=all(sign(m,'evaluation')>0 for m in main)
        opposite=any(sign(m,k)<0 for m in main for k in ('higher','lower'))
        regression=any(sign(m,'evaluation')<0 for m in other)
        full=all(complete[r['mode'],r['model'],r['control'],m,b]for m in main+other for b in ('evaluation','higher','lower'))
        for col,val in [('complete',full),('exceeds',win),('reversal',opposite),('regression',regression),
                        ('clears',win and not opposite and not regression and full)]:
            require(int(r[col])==int(val),'screen '+col)
        for m in main:
            def gain(mode):return sensitivity[mode,r['model'],r['control'],m,'evaluation'][0]
            near(gain(r['mode'])-gain('fixed'),float(r['delta_'+m]),kind='aggregates_mV')

if __name__=='__main__':
    check_files()
    cases={(r['pulse'],r['mode'],r['model']):r for r in rows('case')}
    require(len(cases)==3672,'case count')
    verify_audit()
    verify_native(cases)
    verify_tables(cases)
    print('Kuhn 2327 PASS. Five complete native windows x seven matched models x two slopes.')
    print('All 3672 case summaries, 3456 paired gains, sensitivity sums and decisions verified.')
    print('Largest absolute differences',dict(MAXIMA))
