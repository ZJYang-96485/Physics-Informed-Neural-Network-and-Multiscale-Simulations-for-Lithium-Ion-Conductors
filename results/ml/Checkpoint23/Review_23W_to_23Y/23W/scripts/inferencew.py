"""Descriptive, paired simulation effects. No sampling inference for one experimental section."""
from decisionsw import *
def run():
 t=timer();x=df('Design_Pairs')
 q=x.query("quantity in ['G','peak_sd','t80'] and study in ['fresh','bank','rebuild','swap','permute','tilt','Texture','LowB','HighB','Interaction']")
 rows=[]
 for (g,r,b,tau,bi,k,c),h in q.groupby(['study','ratio','beta','tau','Bi','quantity','contrast']):
    z=h[h.qualified];v=z.gap.values
    if g in ['fresh','bank'] and len(v)>=6:
        # conditional descriptive interval with one draw per parent and only qualified responses
        rng=np.random.default_rng(32284);lo,hi=np.quantile(rng.choice(v,size=(4000,len(v))).mean(axis=1),[.025,.975])
    else:lo=hi=np.nan
    rows.append(dict(study=g,ratio=r,beta=b,tau=tau,Bi=bi,quantity=k,contrast=c,n=len(h),admitted=len(z),positive=int(z.cleared.sum()),negative=int(z.opposite.sum()),tie=int(z.tie.sum()),reversals=int(z.reversal.sum()),minimum=z.gap.min(),maximum=z.gap.max(),mean=z.gap.mean(),median=z.gap.median(),CI025=lo,CI975=hi))
 tab('Effects',rows)
 t0=df('Tradeoff');a=[]
 for group in [['Texture','LowB','HighB'],['bank'],['fresh'],['rebuild']]:
    p=t0[t0.study.isin(group)]
    for r,h in p.groupby('ratio'):
        for rep,y in h.groupby('rep'):
            y=y.sort_values('beta')
            if len(y)!=3:continue
            for metric,decision in [('gap_lead','lead'),('gap_flow','flow'),('gap_spread','spread')]:
                v=y[metric].values;d=y[decision].values
                a.append(dict(study=group[0],ratio=r,rep=rep,variable=metric,admitted='ineligible' not in d,low=v[0],nominal=v[1],high=v[2],change=v[2]-v[0],increasing=bool(np.all(np.diff(v)>0)),flip=v[0]*v[2]<0,confirmed_reversal=set(d[[0,2]])=={'positive','negative'}))
 tab('Beta_Trend',a)
 s=df('Nominal')
 p=s[(s.variable=='ratio')|(s.variable=='base')].pivot(index='ratio',columns='id',values='peak_sd_3')
 tab('Anisotropy_Trend',pd.DataFrame(dict(ratio=p.index,spread9430=p[9430],spread9548=p[9548],gap=p[9430]-p[9548],increment=(p[9430]-p[9548]).diff())).reset_index(drop=True))
 z=df('Finer_Transfer').query("cohort=='reserved' and rule=='spectral'").copy()
 z=z.assign(study='FineG',set=z.seed.astype(str),rep=z.seed,exchange=1.,beta=.06,tau=.003)
 y=[contrast(x.set_index('id',drop=False).loc[i],x.set_index('id',drop=False).loc[j],'G',k) for _,x in z.groupby('rep') for i,j,k in [(9548,12,'advantage'),(9430,9548,'through')]]
 tab('Reserved_Cap_Comparison',y)
 done('Inference',t,n=len(rows))
if __name__=='__main__':run()
