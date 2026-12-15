"""Secondary numerical audit of all 12 fresh families and the same masks after measured-frame substitution."""
from matchedw import *
from decisionsw import contrast
def run(row):
 p=params(rule='spectral' if row['group']=='bank' else 'legacy')
 v=read(F/'parents'/(row['tag']+'.npz'))
 g=Geometry(v['labels'],v['R'],row['parent'],'A',row['source'],4.)
 assert g.digest()==row['digest']
 return dict(**row,**p,**caps(g,p,(4,8)))
def job(row):
 return timejob('family64/'+row['tag'],run,row,need=5)
def report(out):
 t=timer()
 x=pd.DataFrame(out)
 y=df('Matched').query("group in ['bank','fresh'] and beta==.06")
 paired=x.merge(y,on=['group','rep','id','digest','beta','tau','ratio','exchange','rule'],validate='1:1',suffixes=('','_old'))
 assert len(x)==len(paired)==72 and (abs(paired.coarse_G-paired.fine_G_old)<1.e-9).all()
 ref=df('Design_Pairs').query("study in ['bank','fresh'] and beta==.06 and quantity=='G'").set_index(['study','rep','contrast'])
 results=[]
 for (group,j),part in x.groupby(['group','rep']):
    part=part.assign(study=group,set=part.parent).set_index('id',drop=False)
    for i,k,name in [(9430,9548,'through'),(9548,12,'advantage'),(9430,12,'direct')]:
        a=contrast(part.loc[i],part.loc[k],'G',name)
        v=ref.loc[(group,j,name)]
        assert abs(a['previous']-v.gap)<1.e-9
        results.append(dict(**a,decision32=v.decision,qualified32=v.qualified))
 m=pd.DataFrame(results)
 tab('Family64_Pairs',m)
 agg=[]
 for (group,name),a in m.groupby(['study','contrast']):
    good=a[a.qualified];v=good.gap.values
    lo,hi=np.quantile(np.random.default_rng(32284).choice(v,size=(4000,len(v))).mean(axis=1),[.025,.975]) if len(v)>=6 else (np.nan,np.nan)
    agg.append(dict(study=group,contrast=name,n=len(a),qualified=len(good),positive=int(good.cleared.sum()),negative=int(good.opposite.sum()),tie=int(good.tie.sum()),reversals=int(good.reversal.sum()),previous_ties=int((a.decision32=='tie').sum()),resolved_ties=int(((good.decision32=='tie')&~good.tie).sum()),mean=good.gap.mean(),CI025=lo,CI975=hi))
 tab('Family64_Summary',agg)
 done('Family64_Analysis',t,n=len(m),passed=int(x.field.sum()))
if __name__=='__main__':
 rows=df('Parents_W').query("group in ['bank','fresh']").to_dict('records')
 assert len(rows)==72
 f=L/'Family64_Lock.json'
 plan=dict(criterion='Post hoc resolution audit on all twelve families in both configurations, all three siblings, beta=.06 only. Hold all inputs fixed. Use 32 to 64 field tests and the same two-movement threshold. Do not change any registered primary results, ML labels or pulse grades.',parents=sha256(D/'Parents_W.csv'),prior=sha256(D/'Matched.csv'),tags=[r['tag'] for r in rows])
 if not f.exists():write(f,dict(**plan,started=stamp()))
 assert all(json.loads(f.read_text())[k]==v for k,v in plan.items())
 if 'pilot' in sys.argv:print(job(rows[0]))
 else:report(batch('Family64',job,rows,2))
