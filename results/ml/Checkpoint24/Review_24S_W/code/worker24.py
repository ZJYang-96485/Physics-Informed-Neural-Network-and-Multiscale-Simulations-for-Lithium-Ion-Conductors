"""Add endpoint diagnostics in memory. The supplied worker, fit and CLI stay intact."""
from common24 import *
import runpy,contextlib
import pulse24s as ps
from fields import compare,restrict
EVENTS=('240','zero','242','360')
def avg(x,k):
 return x.reshape(tuple(d for n in x.shape for d in (n//k,k))).mean(axis=tuple(range(1,2*x.ndim,2)))
def compare_pair(x,y,i=1,j=2):
 out={}
 for k in EVENTS:
  a=x[k];b=y[k]
  va=np.ones(tuple(n//i for n in a.shape[:3]))
  def remap(z,l):
   return restrict(z[...,1:],np.ones(z.shape[:3])/l**3,va) if l!=1 else z[...,1:]
  aa,bb=remap(a,i),remap(b,j)
  res=compare(aa,bb,va)
  ca,cb=avg(a[...,0],i),avg(b[...,0],j)
  ja,jb=avg(x[k+'_j'],i),avg(y[k+'_j'],j)
  res.update(X_abs_rms=np.mean((ca-cb)**2)**.5,face_abs_rms=np.mean((ja-jb)**2)**.5,
    face_mean_diff=ja.mean()-jb.mean(),face_sign_agree=float(np.mean(np.sign(ja)==np.sign(jb))),
    face_max_delta=float(np.max(abs(ja-jb))))
  out[k]=res
 return out

def supplements(path):
 import panel
 from paired_ml import fit
 rows=sorted(panel.rows(path,False),key=lambda a:(a['metric'],a['context'],a['parent']))
 frozen=[]
 for metric in sorted(panel.METRICS):
  tr,te=[[r for r in rows if r['metric']==metric and r['split']==s]for s in ('train','blind')]
  need(all(r['fine']==r['allowance']=='' for r in te))
  def X(rr):return np.array([[float(z[k])for k in ('coarse','d50_um','d90_um','c2')] for z in rr])
  x,t,y=X(tr),X(te),np.array([float(z['fine']) for z in tr])
  mu,sd=x.mean(0),x.std(0);sd[sd<1e-12]=1
  xx=(x-mu)/sd;tt=(t-mu)/sd
  controls=fit(x,y,t)
  for mode in ('residual','direct'):
   rr=y-x[:,0] if mode=='residual' else y
   for n,key in [(1,'ridge'),(4,'geometry_ridge')]:
    u=xx[:,:n]
    w=np.linalg.solve(u.T@u+np.eye(n),u.T@(rr-rr.mean()))
    pred=(t[:,0] if mode=='residual' else 0)+rr.mean()+tt[:,:n]@w
    if mode=='residual':np.testing.assert_allclose(pred,controls[key],rtol=0,atol=1e-12)
    frozen.append(dict(metric=metric,mode=mode,form=key,mean=mu.tolist(),sd=sd.tolist(),offset=rr.mean(),w=w.tolist(),
        predictions=dict(zip([r['parent'] for r in te],pred.tolist()))))
 return frozen

def main():
 t0=time.perf_counter()
 old=ps.simulate
 memory={};extra={};began=utc()
 def timed(p,pulse,args,level,dt):
  h=args.history
  t=time.perf_counter()
  result,f=old(p,pulse,args,level,dt)
  tm=time.perf_counter()-t
  row=extra.setdefault(h,{})
  row[f'solve_{level}_{dt}']=tm
  if level==1 and dt==.5:
   memory[h]=f
   row['grains']=len(p['labels'])
   row['mixed_z_faces']=int(np.count_nonzero(np.diff(p['ids'],axis=2)))
  elif level==1:
   row['time_delta']=compare_pair(memory[h],f,1,1)
  else:row['mesh_delta']=compare_pair(memory[h],f,1,2)
  return result,f
 ps.simulate=timed
 buf=io.StringIO()
 with contextlib.redirect_stdout(buf):
  runpy.run_path(str(Path(ps.__file__).parent/'panel.py'),run_name='__main__')
 out=json.loads(buf.getvalue())
 if 'stage'in out:
  out.update(diagnostics=extra,started_utc=began,ended_utc=utc(),process_cpu=time.process_time(),measured_s=time.perf_counter()-t0)
  for h in 'AB':
   if 'field_errors'in out['arms'][h]:
    got=extra[h]['mesh_delta']
    for k,d in out['arms'][h]['field_errors'].items():
     for name,v in d.items(): need(got[k][name]==v,name)
     for name in d: del got[k][name]
 emit(out)
if __name__=='__main__':main()
