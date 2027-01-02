"""Build a co-scaled illustrative map centered on the original Site 5 replay."""
from common24 import *
import morphology as mo
def export(D):
 p=next((D/'results/ml/Checkpoint23').glob('23S*'))/'data/EBSD_Full_Field.npz'
 need(sha(p)==load(DATA/'site.json')['hashes']['EBSD_Full_Field.npz'])
 z=np.load(p);g=z['grains'][70:150,254:334].T
 q=review/'seed24Q';s=np.load(q/'ebsd/site.npz')
 need(np.array_equal(g[32:48,32:48],s['original']))
 def view(g,pol,ok):
  a=np.unique(g[ok]);labels=np.searchsorted(a,g)
  return dict(labels=np.where(ok,labels,-1),cx2=pol[a,0]**2)
 imgs=[view(g,z['orientation'][:,:,2],g!=0)]
 bank=np.stack([s[k][:,2]for k in sorted(k for k in s.files if k.endswith('_R'))])
 seed=24530100
 sites=mo.sec.seeds(800,seed)
 poles=bank[np.random.default_rng([seed,240502]).integers(len(bank),size=800)]
 for w in (np.zeros(800),mo.weights(800,seed)):
  grid=mo.labels(sites,w,-.25)[:,:,50]
  imgs.append(view(grid,poles,grid>=0))
 return dict(images=imgs,seed=seed,phase_valid=(z['phase'][70:150,254:334].T==1).astype(int))
if __name__=='__main__':emit(export(Path(sys.argv[1])))