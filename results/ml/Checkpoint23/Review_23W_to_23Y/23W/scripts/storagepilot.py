"""Exploratory rerun after discovering the spectral-rule time failure. Separate from locked comparisons."""
from orientw import *
from loading import op_for
from acquirew import freeze
def first(g,p,k,dt,rule):
 p=dict(p,rule=rule);op=op_for(refine(g,k),p,dt=dt,bc='reservoir',exchange=1.)
 op.rhs(0.,1.)
 f=op.recover(op.solve());v=rw.check(op,f)
 return dict(rule=rule,n=8*k,dt=dt,minimum=f['minimum'],trace_min=f['trace_min'],**v)
def test(r):
 g,p=prepare(r)
 rows=[]
 for k,dt in [(2,.005),(3,.0025),(4,.00125)]:
    for rule in ['legacy','conditional','0.6','1.25','1.5','spectral']:
        v=first(g,p,k,dt,rule)
        rows.append(dict(key=r['key'],**v))
 return dict(rows=rows)
def job(r):return timejob('pilotPulse/'+r['key'],test,r,need=4)
if __name__=='__main__':
 t=timer()
 items=[r for r in historical() if r['cohort']=='Site5' and r['seed']<2 and r['ratio']==8]
 freeze(L/'Storage_Pilot.json',dict(stamp=stamp(),decision='Choose maximum first-step strict successes among oblique Site 5 development draws, then least change from original rule and lower absolute violation. No change to original scores. Follow with a separate untested set on each grid.',items=[r['key'] for r in items]))
 a=[job(i) for i in items];rows=[z for r in a for z in r['rows']];tab('Storage_Pilot',rows)
 print(pd.DataFrame(rows).groupby(['rule','n']).agg(admitted=('strict','sum'),excess=('low','min')))
 done('StorageDevelopment',t,n=len(rows))
