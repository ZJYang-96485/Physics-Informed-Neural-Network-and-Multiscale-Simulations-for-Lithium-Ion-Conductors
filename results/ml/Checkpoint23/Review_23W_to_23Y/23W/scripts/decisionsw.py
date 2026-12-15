from setupw import *
def naming(i):return ('V' if i>100 else 'U')+str(i)
def theme(group,x):
 x=x.copy();x['study']=group
 if group in ['Nominal','HighRes']:
    x['set']=x.key;x['rep']=-1
 if group in ('Texture','HighB','LowB'):
    x['set']=x.seed.astype(str)+'_'+x.ratio.astype(str);x['rep']=x.seed
 if group=='Rotations':
    x['set']=x.key;x['rep']=x.axis_seed.fillna(x.permutation)
    x['study']=np.where(x.axis_seed.notna(),'tilt','permute')
 if group=='Matched':
    x['set']=x.group+x.rep.astype(str)+'_'+x.beta.astype(str);x['study']=x.group
 for k in [1,2,3]+([4,5,6] if group=='HighRes' else []):
    assert np.allclose(x['final_inventory_'+str(k)],x['uptake_integral_'+str(k)],atol=1e-7)
    assert not (x['inaccessible_active_'+str(k)]>0).any()
 x['r']='original' if 'rule' not in x else x.rule
 return x
def pulse_test(row,key,hi):
 x,y,z=(4,5,6) if hi else (1,2,3)
 # 16/.010 ->16/.005 ->24/.005 or 24/.0025 ->32/.0025 ->32/.00125.
 vals=[row[key+'_'+str(j)] for j in (x,y,z)]
 a,b,c=vals
 passed=all(row['pulse_pass_'+str(j)] for j in (x,y,z))
 for f,tol in [('t80',.05),('peak_sd',.10)]:
    d,e,f1=[row[f+'_'+str(j)] for j in (x,y,z)]
    passed=passed and abs(d-e)<tol*max(abs(e),1e-15) and abs(f1-e)<tol*max(abs(f1),1e-15)
 return dict(value=c,space=b-a if hi else c-b,time=c-b if hi else b-a,prior=a,passed=passed)
def contrast(a,b,metric,kind):
 hi=a.study=='HighRes'
 def pack(x):
    if metric=='G':return dict(value=x.fine_G,space=x.fine_G-x.coarse_G,time=0.,prior=x.coarse_G,passed=x.field)
    return pulse_test(x,metric,hi)
 m=pack(a);n=pack(b)
 h=m['value']-n['value'];old=m['prior']-n['prior'];good=m['passed'] and n['passed']
 ds=m['space']-n['space'];dt=m['time']-n['time'];s=abs(m['space'])+abs(n['space']);t=abs(m['time'])+abs(n['time'])
 return dict(study=a.study,case=a['set'],rep=a.rep,contrast=kind,quantity=metric,plus=a.id,minus=b.id,beta=a.beta,ratio=a.ratio,tau=a.tau,Bi=a.exchange,positive=m['value'],negative=n['value'],gap=h,previous=old,delta=h-old,plus_space=m['space'],minus_space=n['space'],plus_time=m['time'],minus_time=n['time'],change_space=ds,change_time=dt,budget_space=s,budget_time=t,movement=s+t,qualified=good,tie=bool(abs(h)<=s+t),reversal=h*old<0,favorable=h>0,cleared=good and h>s+t,opposite=good and h< -s-t,decision='ineligible' if not good else 'tie' if abs(h)<=s+t else 'positive' if h>0 else 'negative')
def pair(x):
 assert not x.duplicated(['study','set','id']).any()
 rows=[];joint=[]
 for (g,k),h in x.groupby(['study','set']):
    if g=='swap':continue
    assert (h[['beta','tau','exchange','ratio']].nunique()==1).all()
    z=h.set_index('id',drop=False);assert {9430,9548,12}.issubset(z.index)
    core={}
    for i,j,tag in [(9430,9548,'through'),(9548,12,'advantage'),(9430,12,'direct'),(34,12,'resistance'),(32,12,'time_control')]:
        if i not in z.index:continue
        for metric in ['G','peak_sd','sd80','t80','sd10','inventory10']:
            v=contrast(z.loc[i],z.loc[j],metric,tag);rows.append(v)
            if (tag,metric) in [('through','G'),('advantage','G'),('through','peak_sd')]:core[tag+'_'+metric]=v
    a=core['advantage_G'];b=core['through_peak_sd'];c=core['through_G']
    joint.append(dict(study=g,case=k,rep=a['rep'],beta=a['beta'],ratio=a['ratio'],tau=a['tau'],Bi=a['Bi'],gap_flow=a['gap'],gap_spread=b['gap'],gap_lead=c['gap'],qualified=a['qualified'] and b['qualified'],both_signs=a['favorable'] and b['favorable'],both_clear=a['cleared'] and b['cleared'],flow=a['decision'],spread=b['decision'],lead=c['decision']))
 for _,r in x[x.study.isin(['swap','rebuild'])].iterrows():
    m=x[(x.study=='Nominal')&(x.beta==r.beta)&(x.ratio==r.ratio)&(x.exchange==r.exchange)&(x.tau==r.tau)&(x.id==r.id)]
    assert len(m)==1
    for metric in ['G','peak_sd','sd80','t80']:
        v=contrast(r,m.iloc[0],metric,'altered_'+str(r.id));v['area_change']=r.m_gbx-m.iloc[0].m_gbx;v['total_area_change']=r.m_boundary-m.iloc[0].m_boundary
        rows.append(v)
 return pd.DataFrame(rows),pd.DataFrame(joint)
def summarize(z):
 return z.groupby(['study','ratio','beta']).agg(n=('case','size'),admitted=('qualified','sum'),both_signs=('both_signs','sum'),both_clear=('both_clear','sum'),G_positive=('flow',lambda h:(h=='positive').sum()),G_negative=('flow',lambda h:(h=='negative').sum()),uniform=('spread',lambda h:(h=='positive').sum()),less_uniform=('spread',lambda h:(h=='negative').sum()),through=('lead',lambda h:(h=='positive').sum()),through_reverse=('lead',lambda h:(h=='negative').sum())).reset_index()
def run():
 t=timer()
 groups=['Nominal','HighRes','Texture','LowB','HighB','Rotations','Matched','Interaction']
 sets=[theme(g,df(g)) for g in groups if (L/(g+'.json')).exists() and g!='Interaction']
 if (L/'Interaction.json').exists():
    h=theme('Texture',df('Interaction'));h['study']='Interaction';h['set']=h['set']+'_'+h.setting
    sets.append(h)
 x=pd.concat(sets,ignore_index=True)
 y,z=pair(x)
 tab('Design_Pairs',y);tab('Tradeoff',z);tab('Summary_Groups',summarize(z))
 tab('Design_Inputs',x[['study','set','rep','id','beta','tau','exchange','ratio','r','digest']+[k for k in x if k.startswith('m_')]])
 out=[]
 for _,r in x.iterrows():
    n=6 if r.study=='HighRes' else 3
    values={k:r[k+'_'+str(n)] for k in ['t80','peak_sd','sd80','inventory80','inventory10','sd10','closed_pores','inaccessible_active','capacity','area_exchange','pulse_pass','pulse_bound','inventory_error','pulse_balance','pulse_local','pulse_law']}
    out.append(dict(study=r.study,case=r['set'],rep=r.rep,id=r.id,beta=r.beta,tau=r.tau,Bi=r.exchange,ratio=r.ratio,field=r.field,G32=r.fine_G,qualified_time=pulse_test(r,'t80',n==6)['passed'],mesh=32 if n==6 else 24,dt=.00125 if n==6 else .005,**values))
 tab('Loading_Outcomes',out)
 assert abs(y.delta-y.change_space-y.change_time).max()<1e-10
 done('Decisions',t,n=len(x),pairs=len(y),groups=sorted(x.study.unique().tolist()))
if __name__=='__main__':run()
