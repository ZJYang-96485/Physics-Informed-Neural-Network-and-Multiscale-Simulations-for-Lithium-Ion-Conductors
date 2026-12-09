"""Generate exact voxel-capacity grain mosaics and strictly matched orientation assignments."""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import numpy as np
from scipy.ndimage import label
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
from scipy.sparse import csgraph

ROOT=Path(__file__).resolve().parents[1]

@dataclass
class Geometry:
    labels: np.ndarray
    centers: np.ndarray
    counts: np.ndarray
    adjacency: np.ndarray
    dimensions: tuple

    @classmethod
    def build(cls,raw):
        valid=np.asarray(raw)>=0
        n,inv=np.unique(raw[valid],return_inverse=True)
        g=np.full(valid.shape,-1,dtype=np.int16)
        g[valid]=inv
        xyz=(np.argwhere(valid)+.5)/np.array(g.shape)
        counts=np.bincount(inv)
        centers=np.stack([np.bincount(inv,weights=p)/counts for p in xyz.T],axis=1)
        adj=np.zeros((len(n),len(n)),bool)
        for a in range(g.ndim):
            l=np.swapaxes(g,0,a)
            q,r=l[:-1],l[1:]
            cond=(q>=0)&(r>=0)&(q!=r)
            adj[q[cond],r[cond]]=True
        adj|=adj.T
        return cls(g,centers,counts,adj,tuple([1.]*g.ndim))

    def contacts(self,axis):
        v=np.swapaxes(self.labels,0,axis)
        return [np.unique(q[q>=0]) for q in (v[0],v[-1])]

@lru_cache(maxsize=100)
def mosaic(seed,family,ndim):
    """Assign every voxel once, with an exact equal capacity for all irregular grains."""
    rng=np.random.default_rng(seed)
    shape=(24,24) if ndim==2 else (12,12,8)
    bins={"equiaxed":(6,6),"elongated":(4,9),"high_jitter":(6,6),"waisted":(6,6),
          "regular":(6,6),"coarse":(4,4),"dense":(8,9)}[family] if ndim==2 else (4,4,2)
    typ=np.asarray(bins)
    coordinate=(np.indices(shape).reshape(ndim,-1).T+.5)/np.asarray(shape)
    ctr=(np.indices(bins).reshape(ndim,-1).T+.5)/typ
    capacity=len(coordinate)//len(ctr)
    assert capacity*len(ctr)==len(coordinate)
    amplitude={"equiaxed":.28,"elongated":.32,"high_jitter":.52,"waisted":.35,"regular":0.,"coarse":.27,"dense":.27}[family]
    bias=rng.uniform(-1,1,size=ctr.shape)/typ*amplitude
    skew=rng.uniform(-.16,.16) if family!="regular" else 0
    xyz=coordinate.copy()
    xyz[:,1]+=skew*np.sin(2*np.pi*coordinate[:,0]+rng.uniform(0,2*np.pi))/typ[1]
    stretch=typ/typ.mean()
    for frac in (1.,.72,.46,0.):
        seeds=ctr+frac*bias
        dst=cdist(xyz*stretch,seeds*stretch,metric="sqeuclidean")
        ii,jj=linear_sum_assignment(np.repeat(dst,capacity,axis=1))
        assert np.array_equal(ii,np.arange(len(ii)))
        g=(jj//capacity).reshape(shape)
        if all(label(g==j)[1]==1 for j in range(len(seeds))):
            break
    else:
        raise ValueError("A voxel grain is disconnected")
    if family=="waisted":
        y=coordinate[:,1]
        x=coordinate[:,0]
        width=.48-.19*np.exp(-((x-.50)/.19)**2)
        g=np.where((abs(y-.5)<width).reshape(shape),g,-1)
        # Connectivity holds for clipped labels from the admitted waist region.
        if any(label(g==j)[1]>1 for j in np.unique(g[g>=0])):
            raise ValueError("Mask cuts a waist grain into multiple regions")
    result=Geometry.build(g)
    if family!="waisted":
        assert np.unique(result.counts).size==1
    return result

def tissue(case):
    with np.load(ROOT/"sources/Site5_Native_Masks.npz") as z:
        u=z[case+"_u"].copy()
        original=z[case+"_grain"]
    keep=np.unique(original[original>=0])
    assert len(keep)<=len(u)
    return Geometry.build(original),u[keep]

def common_axes(geom,axis,seed,fraction=.5,dispersion=12,kind="layered"):
    """Create a single per-parent orientation multiset used by every intervention."""
    n=len(geom.counts)
    rng=np.random.default_rng(seed)
    count=np.clip(round(n*fraction),1,n-1)
    group=np.r_[np.ones(count,bool),np.zeros(n-count,bool)]
    angle=group*np.pi/2
    if kind=="channel":
        angle=np.pi/2-angle
    phi=angle+np.radians(dispersion)*np.clip(rng.normal(size=n),-1.65,1.65)
    theta=np.radians(dispersion*.53)*np.clip(rng.normal(size=n),-1.65,1.65)
    u=np.zeros((n,3))
    other=1 if axis==0 else 0
    u[:,axis]=np.cos(phi)*np.cos(theta)
    u[:,other]=np.sin(phi)*np.cos(theta)
    missing=next(i for i in range(3) if i not in (axis,other))
    u[:,missing]=np.sin(theta)
    return u[rng.permutation(n)]

def shortest_corridor(geom,axis,affinity,allowed=None):
    src,snk=geom.contacts(axis)
    n=len(affinity)
    adj=geom.adjacency.copy()
    if allowed is not None:
        adj&=allowed[:,None]&allowed[None,:]
        src=src[allowed[src]]
        snk=snk[allowed[snk]]
    d=cdist(geom.centers,geom.centers)
    graph=np.zeros((n+2,n+2))
    graph[:n,:n]=np.where(adj,d*(1+3*abs(affinity[:,None]+affinity[None,:])/2),0)
    graph[n,src]=graph[src,n]=.05
    graph[n+1,snk]=graph[snk,n+1]=.05
    distance,prev=csgraph.dijkstra(graph,indices=n,return_predecessors=True,directed=False)
    if not np.isfinite(distance[n+1]):
        return []
    loc=prev[n+1]
    route=[]
    while loc!=n:
        route.append(loc)
        loc=prev[loc]
    return route[::-1]

def ordering_scores(geom,axis,recipe,seed,blend=.5,band=.21):
    pos=geom.centers
    n=len(pos)
    rng=np.random.default_rng(seed)
    x=pos[:,axis]
    transverse=np.delete(pos,axis,axis=1)
    center=.49+.13*np.sin(2*np.pi*x+rng.uniform(0,2*np.pi))
    deviation=np.abs(transverse[:,0]-center)
    if transverse.shape[1]>1:
        deviation=np.hypot(deviation,.7*abs(transverse[:,1]-.5))
    line=shortest_corridor(geom,axis,deviation)
    near=-deviation/max(band,.08)
    connected=near.copy()
    if line:
        connected[line]+=3.
    blocked=abs(x-.5)<band*.89
    interrupted=connected-5*blocked
    point=np.full(pos.shape[1],.51)
    point[axis]=rng.uniform(.29,.77)
    if recipe=="connected":
        return connected
    if recipe=="interrupted":
        return interrupted
    if recipe=="bottleneck":
        score=connected.copy()
        if line:
            index=min(line,key=lambda j: abs(x[j]-.5))
            score[index]-=5
        return score
    if recipe=="blend":
        return (1-blend)*connected+blend*interrupted
    if recipe=="parallel":
        return -abs(transverse[:,0]-.5)
    if recipe=="series":
        return -abs(x-.5)
    if recipe=="random":
        return rng.uniform(size=n)
    if recipe=="clustered":
        return -np.linalg.norm(pos-point,axis=1)
    if recipe=="correlated":
        knots=rng.uniform(.1,.9,size=(5,pos.shape[1]))
        return np.exp(-8*cdist(pos,knots)**2)@rng.normal(size=5)
    if recipe=="dispersed":
        d=cdist(pos,pos)
        seen=[int(rng.integers(n))]
        priority=np.zeros(n)
        priority[seen]=n
        for i in range(n-1):
            radius=d[:,seen].min(1)
            radius[seen]=-1
            j=int(np.argmax(radius))
            seen.append(j)
            priority[j]=n-i-1
        return priority
    raise ValueError(recipe)

def reassign(geom,u,axis,recipe,seed,blend=.5,band=.21,kind="layered"):
    if recipe=="measured":
        return u.copy()
    a=u.copy()
    if recipe in ("radial","tangential"):
        desired=geom.centers-.5
        desired=np.c_[desired,np.zeros(len(desired))] if desired.shape[1]==2 else desired
        desired/=np.linalg.norm(desired,axis=1,keepdims=True).clip(1e-10)
        quality=(desired@u.T)**2
        if recipe=="tangential":
            quality=-quality
    else:
        score=ordering_scores(geom,axis,"random" if recipe=="exact_area_shuffle" else recipe,seed,blend,band)
    for v in np.unique(geom.counts):
        ix=np.flatnonzero(geom.counts==v)
        if recipe in ("radial","tangential"):
            left,right=linear_sum_assignment(-quality[np.ix_(ix,ix)])
            a[ix[left]]=u[ix[right]]
        elif recipe=="exact_area_shuffle":
            a[ix]=u[ix[np.argsort(score[ix],kind="stable")]]
        else:
            target=ix[np.argsort(score[ix],kind="stable")]
            # Slow axis for layered, fast axis for channel; nominal direction is axis.
            order=np.argsort(u[ix,axis]**2,kind="stable")
            src=ix[order if kind=="channel" else order[::-1]]
            a[target]=u[src]
    weights=geom.counts/geom.counts.sum()
    check=lambda v:np.einsum("i,ij,ik->jk",weights,v,v)
    delta=np.max(abs(check(a)-check(u)))
    if delta>2e-14:
        raise ValueError("Volume-weighted axial second moment changed")
    for v in np.unique(geom.counts):
        ids=np.flatnonzero(geom.counts==v)
        if sorted(map(tuple,a[ids]))!=sorted(map(tuple,u[ids])):
            raise ValueError("Exact orientation multiset changed in a size stratum")
    return a
