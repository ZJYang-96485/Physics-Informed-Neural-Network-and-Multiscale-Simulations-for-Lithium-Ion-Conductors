"""Input-only texture statistics, spatial correlations and grain-network transport."""
from dataclasses import dataclass
import argparse
import json
from pathlib import Path
import numpy as np
from scipy.linalg import solve
from scipy.ndimage import label
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components, dijkstra, maximum_flow
from scipy.spatial.distance import cdist
from geometry import Geometry
from parameterization import frames_from_axis, scenario

@dataclass
class GrainGraph:
    geometry: Geometry
    left: np.ndarray
    right: np.ndarray
    normal: np.ndarray
    area: np.ndarray
    center: np.ndarray
    grain_boundary_area: float

    @classmethod
    def build(cls,geom):
        n,d=len(geom.counts),geom.labels.ndim
        h=np.asarray(geom.dimensions)/geom.labels.shape
        left=[];right=[];normal=[];area=[];center=[]
        for ax in range(d):
            view=np.moveaxis(geom.labels,ax,0)
            a,b=view[:-1],view[1:]
            ok=(a>=0)&(b>=0)&(a!=b)
            x,y=a[ok],b[ok]
            order=np.minimum(x,y).astype(int)*n+np.maximum(x,y)
            edge,inv=np.unique(order,return_inverse=True)
            if not len(edge):
                continue
            loc=np.argwhere(ok)
            original=np.empty_like(loc)
            original[:,ax]=loc[:,0]
            original[:,np.arange(d)!=ax]=loc[:,1:]
            x=(original+.5)*h
            x[:,ax]+=.5*h[ax]
            count=np.bincount(inv)
            left.extend(edge//n)
            right.extend(edge%n)
            normal.extend([ax]*len(edge))
            area.extend(count*np.prod(h)/h[ax])
            center.extend(np.stack([np.bincount(inv,weights=v)/count for v in x.T],axis=1))
        A=np.asarray(area,float)
        return cls(geom,np.asarray(left,int),np.asarray(right,int),np.asarray(normal,int),A,
                   np.asarray(center,float).reshape(-1,d),float(A.sum()))

    def network(self, k, axis, beta, fast):
        geom=self.geometry
        ndim=geom.labels.ndim
        n=len(geom.counts)
        h=np.asarray(geom.dimensions)/geom.labels.shape
        total=float(np.prod(geom.dimensions))
        length=geom.dimensions[axis]
        mat=np.zeros((n+2,n+2))
        inverse=np.linalg.inv(k)
        # Uniaxial flux response along a signed facet normal, with zero transverse flux.
        rho=np.diagonal(inverse,axis1=1,axis2=2)
        l,r,a=self.left,self.right,self.normal
        if len(l):
            dist_i=np.abs(self.center[np.arange(len(l)),a]-geom.centers[l,a]).clip(h[a]/2)
            dist_j=np.abs(self.center[np.arange(len(r)),a]-geom.centers[r,a]).clip(h[a]/2)
            values=self.area/(dist_i*rho[l,a]+dist_j*rho[r,a]+beta)
            np.add.at(mat,(l,r),values)
            np.add.at(mat,(r,l),values)
        v=np.swapaxes(geom.labels,0,axis)
        for end,sl in enumerate((v[0],v[-1])):
            g=sl[sl>=0]
            hits=np.bincount(g,minlength=n)
            dist=np.abs(geom.centers[:,axis]-end*length).clip(h[axis]/2)
            conn=hits*(np.prod(h)/h[axis])/(dist*rho[:,axis])
            mat[n+end,:n]=mat[:n,n+end]=conn

        dist=np.zeros_like(mat)
        edge=mat>0
        dist[edge]=1/mat[edge]
        route=float(dijkstra(dist,indices=n,directed=False)[n+1])
        active=connected_components(mat,directed=False,return_labels=True)[1]
        span=np.isfinite(route)
        pot=np.zeros(n+2)
        pot[n]=1
        free=np.flatnonzero(active[:n]==active[n])
        if span and len(free):
            K=np.diag(mat.sum(1))-mat
            pot[free]=solve(K[np.ix_(free,free)],mat[free,n],assume_a="pos")
        conductance=float(mat[n]@(1-pot)) if span else 0.

        cap=csr_matrix(np.rint(mat*1e7).astype(np.int64))
        cut=maximum_flow(cap,n,n+1).flow_value/1e7 if span else 0.
        sub=mat.copy()
        permitted=np.r_[fast,True,True]
        sub[~permitted]=0.
        sub[:,~permitted]=0.
        comp=connected_components(sub,directed=False,return_labels=True)[1]
        fast_span=comp[n]==comp[n+1]
        path_volume=float(geom.counts[(comp[:n]==comp[n])&fast].sum()/geom.counts.sum()) if fast_span else 0.
        xyz=np.vstack((geom.centers,np.mean(geom.centers,axis=0),np.mean(geom.centers,axis=0)))
        geo=cdist(xyz,xyz)
        for end in (0,1):
            geo[n+end,:n]=geo[:n,n+end]=np.abs(geom.centers[:,axis]-end*length)
        geo=np.where(sub>0,np.maximum(geo,1e-9),0)
        route_geo=dijkstra(geo,indices=n,directed=False)[n+1]/length if fast_span else 3.
        norm=length**2/total
        return {"F_graph":conductance*norm,"graph_spanning":bool(span),"graph_fast_spanning":bool(fast_span),
                "graph_fast_spanning_volume":path_volume,"graph_shortest_resistance":min(route,1e4),
                "graph_fast_tortuosity":float(route_geo),"graph_min_cut":float(cut*norm),
                "graph_rank_path_conductance":float(norm/route) if span else 0.}

LEVEL1=("log_ratio","beta","volume_cv","aspect_mean","aspect_cv","shape_direction","c_axis_order",
        "texture_moment4","V","R","H","projection_sd","offdiag","solid","grain_boundary_density","seam_density_axis",
        "grain_count","axis")
LEVEL2=("s2_1","s2_2","s2_4","s2_transverse_2","corr_length","orientation_corr_length",
        "fast_cluster_2","fast_cluster_transverse_2","fast_connected_domain_fraction",
        "lineal_path_1","lineal_path_2","lineal_path_4","lineal_transverse_2",
        "cut_plane_min","cut_plane_sd","neighbor_axial_alignment","neighbor_axial_misorientation")
LEVEL3=("F_graph","graph_fast_spanning","graph_fast_spanning_volume","graph_shortest_resistance",
        "graph_fast_tortuosity","graph_min_cut","graph_rank_path_conductance","graph_anisotropy")

def pair_view(f,ax,lag):
    a=np.moveaxis(f,ax,0)
    return a[:-lag],a[lag:]

def spatial_stats(g,k,u,fast,axis):
    fill=g>=0
    s=np.where(fill,fast[np.maximum(g,0)],False)
    projected=np.where(fill,k[np.maximum(g,0),axis,axis],0.)
    frac=float(s.mean())
    denominator=max(frac*(1-frac),1e-10)
    other=(axis+1)%g.ndim
    cluster,n=label(s)
    cluster_sizes=np.bincount(cluster[s],minlength=n+1)
    def lag(ax,d):
        return max(1,min(g.shape[ax]-1,int(round(g.shape[ax]*d))))
    def cov(ax,d):
        a,b=pair_view(s,ax,lag(ax,d))
        return float(((a-frac)*(b-frac)).mean()/denominator) if 0<frac<1 else 0.
    def C2(ax,d):
        a,b=pair_view(cluster,ax,lag(ax,d))
        return float(((a==b)&(a>0)).mean())
    def lineal(ax,d):
        t=np.moveaxis(s,ax,0)
        m=lag(ax,d)+1
        return float(np.lib.stride_tricks.sliding_window_view(t,m,axis=0).all(-1).mean())
    length=np.arange(1,g.shape[axis]//2+1)
    rf=[cov(axis,i/g.shape[axis]) for i in length]
    field=np.where(fill,u[np.maximum(g,0),axis]**2,0)
    mu=field[fill].mean()
    field=np.where(fill,field-mu,0.)
    var=max(np.mean(field**2),1e-10)
    texture=[]
    for i in length:
        a,b=pair_view(field,axis,i)
        texture.append(float(np.mean(a*b)/var))
    # Positive initial lobe estimated with the first discrete sign crossing.
    csum=lambda arr: float(sum(val for val in arr[:next((i for i,v in enumerate(arr) if v<=0),len(arr))])/g.shape[axis])
    cut=np.moveaxis(projected,axis,0).reshape(g.shape[axis],-1).mean(1)
    return dict(s2_1=cov(axis,.125),s2_2=cov(axis,.25),s2_4=cov(axis,.5),
                s2_transverse_2=cov(other,.25),corr_length=csum(rf),orientation_corr_length=csum(texture),
                fast_cluster_2=C2(axis,.25),fast_cluster_transverse_2=C2(other,.25),
                fast_connected_domain_fraction=float(cluster_sizes.max(initial=0)/g.size),
                lineal_path_1=lineal(axis,.125),lineal_path_2=lineal(axis,.25),
                lineal_path_4=lineal(axis,.5),lineal_transverse_2=lineal(other,.25),
                cut_plane_min=float(cut.min()),cut_plane_sd=float(cut.std()))

def extract(geom,u,k,beta,axis,ratio,network=None):
    g=geom.labels
    n=len(geom.counts)
    d=g.ndim
    if k.shape!=(n,d,d) or len(u)!=n or not 0<=axis<d or beta<0:
        raise ValueError("Mismatched raster, diffusion tensor or applied physical conditions")
    solid=geom.counts.sum()/g.size
    weight=geom.counts/geom.counts.sum()
    graph=GrainGraph.build(geom) if network is None else network
    projection=k[:,axis,axis]
    perm=np.argsort(projection)
    threshold=projection[perm[np.searchsorted(np.cumsum(weight[perm]),.5)]]
    fast=projection>threshold+1e-10
    V=float(weight@projection*solid)
    R=float(solid/(weight@np.linalg.inv(k)[:,axis,axis]))
    H=(V+R)/2
    locations=(np.argwhere(g>=0)+.5)/np.asarray(g.shape)
    delta=locations-geom.centers[g[g>=0]]
    p=g[g>=0]
    cov=np.zeros((n,d,d))
    for i in range(d):
        for j in range(i,d):
            v=np.bincount(p,weights=delta[:,i]*delta[:,j])/geom.counts
            cov[:,i,j]=cov[:,j,i]=v
    cov+=np.diag(1/(12*np.asarray(g.shape)**2))
    s=np.linalg.eigvalsh(cov)
    shape=np.sqrt(s[:,-1]/s[:,0])
    t=(u.T*weight)@u
    align=np.abs(np.sum(u[graph.left]*u[graph.right],axis=1)).clip(0,1)
    avg=lambda a: float(np.average(a,weights=graph.area)) if len(a) else 0.
    counts=geom.counts/geom.counts.mean()
    seam=graph.area[graph.normal==axis].sum()
    diagonal_cross=np.delete(k[:,axis,:],axis,axis=1)
    first=dict(log_ratio=float(np.log10(ratio)),beta=float(beta),volume_cv=float(counts.std()),
               aspect_mean=float(weight@shape),aspect_cv=float(shape.std()/shape.mean()),
               shape_direction=float(weight@(cov[:,axis,axis]/np.trace(cov,axis1=1,axis2=2))),
               c_axis_order=float(np.linalg.eigvalsh(t)[-1]),texture_moment4=float(weight@(u[:,axis]**4)),
               V=V,R=R,H=H,projection_sd=float(np.sqrt(weight@((projection-weight@projection)**2))),
               offdiag=float(np.linalg.norm(weight@diagonal_cross)),solid=float(solid),
               grain_boundary_density=graph.grain_boundary_area,seam_density_axis=float(seam),
               grain_count=n,axis=axis)
    second=spatial_stats(g,k,u,fast,axis)
    second.update(neighbor_axial_alignment=avg(align**2),neighbor_axial_misorientation=avg(np.degrees(np.arccos(align))))
    third=graph.network(k,axis,beta,fast)
    side=graph.network(k,(axis+1)%d,beta,fast)
    third["graph_anisotropy"]=float(np.log10(max(third["F_graph"],1e-5)/max(side["F_graph"],1e-5)))
    return first|second|third|{"fast_fraction":float(weight@fast),"fast_K_threshold":float(threshold)}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path,help="NPZ with grain labels and unit vectors, keys grain and u")
    p.add_argument("output",type=Path,help="Output JSON")
    p.add_argument("--ratio",type=float,required=True)
    p.add_argument("--beta",type=float,default=.02)
    p.add_argument("--axis",type=int,default=0)
    p.add_argument("--class",dest="kind",choices=["channel","layered","cubic","orthorhombic"],default="layered")
    args=p.parse_args()
    with np.load(args.input) as z:
        g=Geometry.build(z["grain"])
        u=z["u"][np.unique(z["grain"][z["grain"]>=0])]
    k=scenario(args.ratio,args.kind).tensors(frames_from_axis(u),g.labels.ndim)
    graph=GrainGraph.build(g)
    values=extract(g,u,k,args.beta,args.axis,args.ratio,network=graph)
    values["F_upper"]=values["V"]
    out=dict(features=values,grain_graph=dict(left=graph.left.tolist(),right=graph.right.tolist(),
             facet_normal=graph.normal.tolist(),facet_area=graph.area.tolist(),facet_centroid=graph.center.tolist(),
             grain_centroids=g.centers.tolist(),grain_voxels=g.counts.tolist(),orientation_axes=u.tolist(),
             grain_tensors=k.tolist(),drive_contacts=[x.tolist() for x in g.contacts(args.axis)]))
    args.output.write_text(json.dumps(out,indent=2,allow_nan=False),encoding="utf8")
if __name__=="__main__":
    main()
