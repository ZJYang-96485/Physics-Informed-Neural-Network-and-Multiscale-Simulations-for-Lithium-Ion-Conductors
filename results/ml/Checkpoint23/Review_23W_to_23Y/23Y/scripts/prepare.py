"""Generate paired orientations and fixed-pitch family tests. No transport outcomes read."""
from core import *
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
from scipy import ndimage as nd
import pandas as pd,numpy as np
kit=X/'23Y_Study_Kit'
def manifest():
 z=pd.concat([pd.read_csv(kit/f'{p}_cases.csv',dtype=str,keep_default_na=False) for p in ['orientation','size']])
 assert z.case_id.nunique()==len(z)==657
 z['key']=[r.block+'_'+(r.box_um+'_' if r.block[0]=='S' else '')+r.design_template for r in z.itertuples()]
 z['box_um']=z.box_um.astype(int)
 z['beta']=z.rn_level.map({'reference':.06,'one_third':.02,'triple':.18,'three':.18,'three_times':.18})*4/z.box_um
 assert z.beta.notna().all(),z.rn_level.unique()
 z['bi']=z.box_um/4;z['tau']=.003*4/z.box_um
 return z
def rot(a):
 # axial frame deviation from sample normal, partial geodesic interpolation
 u=a[:,:,2].copy();u*=np.where(u[:,2:3]<0,-1,1)
 axis=np.cross([0.,0.,1.],u);l=np.linalg.norm(axis,axis=1)
 return Rotation.from_rotvec(axis*(.4*np.arctan2(l,u[:,2])/np.maximum(l,1e-14))[:,None]).as_matrix()
def digest(a,r):
 return hashlib.sha256(a.astype('<i4').tobytes()+np.round(r,10).astype('<f8').tobytes()).hexdigest()
ids={'V9430':9430,'V9548':9548,'U12':12}
def template(name):
 with np.load(OLD/f'data/inputs/N_{ids[name]}.npz') as p:return p['labels'],p['R']
def family(r):
 # 250 nm master voxel. Nested 125 and 62.5 nm representations exactly preserve the geometry.
 Lg=int(r.box_um);n=4*Lg;g=np.random.default_rng(int(r.geometry_seed));name=r.design_template
 y=(np.arange(n)+.5)/n-.5
 x=np.stack(np.meshgrid(y,y,y,indexing='ij'),axis=-1)
 # rounded prism with caps and a single connected blind slot from the +y side
 m=(abs(x[...,1])**2.4+abs(x[...,2])**2.4<.485**2.4)
 width=n//16;off=int(g.integers(-n//8,n//8))
 slot=m&(x[...,1]>-.0625)&(np.abs(x[...,0])<.375)
 slot&=(np.arange(n)>=n//2+off)&(np.arange(n)<n//2+off+width)
 m[slot]=False
 assert nd.label(m)[1]==1 and nd.label(slot)[1]==1
 target=(9 if name!='U12' else 19)*(Lg//4)**3
 pts=x[m]*Lg;centers=pts[g.choice(len(pts),target,replace=False)]+g.uniform(-.09,.09,(target,3))
 if name=='V9430':
  stretch=[.45,1,1];idx=cKDTree(centers*stretch).query(pts*stretch)[1]
 elif name=='V9548':
  # local radial metric at the nearest nucleus, extending along radius
  v=centers/np.linalg.norm(centers,axis=1)[:,None];idx=[]
  for part in np.array_split(pts,1+len(pts)//5000):
   near=cKDTree(centers).query(part,k=min(48,target))[1]
   d=part[:,None,:]-centers[near];dist=(d*d).sum(2)-.75*(d*v[near]).sum(2)**2
   idx.extend(near[np.arange(len(part)),dist.argmin(1)])
  idx=np.asarray(idx)
 else:idx=cKDTree(centers).query(pts)[1]
 # Connected components are explicit separate crystallites (adjacent voxels share a face).
 from skimage.measure import label
 a=np.zeros(m.shape,'int32');a[m]=idx+1;a=label(a,connectivity=1)-1
 # absorb isolated one-voxel islands by largest number of face contacts, deterministic tie
 for j in np.where(np.bincount(a[m])==1)[0]:
  q=np.argwhere(a==j)[0];nb=q+np.vstack([np.eye(3,dtype=int),-np.eye(3,dtype=int)])
  b=a[tuple(nb[((nb>=0)&(nb<n)).all(1)].T)];b=b[b>=0]
  if len(b):a[tuple(q)]=np.bincount(b).argmax()
 a[m]=np.unique(a[m],return_inverse=True)[1].ravel()
 lab,T=template(name)
 # probability of slow-axis category by grain count in archived template, fixed across size.
 rng=np.random.default_rng(int(r.orientation_seed));p=np.arange(a.max()+1)
 axes=np.argmax(abs(T[:,:,2]),1);prob=np.bincount(axes,minlength=3)/len(T)
 pick=np.searchsorted(np.cumsum(prob), (rng.permutation(len(p))+.5)/len(p))
 frames=np.array([np.roll(np.eye(3),int(j)-2,axis=0) for j in pick])
 return a,frames,slot,pick
def prepare():
 assert not (K/'input.json').exists()
 z=manifest();check=read(K/'seedscan.json');assert check['code']==1 and not check['stderr']
 assert set(check['seeds'])==set(z.orientation_seed)|(set(z.geometry_seed)-{''})
 b=V/'sources/EBSD_Grain_Parameter_Database.csv'
 bank=pd.read_csv(b).query('not edge_truncated').set_index('grain')
 prior=[V/'data/Site5_Assignment.csv',W/'data/Reserved_Frames.csv',OLD/'data/cases.csv']
 used=set(int(i) for p in prior for v in pd.read_csv(p).draw.dropna() for i in v.split())
 pool=set(bank.index)-used;assert len(pool)==698
 save(K/'exclusions.json',dict(previous=sorted(used),sources={str(p.relative_to(ROOT)):sha(p) for p in prior+[b]},bank_size=len(bank)))
 prev=set()
 for p in (OLD/'data/inputs').glob('*.npz'):
  with np.load(p) as q:prev.add(digest(q['labels'],q['R']))
 for p in ('N_9430','N_9548','N_12','F03_9548','F03_12','R06_12'):
  shutil.copyfile(OLD/f'data/inputs/{p}.npz',D/f'inputs/{p}.npz')
 specs=[];assignments=[]
 for block,group in z.groupby('block',sort=True):
  if block[0]=='O':
   draw=np.random.default_rng(int(group.orientation_seed.iloc[0])).choice(sorted(pool),9,replace=False);pool-=set(draw)
   frames=bank.loc[draw,[f'R{j}{k}' for j in range(3) for k in range(3)]].values.reshape(-1,3,3)
   Q=rot(frames);a0,_=template('V9430');weights=np.sort(np.bincount(a0[a0>=0]))[::-1];target=weights/weights.sum()
  for r in group.drop_duplicates('key').itertuples():
   if block[0]=='O':
    a,T=template(r.design_template);slot=np.zeros_like(a,bool);wt=np.bincount(a[a>=0]);tags=np.empty(len(wt),int);fill=np.zeros(9)
    for k,j in enumerate(np.argsort(-wt,kind='stable')):
     b=k if k<9 else np.argmax(target-fill)
     tags[j]=b;fill[b]+=wt[j]/wt.sum()
    U=Q[tags]@T;origin=draw[tags]
   else:a,U,slot,origin=family(r)
   assert np.max(abs(U@U.transpose(0,2,1)-np.eye(3)))<1e-8 and min(np.linalg.det(U))>.99999
   h=digest(a,U)
   if h in prev:
    save(K/'collision.json',dict(key=r.key,digest=h));raise ValueError('collision')
   prev.add(h);p=D/f'inputs/{r.key}.npz'
   np.savez(p,labels=a,R=U,L_um=r.box_um,slot=slot)
   m=a>=0;g=np.bincount(a[m]);dx=r.box_um/len(a)
   M=np.einsum('ij,ik,i->jk',U[:,:,2],U[:,:,2],g/g.sum())
   edges=[0,0,0];internal=0;area=0
   for i in range(3):
    x,y=np.moveaxis(a,i,0)[:-1],np.moveaxis(a,i,0)[1:];edges[i]=((x>=0)&(y>=0)&(x!=y)).sum()*dx**2
    area+=np.abs(np.diff(m.astype(int),axis=i,prepend=0,append=0)).sum()*dx**2
    internal+=(np.diff(np.moveaxis(slot,i,0).astype(int),axis=0).astype(bool)&((x>=0)|(y>=0))).sum()*dx**2
   # Euclidean nearest void-centre distances on the master geometry
   dist=nd.distance_transform_edt(np.pad(m,1))[1:-1,1:-1,1:-1][m]*dx
   seal=nd.distance_transform_edt(np.pad(m|slot,1))[1:-1,1:-1,1:-1][m]*dx
   sizes=(6/np.pi*g)**(1/3)*dx
   for i,n in enumerate(g):assignments.append(dict(key=r.key,grain=i,frame_or_axis=origin[i],nvox=n,um3=n*dx**3,diam_um=sizes[i],cx=U[i,0,2],cy=U[i,1,2],cz=U[i,2,2]))
   specs.append(dict(key=r.key,block=block,design=r.design_template,L=r.box_um,n=len(a),ng=len(g),solid=m.mean(),area_um2=area,internal_um2=internal,gbx=edges[0],gby=edges[1],gbz=edges[2],nearest_p95_um=np.quantile(dist,.95),sealed_p95_um=np.quantile(seal,.95),dmean=sizes.mean(),dstd=sizes.std(),d50=np.median(sizes),Mxx=M[0,0],Myy=M[1,1],Mzz=M[2,2],fast=1-.875*M[0,0],digest=h,sha=sha(p)))
 for name,q in [('input_parameters',pd.DataFrame(specs)),('assignment',pd.DataFrame(assignments)),('loads',z)]:q.to_csv(D/f'{name}.csv',index=False)
 files=list(kit.glob('*'))+list((D/'inputs').glob('*'))+[D/f'{n}.csv' for n in ['input_parameters','assignment','loads']]+[K/'seedscan.json',K/'exclusions.json',S/'prepare.py',K/'protocol.md']
 save(K/'input.json',dict(utc=stamp(),hashes={p.relative_to(X).as_posix():sha(p) for p in files},remaining=len(pool),independent_measured_specimens=1))
 print(len(specs),len(z),len(pool))
if __name__=='__main__':prepare()
