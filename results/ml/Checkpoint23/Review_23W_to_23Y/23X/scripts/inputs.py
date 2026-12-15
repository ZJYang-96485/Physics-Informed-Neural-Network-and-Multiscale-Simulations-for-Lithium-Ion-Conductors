from core import *
sys.path.insert(0,str(W/'scripts'))
import orientw as ow,numpy as np,pandas as pd
def tbl(n):return pd.read_csv(W/'data'/f'{n}.csv')
assert not (L/'Draw_lock.json').exists()
out=D/'inputs';out.mkdir(exist_ok=True)
prev=ow.historical()+ow.reserved()
used=set(int(i) for r in prev for i in r.get('draw','').split())
pool=set(ow.bank().index)-used;rows=[]
def add(key,group,i,s,draw,ref=None,mode=''):
 g=ow.base(i);lab=g.labels
 if draw:g.R=ow.rotations([int(i) for i in draw.split()])
 digest=g.digest()
 tags=np.bincount(lab[lab>=0],minlength=len(g.R))
 m=np.einsum('ij,ik,i->jk',g.R[:,:,2],g.R[:,:,2],tags/tags.sum())
 p=out/(key+'.npz');np.savez(p,labels=lab,R=g.R,L_um=g.L_um)
 rows.append(dict(case=key,group=group,id=i,seed=s,draw=draw,style=mode,digest=digest,nlabels=len(tags),volumes=' '.join(map(str,tags)),Mxx=m[0,0],Myy=m[1,1],Mzz=m[2,2],um=g.L_um,sha=sha(p),**(ref or {})))
c=tbl('Orientation_Replay').query("cohort=='Site5' & rule=='spectral' & ratio==8")
h=tbl('HighTexture')
assert len(c)==80 and len(h)==36
for k,(_,r) in enumerate(c.iterrows()):add(f'C{k:02}','control',int(r.id),r.seed,r.draw,dict(old_G=r.fine_G,historical=r.key),r['mode'])
for _,r in h.iterrows():
 add(f'R{int(r.seed)-30000:02}_{int(r.id)}','reserve',int(r.id),r.seed,r.draw,dict(old_G=r.fine_G,historical=r.key,old_bound=r.pulse_bound_6,old_peak=r.peak_sd_6))
 assert rows[-1]['digest']==r.digest
for i in [9430,9548,12]:add(f'N_{i}','nominal',i,-1,'')
for s in range(230810,230814):
 draw=np.random.default_rng(s).choice(sorted(pool),size=9,replace=False);pool-=set(draw)
 for i in [9430,9548,12]:
  g=ow.base(i);wt=np.bincount(g.labels[g.labels>=0],minlength=len(g.R));ix=np.argsort(-wt,kind='stable')
  ref=ow.base(9430);wts=np.bincount(ref.labels[ref.labels>=0],minlength=9);target=np.sort(wts)[::-1]/wts.sum()
  assert len(wt)>=9
  order=np.zeros(len(wt),int);fill=0*target
  for k,j in enumerate(ix):
   a=k if k<9 else np.argmax(target-fill)
   order[j]=draw[a];fill[a]+=wt[j]/wt.sum()
  add(f'F{s-230810:02}_{i}','fresh',i,s,' '.join(map(str,order)),mode='shared nine')
z=pd.DataFrame(rows);write(D/'cases.csv',z.to_csv(index=False))
save(L/'Draw_lock.json',dict(utc=stamp(),input_code=sha(__file__),cases=sha(D/'cases.csv'),fresh='230810..813 without replacement after excluding all 23W historical and reserved draws, one Site 5 bank. Shared nine assigned by descending grain volume then label. For additional U12 grains choose largest remaining volume deficit relative to V9430, break ties first. Texture weights imperfect.',prior=len(used),remaining=len(pool)))
print(z.groupby(['group','id']).size(),z.groupby('group').um.unique(),len(pool))

