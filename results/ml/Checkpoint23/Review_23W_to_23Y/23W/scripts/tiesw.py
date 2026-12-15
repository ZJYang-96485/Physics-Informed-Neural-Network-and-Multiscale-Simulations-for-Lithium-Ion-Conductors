"""Escalate only the unresolved nested 48→96 matches. Every retained case is kept."""
from critical import checkcase
from cases import *
if __name__=='__main__':
 t=timer();x=df('Critical_Margins');q=x[(x.coarse==48)&(x.fine==96)&~x.clears]
 assert set(q['sample'])=={5,15,17,45,51,57}
 lock=L/'Ties128_Lock.json'
 if not lock.exists():write(lock,dict(stamp=stamp(),criterion='all unresolved on 48→96, repeat the nested comparison on 64→128, preserve earlier grades',cases=[15,45,5,51,57,17],prior=sha256(D/'Critical_Margins.csv')))
 rows=[];out=[]
 for s in [15,45,5,51,57,17]:
    r=df('Recheck_Lock').query('sample==@s').iloc[0].to_dict()
    for i in [9430,9548]:
        d=timejob(f'critical/{s}_{i}_8',checkcase,i,r,8,need=10.8)
        a=df('Critical_64').query('sample==@s and id==@i').iloc[0]
        assert abs(d['coarse_G']-a.fine_G)<1e-9
        rows.append(d)
    u,v=rows[-2:];gap=u['fine_G']-v['fine_G'];prev=u['coarse_G']-v['coarse_G']
    m=sum(abs(a['fine_G']-a['coarse_G']) for a in (u,v))
    ok=u['field'] and v['field']
    out.append(dict(sample=s,beta=r['beta'],coarse=64,fine=128,qualified=ok,old_gap=prev,gap=gap,change=gap-prev,movement=m,reversed=prev*gap<0,clears=ok and abs(gap)>m,winner='unresolved' if abs(gap)<=m or not ok else 'V9430' if gap>0 else 'V9548'))
    tab('Critical_128',rows);tab('Final_Margins',out);print(s,out[-1]['winner'],flush=True)
 done('Ties128',t,n=len(rows),workers=sum(a['cpu_s'] for a in rows))
