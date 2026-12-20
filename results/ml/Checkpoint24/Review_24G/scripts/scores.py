"""Paired scores. One independent unit per parent seed. Runs directly on the review CSVs."""
from pathlib import Path
import sys
import pandas as pd, numpy as np
F=Path(__file__).resolve().parents[1]
R=F/'results';out=F/'work/trial' if 'trial' in sys.argv else R
def write(name,a):
 t=pd.DataFrame(a)
 t.to_csv(out/(name+'.csv.gz'),index=False,float_format='%.14g',compression={'method':'gzip','mtime':0})
 return t
def get(name):return pd.read_csv(out/(name+'.csv'))
def contrasts(parent):
 d='D'+str(parent)
 def key(tex,u,z,h):return f'{d}{tex}_{u}_{z}_{h}'
 for t in 'RF':
  for z in (0,1,2):
   for u in 'ibo':
    yield 'level',key(t,u,z,t+u),[(key(t,u,z,t+u),1)]
   yield 'wall-own',t+str(z),[(key(t,'o',z,t+'o'),1),(key(t,'b',z,t+'b'),-1)]
  B,O,b,o=[key(t,u,1,t+h) for h in 'bo' for u in 'bo']
  yield 'wall-Hb',t,[(O,1),(B,-1)]
  yield 'wall-Ho',t,[(o,1),(b,-1)]
  yield 'history-B',t,[(b,1),(B,-1)]
  yield 'history-O',t,[(o,1),(O,-1)]
  yield 'interaction',t,[(o,1),(b,-1),(O,-1),(B,1)]
  yield 'wall-N1',t,[(key(t,'o',1,'N1'),1),(key(t,'b',1,'N1'),-1)]
  for u in 'bo':
   for h in ['Rb','N1']:yield 'level-'+h,t+u,[(key(t,u,1,h),1)]
   yield 'history-N1-Rb',t+u,[(key(t,u,1,'N1'),1),(key(t,u,1,'Rb'),-1)]
 for z in range(3):
  for u in 'ibo':
   yield 'texture-own',u+str(z),[(key('F',u,z,'F'+u),1),(key('R',u,z,'R'+u),-1)]
 for h in ['Rb','N1']:
  for u in 'bo':yield 'texture-'+h,u,[(key('F',u,1,h),1),(key('R',u,1,h),-1)]
def predict():
 dt=get('Certificates');obs=get('Observations')
 fore=pd.read_csv(R/'Forecasts.csv').set_index(['code','event','target']).to_dict('index')
 fields=obs.set_index(['phase','code','event','n','dt']).to_dict('index')
 valid=dt[dt.phase=='W'].set_index(['code','event']).to_dict('index')
 table=[]
 for method in ['initial','qualified']:
  for b in sorted(dt.parent.unique()):
   for event in ['early','equal','deadline']:
    for name,pair,arms in contrasts(int(b[1:])):
     if any((k,event) not in valid for k,s in arms):
      assert out!=R
      continue
     flags=[valid[k,event] for k,s in arms]
     ok=all(f[method] for f in flags)
     sizes=[(f['n'] if method=='qualified' else 128) for f in flags]
     for y in ['raw_rms','moment_x','moment_y','moment_z','lag']:
      models=['coarse','average','ridge']+(['gain'] if y=='raw_rms' else [])+(['zero'] if len(arms)>1 else [])
      x=dict(set=method,target=y,contrast=name,parent=b,pair=pair,event=event,keys=' '.join(str(s)+'*'+k for k,s in arms),admit=ok,refined=max(sizes)==160,mixed=len(set(sizes))>1 and ok)
      pred={m:sum(s*fore[k,event,y][m] for k,s in arms) if m!='zero' else 0. for m in models}
      if ok:
       val=mesh=step=radius=0.
       for (k,s),n in zip(arms,sizes):
        phase='W' if n==128 else 'Q';lo=n-32
        hi=fields[phase,k,event,n,5][y];low=fields[phase,k,event,lo,5][y]
        half=fields[phase,k,event,lo,2.5][y]
        val+=s*hi;mesh+=s*(hi-low);step+=s*(half-low);radius+=abs(hi-low)+abs(half-low)
       resolved=abs(val)>radius
       x.update(truth=val,radius=radius,mesh=mesh,step=step,tight=abs(mesh)+abs(step),resolved=resolved)
      table.append(dict(**x,**pred))
 if (out/'Conductance.csv').exists():
  g=get('Conductance')
  for a in g.itertuples():
   x=dict(set='fixed',target='G',contrast='axis'+str(a.axis),parent='D'+str(a.parent),pair=a.p+a.mask,event='steady',keys=a.p+a.mask,admit=a.eligible,refined=False,mixed=False,coarse=a.G32,average=a.average,ridge=a.ridge)
   if a.eligible:x.update(truth=a.G96,radius=abs(a.G128-a.G96)+abs(a.G96-a.G64),mesh=a.G96-a.G64,step=a.G128-a.G96,tight=abs(a.G128-a.G96)+abs(a.G96-a.G64),resolved=True)
   table.append(x)
 df=write('Contrasts',table)
 return df
def aggregate(df):
 family=[];aggregate=[];ngrp=['set','event','target','contrast']
 for key,part in df.groupby(ngrp,sort=False):
  z=dict(zip(ngrp,key));q=part.loc[part.admit]
  present=sorted(part.parent.unique()); ids=sorted(q.parent.unique())
  idx={b:np.where(q.parent.values==b)[0] for b in ids}
  options=[m for m in ['coarse','average','ridge','gain','zero'] if m in part and part[m].notna().all()]
  if not len(q):
   for m in options:
    aggregate.append(dict(**z,model=m,total=len(part),admitted=0,missing=1,n_parent=0))
    for b in present:family.append(dict(**z,model=m,parent=b,total=(part.parent==b).sum(),admitted=0))
   continue
  vals=q.truth.values; eps=q.radius.values
  err={m:np.abs(q[m].values-vals) for m in options}
  def means(t):return np.array([np.mean(t[i]) for i in idx.values()])
  def avg(t):return np.mean(means(t))
  best=min((m for m in options if m in ('average','coarse','zero')),key=lambda m:avg(err[m]))
  def compare(m1,m2,t):return abs(q[m1].values-t)-abs(q[m2].values-t)
  for m in options:
   p=q[m].values
   gain=err[best]-err[m]
   lower=np.minimum(compare(best,m,vals-eps),compare(best,m,vals+eps))
   upper=np.maximum(compare(best,m,vals-eps),compare(best,m,vals+eps))
   roundoff=16*np.spacing(1.+abs(vals)+abs(p)+eps+abs(q[best].values))
   assert np.all((lower<=gain+roundoff)&(gain<=upper+roundoff))
   lower=np.minimum(gain,lower);upper=np.maximum(gain,upper)
   gain_lo=compare(best,m,vals-q.mesh.values)
   gain_alt=compare(best,m,vals-q.mesh.values+q.step.values)
   resolved=abs(vals)>eps
   agree=(np.sign(p)==np.sign(vals))&resolved
   mae=means(err[m]);a=avg(abs(vals))
   for parent in present:
    i=idx.get(parent,[])
    f=dict(**z,parent=parent,model=m,baseline=best,total=(part.parent==parent).sum(),admitted=len(i))
    if len(i):
     f.update(MAE=err[m][i].mean(),bias=(p-vals)[i].mean(),signal=abs(vals[i]).mean(),radius=eps[i].mean(),agreement=agree[i].sum(),resolved=resolved[i].sum(),gain=gain[i].mean(),lower=lower[i].mean(),upper=upper[i].mean(),vs_coarse=(err['coarse']-err[m])[i].mean())
    family.append(f)
   j=np.argmax(mae);loo=(mae.sum()-mae)/(len(ids)-1) if len(ids)>1 else mae
   gains=means(gain);loo_gain=(gains.sum()-gains)/(len(ids)-1) if len(ids)>1 else gains
   aggregate.append(dict(**z,model=m,total=len(part),admitted=len(q),refined=q.refined.sum(),mixed=q.mixed.sum(),missing=1-len(q)/len(part),n_parent=len(ids),MAE=mae.mean(),bias=avg(p-vals),signal=a,relative=mae.mean()/a if a>1e-12 else np.nan,mean_signed=avg(vals),radius=avg(eps),worst_id=ids[j],worst=mae[j],LOO_min=loo.min(),LOO_max=loo.max(),agreement=agree.sum(),resolved=resolved.sum(),uncertain=(~resolved).sum(),baseline=best,gain=avg(gain),lower=avg(lower),upper=avg(upper),vs_coarse=avg(err['coarse']-err[m]),win_parent=(gains>0).sum(),gain_loo_min=loo_gain.min(),gain_loo_max=loo_gain.max(),mesh_gain=avg(gain_lo),half_gain=avg(gain_alt),gain_robust=avg(lower)>0))
 w=write('Family',family)
 u=write('Performance',aggregate)
 focus=u[((u.target=='raw_rms') & (u.model.isin(['coarse','gain'])) & (u['set']=='qualified'))| (u.target=='G')]
 focus.to_csv(out/'Decision_table.csv',index=False)
 print(focus[(focus.event=='deadline')&(focus.model=='gain')][['contrast','total','admitted','MAE','signal','baseline','gain','lower','upper','agreement','resolved']].to_string(index=False))
def support():
 x=pd.read_csv(R/'Forecasts.csv').query('target=="raw_rms"').merge(pd.read_csv(R/'Input.csv')[['code','group','event','rate','loss','z','hist','form','p']],on=['code','event'])
 x['offsets']=x.ridge-x.coarse
 a=x.groupby(['group','event']).agg(n=('code','size'),inside=('in_range','sum'),u_min=('normalized','min'),u_max=('normalized','max'),loss=('loss','mean'),rate=('rate','mean'),add=('drift','mean'),term=('term','mean'),net=('offsets','mean'))
 a.to_csv(out/'Domain.csv')
if __name__=='__main__':
 aggregate(predict());support()
