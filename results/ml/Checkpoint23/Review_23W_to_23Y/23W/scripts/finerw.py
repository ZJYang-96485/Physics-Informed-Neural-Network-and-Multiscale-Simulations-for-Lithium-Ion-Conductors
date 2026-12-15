"""Out-of-resolution test, reported separately without changing the locked stencil."""
from orientw import *
from loading import caps
def trial(r,rule,mode):
 g,p=prepare(r);p['rule']=rule
 if mode=='aligned':g.R=g.R[:,:,[1,2,0]]
 h=caps(g,p,(2,4) if mode=='aligned' else (4,8))
 return dict(key=r['key'],mode=mode,cohort=r['cohort'],id=r['id'],seed=r['seed'],rule=rule,ratio=r['ratio'],**h)
def job(x):
 r,rule,mode=x
 return timejob('finer/'+r['key']+rule+mode,trial,*x,need=5)
if __name__=='__main__':
 ch=[r for r in historical() if r['cohort']=='channel']
 hold=[r for r in reserved() if r['ratio']==8]
 jobs=[(r,l,'aligned') for r in ch for l in ['legacy','spectral']]+[(r,'spectral','fine') for r in hold+ch]+[(r,'legacy','fine') for r in hold if r['seed']<30004]
 batch('Finer_Transfer',job,jobs,1)
