"""Second numerical audit, prospectively sealed after 32³ scoring. Not a new acquisition benchmark."""
from acquirew import *
def pair(i,b):
 a,h=group(i);p=params(beta=b)
 x=caps(a,p,(4,8));y=caps(h,p,(4,8))
 return dict(id=i,**{'a_'+k:v for k,v in x.items()},**{'b_'+k:v for k,v in y.items()})
def job(tup):return timejob('deep/'+str(tup[0]),pair,*tup,need=5)
def results():
 a=df('Reference_W').set_index('id');d=df('Deep_Pairs').set_index('id');q=df('Screen_W').set_index('id')
 assert len(d)==96 and set(d.index)==set(q[q.split=='pool'].index)
 for j in ['a','b']:assert max(abs(a.loc[d.index,j+'_fine_G']-d[j+'_coarse_G']))<1e-9
 v=df('Blinded_Audit').join(d,on='id')
 v['gap64']=v.a_fine_G-v.b_fine_G;v['eligible64']=v.a_field&v.b_field
 v['sum64']=abs(v.a_fine_G-v.a_coarse_G)+abs(v.b_fine_G-v.b_coarse_G)
 v['tie64']=abs(v.gap64)<=v.sum64;v['flip']=v.gap64*v.true_gap<0
 v['resolved64']=~v.tie64&v.eligible64
 v['cleared']=v.tie&v.resolved64;v['lost']=~v.tie&~v.resolved64
 v['per100']=100*v.cleared/v.cpu_s
 tab('Deep_Audit',v)
 tab('Deep_Policy',v.groupby(['policy','chosen']).agg(n=('id','size'),eligible=('eligible64','sum'),ties32=('tie','sum'),ties64=('tie64','sum'),cleared=('cleared','sum'),lost=('lost','sum'),flips=('flip','sum'),cost=('cpu_s','sum')).reset_index())
if __name__=='__main__':
 q=df('Screen_W').query("split=='pool'");jobs=list(zip(q.id,q.beta))
 lock=freeze(L/'Deep_Lock.json',dict(stamp=stamp(),prior=sha256(D/'Blinded_Audit.csv'),ids=q.id.tolist(),rule='Verify every one of the 96 selectable comparisons at 32 to 64. Compare changes in resolution, losses and reversals. Never refit on the audit or add precision claims to the original model.'))
 assert lock['prior']==sha256(D/'Blinded_Audit.csv')
 batch('Deep_Pairs',job,jobs,1);results()
