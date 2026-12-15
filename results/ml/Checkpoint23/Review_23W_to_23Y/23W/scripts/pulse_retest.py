"""Prospective follow-up on new grain IDs, secondary to all locked comparisons."""
from storagepilot import *
from designw import proposed,parameters
from loading import stages,caps
from decisionsw import theme,pair
def plan():
 prior={int(s) for r in historical() for s in r.get('draw','').split()}
 reserved_ids={int(s) for r in reserved() for s in r.get('draw','').split()}
 bank_ids={int(w) for s in df('Parents_W').query("group=='bank'").source for w in s.split()[1].split(',')}
 remain=np.array(sorted(set(bank().index)-prior-reserved_ids-bank_ids))
 np.random.default_rng(66001).shuffle(remain)
 ix=0;out=[]
 for j in range(10):
    for i in (9430,9548,12):
        n=len(base(i).R)
        out.append(dict(key=f'extra{j}_{i}',seed=66001+j,ratio=8.,id=i,cohort='unseen',draw=' '.join(map(str,remain[ix:ix+n]))));ix+=n
 assert ix<=len(remain)
 for group,r,i,seq in proposed('Texture'):
    if r['ratio']==8:out.append(dict(r,id=i))
 return out
def job(r):
 i=r['id'];key=r['key'];p=params(rule='1.25')
 g=base(i);g.R=rotations([int(j) for j in r['draw'].split()])
 # Independently score the cap experiment using the frozen spectral solver.
 h=timejob('pulseCap/'+key,caps,g,params(rule='spectral')) if r['cohort']=='unseen' else json.loads((R/f"Texture/{key}_{i}_0.json").read_text())
 x=stages('PulseRetest',r,g,p,i,[1,2,3],True);v=timejob('pulseFine/'+key,first,g,p,4,.00125,'1.25')
 x.update({k:h[k] for k in ['fine_G','coarse_G','field']})
 x.update(early32=v['strict'],early32min=v['low'],early32cell=v['minimum'],early32trace=v['trace_min'],cap_rule='spectral')
 x['cpu_s']+=v['cpu_s']+(h['cpu_s'] if r['cohort']=='unseen' else 0)
 return x
if __name__=='__main__':
 a=plan();q=df('Storage_Pilot')
 rule=q.groupby('rule').strict.sum().idxmax()
 assert rule=='1.25'
 v=freeze(L/'Storage_Freeze.json',dict(rule=rule,items=a,time=stamp(),pilot=sha256(D/'Storage_Pilot.csv'),comparison='full 16/.01, 16/.005 and 24/.005 strict screening. First-step falsification at 32/.00125. Keep all cases independent of failures. Always retain primary 23W grades.'))
 assert a==v['items']
 x=pd.DataFrame(batch('PulseRetest',job,a,1))
 x=theme('Texture',x);x['study']=x.cohort
 y,z=pair(x)
 tab('Pulse_Retest_Pairs',y);tab('Pulse_Retest_Decisions',z)
