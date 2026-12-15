"""Exploratory, post-audit check of a stricter gate. No changes to the sealed policies."""
from acquirew import *
def evaluate():
 t=timer()
 a=df('Reference_W').set_index('id')
 q=df('Screen_W').set_index('id')
 rows=[]
 for i in range(4):
    f=json.loads((R/'forecasts'/f'{i}_4.json').read_text())
    for r in f['policies']:
        v=pd.DataFrame(r['predictions']).set_index('id')
        test=q.index[(q.pool==i)&(q.split=='test')];cal=[j for j in r['cal'] if a.loc[j,'eligible']]
        for model in models:
            p=v.loc[test,model];y=a.loc[test,'true_gap'];m=a.loc[test,'movement']
            scores=abs(v.loc[cal,model]-a.loc[cal,'true_gap'])+a.loc[cal,'movement']
            radius=np.sort(scores)[int(np.ceil(.9*(len(cal)+1)))-1]
            for gate,h in [('original',v[model+'_q'].iloc[0]),('screened',radius)]:
                eligible=a.loc[test,'eligible'];call=(abs(p)>h)&eligible;support=(abs(y)>m)&eligible
                rows.append(dict(pool=i,policy=r['policy'],model=model,gate=gate,n=len(test),radius=h,mae=abs(p-y).mean(),called=call.sum(),abstained=(~call).sum(),unsupported=(call&~support).sum(),correct=(call&support&(p*y>0)).sum(),wrong=(call&support&(p*y<0)).sum(),coverage=(abs(y-p)<=h).sum(),covers_motion=(abs(y-p)+m<=h).sum(),resolved=support.sum()))
 tab('Gate_Sensitivity',rows)
 tab('Gate_Summary',pd.DataFrame(rows).groupby(['model','policy','gate']).agg(n=('n','sum'),mae=('mae','mean'),radius=('radius','mean'),called=('called','sum'),abstain=('abstained','sum'),unsupported=('unsupported','sum'),correct=('correct','sum'),wrong=('wrong','sum'),covers=('coverage','sum'),covers_motion=('covers_motion','sum'),resolved=('resolved','sum')).reset_index())
 done('GateSensitivity',t)
if __name__=='__main__':evaluate()
