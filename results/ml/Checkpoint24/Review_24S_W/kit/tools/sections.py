"""Read-only 24Q virtual sections and optional geometry-only seed-count pilot.
Use ordinary Python 3.10+ with NumPy and SciPy. Published 24Q files are never imported.
"""
import os
for k in ['OMP','OPENBLAS','MKL','NUMEXPR','BLIS']:
    os.environ[k+'_NUM_THREADS']='1'
import argparse, hashlib, json, csv, math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
KIT=Path(__file__).resolve().parents[1]
PITCH=0.05
def solid(x,y,z):
    return ((abs(x)<2)&(abs(y)**2.4+abs(z)**2.4<1.94**2.4)
            & np.logical_not((abs(x)<1.5)&(y>-.25)&(abs(z)<.125)))

def inputs(root):
    spec=json.loads((KIT/'inputs.json').read_text(encoding='utf8'))
    for rel,h in spec['sha256'].items():
        if hashlib.sha256((root/rel).read_bytes()).hexdigest()!=h:raise ValueError('24Q byte mismatch '+rel)
    def rows(rel):
        return list(csv.DictReader((root/rel).read_text(encoding='utf8').splitlines()))
    parents={}
    diam=[]
    for x in rows('simulation/grains.csv'):
        if int(x['placement'])!=0:continue
        parents.setdefault(int(x['parent']),[]).append([float(x['site_'+d+'_um']) for d in 'xyz'])
        diam.append(float(x['d_sphere_um']))
    assert len(parents)==8 and all(len(x)==9 for x in parents.values())
    q=rows('ebsd/stereology.csv')
    ref=np.array([[float(x[k]) for k in ('q10','q25','q50','q75','q90')] for x in q if x['domain']=='observed 2D'])
    priors=[float(x['q50']) for x in q if x['domain'].startswith('inferred')]
    assert ref.shape==(3,5) and (ref==ref[0]).all() and len(priors)==3
    return parents,np.median(diam),ref[0],priors

def seeds(n,seed):
    # Deliberately simple development control. Uniform random sites inside the same solid.
    rng=np.random.default_rng(seed)
    a=[]
    while len(a)<n:
        v=rng.uniform(-2,2,(n,3))
        a.extend(v[solid(*v.T)])
    return np.asarray(a[:n])

def label(sites,phase,x_weight=.45):
    # 80 slices at each of the three normals. Pixel centers avoid slot-wall ties.
    t=-2+PITCH*(np.arange(80)+.5+phase)
    mask=solid(*np.ix_(t,t,t))
    a=np.full(mask.shape,-1,np.int32)
    weight=np.array([x_weight,1.,1.])
    tree=cKDTree(np.asarray(sites)*weight)
    a[mask]=tree.query(t[np.argwhere(mask)]*weight,workers=1)[1]
    return a

def counts(a,axis=0,neighbors=4):
    # Connect only equal IDs in the same slice. No adjacency across parallel planes.
    # A virtual particle sits in a padded field. Its external boundary is not a scan edge.
    # Split disconnected islands before filtering on section area.
    b=np.moveaxis(a,axis,0)
    if neighbors not in (4,8):raise ValueError('4 or 8 neighbors')
    ids=np.arange(b.size,dtype=np.int32).reshape(b.shape)
    u=[];v=[]
    for du,dv in ([(1,0),(0,1)] if neighbors==4 else [(1,0),(0,1),(1,1),(1,-1)]):
        def part(k):
            return slice(max(0,-k),-k if k>0 else None)
        p=(slice(None),part(du),part(dv))
        q=(slice(None),part(-du),part(-dv))
        good=(b[p]>=0)&(b[p]==b[q])
        u.append(ids[p][good]);v.append(ids[q][good])
    i,j=np.concatenate(u),np.concatenate(v)
    g=csr_matrix((np.ones(i.size,dtype=np.uint8),(i,j)),shape=(b.size,b.size))
    _,c=connected_components(g,directed=False)
    n=np.bincount(c[b.ravel()>=0])
    n=n[n>0]
    assert n.sum()==(a>=0).sum()
    return n

def quant(n,minimum=12):
    sel=n[n>=minimum]
    d=2*PITCH*np.sqrt(sel/np.pi)
    return len(d), np.quantile(d,[.1,.25,.5,.75,.9])

def test():
    a=np.array([[[1,1,-1],[1,-1,2],[-1,1,2]],[[1,1,1],[1,1,1],[1,1,1]]])
    assert sorted(counts(a,0,4))==[1,2,3,9]
    assert sorted(counts(a,0,8))==[2,4,9]
    assert quant(np.array([1,11,12,13]))[0]==2
    assert np.isclose(quant(np.array([12]))[1][2],2*.05*math.sqrt(12/math.pi))
    assert solid(0,0,.2) and not solid(0,0,0) and not solid(0,2,0)
    assert np.all(solid(*seeds(120,42).T))

def run(root,neighbors=4,n=None,seed=240700,x_weight=.45):
    if not __debug__:raise ValueError('Disable Python optimization flags')
    test()
    p,d,obs,pr=inputs(root)
    if n is not None:
        if not 1<=n<=20000 or not 0<x_weight<=10:raise ValueError('Check site count or metric')
        p={seed:seeds(n,seed)}
    else:
        if x_weight!=.45:raise ValueError('Use the published metric on 24Q sites')
    print('model',('24Q' if n is None else 'exploratory '+str(n)+' requested sites, seed '+str(seed)), 'neighbors',neighbors,'x_weight',x_weight)
    print('24Q 3D median um %.5f | 3 EBSD conditional medians'%d,np.round(pr,5))
    print('EBSD observed 2D Q10 Q25 Q50 Q75 Q90 um',np.round(obs,5))
    byphase=[]
    for phase in (-.25,.25):
        acc=[[] for _ in range(3)];meds=[];seen=[]
        for key,s in sorted(p.items()):
            a=label(s,phase,x_weight)
            seen.append(len(np.unique(a[a>=0])))
            cc=[counts(a,i,neighbors) for i in range(3)]
            for bag,c in zip(acc,cc):bag.append(c)
            meds.append(quant(np.concatenate(cc))[1][2])
        if n is None:assert min(seen)==max(seen)==9
        print('phase %.2f px | sampled sites per parent %d to %d | within-parent medians %.5f to %.5f'%(phase,min(seen),max(seen),min(meds),max(meds)))
        arrays=[np.concatenate(g) for g in acc]
        for k,arr in zip('xyz*',arrays+[np.concatenate(arrays)]):
            m,qs=quant(arr)
            print(k,'count',m,'Q10 Q25 Q50 Q75 Q90 um',np.round(qs,5),'median / observed %.3f'%(qs[2]/obs[2]))
            if k=='*':byphase.append(qs)
    return np.array(byphase)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--review',required=True,type=Path)
    p.add_argument('--neighbors',type=int,choices=(4,8),default=4)
    p.add_argument('--trial-sites',type=int,help='Separate diagnostic on freshly sampled geometry only')
    p.add_argument('--seed',type=int,default=240700)
    p.add_argument('--x-weight',type=float,default=.45,help='Trial metric only')
    args=p.parse_args()
    run(args.review.resolve(),args.neighbors,args.trial_sites,args.seed,args.x_weight)
