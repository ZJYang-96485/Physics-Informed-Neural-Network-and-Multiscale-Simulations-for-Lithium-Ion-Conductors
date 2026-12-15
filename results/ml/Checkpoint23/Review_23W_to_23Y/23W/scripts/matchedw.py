from loading import *
from scipy.optimize import linear_sum_assignment
from scipy.ndimage import binary_dilation
from orientw import rotations,bank,historical
def clone(g):return Geometry(g.labels.copy(),g.R.copy(),g.parent,g.evidence,g.source,g.L_um)
def dx(g):
 a=g.labels
 return np.array([((np.diff(a,axis=j)!=0)&(a.take(range(7),axis=j)>=0)&(a.take(range(1,8),axis=j)>=0)).sum()/64 for j in range(3)])
def connected(a,n):return all(label(a==j)[1]==1 for j in range(n))
def swap(g,seed):
 # Opposing movements of adjacent grain patches, preserving every grain count.
 a=g.labels.copy();rng=np.random.default_rng(seed);init=dx(g);steps=0;best=init
 for _ in range(1500):
    l=int(rng.integers(len(g.R)))
    adj=(a>=0)&(a!=l)&binary_dilation(a==l)
    if not adj.any():continue
    x=tuple(rng.choice(np.argwhere(adj)));m=a[x]
    y=tuple(rng.choice(np.argwhere((a==l)&binary_dilation(a==m))))
    a[x],a[y]=l,m;h=clone(g);h.labels=a
    now=dx(h);change=(now-best)
    if change[0]>0 and change.sum()<=change[0]+.032 and label(a==m)[1]==label(a==l)[1]==1:
        best=now;steps+=1
        if best[0]-init[0]>=.125:break
    else:a[x],a[y]=m,l
 assert np.array_equal(np.sort(g.labels.ravel()),np.sort(a.ravel()))
 h=clone(g);h.labels=a
 return h
def reconstruct(g,seed):
 # Independently reseed centroids and solve a capacitated power assignment.
 rng=np.random.default_rng(seed);h=clone(g);u=g.labels>=0
 x=np.argwhere(u);ids=g.labels[u];centers=np.stack([x[ids==j].mean(0) for j in range(len(g.R))])
 for j in range(80):
    c=centers+rng.normal(size=centers.shape)*.38
    dist=np.sum((x[:,None,:]-c[None,:,:])**2,axis=2)
    ix,cols=linear_sum_assignment(dist[:,ids]);h.labels[u]=ids[cols]
    if connected(h.labels,len(g.R)):return h
 raise ValueError(seed)
def summary(g,h):
 def moments(g):
    u=g.labels[g.labels>=0];w=np.bincount(u);d=np.cbrt(6*w/np.pi)*.5
    D=g.tensors(np.diag([1.,1.,.125]))[u].mean(0)
    return d.mean(),d.std()/d.mean(),D
 l,c,D0=moments(g);r,k,D1=moments(h)
 return dict(dx=dx(h)[0]-dx(g)[0],darea=dx(h).sum()-dx(g).sum(),dsize=r/l-1,dcv=k-c,dfast=D1[0,0]-D0[0,0],dtensor=np.linalg.norm(D1-D0),changed=(g.labels!=h.labels).mean(),same_support=np.array_equal(g.labels>=0,h.labels>=0))
def qualifies(d):
 return d['same_support'] and abs(d['dsize'])<=.05 and abs(d['dcv'])<=.08 and abs(d['dfast'])<=.025 and d['dx']>=.12
def siblings(i,allfast=True):
 a,_=design(i,shape='axial',texture='aligned',crack=0);b,_=design(i,shape='radial',texture='aligned',crack=0)
 a.L_um=b.L_um=4.;a.parent=b.parent='W'+str(i)
 if allfast:
    rng=np.random.default_rng(i+8000)
    a.R=frame(np.eye(3)[rng.integers(1,3,len(a.R))],rng.uniform(0,2*np.pi,len(a.R)))
 b.R=a.R.copy()
 return a,b
def control(a,seed):
 rng=np.random.default_rng(seed);x=np.argwhere(a.labels>=0);u=x[rng.choice(len(x),19,replace=False)]
 for k in range(120):
    v=((x[:,None,:]-u[None,:,:])**2).sum(2);h=clone(a);h.labels[tuple(x.T)]=v.argmin(1)
    if connected(h.labels,19):
        c=rng.integers(1,3,19);c[rng.integers(19)]=0;h.R=frame(np.eye(3)[c],rng.uniform(0,2*np.pi,19));return h
    u=x[rng.choice(len(x),19,replace=False)]
 raise ValueError(seed)
def construct():
 t=timer();matched=[];out=[]
 def add(tag,group,rep,i,g,original=None):
    path=F/'parents';path.mkdir(exist_ok=True)
    np.savez_compressed(path/(tag+'.npz'),labels=g.labels,R=g.R)
    out.append(dict(tag=tag,group=group,rep=rep,id=i,gbx=dx(g)[0],boundary=dx(g).sum(),vol=(g.labels>=0).mean(),grains=len(g.R),digest=g.digest(),source=g.source,parent=g.parent))
    if original is not None:matched.append(dict(tag=tag,**summary(original,g),qualified=qualifies(summary(original,g))))
 for i in [9430,9548,12]:
    g=base(i)
    for j in range(6):
        for group,h in [('rebuild',reconstruct(g,42000+j)),('swap',swap(g,42100+j))]:
            add(f'{group}_{j}_{i}',group,j,i,h,g)
 j=0;used=set();prior=set(int(v) for r in historical() for v in r.get('draw','').split())
 prior.update(int(v) for l in df('Reserved_Frames').draw for v in l.split())
 frames=np.array(sorted(set(bank().index)-prior));np.random.default_rng(44309).shuffle(frames)
 for i in range(45000,49000):
    a,b=siblings(i)
    if len(a.R)!=9 or a.labels.size-(a.labels>=0).sum()<106:continue
    ab=(a.labels>=0).tobytes()
    if ab in used or not qualifies(summary(a,b)):continue
    used.add(ab);c=control(a,i+1)
    for ix,h in [(9430,a),(9548,b),(12,c)]:
        add(f'fresh_{j}_{ix}','fresh',j,ix,h,a if ix==9548 else None)
        z=clone(h);ids=frames[28*j+(9 if ix==12 else 0):28*j+(28 if ix==12 else 9)]
        z.R=rotations(ids.tolist());z.source='Site5 '+','.join(map(str,ids))
        add(f'bank_{j}_{ix}','bank',j,ix,z)
    j+=1
    if j==12:break
 assert j==12
 tab('Parents_W',out);tab('Matching',matched)
 done('Parent_Build',t,n=len(out))
def job(x):
 row,beta=x;i=int(row['id']);a=read(F/'parents'/(row['tag']+'.npz'))
 g=Geometry(a['labels'],a['R'],row['parent'],'A',row['source'],4.)
 p=params(beta=beta,rule='spectral' if row['group']=='bank' else 'legacy')
 return stages('Matched',dict(key=row['tag']+'_'+str(beta),group=row['group'],rep=row['rep']),g,p,i,range(4),True)
if __name__=='__main__':
 if 'build' in sys.argv:construct()
 else:
    jobs=[(r,b) for b in [.06,.01,.18] for r in df('Parents_W').to_dict('records')]
    batch('Matched',job,jobs,2)
