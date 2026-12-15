"""Score sealed forecasts after all prospectively blind outcomes have been solved."""
from acquirew import *
def pareto(q):
 y=np.r_[q.a_fine_G,q.b_fine_G];x=np.r_[q.axa,q.axb];ids=np.tile(q.index,2)
 ok=np.array([not np.any((y>=u)&(x<=v)&((y>u)|(x<v))) for u,v in zip(y,x)])
 return set(ids[ok])
def stats(z,pred,q,known):
 good=z.eligible;v=z.loc[good];y=v.true_gap;mu=pred.loc[good];h=q.loc[good];e=(mu-y).abs()
 bought=v.index.isin(known);call=abs(mu)>h
 sign=(np.sign(mu)==np.sign(y))
 right=call&sign&v.resolved;false=call&~sign&v.resolved;over=call&~v.resolved
 return dict(n=len(v),attempted=len(z),qualified=good.sum(),resolved=v.resolved.sum(),mae=e.mean(),coverage=(e<=h).mean(),width=2*h.mean(),correct=right.sum(),false=false.sum(),unsupported=over.sum(),abstain=(~call).sum(),called=call.sum(),hybrid_right=(right&~bought).sum()+(bought&v.resolved).sum(),hybrid_false=(false&~bought).sum(),hybrid_over=(over&~bought).sum(),hybrid_abstain=((~call)&~bought).sum()+(bought&~v.resolved).sum())
def score():
 t=timer();q=df('Screen_W').set_index('id');z=df('Reference_W').set_index('id')
 ledger=df('Prospective_Ledger')
 assert len(z)==256 and len(ledger)==60 and z.index.is_unique
 rows=[];ranks=[];forecast=[];costs=[];checks=[]
 for k,sub in q.groupby('pool'):
    test=sub.index[sub.split=='test'];candidates=sub.index[sub.split=='pool']
    opt=sub.loc[candidates].join(z.drop(columns=['cpu_s','wall_s','started','ended','peak_MiB']))
    good=opt[opt.eligible];front=pareto(good)
    winner=good[['a_fine_G','b_fine_G']].max(axis=1).idxmax()
    for policy in policies:
        fit=0.
        for j in range(5):
            com=ledger[(ledger.pool==k)&(ledger.policy==policy)&(ledger.step==j)].iloc[0]
            file=R/f'forecasts/{k}_{j}.json'
            assert sha256(file)==com.sha
            m=next(r for r in json.loads(file.read_text())['policies'] if r['policy']==policy)
            pre=pd.DataFrame(m['predictions']).set_index('id')
            tr=m['train'];cal=m['cal'];acq=tr[16:]
            assert len(tr)==len(set(tr))==16+j and not set(test)&set(tr+cal) and not set(cal)&set(tr)
            if j<4:assert query(sub,policy,tr,pre)[0]==int(com.proposed)
            # All four estimators charged in every policy, even if acquisition used no GP.
            fit+=m['cpu_s'];init=z.loc[tr[:16],'cpu_s'].sum();calcost=z.loc[cal,'cpu_s'].sum()
            acquisition=z.loc[acq,'cpu_s'].sum()
            feat=sub.cpu_s.sum()+json.loads((L/'Split.json').read_text())['cpu_s']/4
            cost=init+calcost+fit+feat+acquisition
            audit=z.loc[list((set(candidates)|set(test))-set(acq)),'cpu_s'].sum()
            costrow=dict(pool=k,policy=policy,step=j,screen=feat,train=init,calibration=calcost,fit_select=fit,references=acquisition,cpu=cost,audit=audit,total=cost+audit)
            costs.append(costrow)
            for split,ids in [('test',test),('pool',candidates)]:
                for name in models:
                    result=stats(z.loc[ids],pre.loc[ids,name],pre.loc[ids,name+'_q'],acq)
                    rows.append(dict(**costrow,model=name,split=split,**result,correct_per_100s=100*result['hybrid_right']/cost,pareto_found=len(front&set(acq)),front_size=len(front),winner_found=winner in acq))
                for i in ids:forecast.append(dict(pool=k,step=j,policy=policy,split=split,id=i,selected=i in acq,eligible=z.loc[i,'eligible'],resolved=z.loc[i,'resolved'],gap=z.loc[i,'true_gap'],motion=z.loc[i,'movement'],**pre.loc[i].to_dict()))
            if j==4:
                refit=predict(sub,tr,cal)
                assert np.max(abs(pre[models].values-refit[models].values))<1e-8
                for i in candidates:
                    ranks.append(dict(id=i,pool=k,policy=policy,chosen=i in acq,pareto=i in front,best_G=winner==i,coarse_gap=q.loc[i,'g'],true_gap=z.loc[i,'true_gap'],qualified=z.loc[i,'eligible'],tie=not z.loc[i,'resolved'],forecast=pre.loc[i,'GP'],radius=pre.loc[i,'GP_q']))
    s=pd.DataFrame(costs).query('pool==@k')
    lo=s[s.step==0].cpu.max();hi=s[s.step==4].cpu.min()
    assert hi>lo
    for b,budget in enumerate(np.linspace(lo,hi,5)):
        for pol in policies:
            spent=s[(s.policy==pol)&(s.cpu<=budget+1e-8)].sort_values('step').iloc[-1]
            checks.append(dict(pool=k,budget_index=b,budget=budget,step=spent.step,policy=pol))
 x=pd.DataFrame(rows);tab('Prospective_Scores',x);tab('CPU_Accounting',costs);tab('Blinded_Audit',ranks);tab('Sealed_Predictions',forecast)
 w=pd.DataFrame(checks).merge(x,on=['pool','step','policy'],validate='m:m');tab('Equal_CPU',w)
 tab('Policy_Summary',w.query("model=='GP' and split=='pool'").groupby(['policy','budget_index']).agg(pools=('pool','nunique'),verified=('step','sum'),budget_s=('budget','sum'),spent_s=('cpu','sum'),correct=('hybrid_right','sum'),false=('hybrid_false','sum'),unsupported=('hybrid_over','sum'),abstain=('hybrid_abstain','sum'),pareto=('pareto_found','sum'),possible=('front_size','sum'),winners=('winner_found','sum'),MAE=('mae','mean'),coverage=('coverage','mean'),width=('width','mean')).reset_index())
 done('Score',t,n=len(rows),test=len(q[q.split=='test']))
if __name__=='__main__':score()
