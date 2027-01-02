"""Independent endpoint and parent-section controls. Does not re-fit anything."""
from common24 import *
import morphology as mo
from path_screen import features
def provenance(D,q):
 f=D/'results/ml/Checkpoint21/IonPath_ALIGNN/encoder_requests_v1.json'
 fp=next((D/'results/ml/Checkpoint22').glob('22P*'))/'data/dft_endpoint_descriptors.csv'
 backup={r['source_record_id']:r for r in table(fp)}
 p=load(f);s={r['key']:r for r in p['structures']}
 need(len(p['paths'])==1681 and len(s)==len(p['structures'])==3362 and len(backup)==1681)
 same=[];bad=[];diff=[];long=[];host=[];V=[]
 for z in p['paths']:
  k=z['source_record_id']
  need(z['initial_key']==k+':initial' and z['final_key']==k+':final')
  a,b=[s[z[key+'_key']] for key in ('initial','final')]
  i,j=[n['mover_index']for n in (a,b)]
  A,B=a['structure'],b['structure']
  need(np.array_equal(np.delete(A['elements'],i),np.delete(B['elements'],j)))
  df=np.delete(A['coords'],i,0)-np.delete(B['coords'],j,0)
  host.append(np.max(np.linalg.norm((df-np.rint(df))@A['lattice_mat'],axis=1)))
  if host[-1]>1e-5:bad.append(k)
  same.append(i==j)
  v,test=features(a,b,z['edge_length_A']);row=backup[k]
  if test['mic']>5e-5:long.append(k)
  diff.append([test['raw'],abs(abs(v[0]-float(row['hop_A']))-test['mic']),abs(v[4]-float(row['volume_per_atom_A3'])),
    abs(v[12]-float(row['min_neighbor_1_A'])),abs(v[24]-float(row['coordination_min_3A']))])
  V.append(v)
 d=np.array(diff)
 parents=set(k.split('_')[0]for k in long)
 sub=[abs(z['target']-z['path'])for z in load(DATA/'dft.json')['scores'] if z['parent'] not in parents]
 return dict(count=len(s),same_mover_index=sum(same),nonzero_host_shift=bad,max_host_shift_A=max(host),endpoint22P_sha=sha(fp),
  nonsimple=long,nonMIC_parents=len(parents),path_mae_remaining_fixed=np.mean(sub),feature_max_difference=d.max(0),
  n_diff_gt1e_5=(d>1e-5).sum(0),feature_order='raw length, MIC adjustment, volume, min neighbor, min count',width=len(V[0]))
def geometry(q):
 historic=mo.sec.inputs(q)[0];rows=[]
 for seed,sites in historic.items():
  for phase in (-.25,.25):
   g=mo.sec.label(sites,phase)
   pair,area=mo.contacts(g,9)
   for n in (4,8):
    a=[mo.sec.counts(g,i,n) for i in range(3)]
    for norm,c in zip(('x','y','z','pooled'),a+[np.concatenate(a)]):
     cnt,val=mo.sec.quant(c)
     rows.append(dict(parent=seed,phase=phase,normal=norm,neighbors=n,volume_um3=(g>=0).sum()*.05**3,
          used=len(np.unique(g[g>=0])),pairs=pair,interface_um2=area,n=cnt,quantiles=val))
 return rows
def sizes():
 r=[];stress=[]
 for p in sorted(DATA.glob('morph*.json')):
  d=load(p);r+=d['sections'];stress+=d['test']
 target=load(DATA/'site.json')['primary']['diameter_um'];lines=[];brief=[]
 for k,seeds in [('train',range(24530000,24530008)),('blind',range(24530100,24530108)),('shift',range(24530200,24530208))]:
  for model in ('power','uniform'):
   for nb in (4,8):
    for norm in ('x','y','z','pooled'):
     ok=[];zz=[]
     for seed in seeds:
      sub=[a for a in r if a['model']==model and a['normal']==norm and a['neighbors']==nb and a['seed']==seed]
      need(len(sub)==2)
      vals=[[a['q'+t+'_um']for t in ['10','50','90']]for a in sub];err=100*(np.array(vals)/target-1)
      ok.append(np.all(abs(err)<=[15,10,15]))
      zz+=sub
      lines.append(dict(group=k,seed=seed,model=model,neighbors=nb,axis=norm,both=ok[-1],max_q50_abs_pct=max(abs(err[:,1]))))
     brief.append(dict(group=k,model=model,neighbors=nb,axis=norm,both=sum(ok),
          **{col:np.median([z[col]for z in zz])for col in ('q10_um','q50_um','q90_um','delta_q50_pct','used_sites','contact_pairs','gb_grid_um2')}))
 return dict(placements=csvout(r),passing=csvout(lines),summary=csvout(brief))
if __name__=='__main__':
 d,q=map(Path,sys.argv[1:])
 emit(dict(old=geometry(q),dft=provenance(d,q),**sizes()))
