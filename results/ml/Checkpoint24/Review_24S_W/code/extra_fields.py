"""Independent signed-field study. One isolated case, compact reductions only."""
from common24 import *
from worker24 import ps,compare_pair,avg,EVENTS
from types import SimpleNamespace
def zones(g):
 out={}
 for i in range(3):
  diff=np.diff(g,axis=i)!=0
  m=np.zeros(g.shape,bool)
  a=np.moveaxis(m,i,0);d=np.moveaxis(diff,i,0)
  a[1:]|=d;a[:-1]|=d
  out['gb'+'xyz'[i]]=m
 out['gb']=np.logical_or.reduce(list(out.values()))
 out['reacting']=np.indices(g.shape)[0]==len(g)-1
 out['interior']=~(out['gb']|out['reacting'])
 out['caps']=np.isin(np.indices(g.shape)[2],[0,g.shape[2]-1])
 return out
def local(x,y,i,j,g):
 out={}
 for e in ('240','242'):
  acc={}
  def project(z,k):return np.stack([avg(t,k) for t in np.moveaxis(z[e][...,1:],-1,0)],-1)
  l,r=project(x,i),project(y,j)
  sq=(l-r)**2
  for key,m in zones(g).items():
   if not m.any():continue
   acc[key]=dict(n=m.sum(),err=np.sqrt(sq[m].mean(0)),Jz_sign_opposite=(l[m,2]*r[m,2]<0).mean(),
       share_z=sq[m,2].sum()/max(1e-80,sq[...,2].sum()),share=sq[m].sum()/max(1e-80,sq.sum()))
  out[e]=acc
 return out

def job(q,name,h,ext=False):
 t=time.perf_counter()
 eb=ps.pin_solver(q)
 sys.path.insert(0,str(eb))
 import pulse
 a=SimpleNamespace(kind='site',q=q,window='original',port='right',history=h,mode='full',ratio=8,d0=4e-15,contact_nm=48,phase=-.25,seed=None)
 if name in ('original','near','balanced','triple'):a.window=name
 elif name.startswith('P'):
  a.kind='power';a.seed=int(name[1:-1]);a.phase=.25 if name[-1]=='p' else -.25
 elif name in ('iso','iso240','perfect','iso0'):a.ratio=1
 elif name=='half':a.d0=2e-15;a.contact_nm=24
 elif name=='double':a.d0=8e-15;a.contact_nm=96
 elif name in ('nearest','diag'):a.mode=name
 elif name not in ('gb240','permute','rotate','deep','deep3d','mirror','thin'):raise ValueError(name)
 if name in ('gb240','iso240'):a.contact_nm=240
 if name in ('perfect','iso0'):a.contact_nm=0
 if name in ('deep3d','mirror'):a.kind='power';a.seed=240700
 p=ps.specimen(a,eb)
 if name in ('rotate','permute','deep','thin','mirror','deep3d'):
  a.kind='control'
  if name=='rotate':
   p.update(ids=p['ids'][::-1,::-1,:],axes=p['axes']*[-1,-1,1]);a.port='left'
  if name=='permute':p.update(axes=np.roll(p['axes'],1,0))
  if name in ('thin','deep'):p.update(ids=np.repeat(p['ids'][:,:,:1],4 if name=='deep' else 1,axis=2))
  if name=='mirror':
   p.update(ids=p['ids'][:,:,::-1],axes=p['axes']*[1,1,-1])
  if name=='deep3d':p.update(ids=np.repeat(p['ids'],2,axis=2))
  p['grain']=p['ids'][:,:,0]
 g=p['ids']
 keep=h=='A' and name in ('original','P240700m') and not ext
 out=dict(case=name,h=h,params={k:v for k,v in vars(a).items()if k!='q'},shape=g.shape,grain_ids=p['labels'],axes=p['axes'],
  fingerprint=digest(g.astype('<i4').tobytes()+p['axes'].astype('<f8').tobytes()),runs={},changes={},regions={},start=utc())
 if keep:out['ids']=g
 mem={}
 for l,dt,key in ([(1,.5,'base'),(2,.5,'fine'),(1,.25,'half')] if not ext else [(2,.5,'fine'),(2,.25,'fineHalf'),(3,.5,'third')]):
  old=pulse.run
  def capture(*args,**kw):
   ans=old(*args,trace=keep and key=='base',**kw)
   if keep and key=='base':out['history_s_mA_uV']=ans[-1]
   return ans
  pulse.run=capture
  try:z,f=ps.simulate(p,pulse,a,l,dt)
  finally:pulse.run=old
  aa=z['audit']
  need(abs(aa['volume_um3']-g.size*.05**3)<1e-12 and abs(aa['area_um2']-g[0].size*.05**2)<1e-12)
  for e,row in z['events'].items():
   need(abs(row['mean_X']-(pulse.X-.1425/(pulse.va*pulse.F*pulse.C)))<1e-10,'dose')
   need(abs(row['current_A']-(.0005 if e=='240' else 0)*aa['volume_um3']*1e-18/pulse.va)<1e-23,'integral')
  if keep and key in ('base','fine'):
   out['view_'+key]={e:f[e]for e in ('240','242')}
  out['runs'][key]=z
  mem[key]=f
 for label,k1,k2,i,j in ([('mesh','base','fine',1,2),('step','base','half',1,1)] if not ext else [('mesh23','fine','third',2,3),('step2','fine','fineHalf',2,2)]):
  out['changes'][label]=compare_pair(mem[k1],mem[k2],i,j)
  if i!=j and a.port=='right':out['regions'][label]=local(mem[k1],mem[k2],i,j,g)
 if name in ('rotate','mirror'):
  other=load(DATA/('case_'+('original' if name=='rotate' else 'P240700m')+h+'.json'))
  for k in ('base','fine'):
   z={}
   for e,v in other['view_'+k].items():
    f=mem[k][e]
    b=f[::-1,::-1,:]*[1,-1,-1,1] if name=='rotate' else f[:,:,::-1]*[1,1,1,-1]
    z[e]=np.max(abs(b-v),axis=(0,1,2))
   out[k+'_covariance']=z
 out.update(cpu_s=time.process_time(),elapsed_s=time.perf_counter()-t)
 return out
if __name__=='__main__':emit(job(Path(sys.argv[1]),sys.argv[2],sys.argv[3],len(sys.argv)>4))
