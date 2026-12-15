"""Retrospective associations in unselected reserved draws. No fitting, parameter tuning or computational screening."""
from setupw import *
def probe():
 t=timer()
 from orientw import rotations
 from cases import base
 a=df('Design_Inputs').query("study=='Texture' and ratio==8").copy()
 draws=df('Reserved_Frames').query("ratio==8").set_index(['seed','id'])
 ids=[]
 for r in a.itertuples():
    sel=list(map(int,draws.loc[(r.rep,r.id),'draw'].split()))
    g=base(r.id);vol=np.bincount(g.labels[g.labels>=0])
    check=np.average(1-(1-1/r.ratio)*rotations(sel)[:,0,2]**2,weights=vol)
    assert abs(r.m_fast_x-check)<1.e-11
    ids.extend(sel)
 assert len(ids)==len(set(ids))==444
 x=df('Reserved_Cap_Comparison')
 h=df('Design_Pairs').query("study=='bank' and beta==.06 and quantity=='G' and contrast=='through'")
 b=df('Design_Inputs').query("study=='bank' and beta==.06")
 rows=[];agg=[]
 for group,src,v,name,mesh in [('reserved',a,x,'through',64),('reserved',a,x,'advantage',64),('same frames',b,h,'through',32)]:
    z=v[v.contrast==name].set_index('rep')
    assert len(z)==12 and z.qualified.all()
    i,j=int(z.plus.iloc[0]),int(z.minus.iloc[0])
    q=src.pivot(index='rep',columns='id',values='m_fast_x');d=q[i]-q[j]
    score=d.corr(z.gap,method='spearman')
    for k,r in z.iterrows():
        rows.append(dict(group=group,contrast=name,rep=k,N=mesh,plus=i,minus=j,Dxx_plus=q.loc[k,i],Dxx_minus=q.loc[k,j],difference=d[k],gap=r.gap,movement=r.movement,decision=r.decision,sign_match=d[k]*r.gap>0))
    leave=[d.drop(k).corr(z.gap.drop(k),method='spearman') for k in z.index]
    agg.append(dict(group=group,contrast=name,N=mesh,n=len(z),signed_agreement=(d*z.gap>0).sum(),resolved=(~z.tie).sum(),rho=score,leave_min=min(leave),leave_max=max(leave),Dxx_min=d.min(),Dxx_max=d.max()))
 tab('Texture_Association',rows);tab('Texture_Association_Summary',agg)
 done('Mechanism',t,comparisons=len(rows))
if __name__=='__main__':probe()
