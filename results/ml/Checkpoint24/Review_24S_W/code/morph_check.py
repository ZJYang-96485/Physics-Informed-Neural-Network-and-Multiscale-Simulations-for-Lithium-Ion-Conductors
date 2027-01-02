"""Per-parent geometric sections and a deliberately separate observation model."""
from common24 import *
import morphology as mo
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.transform import Rotation
from collections import Counter
ang=np.arange(3)*np.pi/3
sym=np.concatenate([Rotation.from_euler('Z',2*ang).as_matrix(),Rotation.from_rotvec(np.pi*np.c_[np.cos(ang),np.sin(ang),ang*0]).as_matrix()])
def angles(a,b):
 return np.degrees(np.arccos(np.clip((np.einsum('...ij,kji->...k',a.swapaxes(-1,-2)@b,sym).max(-1)-1)/2,-1,1)))
def quant(v):
 return np.quantile(v,[.1,.5,.9]).tolist()
def geomStats(v,rot,masks,mode):
 n=len(rot);v=v.copy()
 if mode=='mask5':
  drop=masks[np.arange(len(v))%len(masks)]
  v[~drop]=-1
 flat=v.ravel()
 nodes=np.arange(len(flat),dtype='i4').reshape(v.shape)
 edges=[];different=[]
 for dim in [1,2]:
  q=np.moveaxis(nodes,dim,0);a=q[:-1].ravel();b=q[1:].ravel()
  good=(flat[a]>=0)&(flat[b]>=0)
  a=a[good];b=b[good]
  diff=flat[a]!=flat[b]
  codes=flat[a[diff]]*n+flat[b[diff]]
  different.append(codes)
  if mode!='ideal':
   unique,inv=np.unique(codes,return_inverse=True)
   diff[diff]=angles(rot[unique//n],rot[unique%n])[inv]>5
  edges.append((a[~diff],b[~diff]))
 a,b=[np.concatenate(z)for z in zip(*edges)]
 size=len(flat)
 lab=connected_components(csr_matrix((np.ones(len(a),dtype='i1'),(a,b)),shape=(size,size)),directed=False)[1]
 take=flat>=0
 k=lab[take];idx=nodes.ravel()[take];x=idx%80;y=(idx//80)%80
 count=np.bincount(k);sel=count>=12
 def avg(z):return np.bincount(k,z)[sel]/count[sel]
 vx=avg(x*x)-avg(x)**2+1/12;vy=avg(y*y)-avg(y)**2+1/12
 l=np.hypot(vx-vy,2*(avg(x*y)-avg(x)*avg(y)))
 aspect=np.sqrt((vx+vy+l)/(vx+vy-l))
 d=.1*np.sqrt(count[sel]/np.pi)
 codes=np.concatenate(different)
 pole=rot[:,:,2]
 axial=np.degrees(np.arccos(np.clip(abs((pole[codes//n]*pole[codes%n]).sum(1)),0,1)))
 return dict(mode=mode,frac=float(take.sum()/v.size),kept=len(d),diam=quant(d),aspect=quant(aspect),
  premerge_axis_length_median_deg=np.median(axial),retained_pixels=int(count[sel].sum()))
def drawmaps(path):
 src=next((path/'results/ml/Checkpoint23').glob('23S*'))/'data/EBSD_Full_Field.npz'
 need(sha(src)=='4c7611f1407fd5dbefeb3414cd585882f5547be854ac584fb68ed3ab0fa8a967')
 phase=np.load(src,allow_pickle=False)['phase'].reshape(449,599)==1
 return np.stack([phase[i:i+80,j:j+80]for i in range(0,400,80) for j in range(0,560,80)])
def main(q,path,seeds):
 out=[];stress=[];masks=drawmaps(path)
 with np.load(q/'ebsd/site.npz')as z:
  bank=np.array([z[key]for key in sorted(k for k in z.files if k.endswith('_R'))])
 for seed in seeds:
  for nb in (4,8):
   for row in mo.study(q,seed,800,.1,.35,.45,nb):
    out.append(dict(zip(mo.COLUMNS,row,strict=True)))
  s=mo.sec.seeds(800,seed)
  rot=bank[np.random.default_rng([seed,240502]).integers(len(bank),size=800)]
  for name,w in [('uniform',np.zeros(800)),('power',mo.weights(800,seed))]:
   for phase in (-.25,.25):
    g=mo.labels(s,w,phase)
    grains=np.bincount(g[g>=0],minlength=800)
    moments=np.average(rot[:,:,2]**2,axis=0,weights=grains)
    for axis in range(3):
     modes=['ideal','merge5','mask5'] if phase<0 else ['ideal']
     for mode in modes:
      z=geomStats(np.moveaxis(g,axis,0),rot,masks,mode)
      stress.append(dict(seed=seed,model=name,normal='xyz'[axis],phase=phase,moments=moments,**z))
 emit(dict(sections=out,test=stress,bank=len(bank)))
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),list(map(int,sys.argv[3:])))
