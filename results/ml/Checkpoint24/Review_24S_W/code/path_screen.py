"""Reconstruct planned hops before touching the sampled energy profiles."""
from common24 import *
import gzip,re
from collections import defaultdict
def images(n):
 return np.array(list(itertools.product(range(-n,n+1),repeat=3)))
def features(a,b,length):
 m=a['mover_index'];n=b['mover_index']
 A=a['structure'];B=b['structure'];H=np.array(A['lattice_mat'])
 need(not A['cartesian'] and not B['cartesian'] and np.allclose(H,B['lattice_mat'],atol=1e-6,rtol=0))
 x=np.array(A['coords']);y=np.array(B['coords']);w=np.array(A['elements']);host=w!='Li'
 need(w[m]=='Li' and B['elements'][n]=='Li')
 s=np.linalg.svd(H,compute_uv=False).min()
 raw=y[n]-x[m];u=raw-np.rint(raw)
 ds=(u+images(max(1,int(np.ceil((length+.00005)/s-.5)))))@H
 l=np.linalg.norm(ds,axis=1)
 err=abs(np.linalg.norm(raw@H)-length)
 if err<5e-5:hop=raw@H;mode='explicit'
 elif abs(l.min()-length)<5e-5 and np.count_nonzero(abs(l-length)<5e-5)==1:hop=ds[l.argmin()];mode='MIC'
 else:return None,dict(mode='ambiguous_or_mismatch',raw=err,mic=abs(l.min()-length))
 if host.sum()<6:return None,dict(mode='too_few_hosts')
 # Use only initial host coordinates for both ends. Certify omitted images by singular-value bound.
 coords=x[host]-x[m]-.5*hop@np.linalg.inv(H);coords-=np.rint(coords)
 k=1
 while True:
  r=(coords[:,None,:]+images(k))@H
  d=np.linalg.norm(r,axis=2).min(1)
  ends=np.array([np.linalg.norm(r+a*hop,axis=2).min(1) for a in (-.5,.5)])
  six=np.sort(ends)[:,:6]
  near=np.argsort(d,kind='stable')[:4]
  if s*(k+.5)-.5*length>max(3.0001,six.max(),d[near].max()):break
  k+=1;need(k<=10)
 dist=np.linalg.norm(r-np.clip(r@hop/(hop@hop),-.5,.5)[...,None]*hop,axis=2)
 cs=(H@hop/np.linalg.norm(H,axis=1)/np.linalg.norm(hop))**2
 # Include the entire shell at the fourth distance in the chemical fraction to avoid ID tie-breaking.
 o=(w[host][d<=max(d[near])+1e-8]=='O').mean()
 f=np.r_[np.linalg.norm(hop),cs,abs(np.linalg.det(H))/len(x),(~host).mean(),
    *[getattr(six,j)(0) for j in ['mean','min','max']],np.sort((ends<3).sum(1)),d[near],o,dist.min()]
 return f,dict(mode=mode,raw=err,mic=abs(l.min()-length),depth=k)
def learn(groups,allforms):
 keys=sorted(groups)
 names=np.array([groups[k][0]for k in keys]);y=np.array([groups[k][1] for k in keys]);X=np.array([groups[k][3]for k in keys])
 folds=np.array_split(np.random.default_rng(240901).permutation(allforms),5)
 def train(a,b,yy):
  chemistry=[groups[k][2]for k in keys]
  cols=sorted(set().union(*(chemistry[i]for i in np.flatnonzero(a))))
  c=np.array([[v.get(j,0)for j in cols]for v in chemistry])
  def ridge(z,scale):
   mu=yy[a].mean();f=z-z[a].mean(0)
   if scale:
    sd=f[a].std(0);f/=np.where(sd<1e-12,1.,sd)
   w=np.linalg.solve(f[a].T@f[a]+np.eye(f.shape[1]),f[a].T@(yy[a]-mu))
   return mu+f[b]@w
  return np.array([np.full(b.sum(),np.median(yy[a])),np.full(b.sum(),yy[a].mean()),ridge(c,False),
                  ridge(c,True),ridge(np.c_[c,X],True)])
 models=['median','mean','composition','composition_z','path']
 p=np.zeros((len(models),len(keys)));fold=np.zeros(len(keys),int)
 def desc(b):
  d=p[:,b]-y[b];w=np.abs(d).argmax(1)
  return dict(parents=b.sum(),compositions=len(np.unique(names[b])),metrics={m:dict(mae=abs(e).mean(),bias=e.mean(),
      worst=np.array(keys)[b][j],worst_error=e[j]) for m,e,j in zip(models,d,w)})
 rec=[]
 for i,hold in enumerate(folds):
  b=np.isin(names,hold);a=~b
  need(b.any() and not set(names[a])&set(names[b]))
  p[:,b]=train(a,b,y);fold[b]=i+1
  np.testing.assert_array_equal(p[:,b],train(a,b,y+123*b))
  rec.append(desc(b))
 need(fold.min()>0)
 allrows=[dict(parent=k,fold=f,target=v,formula=c,**dict(zip(models,row)))for k,f,v,c,row in zip(keys,fold,y,names,p.T)]
 return dict(folds=rec,overall=desc(fold>0),scores=allrows)
def main(q,D):
 t=time.perf_counter()
 root=D/'results/ml'
 rg=next((root/'Checkpoint22').glob('22N*'))/'path_identity_registry.csv'
 enc=root/'Checkpoint21/IonPath_ALIGNN/encoder_requests_v1.json'
 f=q/'materials/profiles.csv.gz'
 need(sha(f)==load(Path(__file__).resolve().parents[1]/'plan.json').get('profile_sha',load(Path(__import__('screen').__file__).parents[1]/'inputs.json')['screen_sha256']['materials/profiles.csv.gz']))
 need(digest(enc.read_bytes().replace(b'\r\n',b'\n'))=='8c46217279e060222ee5ecb24105d9bc4b12631c6154a3ab8b8a4e0ee929cada')
 a=load(enc)
 need(not a['target_labels_present'])
 source={x['key']:x for x in a['structures']}
 X={};audit={};failed=[]
 for row in a['paths']:
  key=row['source_record_id']
  try:vec,z=features(source[row['initial_key']],source[row['final_key']],row['edge_length_A'])
  except ValueError as e:vec,z=None,dict(mode=str(e))
  if vec is None:failed.append(key)
  else:X[key]=vec
  audit[key]=z
 need(len(audit)==1681,'paths')
 from collections import Counter
 seconds=time.perf_counter()-t
 registry={x['source_record_id']:x for x in table(rg)}
 with gzip.open(f,'rt')as stream:rows=list(csv.DictReader(stream))
 need(len({x['trajectory_sha256'] for x in rows})==len(rows)==1681)
 data=defaultdict(list);errors=[]
 for r in rows:
  k=r['source_record_id'];h=registry[k];v=np.array(r['from_first_eV'].split(),float)
  need(k in audit and r['trajectory_sha256']==h['DFT_member_sha256'] and int(h['DFT_image_count'])==len(v))
  errors.append(abs(np.ptp(v)-float(r['target_eV'])))
  data[k.split('_',1)[0]].append(r)
 need(max(errors)<1e-6 and len(data)==867)
 groups={};excluded={};allforms=[]
 for k,rows0 in data.items():
  meta={(r['normalized_composition'],r['spacegroup_symbol'])for r in rows0};need(len(meta)==1)
  comp,sg=meta.pop();allforms.append(comp)
  if not all(z['source_record_id']in X for z in rows0):excluded[k]=comp;continue
  chem={k0:float(v)for k0,v in re.findall(r'([A-Z][a-z]?)([0-9.]+)',comp)}
  need(abs(sum(chem.values())-1)<1e-5);chem['sg_'+sg]=1.
  groups[k]=(comp,np.mean([float(z['target_eV'])for z in rows0]),chem,np.mean([X[z['source_record_id']]for z in rows0],0))
 run=learn(groups,np.unique(allforms))
 emit(dict(**run,feature_seconds=seconds,elapsed_s=time.perf_counter()-t,process_cpu=time.process_time(),
  SHA={x.name:sha(x) for x in (rg,enc,f)},features_accepted=len(X),directional=sum(x['strict_directional_barrier_qualified']=='True' for x in rows),
  maximum_span_difference_eV=max(errors),modes=Counter(x['mode']for x in audit.values()),excluded=excluded,
  failed={k:audit[k]for k in failed},mic_deviation_count=sum(v.get('mic',0)>5e-5 for v in audit.values()),max_shell=max([v.get('depth',0)for v in audit.values()])))
if __name__=='__main__': main(*map(Path,sys.argv[1:]))
