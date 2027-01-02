"""Recheck individual arms, projection, conservation, ML splits, error and cost."""
from common24 import *
import run_panel as rp,panel
from worker24 import supplements,EVENTS
from paired_ml import fit
METHODS=['raw','offset','ridge','geometry_ridge','direct','direct_geometry']
def freeze(folder):
 lock=rp.read(folder,'lock.rcpt');d=lock['lock_sha256']
 need(panel.score(folder,None)==lock,'primary predictions')
 original=rp.read(folder,'scores.rcpt')
 need(panel.score(folder,d)==original,'scores')
 need(rp.read(folder,'additional.rcpt')==dict(models=supplements(folder),primary=d),'additional fits')
 return d
def arm(label,h,kind,runs,errors):
 tests=[];solutions=[]
 for key,z in runs.items():
  a=z['audit'];events=z['events'];c=events['240']
  depth=.05*round(a['depth_um']/.05)
  va=np.pi*.009**2*74e-6*.77*.92
  need(abs(depth*a['L_um']**2-a['volume_um3'])<1e-12 and abs(depth*a['L_um']-a['area_um2'])<1e-12)
  need(a['min_X']>0 and a['max_X']<1 and a['source_abs_uA']<1e-8)
  residual=max(a[k] for k in ['inventory_abs','rate_abs_A_m2','kinetic_abs_V','linear_abs','face_abs'])
  need(residual<1e-10)
  rest=max(abs(row['mean_X']-c['mean_X'])for row in events.values())
  source=0
  for e,row in events.items():
   need(abs(row['area_m2']-a['area_um2']*1e-12)<1e-24)
   need(abs(row['mean_X']-(.7949617296261753-.1425/(va*96485.33212*63104)))<1e-10)
   current=(.0005 if e=='240'else 0)*a['volume_um3']*1e-18/va
   source=max(source,abs(current-row['current_A']),abs(row['outward_A']+row['inward_signed_A']-row['current_A']))
  need(rest<1e-10 and source<1e-23)
  a.setdefault('archived_slice_replay',False)
  solutions.append(dict(id=label,h=h,family=kind,run=key,rest=rest,source_A=source,worst=residual,
    current=c['mean_A_m2'],X240=c['mean_X'],**{k:panel.endpoint(z,k)for k in panel.METRICS},**a))
 for axis,ev in errors.items():
  old,new={'mesh':('base','fine'),'step':('base','half'),'mesh23':('fine','third'),'step2':('fine','fineHalf')}[axis]
  u,v=[runs[z]['events']['240']['top5_A_m2']for z in (old,new)];hot=100*abs(u/v-1)
  for e,w in ev.items():
   rr=w['reference_rms'];total=w['vector_rms_error'];abc=w['xyz_reference_rms'];err=w['xyz_rms_error']
   need(abs(np.linalg.norm(err)-total)<1e-12)
   # Values at floating-point zero have only absolute residuals. No positive call.
   def flag(i):
    if rr<1e-12 or abc[i]<1e-12:return 'zero'
    if abc[i]>=.05*rr:return 'pass' if err[i]<=.1*abc[i] else 'fail'
    if err[i]>.01*rr:return 'fail'
    return 'weak' if err[i]>.1*abc[i] else 'pass'
   states=[flag(i) for i in range(3)]
   joint=rr>=1e-12 and w['vector_error_pct']<=5 and w['mean_angle_deg'] is not None and w['mean_angle_deg']<=5 and w['angular_volume_pct']>=90 and (e!='240' or hot<=5)
   row=dict(id=label,h=h,family=kind,check=axis,event=e,reference=rr,abs_rms=total,pct=w['vector_error_pct'] if rr>=1e-12 else None,
    angle=w['mean_angle_deg'] if rr>=1e-12 else None,coverage=w['angular_volume_pct'],X_rms=w['X_abs_rms'],face_rms=w['face_abs_rms'],
    hot_pct=hot if e=='240' else None,global_pass=joint,strict=joint and states==['pass']*3,gate=e in ('240','242'))
   for i,k in enumerate('xyz'):
    row.update({k+'_rms':abc[i],k+'_abs':err[i],k+'_pct':w['xyz_error_pct'][i] if abc[i]>=1e-12 else None,k+'_flag':states[i],
      k+'_share':w['xyz_squared_error_share_pct'][i] if total>=1e-12 else None})
   tests.append(row)
 return tests,solutions
def stats(a):
 return dict(n=len(a),lo=min(a),median=np.median(a),hi=max(a),mean=np.mean(a))
def fields(folder):
 tests=[];solves=[]
 def add(*args):
  t,s=arm(*args);tests.extend(t);solves.extend(s)
 for group,seeds in panel.GROUPS.items():
  for seed in seeds:
   coarse,b=[rp.read(folder,f'{seed}_{stage}.rcpt')for stage in ['coarse','fine']]
   for h in 'AB':
    d=b['diagnostics'][h];a=b['arms'][h]
    mesh={e:{**a['field_errors'][e],**d['mesh_delta'][e]}for e in EVENTS}
    add(str(seed),h,group,dict(first=coarse['arms'][h]['coarse'],base=a['coarse'],fine=a['fine'],half=a['half']),
      dict(mesh=mesh,step=d['time_delta']))
 for pattern,kind in [('case_*','case'),('third_*','extra'),('ref_*','post')]:
  for f in sorted(DATA.glob(pattern+'.json')):
   b=load(f);k=kind if kind!='post' else 'post_'+b['cohort']
   if kind=='case' and b['case']in ('near','original','balanced','triple'):k='site'
   add(b['case'],b['h'],k,b['runs'],b['changes'])
 for path in sorted(DATA.glob('time_*.json')):
  b=load(path)
  _,r=arm(b['case'],'A','temporal',b['runs'],{})
  solves+=r
 brief={}
 for fam in sorted({r['family']for r in tests}):
  for check in ('mesh','step','mesh23','step2'):
   for ev in EVENTS:
    rows=[r for r in tests if r['family']==fam and r['check']==check and r['event']==ev]
    if not rows:continue
    ns={k:sum(bool(r[k])for r in rows)for k in ('strict','global_pass')}
    for k in 'xyz':
     for key in ('pass','weak','fail','zero'):ns[k+'_'+key]=sum(r[k+'_flag']==key for r in rows)
    for k in ('pct','x_pct','y_pct','z_pct','angle','coverage','hot_pct','face_rms','X_rms','z_share'):
     vals=[r[k] for r in rows if r[k]!=None]
     if vals:ns[k]=stats(vals)
    brief['_'.join((fam,check,ev))]=dict(arms=len(rows),**ns)
 brief['solutions']={k:stats([r[k]for r in solves])for k in ('worst','rest','min_X','max_X','source_A','source_abs_uA','face_abs')}
 return dict(summary=brief,solves=csvout(solves)) if sys.argv[2]=='audit' else dict(tests=csvout(tests))
def prediction(folder):
 digest0=freeze(folder)
 raw=rp.read(folder,'lock.rcpt')['predictions']
 coeff=rp.read(folder,'additional.rcpt')['models']
 hold={(j['metric'],j['parent']):j for j in raw}
 rows=list(panel.rows(folder,True))
 def feature(z):return [float(z[k])for k in ['coarse','d50_um','d90_um','c2']]
 samples=[];timing=[];results=[];ranges=[]
 n=0
 course=load(DATA/'report.json')
 for k,group in panel.GROUPS.items():
  for parent in group:
   a,b=[rp.read(folder,str(parent)+'_'+s+'.rcpt')for s in ('coarse','fine')]
   if k!='train':need(b['predictions_locked']==digest0)
   direct=sum(t['solve_2_0.5']for t in b['diagnostics'].values())
   timing.append(dict(parent=parent,group=k,coarse_s=a['seconds'],direct_s=direct,full_verified_s=a['seconds']+b['seconds'],
      **a['features'],ids=a['diagnostics']['A']['grains'],cross_z=a['diagnostics']['A']['mixed_z_faces']))
 def benchmark(metric,train):
  x=np.array([feature(r) for r in train]);y=np.array([float(r['fine'])for r in train])
  def fitgeo():
   r=y-x[:,0];sd=x.std(0);sd[sd<1e-12]=1.;mu=x.mean(0);a=(x-mu)/sd
   return r.mean(),mu,sd,np.linalg.solve(a.T@a+np.eye(4),a.T@(r-r.mean()))
  b,mu,sd,w=fitgeo()
  test=np.array([feature(z) for z in rows if z['metric']==metric and z['split']=='blind'])
  def apply(v):return v[0]+b+((v-mu)/sd)@w if v.ndim==1 else v[:,0]+b+((v-mu)/sd)@w
  np.testing.assert_allclose(apply(test),fit(x,y,test)['geometry_ridge'],atol=1e-12,rtol=0)
  def once(v):return v[0]+b+((v-mu)/sd)@w
  def clock(fun,n):
   secs=[]
   for i in range(5):
    t=time.perf_counter()
    for j in range(n):fun()
    secs.append((time.perf_counter()-t)/n)
   return float(np.median(secs))
  return dict(train_s=clock(fitgeo,200),predict_s=clock(lambda:once(test[0]),3000))
 clocks={}
 for metric in sorted(panel.METRICS):
  train=[r for r in rows if r['metric']==metric and r['split']=='train']
  clocks[metric]=benchmark(metric,train)
  xtrain=np.array([feature(r)for r in train])
  for k,seeds in panel.GROUPS.items():
   rr=[r for r in rows if r['metric']==metric and int(r['parent'])in seeds]
   xx=np.array([feature(r)for r in rr])
   for j,col in enumerate(('coarse','d50_um','d90_um','c2')):
    v=xx[:,j];t=xtrain[:,j];ranges.append(dict(group=k,metric=metric,feature=col,minimum=v.min(),maximum=v.max(),outside=((v<t.min())|(v>t.max())).sum()))
   if k=='train':continue
   yy=np.array([float(r['fine'])for r in rr]);allow=np.array([float(r['allowance'])for r in rr])
   ids=[r['parent']for r in rr]
   pred={m:np.array([hold[metric,p][m]for p in ids])for m in METHODS[:4]}
   for key,m in zip(METHODS[4:],METHODS[2:4]):
    d=next(z for z in coeff if z['mode']=='direct'and z['metric']==metric and z['form']==m)
    pred[key]=np.array([d['predictions'][p]for p in ids])
   use=abs(yy)>allow;errs={m:abs(v-yy)for m,v in pred.items()}
   best=min(METHODS[:3],key=lambda m:errs[m].mean())
   g='geometry_ridge';gain=errs[best].mean()-errs[g].mean()
   pairs=[(i,j)for i,j in itertools.combinations(range(8),2)if abs(yy[i]-yy[j])>allow[i]+allow[j]]
   need(course[k]['ML'][metric]['eligible_pairs']==len(pairs))
   wins=errs[g]<errs[best]
   for i,p in enumerate(ids):
    samples.append(dict(metric=metric,group=k,parent=p,y=yy[i],allowance=allow[i],eligible=int(use[i]),best=best,better=int(wins[i]),
     **{m:v[i]for m,v in pred.items()},**{m+'_residual':v[i]-yy[i]for m,v in pred.items()}))
   for m,v in pred.items():
    e=errs[m];i=np.argmax(e)
    results.append(dict(metric=metric,group=k,method=m,mae=e.mean(),bias=(v-yy).mean(),worst=ids[i],worst_abs=e[i],
     eligible_signs=use.sum(),correct_signs=sum((v[use]*yy[use])>0),eligible_pairs=len(pairs),correct_pairs=sum((v[i]-v[j])*(yy[i]-yy[j])>0 for i,j in pairs),
     baseline=best,wins=(e<errs[best]).sum(),gain=errs[best].mean()-e.mean(),gain_pct=100*(1-e.mean()/errs[best].mean()),
     median_sensitivity=np.median(allow),primary_pass=(m==g and wins.sum()>=6 and gain>=.1*errs[best].mean())))
   need(course[k]['ML'][metric]['parents_improved_vs_best']==wins.sum())
 need(len(samples)==64)
 inference=sum(v['predict_s']for v in clocks.values())
 for t in timing:t.update(inference4_s=inference,all4_s=inference+t['coarse_s'],ratio=t['direct_s']/(t['coarse_s']+inference))
 costs={}
 for k in panel.GROUPS:
  rows0=[u for u in timing if u['group']==k]
  costs[k]={x:sum(z[x] for z in rows0)for x in ('coarse_s','direct_s','all4_s','full_verified_s')}
 return dict(lock=digest0,train_inference=clocks,costs=costs,rows=csvout(rows),predictions=csvout(samples),metrics=csvout(results),timing=csvout(timing),ranges=csvout(ranges))
if __name__=='__main__':
 path=Path(sys.argv[1])
 emit(prediction(path) if sys.argv[2]=='ml'else fields(path))
