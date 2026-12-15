"""Test endpoint gaps at 160³ because the 128³ zero-resistance gap nearly equalled movement."""
from switchw import *
if __name__=='__main__':
 t=timer();rows=[];x=df('Independent_Switch')
 if not (L/'Endpoint_Lock.json').exists():write(L/'Endpoint_Lock.json',dict(stamp=stamp(),baseline=sha256(D/'Independent_Switch.csv'),purpose='additional independent scalar sensitivity only',beta=[0.,.01,.00375,.004375]))
 for b in (0.,.01,.00375,.004375):
    for i in [9430,9548]:
        rows.append(timejob(f'switch/s160_{i}_{b:.9f}',solve,i,160,b,need=8))
    tab('Independent_Endpoints',rows)
 v=pd.concat([x,pd.DataFrame(rows)]).pivot(index='beta',columns=['n','id'],values='G');a=[]
 for b,h in v.dropna(subset=[(160,9430)]).iterrows():
    m=sum(abs(h[160,i]-h[128,i]) for i in [9430,9548])
    d=h[160,9430]-h[160,9548]
    a.append(dict(beta=b,gap=d,prior=h[128,9430]-h[128,9548],movement=m,clear=abs(d)>m))
 tab('Endpoint_Margins',a);done('Endpoints',t,n=len(rows),workers=sum(r['cpu_s'] for r in rows))
