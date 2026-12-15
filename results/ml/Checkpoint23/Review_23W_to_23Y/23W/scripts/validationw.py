from setupw import *
def run():
 t=timer()
 p=df('Published_23V');ref=old('Margin_Refinement')
 assert (df('Source_Comparison').match).all() and (p.status=='identical').sum()==235
 for h in [48,64,96]:
    q=df('Critical_'+str(h));assert len(q)==24 and not q.duplicated(['id','sample']).any()
    if h==64:
        v=q.merge(ref,on=['id','sample']);assert (abs(v.fine_G_x-v.fine_G_y)<1e-9).all()
    if h==96:
        v=q.merge(df('Critical_48'),on=['id','sample']);assert max(abs(v.coarse_G_x-v.fine_G_y))<1e-9
 x=pd.concat([df('Critical_'+str(n)) for n in [48,64,96]]);rows=[]
 for s,g in x.groupby('sample'):
    g=g.set_index(['n','id'])
    a,b=9430,9548
    seq={}
    for i in (a,b):
        seq[i]={n:g.loc[(n,i),'fine_G'] for n in [48,64,96]}
        seq[i].update({24:g.loc[(48,i),'coarse_G'],32:g.loc[(64,i),'coarse_G']})
    for c,f in [(24,48),(32,64),(48,64),(48,96),(64,96)]:
        pa=seq[a][f]-seq[a][c];pb=seq[b][f]-seq[b][c]
        d=seq[a][f]-seq[b][f];prior=seq[a][c]-seq[b][c];m=abs(pa)+abs(pb)
        goods=g.loc[f].field.all() and (g.loc[c].field.all() if c>=48 else True)
        rows.append(dict(sample=s,beta=g.iloc[0].beta,ratio=g.iloc[0].ratio,tau=g.iloc[0].tau,tilt=g.iloc[0].tilt,coarse=c,fine=f,nested=f==c*2,qualified=goods,old_gap=prior,gap=d,V9430=seq[a][f],V9548=seq[b][f],plus_move=pa,minus_move=pb,change=d-prior,movement=m,reversed=d*prior<0,clears=abs(d)>m and goods,tie=abs(d)<=m,winner='unresolved' if (abs(d)<=m or not goods) else 'V9430' if d>0 else 'V9548'))
 tab('Critical_Margins',rows)
 q=df('Independent_Switch');assert q.valid.all()
 a=q.pivot(index='beta',columns=['n','id'],values='G');rows=[]
 for lo,hi in [(32,64),(64,96),(96,128)]:
    for b,h in a.dropna(subset=[(lo,9430),(hi,9430)]).iterrows():
        m=sum(abs(h[hi,i]-h[lo,i]) for i in [9430,9548])
        d=h[hi,9430]-h[hi,9548];o=h[lo,9430]-h[lo,9548]
        rows.append(dict(beta=b,lo=lo,hi=hi,gap=d,movement=m,reversed=d*o<0,clear=abs(d)>m,old=o))
 tab('Switch_Margin',rows)
 z=df('Nominal');r=z[(z.variable=='beta')|(z.variable=='base')];vals=r[r.id.isin([9430,9548])].merge(q[q.n==32],on=['beta','id'])
 assert len(vals)>=20 and abs(vals.fine_G-vals.G).max()<1e-8
 done('Numerical_Checks',t,independent32=len(vals),max_error=float(abs(vals.fine_G-vals.G).max()))
def transfer():
 q=df('Orientation_Replay')
 assert len(q)==592 and not q.duplicated(['key','rule']).any()
 g=q.query("rule=='legacy' and cohort=='Site5'")
 assert g.groupby('ratio').field.sum().tolist()==[80,2] and (g.effective_error<.05).all() and (g.J_L2<.10).all() and (g.ratio.eq(8)&~g.strict_32).sum()==78
 assert (q.gb_res_32<1.e-6).all() and (q.half_error_32<1.e-10).all()
 control=q[q.rule=='legacy'].set_index('key')
 rev=q[q.rule=='spectral'].set_index('key')
 z=pd.DataFrame(dict(cohort=rev.cohort,ratio=rev.ratio,seed=rev.seed,id=rev.id,original=control.field,revised=rev.field,orig_G=control.fine_G,new_G=rev.fine_G,rel_G=rev.fine_G/control.fine_G-1,orig_wall=control.wall_excess_32,revised_wall=rev.wall_excess_32,orig_trace=control.trace_excess_32,new_trace=rev.trace_excess_32))
 tab('Stencil_Pairs',z.reset_index())
 tab('Transfer_Qualification',q.groupby(['cohort','rule','ratio']).agg(n=('id','size'),strict16=('strict_16','sum'),strict32=('strict_32','sum'),passed=('field','sum'),max_G_change=('effective_error','max'),max_vector_change=('J_L2','max'),max_cell=('cell_excess_32','max'),max_wall=('wall_excess_32','max'),max_trace=('trace_excess_32','max'),gb_res=('gb_res_32','max'),original_defect=('old_res_32','max'),new_defect=('constitutive','max')).reset_index())
 v=df('Finer_Transfer');assert len(v)==144
 u=v[v['mode']=='fine'].merge(q[['key','rule','fine_G','field']],on=['key','rule'])
 assert max(abs(u.coarse_G-u.fine_G_y))<1.e-9
 tab('Resolution_Transfer',u.groupby(['cohort','rule']).agg(n=('key','size'),coarse=('field_y','sum'),fine=('field_x','sum'),strict64=('fine_strict','sum')).reset_index())
if __name__=='__main__':run();transfer()
