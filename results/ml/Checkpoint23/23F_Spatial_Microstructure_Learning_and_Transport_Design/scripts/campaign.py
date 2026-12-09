"""Registered numerical runs with immutable case plans and resumable per-case records."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
import time
import numpy as np
import pandas as pd
from scipy.sparse.linalg import spsolve

from descriptors import GrainGraph, extract
from geometry import ROOT, Geometry, common_axes, mosaic, reassign, tissue
from parameterization import frames_from_axis, scenario
from vendor.continuum import Grid, quadrature, verification

STAGE=ROOT/"stages"
OUT=ROOT/"data"
LEDGER=ROOT/"runs"/"fe"

def jwrite(path, obj):
    tmp=path.with_suffix(".pending")
    tmp.write_text(json.dumps(obj,indent=2,allow_nan=False),encoding="utf8")
    tmp.replace(path)

def freeze(path,obj):
    if path.exists():
        if json.loads(path.read_text(encoding="utf8"))!=obj:
            raise ValueError(f"Registered plan mismatch: {path}")
    else:
        jwrite(path,obj)

def spec(parent,family,dimension,partition,architecture,ratio,beta,axis=0,
         context=0,disp=12.,blend=.5,band=.21,fraction=.5,kind="layered",source="mosaic"):
    body=dict(parent=parent,family=family,dimension=dimension,partition=partition,architecture=architecture,
              ratio=ratio,beta=beta,axis=axis,context=context,dispersion=disp,blend=blend,band=band,
              fraction=fraction,tensor_class=kind,source=source)
    cid=hashlib.sha256(json.dumps(body,sort_keys=True).encode()).hexdigest()[:18]
    return dict(id=cid,**body)

def core_plan():
    plan=[]
    families=("equiaxed","elongated","high_jitter")
    recipes=("connected","bottleneck","interrupted","random","correlated","clustered","dispersed")
    for role,count,start in [("train",10,231000),("calibration",4,232000),("test",5,233000),("held_family",5,234000)]:
        group=families if role!="held_family" else ("waisted",)
        for j,family in enumerate(group):
            for i in range(count):
                parent=start+100*j+i
                rng=np.random.default_rng(parent+72)
                for context in (0,1):
                    ratio=float(rng.uniform(2,13))
                    beta=[.0,.018,.06,.13][(i+j+context)%4]
                    axis=int(context and i%3==1)
                    disp=[6.,12.,21.][(i+j)%3]
                    for architecture in recipes:
                        plan.append(spec(parent,family,2,role,architecture,ratio,beta,axis,context,disp))
    for i in range(8):
        for context in (0,1):
            ratio=(3.,7.,10.,14.)[(i+context)%4]
            beta=(.009,.055)[context]
            for arch in ("connected","interrupted","random","correlated"):
                plan.append(spec(235000+i,"equiaxed" if i%2==0 else "high_jitter",3,
                                 "dimension_transfer",arch,ratio,beta,i%2,context,12.))
    return plan

def sensitivity_plan():
    plan=[]
    for i in range(6):
        parent=236100+i
        for j,ratio in enumerate((2.,4.,8.,16.)):
            for k,beta in enumerate((0.,.02,.08,.20)):
                for arch in ("connected","bottleneck","interrupted"):
                    plan.append(spec(parent,"high_jitter",2,"sensitivity",arch,ratio,beta))
        for j,blend in enumerate((0.,.2,.4,.6,.8,1.)):
            plan.append(spec(parent,"high_jitter",2,"transition","blend",8.,.02,
                             context=100,blend=blend))
    for i in range(6):
        parent=236300+i
        family=("equiaxed","elongated","high_jitter")[i%3]
        for kind in ("layered","channel","cubic","orthorhombic"):
            for beta in (.02,.10):
                for arch in ("connected","interrupted","radial","tangential"):
                    plan.append(spec(parent,family,2,"tensor_class",arch,8.,beta,kind=kind))
    for i,source in enumerate(("D001","D011","D021")):
        for repeat in range(4):
            arch="measured" if repeat==0 else "exact_area_shuffle"
            plan.append(spec(237100+i,"EBSD",2,"measured",arch,5.,.015,context=repeat,source=source))
    for i in range(4):
        for ratio in (4.,10.):
            for kind in ("radial","tangential","random"):
                plan.append(spec(237900+i,"annulus",2,"annular",kind,ratio,.04,source="annulus"))
    return plan

def annular_inputs(s):
    # Exact input raster and boundary all cases. Rotate the grain axial direction on this
    # geometry; discrete area differences under rotation are recorded as a diagnostic.
    n=48
    rad,theta=np.meshgrid((np.arange(n)+.5)/n-.5,(np.arange(n)+.5)/n-.5,indexing="ij")
    r=np.hypot(rad,theta)
    angle=np.mod(np.arctan2(theta,rad),2*np.pi)
    sectors=12; shells=3
    g=(angle*sectors/(2*np.pi)).astype(int)+sectors*np.clip(((r*r-.16**2)/(.46**2-.16**2)*shells).astype(int),0,shells-1)
    g[(r<.16)|(r>=.46)]=-1
    geom=Geometry.build(g)
    a=np.tile((np.arange(sectors)+.5)*2*np.pi/sectors,shells)
    # Shared global angular offset simply permits independent starting assignments.
    a+=np.random.default_rng(s["parent"]).uniform(-.12,.12)
    if s["architecture"]=="radial":
        a+=np.pi/2
    if s["architecture"]=="random":
        a=np.random.default_rng(s["parent"]+42).permutation(a)
    u=np.c_[np.cos(a),np.sin(a),np.zeros(len(a))]
    return geom,u,u

def inputs(s):
    axis,ratio,beta=s["axis"],s["ratio"],s["beta"]
    if s["source"]=="annulus":
        geom,u,a=annular_inputs(s)
    elif s["source"]=="mosaic":
        geom=mosaic(s["parent"],s["family"],s["dimension"])
        u=common_axes(geom,axis,s["parent"]+17*s["context"]+13,
                      s["fraction"],s["dispersion"],s["tensor_class"])
        a=reassign(geom,u,axis,s["architecture"],s["parent"]+131*s["context"]+270113,
                   s["blend"],s["band"],s["tensor_class"])
    else:
        geom,u=tissue(s["source"])
        a=reassign(geom,u,axis,s["architecture"],237100+s["parent"]+s["context"])
    k=scenario(ratio,s["tensor_class"]).tensors(frames_from_axis(a),s["dimension"])
    return geom,u,a,k

def subdivide(g,factor):
    a=g
    for ax in range(g.ndim):
        a=np.repeat(a,factor,axis=ax)
    return a

def solve_radial(grid):
    # Face connectivity distinguishes inner and outer raster boundaries.
    bits,_,_,_=quadrature(2,tuple(grid.h))
    mask=np.pad(grid.g>=0,1,constant_values=False)
    cells=grid.cell+1
    boundaries=[[],[]]
    for ax in (0,1):
        for end in (0,1):
            neighbors=cells.copy()
            neighbors[:,ax]+=2*end-1
            exposed=~mask[tuple(neighbors.T)]
            face=bits[:,ax]==end
            center=grid.x[exposed][:,face,:].mean(axis=1)-.5
            outer=np.linalg.norm(center,axis=1)>(.16+.46)/2
            for j in (0,1):
                boundaries[j].extend(grid.loc[exposed][:,face][outer==bool(j)].ravel())
    inner,outer=map(np.unique,boundaries)
    assert not np.intersect1d(inner,outer).size and len(inner) and len(outer)
    c=np.zeros(grid.ndof)
    c[outer]=1.
    free=np.ones(grid.ndof,bool)
    free[np.r_[inner,outer]]=False
    operator=grid.A[free][:,free]
    c[free]=spsolve(operator,-(grid.A@c)[free])
    r=grid.A@c
    flow=(r[outer].sum()-r[inner].sum())/2
    residual=np.max(abs(r[free]),initial=0)
    relative=abs(r[outer].sum()+r[inner].sum())/max(abs(flow),1e-10)
    conc,flux=grid.field(c[grid.loc])
    return float(flow),float(residual),float(relative),conc,flux

def run_case(s,factors=None,persist=True):
    path=LEDGER/f'{s["id"]}.json'
    if persist and path.exists():
        return json.loads(path.read_text(encoding="utf8"))
    begin=time.perf_counter()
    cpu=time.process_time()
    geom,u,a,k=inputs(s)
    if s["source"]=="annulus":
        descriptors={}
    else:
        descriptors=extract(geom,a,k,s["beta"],s["axis"],s["ratio"],GrainGraph.build(geom))
    prep=time.perf_counter()-begin
    weights=geom.counts/geom.counts.sum()
    m0=np.einsum("i,ij,ik->jk",weights,u,u)
    m1=np.einsum("i,ij,ik->jk",weights,a,a)
    moment=float(np.max(abs(m0-m1)))
    changed=float(weights[np.abs(np.sum(u*a,axis=1))<1-1e-10].sum())
    original_ids=np.asarray(geom.labels,dtype=np.int16)
    geometry_sha=hashlib.sha256(original_ids.tobytes()).hexdigest()
    texture_hash=hashlib.sha256(np.unique(np.round(u,12),axis=0).tobytes()).hexdigest()
    meshes=[]
    tensor_diagonal=k[:,s["axis"],s["axis"]]
    if factors is None:
        factors=(1,2,3) if s["source"]=="annulus" else ((1,2,3) if s["source"]!="mosaic" else (2,3,4))
    for index,factor in enumerate(factors):
        t0=time.perf_counter()
        q=subdivide(geom.labels,factor)
        if q.size>80_000:
            break
        grid=Grid(q,k,s["beta"],geom.dimensions)
        if s["source"]=="annulus":
            f,res,balance,conc,flux=solve_radial(grid)
            iso=Grid(q,np.tile(np.eye(2),(len(k),1,1)),0.,geom.dimensions)
            denominator,_,_,_,_=solve_radial(iso)
            F=f/denominator
            span=True
            upper=1.
            method="radial-direct"
        else:
            r=grid.solve(s["axis"])
            F,res,span,upper,flux,conc,method=r.factor,r.residual,r.spans,r.bound,r.flux,r.concentration,r.method
            balance=r.balance/max(abs(F),1e-9) if span else r.balance
        acceptable=(res<1e-9 and balance<1e-8 and F>=0 and F<=upper+1e-8)
        meshes.append(dict(subdivision=factor,cells=q.size,dofs=grid.ndof,F=F,residual=res,
                           rel_balance=balance,valid=bool(acceptable),method=method,
                           seconds=time.perf_counter()-t0))
        if index>=1 and abs(meshes[-2]["F"]-F)/max(F,1e-8)<=.02:
            break
    if len(meshes)==0:
        raise ValueError("No mesh met the resource gate")
    error=abs(meshes[-2]["F"]-F) if len(meshes)>1 else None
    qualified=bool(error is not None and error/max(F,1e-8)<=.02 and all(m["valid"] for m in meshes))
    row={**s,**descriptors,**{"F":float(F),"mesh_delta":float(error) if error is not None else None,
              "relative_mesh_change":float(error/max(F,1e-8)) if error is not None else None,
              "F_upper":float(upper),"configured_spans":bool(span),"qualified":qualified,
              "geometry_sha256":geometry_sha,"orientation_multiset_sha256":texture_hash,
              "texture_moment_max_change":moment,"changed_orientation_volume_fraction":changed,
              "grain_volume_cv":float(geom.counts.std()/geom.counts.mean()),"preprocess_s":prep,
              "wall_s":time.perf_counter()-begin,"cpu_s":time.process_time()-cpu,"meshes":meshes}}
    if persist:
        if s["partition"] in ("test","held_family","fresh_robust") and s["architecture"] in ("connected","interrupted","blend"):
            np.savez_compressed(LEDGER/f'{s["id"]}_fields.npz',grain=original_ids,u=a,K=k,flux=flux,concentration=conc,
                                factor=meshes[-1]["subdivision"])
        jwrite(path,row)
    return row

def safe(s):
    try:
        return run_case(s), None
    except Exception as e:
        return None,dict(id=s["id"],parent=s["parent"],partition=s["partition"],source=s["source"],error=repr(e))

def tables(rows,path):
    summary=pd.DataFrame([{k:v for k,v in r.items() if k!="meshes"} for r in rows])
    summary.to_csv(path,index=False)
    return summary

def numerical_checks():
    checks=verification()
    g=np.zeros((12,12),int)
    g[6:]=1
    K=np.array([np.eye(2),.25*np.eye(2)])
    geom=Geometry.build(g)
    reduced=GrainGraph.build(geom).network(K,0,.12,np.array([True,False]))
    np.testing.assert_allclose(reduced["F_graph"],1/(.5+.5/.25+.12),atol=1e-12)
    # Rotation exchange of x/y for the complete pipeline.
    a,_,u,k=inputs(spec(230019,"equiaxed",2,"fixture","connected",8.,.025))
    old=extract(a,u,k,.025,0,8.)
    rotated=Geometry.build(a.labels.T)
    order=np.array([1,0])
    kR=k[:,order,:][:,:,order]
    uR=u[:,[1,0,2]]
    new=extract(rotated,uR,kR,.025,1,8.)
    for key in ("V","R","H","s2_1","fast_cluster_2","lineal_path_2","F_graph","graph_min_cut"):
        np.testing.assert_allclose(old[key],new[key],atol=1e-10)
    checks.update(graph_analytic_series=reduced["F_graph"],graph_rotation_covariance=True,
                  tensor_eigenvalues_preserved=True)
    jwrite(OUT/"Numerical_Controls.json",checks)

def run(stage,workers):
    start=time.perf_counter()
    LEDGER.mkdir(exist_ok=True,parents=True)
    plans=core_plan() if stage=="Core" else sensitivity_plan()
    assert len({s["id"] for s in plans})==len(plans)
    freeze(STAGE/f"{stage}_FE_Plan.json",plans)
    if stage=="Core":
        numerical_checks()
    rows=[]; failures=[]
    with ProcessPoolExecutor(max_workers=workers) as p:
        for i,(r,err) in enumerate(p.map(safe,plans,chunksize=2),1):
            if r:
                rows.append(r)
            else:
                failures.append(err)
            if i%100==0 or i==len(plans):
                print(stage,i,len(plans),f"{time.perf_counter()-start:.1f}s",len(failures),"failures",flush=True)
    d=tables(rows,OUT/f"{stage}_Spatial_Features_and_Transport.csv")
    jwrite(OUT/f"{stage}_Failures.json",failures)
    print(d.groupby("partition").qualified.agg(["sum","count"]).to_string(),flush=True)
    jwrite(OUT/f"{stage}_Numerical_Summary.json",dict(elapsed_s=time.perf_counter()-start,
       unique_parents=int(d.parent.nunique()),solves=int(sum(len(v["meshes"])*(2 if v["source"]=="annulus" else 1) for v in rows)),
       planned=len(plans),completed=len(rows),failed=len(failures),qualified=int(d.qualified.sum()),
       cpu_s=float(d.cpu_s.sum()),max_relative_balance=max(m["rel_balance"] for r in rows for m in r["meshes"]),
       max_residual=max(m["residual"] for r in rows for m in r["meshes"])))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage",choices=["Core","Sensitivity"])
    p.add_argument("--workers",type=int,default=4)
    args=p.parse_args()
    run(args.stage,args.workers)
