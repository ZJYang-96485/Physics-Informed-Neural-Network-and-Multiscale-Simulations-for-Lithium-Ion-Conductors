"""One isolated, read-only 24S pulse. Pinned 24Q kinetics with a general 3D grain grid.
Writes one JSON object to stdout. One process per job. No shared solver session.
"""
import os
for k in ('OPENBLAS','OMP','MKL','BLIS','NUMEXPR','VECLIB'):
    os.environ[k+'_NUM_THREADS']='1'
import argparse,sys,json,time,hashlib
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
import morphology as mo
from verify import check,pin_solver
from fields import surface,compare,restrict

def assemble(p, texture, level, nz, beta, mode, ratio, stack):
    """24Q cell/trace energy generalized to frozen arbitrary 3D labels.
    Axis x is the applied direction. Local potential traces are shared except at resistive boundaries.
    """
    check(texture=='ordered' and stack=='column' and nz==p['ids'].shape[2],'Unsupported setup')
    g=p['ids']
    for k in range(3):g=np.repeat(g,level,k)
    n=g.shape[0];h=1./n
    c=p['axes']
    if mode=='nearest':c=np.eye(3)[np.argmax(np.abs(c),axis=1)]
    D=np.eye(3)-(1-1/ratio)*c[...,None]*c[:,None,:]
    if mode=='diag':D*=np.eye(3)
    check(np.linalg.eigvalsh(D).min()>0 and np.allclose(np.linalg.norm(c,axis=1),1,rtol=0,atol=5e-7),'tensor')
    ndof=g.size
    faces=[np.arange(ndof).reshape(g.shape)]
    seams=[]
    for d in range(3):
        dims=list(g.shape);dims[d]+=1
        ids=np.arange(ndof,ndof+int(np.prod(dims))).reshape(dims)
        ndof+=ids.size
        trace=np.moveaxis(ids,d,0)
        a,b=trace[:-1].copy(),trace[1:].copy()
        if beta>0:
            gap=np.diff(np.moveaxis(g,d,0),axis=0)!=0
            before=a[1:][gap]
            after=np.arange(ndof,ndof+before.size)
            ndof+=before.size
            a[1:][gap]=after
            seams.append((before,after))
        faces.extend(np.moveaxis(t,0,d) for t in (a,b))
    conn=np.stack(faces,-1).reshape(-1,7)
    grad=np.zeros((3,7))
    for d in range(3):grad[d,1+2*d:3+2*d]=(-1,1)
    mid=abs(grad)/2;mid[:,0]=-1
    block=h*(grad.T@D@grad+4*mid.T@(D*np.eye(3))@mid)
    K=coo_matrix((block[g.ravel()].ravel(),(np.repeat(conn,7),np.tile(conn,(1,7)).ravel())),
                 shape=(ndof,ndof)).tocsc()
    for u,v in seams:
        if not len(u):continue
        a=np.concatenate([u,v]);b=np.concatenate([v,u])
        ii=np.r_[a,a];jj=np.r_[a,b]
        K+=coo_matrix((np.where(ii==jj,1.,-1.)*h*h/beta,(ii,jj)),shape=K.shape).tocsc()
    K.eliminate_zeros()
    check(abs(K@np.ones(ndof)).max()<1e-11,'constant state')
    return dict(K=K,h=h,nc=g.size,n=n,shape=g.shape,nd=conn,grad=grad/h,mat=D[g.ravel()],
                left=faces[1][0].ravel(),right=faces[2][-1].ravel(),volume_grain=g)

def specimen(args,ebsd):
    with np.load(ebsd/'site.npz',allow_pickle=False) as z:
        keys=sorted(k for k in z.files if k.endswith('_R'))
        if args.kind=='site':
            m=z[args.window]
            labs=np.unique(m)
            grid=np.repeat(np.searchsorted(labs,m)[:,:,None],2,axis=2)
            c=np.stack([z[str(k)+'_R'][:,2] for k in labs])
        else:
            n=800;s=mo.sec.seeds(n,args.seed);w=mo.weights(n,args.seed)
            if args.kind=='uniform':w*=0
            # Identical fixed 600 x 600 x 100 nm core, 50 nm indexing grid.
            xyz=np.stack(np.meshgrid(np.arange(34,46),np.arange(34,46),np.arange(50,52),
                                      indexing='ij'),-1)
            points=-2+.05*(xyz.reshape(-1,3)+.5+args.phase)
            check(mo.sec.solid(*points.T).all(),'crop outside particle')
            g=mo.owner(points,s,w)
            labs,inv=np.unique(g,return_inverse=True)
            grid=inv.reshape(xyz.shape[:3])
            # Exposed 24Q poles, assigned by site ID. No claim about texture statistics.
            ids=np.random.default_rng([args.seed,240502]).integers(len(keys),size=n)
            c=np.stack([z[keys[ids[k]]][:,2] for k in labs])
    return dict(ids=grid,grain=grid[:,:,0],labels=labs,axes=c)

def simulate(p,pulse,args,level,dt):
    tic=time.perf_counter()
    old=pulse.cell_data
    try:
        pulse.cell_data=assemble
        result=pulse.run(p,history=args.history,port=args.port,level=level,nz=p['ids'].shape[2],
                  mode=args.mode,ratio=args.ratio,D0=args.d0,beta=args.contact_nm/(50*len(p['grain'])),dt=dt)
    finally:
        pulse.cell_data=old
    elapsed=time.perf_counter()-tic
    audit,events,field,_=result
    rows={};h=50e-9/level
    for ev in events:
        k=ev['event']
        if k not in field:continue
        j=field[k+'_j']
        su=surface(j,np.full_like(j,h*h))
        check(abs(su['current_A']-ev['patch_net_fA']*1e-15)<1e-23,'face current')
        v=field[k][...,1:]
        rows[k]=dict(mV_rise=ev['deltaV_uV']/1000,lag_mol_m3=ev['lag_mol_m3'],
            mean_X=ev['mean_occupancy'],xyz_mean=v.mean(axis=(0,1,2)).tolist(),
            xyz_rms=np.sqrt((v**2).mean(axis=(0,1,2))).tolist(),**su)
    check(abs(rows['240']['mean_X']-rows['360']['mean_X'])<1e-10,'rest inventory')
    check(abs(rows['240']['current_A']-.0005*audit['volume_um3']*1e-18/pulse.va)<1e-23,'rate')
    if args.kind=='site' and args.window=='original' and args.mode=='full' and args.history=='A' and args.port=='right' and args.contact_nm==48 and args.ratio==8 and args.d0==4e-15 and level==1 and dt==.5:
        with np.load(args.q/'ebsd'/'section.npz',allow_pickle=False) as z:
            for k in rows:
                np.testing.assert_allclose(field[k][:,:,0,:],z['full_'+k],atol=1e-8,rtol=0)
                np.testing.assert_allclose(field[k+'_j'],z['full_'+k+'_j'],atol=1e-8,rtol=0)
        check(abs(rows['240']['mV_rise']-3.16822121893)<1e-7,'original voltage')
        audit['archived_slice_replay']=True
    return dict(audit=audit,events=rows,seconds=elapsed),field

def run(a):
    check(__debug__ and a.ratio>=1 and 0<a.d0<1 and 0<=a.contact_nm<1e6,'Invalid physical inputs')
    check(a.kind=='site' or a.seed is not None,'Supply explicit parent seed')
    ebsd=pin_solver(a.q)
    sys.path.insert(0,str(ebsd))
    import pulse
    p=specimen(a,ebsd)
    info=dict(kind=a.kind,seed=a.seed if a.kind!='site' else None,
        window=a.window if a.kind=='site' else None,phase=a.phase if a.kind!='site' else None,
        history=a.history,mode=a.mode,port=a.port,contact_nm=a.contact_nm,
        crop_axes_c2=float(np.mean(p['axes'][p['ids'],0]**2)),crop_site_ids=len(p['labels']),
        crop_SHA256=hashlib.sha256(p['ids'].astype('<i4').tobytes()+p['axes'].astype('<f8').tobytes()).hexdigest(),
        J_units='umol m-2 s-1',geometry='prescribed 3D patch, no tangential boundary sheet')
    out=dict(meta=info)
    base,fc=simulate(p,pulse,a,a.level,a.dt)
    out['base']=base
    if a.refine:
        fine,ff=simulate(p,pulse,a,2*a.level,a.dt)
        out['fine']=fine
        out['differences']={}
        for k in base['events']:
            coarse=fc[k][...,1:]
            v=np.ones(coarse.shape[:-1])
            j=ff[k][...,1:]
            ref=restrict(j,np.full(j.shape[:-1],1/8),v)
            out['differences'][k]=compare(coarse,ref,v)
    return out
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--q',type=Path,required=True)
    ap.add_argument('--kind',choices=['site','uniform','power'],default='site')
    ap.add_argument('--seed',type=int)
    ap.add_argument('--phase',type=float,choices=[-.25,.25],default=-.25)
    ap.add_argument('--window',choices=['original','near','balanced','triple'],default='original')
    ap.add_argument('--port',choices=['left','right'],default='right')
    ap.add_argument('--mode',choices=['full','diag','nearest'],default='full')
    ap.add_argument('--history',choices=['A','B'],default='A')
    ap.add_argument('--ratio',type=float,default=8.)
    ap.add_argument('--d0',type=float,default=4e-15)
    ap.add_argument('--contact-nm',type=float,default=48.)
    ap.add_argument('--dt',type=float,choices=[.25,.5],default=.5)
    m=ap.add_mutually_exclusive_group()
    m.add_argument('--level',type=int,choices=[1,2,3],default=1)
    m.add_argument('--refine',action='store_true',help='level 1 and 2 as a matched pair')
    print(json.dumps(run(ap.parse_args()),allow_nan=False,default=lambda x:x.item()))
