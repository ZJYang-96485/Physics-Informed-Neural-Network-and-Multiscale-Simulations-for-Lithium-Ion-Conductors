"""Independent scalar confirmation on every equal-volume interface exchange."""
from switchw import *
def one(tag,i,j,b,n):
 if j<0:g=base(i)
 else:
    v=read(F/'parents'/(tag+'.npz'));g=Geometry(v['labels'],v['R'],tag,'A','capacity-preserving exchanges',4.)
 p=params(beta=b)
 s=finite_volume(refine(g,n//8),g.tensors(principal(p)),b,p['tau'])
 return dict(tag=tag,id=i,rep=j,beta=b,n=n,**s,strict=s['residual']<1e-7 and s['imbalance']<1e-7 and s['low']>=-1e-7 and s['high']<=1+1e-7)
def execute():
 t=timer();higher=[]
 a=df('Parents_W').query("group=='swap'");tasks=[(r.tag,r.id,r.rep) for r in a.itertuples()]+[(f'base_{i}',i,-1) for i in [12,9430,9548]]
 if not (L/'Area_Lock.json').exists():write(L/'Area_Lock.json',dict(stamp=stamp(),reason='All ΔG small at 32. No subset selection. Independent scalar confirmation for all 18 exchanges at beta .06 and .18.',n=[32,64,96,128]))
 for n in [32,64,96,128]:
    for b in [.18,.06]:
        for tag,i,j in tasks:
            higher.append(timejob(f'area/{tag}_{b}_{n}',one,tag,i,j,b,n,need=5.5))
        tab('Area_Check',higher);print(n,b,flush=True)
 x=pd.DataFrame(higher);assert len(x)==168 and x.strict.all()
 y=[];z=df('Matched').query("group=='swap'")
 for (b,i),hh in x.groupby(['beta','id']):
    val=hh.pivot(index='rep',columns='n',values='G')
    for j in range(6):
        r=z[(z.beta==b)&(z.rep==j)&(z.id==i)].iloc[0]
        assert abs(val.loc[j,32]-r.fine_G)<1e-9
        for lo,hi in [(32,64),(64,96),(96,128)]:
            base=val.loc[-1,hi];d=val.loc[j,hi]-base
            s=abs(val.loc[j,hi]-val.loc[j,lo])+abs(val.loc[-1,hi]-val.loc[-1,lo])
            old=val.loc[j,lo]-val.loc[-1,lo]
            y.append(dict(beta=b,id=i,rep=j,lo=lo,hi=hi,base=base,changed=val.loc[j,hi],gap=d,previous=old,change=d-old,movement=s,tie=abs(d)<=s,negative=d< -s,reversed=old*d<0,field32=r.field))
 tab('Area_Margins',y)
 done('Area_Check',t,n=len(higher),workers=x.cpu_s.sum())
if __name__=='__main__':execute()
