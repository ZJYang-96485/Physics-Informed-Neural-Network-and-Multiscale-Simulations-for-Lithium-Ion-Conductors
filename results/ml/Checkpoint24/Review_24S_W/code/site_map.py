from common24 import *
from morph_check import angles,sym,quant
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.transform import Rotation
def native(archive,q):
 s=next((archive/'results/ml/Checkpoint23').glob('23S*'))
 files=load(q/'ebsd/sources.json')['source_sha256']
 for file,v in files.items():need(sha(archive/file)==v,file)
 meta=load(s/'sources/Site5_Orientation_Provenance.json')
 rf=next(s.parent.glob('23C*'))/'data/EBSD_Site5_Registration.json'
 need(sha(rf)==meta['registration_sha256'])
 reg=load(rf);dx,dy=reg['xy_step_um'];shape=tuple(reg['shape_native'])
 need(shape==(449,599) and np.allclose([dy,dx],[.05,.05]) and reg['same_site_registration_supported'])
 with np.load(s/'sources/Site5_Native_Orientation_Channels.npz')as src:
  e,phase,mad=src['Euler'],src['Phase'],np.degrees(src['MAD'].astype(float))
 active=(phase==1)&np.isfinite(e).all(1)
 rot=Rotation.from_euler('ZXZ',np.nan_to_num(e)).as_matrix()
 grid=np.arange(len(e)).reshape(shape)
 def edges(y,x):
  def shift(t):return slice(max(0,-t),-t if t>0 else None)
  i=grid[shift(y),shift(x)].ravel();j=grid[shift(-y),shift(-x)].ravel()
  ok=active[i]&active[j];i,j=i[ok],j[ok]
  return i,j,angles(rot[i],rot[j])
 E=[edges(*pair) for pair in [(1,0),(0,1),(1,1),(1,-1)]]
 report=[]
 with np.load(s/'data/EBSD_Full_Field.npz')as z:
  old=z['grains'];ave=z['orientation']
 for nb,mad1,cut in [(4,b,h)for b in (False,True)for h in (3,5,10)]+[(8,False,5)]:
  live=active&(mad<=1) if mad1 else active
  pair=[]
  for i,j,phi in E[:nb//2]:
   v=live[i]&live[j]&(phi<=cut)
   pair.append([i[v],j[v]])
  i,j=map(np.concatenate,zip(*pair))
  lab=connected_components(coo_matrix((np.ones(len(i),dtype=bool),(i,j)),shape=(len(e),len(e))),directed=False)[1]+1
  lab[~live]=0
  count=np.bincount(lab)
  lab=lab.reshape(shape)
  keep=count>=12;keep[0]=False
  lab=np.where(keep[lab],lab,0)
  inside=keep.copy();inside[np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]]=False
  retained=np.flatnonzero(keep);inner=np.flatnonzero(inside)
  v=lab.ravel()
  pos=np.argsort(v,kind='stable')
  ends=np.r_[0,np.bincount(v).cumsum()]
  ar=[];R=np.zeros((len(keep),3,3))
  for g in retained:
   qid=pos[ends[g]:ends[g+1]]
   pts=rot[qid];ref=pts[np.argmin(mad[qid])]
   k=np.einsum('nij,kji->nk',ref.T@pts,sym).argmax(1)
   u,_,vt=np.linalg.svd((pts@sym[k]).mean(0));u[:,-1]*=np.linalg.det(u@vt)
   R[g]=u@vt
   if inside[g]:
    yy,xx=np.unravel_index(qid,shape)
    xy=np.c_[(xx+.5)*dx,(yy+.5)*dy]
    eig=np.linalg.eigvalsh(np.cov(xy,rowvar=False,bias=True)+np.diag([dx*dx,dy*dy])/12)
    ar.append(math.sqrt(eig[1]/eig[0]))
  pairs=[]
  for i,j,_ in E[:2]:
   a,b=v[i],v[j];ok=(a!=b)&(a>0)&(b>0)
   pairs.append(np.sort(np.c_[a[ok],b[ok]],axis=1))
  uu,n=np.unique(np.concatenate(pairs),axis=0,return_counts=True);a,b=uu.T
  phi=angles(R[a],R[b])
  axial=np.degrees(np.arccos(np.clip(abs((R[a,:,2]*R[b,:,2]).sum(1)),0,1)))
  degree=np.bincount(uu.ravel(),minlength=len(keep))[inner]
  item=dict(neighbors=nb,mad_filter=mad1,threshold=cut,indexed=int(live.sum()),grains=len(retained),interior=len(inner),
    retained_pixels=int(count[keep].sum()),diameter_um=quant(2*np.sqrt(count[inside]*dx*dy/np.pi)),
    aspect=quant(ar),contacts=len(uu),contact_length_um=n.sum()*dx,contact_degree=quant(degree),
    isolated=int((degree==0).sum()),c2_xyz=(R[inside,:,2]**2).mean(0),disorientation_deg=quant(phi),
    pole_gap_deg=quant(axial),low15_contact_fraction=n[phi<15].sum()/n.sum())
  if (nb,mad1,cut)==(4,False,5):
   item['label_mismatch']=int((lab!=old).sum())
   item['max_rotation_error']=float(abs(R[retained]-ave[retained]).max())
   need(item['label_mismatch']==0 and len(inner)==1605 and len(uu)==1463,'registration mismatch')
  report.append(item)
 return dict(pitch_xy_um=[dx,dy],shape_yx=shape,specimen=meta['specimen'],hashes={Path(k).name:v for k,v in files.items()},
  registration=sha(rf),primary=report[1],variants=report)
if __name__=='__main__':emit(native(Path(sys.argv[1]),Path(sys.argv[2])))
