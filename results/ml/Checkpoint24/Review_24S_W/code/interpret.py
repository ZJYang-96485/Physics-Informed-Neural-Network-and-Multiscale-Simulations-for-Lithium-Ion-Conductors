"""Post-score diagnosis only, including support checks and region definitions."""
from reduce import *
R=review/'receipts'
def placement():
 out=[]
 for p in ('240700','24530000','24530001'):
  for phase in 'mp':
   if p!='240700' and phase=='m':
    pair=list(rp.read(R,p+'_fine.rcpt')['arms'].values())
    for v in pair:v['base']=v['coarse']
   else:pair=[load(DATA/('case_P'+p+phase+k+'.json'))['runs']for k in 'AB']
   x,y=pair
   for key in panel.METRICS:
    a,b=[[panel.endpoint(v[j],key)for j in ('base','fine','half')]for v in (x,y)]
    u=sum(abs(z[1]-z[0])+abs(z[0]-z[2])for z in (a,b))
    d=a[1]-b[1]
    out.append(dict(parent=p,phase=phase,metric=key,difference=d,allowance=u,eligible=abs(d)>u))
 return out
def stress():
 out=[]
 for model in ('power','uniform'):
  a=[r for j in '01'for r in load(DATA/('morph_blind'+j+'.json'))['test']if r['model']==model and r['phase']<0]
  for mode in ('ideal','merge5','mask5'):
   b=[x for x in a if x['mode']==mode]
   need(len(b)==24)
   out.append(dict(model=model,mode=mode,axes=len(b),grain_c2=np.mean([x['moments']for x in b],axis=0),
     aspect_d50_polegap_fraction=np.median([[x['aspect'][1],x['diam'][1],x['premerge_axis_length_median_deg'],x['frac']]for x in b],axis=0)))
 return out
def decomposition():
 x=table(review/'tables/ml_rows.csv')
 result=[]
 for z in rp.read(R,'additional.rcpt')['models']:
  if z['form']!='geometry_ridge'or z['mode']!='residual':continue
  for r in x:
   if r['split']=='train'or z['metric']!=r['metric']:continue
   u=np.array([float(r[k])for k in ('coarse','d50_um','d90_um','c2')])
   scaled=(u-z['mean'])/z['sd']
   contributions=scaled*z['w']
   pred=u[0]+z['offset']+contributions.sum()
   need(abs(pred-z['predictions'][r['parent']])<1e-12)
   result.append(dict(parent=r['parent'],metric=z['metric'],context=r['context'],offset=z['offset'],
       standardized=scaled,contributions=contributions))
 return result
def local():
 out=[]
 a=table(review/'tables/post_local.csv')
 for e in ('240','242'):
  r=[x for x in a if x['event']==e]
  out.append(dict(event=e,n=len(r),median_gb_volume=np.median([float(x['gb'])/float(x['cells'])for x in r]),
   median_gb_zshare=np.median([float(x['gb_zshare'])for x in r]),median_skin_zshare=np.median([float(x['skin_zshare'])for x in r])))
 return out
if __name__=='__main__':emit(dict(placement=placement(),morphology=stress(),contributions=decomposition(),regions=local()))