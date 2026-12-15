"""Descriptive diagnostics. The primary outcome and priority rules are unchanged."""
from core import *
import pandas as pd,numpy as np
def tab(k):return pd.read_csv(D/(k+'.csv'))
def sim():
 out=[];diff=[];rng=np.random.default_rng(241216)
 for task,q in tab('predictions_scored').query("phase=='reserved'").groupby('target'):
  for flag,b in q.groupby(q.OOD_features>0):
   out.append(dict(target=task,outside=flag,n=len(b),blocks=b.block.nunique(),coverage=b.gp_90.mean(),width90=3.289707254*b.GP_sd.mean(),mae_GP=b.err_GP.abs().mean(),mae_ridge=b.err_ridge.abs().mean()))
  e=q.assign(paired=q.err_GP.abs()-q.err_ridge.abs()).groupby('block').paired.mean()
  ix=rng.integers(0,len(e),(10000,len(e)))
  l,h=np.quantile(e.values[ix].mean(1),[.025,.975])
  diff.append(dict(target=task,blocks=len(e),GP_minus_ridge=e.mean(),lo=l,hi=h,lower_ridge=(e>0).sum()))
 pd.DataFrame(out).to_csv(D/'GP_diagnostics.csv',index=False)
 pd.DataFrame(diff).to_csv(D/'ridge_GP_paired.csv',index=False)
 print(pd.DataFrame(out).round(7).to_string(index=False));print(pd.DataFrame(diff).round(7).to_string(index=False))
def high():
 t=tab('second_margins').query("phase=='reserved'");sel=tab('second_forecasts_scored').set_index('case_id')
 out=[]
 for m in ['coarse','ridge','GP']:
  rows=[]
  for a in t.itertuples():
   p,q=sel.loc[a.plus_case],sel.loc[a.minus_case]
   v=abs(p[m]-q[m])-abs(p[m]-p.coarse)-abs(q[m]-q.coarse)
   yes=a.decision in ['negative','positive'];was=a.decision_32 in ['negative','positive']
   rows.append(dict(score=v,cost=a.cost_s,block=a.block,new=int(yes and not was),lost=int(not yes and was),reversed=int(was and yes and a.decision!=a.decision_32)))
  b=pd.DataFrame(rows).groupby('block').agg(score=('score','min'),cost=('cost','sum'),new=('new','sum'),lost=('lost','sum'),reversed=('reversed','sum')).sort_values('score',kind='stable')
  assert len(b)==24
  for budget in [.25,.5,1.]:
   top=b.iloc[:int(budget*len(b))]
   out.append(dict(model=m,budget=budget,blocks=' '.join(top.index),cpu_h=top.cost.sum()/3600,gained=top.new.sum(),lost=top.lost.sum(),switched=top.reversed.sum(),gain_per_h=top.new.sum()*3600/top.cost.sum()))
 pd.DataFrame(out).to_csv(D/'resolution_value.csv',index=False)
 print(pd.DataFrame(out).drop(columns='blocks').round(3))
if __name__=='__main__':
 for op in sys.argv[1:]:globals()[op]()

