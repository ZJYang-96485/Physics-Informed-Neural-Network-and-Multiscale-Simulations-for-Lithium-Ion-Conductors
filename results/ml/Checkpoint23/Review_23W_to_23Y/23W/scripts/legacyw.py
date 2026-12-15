from setupw import *
params='ratio beta tau exchange tilt'.split()
def rebuild():
 t=timer()
 a,b=old('Joint_Matched'),old('Joint_Time_Audit')
 for x in (a,b):
    assert len(x)==320 and not x.duplicated(['sample','id']).any() and (x.groupby('sample')[params].nunique()==1).all().all()
    assert set(x.id)=={9430,9548,12,34,32} and x['sample'].nunique()==64
 assert a.set_index(['sample','id'])[params].sort_index().equals(b.set_index(['sample','id'])[params].sort_index())
 assert a.field.all() and b.pulse_pass.all()
 def piv(x,k):return x.pivot(index='sample',columns='id',values=k)
 m=piv(a,'fine_G');e=abs(m-piv(a,'coarse_G'));d=m[9430]-m.drop(columns=9430).max(axis=1)
 first=(d>e[9430]+e.drop(columns=9430).max(axis=1))
 assert (d>0).sum()==63 and first.sum()==39
 y=old('Margin_Refinement')
 assert len(y)==50 and set(y['sample'])==set(first[~first].index) and y.field.all()
 q=piv(y,'fine_G');change=abs(q-piv(y,'coarse_G'));sep=(q[9430]-q[9548]>change.sum(axis=1))
 ind=sep[~sep].index.tolist()
 assert ind==[3,5,15,17,27,29,33,39,45,51,53,57] and a[a['sample'].isin(ind)].beta.max()<.048
 rows=[]
 for key,x,hi,lo,i,j in [('G',a,'fine_G','coarse_G',9548,12),('spread',b,'peak_sd','sd16',9430,9548),('through',a,'fine_G','coarse_G',9430,9548)]:
    h,l=piv(x,hi),piv(x,lo)
    for s in h.index:
        dh=h.loc[s,i]-h.loc[s,j];dl=l.loc[s,i]-l.loc[s,j];u=h.loc[s,i]-l.loc[s,i];v=h.loc[s,j]-l.loc[s,j]
        rows.append(dict(sample=s,quantity=key,plus=i,minus=j,low_gap=dl,gap=dh,move_plus=u,move_minus=v,movement=abs(u)+abs(v),delta=dh-dl,reversal=bool(dh*dl<0),tie=abs(dh)<=abs(u)+abs(v),advantage=dh>abs(u)+abs(v),**a[a['sample']==s].iloc[0][params].to_dict()))
 r=pd.DataFrame(rows);tab('Historical_Paired',r)
 z=r.pivot(index='sample',columns='quantity',values='advantage')
 assert z.G.sum()==57 and z.spread.sum()==32 and (z.G&z.spread).sum()==30
 for hi,lo,n in [('t80','t16',0),('peak_sd','sd16',1)]:
    h,l=piv(b,hi),piv(b,lo);vals=[]
    for s in h.index:
        i,j=h.loc[s].nsmallest(2).index
        vals.append(h.loc[s,j]-h.loc[s,i]>abs(h.loc[s,i]-l.loc[s,i])+abs(h.loc[s,j]-l.loc[s,j]))
    assert sum(vals)==n
 tab('Recheck_Lock',a[(a.id==9430)&a['sample'].isin(ind)][['sample']+params])
 done('Historical',t,through=int(first.sum()),extra=int(sep.sum()),dual=int((z.G&z.spread).sum()),cases=ind)
if __name__=='__main__':rebuild()
