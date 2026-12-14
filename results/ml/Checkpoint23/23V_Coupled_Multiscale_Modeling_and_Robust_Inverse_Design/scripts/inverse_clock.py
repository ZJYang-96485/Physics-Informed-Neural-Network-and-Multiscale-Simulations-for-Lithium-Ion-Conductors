"""Repeat every matched perturbation at 24^3 and halve dt. Invert a conditional physical scale only."""
from confirm import *
import psutil
def checkone(r):
    i,j=int(r['id']),int(r['sample'])
    file=L/f'clock_{j}_{i}.json'
    if file.exists():return json.loads(file.read_text())
    guard()
    while psutil.virtual_memory().available<5*2**30:time.sleep(15);guard()
    t=timer();g,p=geometry2(i,'base')
    p={k:float(r[k]) for k in ['ratio','beta','tau','exchange','tilt']}
    a=pulse(refine(family(g,p),3),p,.005)[0]
    x=dict(id=i,sample=j,**p,**a,t16=r['t80'],sd16=r['sd'],util16=r['util'],wall_s=time.perf_counter()-t[0],cpu_s=time.process_time()-t[1])
    x['pass_time']=bool(a['pulse_pass'] and abs(r['t80']/a['t80']-1)<.05)
    x['pass_spread']=bool(a['pulse_pass'] and abs(r['sd']/a['peak_sd']-1)<.10)
    atomic_json(file,x);return x
def inverse(w):
    # All new parents share a 4 micron external cube. This is a required D0, never a prediction of D.
    w=w.copy();ell=4e-6
    b=w.t80*ell**2/900
    w['required_D0_m2_s']=b;w['matching_ks_m_s']=w.exchange*b/ell
    w['matching_R_s_m']=w.beta*ell/b;w['matching_P_m3_s']=w.tau*b*ell
    w['conditional_only']=True;return w
def report(x):
    v=inverse(x)
    tab('Joint_Time_Audit',v)
    q=v.groupby('sample')[['pass_time','pass_spread']].sum()
    wins=[]
    for metric,old,field,sign in [('t80','t16','pass_time',1),('peak_sd','sd16','pass_spread',1),('intake25','util16','pass_time',-1)]:
        z=v[v['sample'].isin(q[q[field]==5].index)]
        for j,w in z.groupby('sample'):
            a=w.sort_values(metric,ascending=sign==1)
            b=a.iloc[0];c=a.iloc[1]
            change=abs(b[old]-b[metric])+abs(c[old]-c[metric])
            wins.append(dict(sample=j,quantity=metric,first=int(b.id),runner_up=int(c.id),previous=int(a.sort_values(old,ascending=sign==1).iloc[0].id),gap=abs(b[metric]-c[metric]),movement=change,above_movement=bool(abs(b[metric]-c[metric])>change)))
    tab('Time_Margins',wins)
    a=df('Uptake_Audit');a['exchange']=1.;a['beta']=.06;a['tau']=.003
    tab('Engineering_Requirements',inverse(a))
if __name__=='__main__':
    t=timer();study=df('Joint_Matched').sort_values(['sample','id'])
    assert len(study)==320
    if not (L/'Clock_Registration.json').exists():atomic_json(L/'Clock_Registration.json',dict(n=24,dt=.005,compare='16 and .01',time=.05,spread=.10,scope='All joint parameter scenarios. Nominal inverse clock uses 32 cube.',n_parents=5,n_designs=64))
    out=[]
    for it,r in enumerate(study.to_dict('records')):
        out.append(checkone(r))
        if (it+1)%10==0:print(it+1,round(time.perf_counter()-t[0],2),flush=True);tab('Joint_Time_Audit',out)
    report(pd.DataFrame(out))
    done('Clock',t,total=len(out),cases_cpu=sum(r['cpu_s'] for r in out))
