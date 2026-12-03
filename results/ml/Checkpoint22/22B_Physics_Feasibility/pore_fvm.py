"""Conservative cell-centered steady scalar diffusion on voxel phase domains.

This new continuum routine does not replace CP18 atomistic KMC/correctors.
Array axes are z,y,x. Coefficients are D/D0;zero is an impermeable cell.
Dirichlet reservoirs are at voxel FACES,with half-cell resistance. Side faces
are insulating or periodically paired. No absolute electrolyte D is assumed.
"""
import sys,time
sys.dont_write_bytecode=True
import numpy as np
from scipy import ndimage as ndi,sparse
from scipy.sparse.linalg import cg,LinearOperator,spsolve
from threadpoolctl import threadpool_limits
SIX=ndi.generate_binary_structure(3,1)

def component_labels(mask,periodic_axes=()):
    mask=np.asarray(mask,bool)
    if mask.ndim!=3:raise ValueError('Three-dimensional voxel mask required')
    labels,n=ndi.label(mask,structure=SIX)
    if not periodic_axes or n==0:return labels,n
    parent=np.arange(n+1,dtype=np.int32)
    def root(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=int(parent[i])
        return i
    for axis in periodic_axes:
        a=np.take(labels,0,axis).ravel();b=np.take(labels,-1,axis).ravel();valid=(a>0)&(b>0)&(a!=b)
        for i,j in np.unique(np.column_stack([a[valid],b[valid]]),axis=0):
            x,y=root(int(i)),root(int(j))
            if x!=y:parent[max(x,y)]=min(x,y)
    for i in range(1,n+1):parent[i]=root(i)
    labels=parent[labels];return labels,len(np.unique(parent[1:]))

def connectivity(mask,periodic_axes=(),return_labels=False):
    labels,n=component_labels(mask,periodic_axes);sizes=np.bincount(labels.ravel());sizes[0]=0;accessible=int(sizes.sum());out=dict(accessible_voxels=accessible,accessible_fraction=accessible/labels.size,components=n,largest_component_voxels=int(sizes.max()) if n else 0,largest_fraction_of_accessible=float(sizes.max()/accessible) if accessible else 0.)
    for axis,name in enumerate(['z','y','x']):
        a=np.unique(np.take(labels,0,axis));b=np.unique(np.take(labels,-1,axis));common=np.intersect1d(a[a>0],b[b>0]);out['percolates_'+name]=bool(len(common));out['spanning_components_'+name]=len(common);out['spanning_fraction_'+name]=float(sizes[common].sum()/labels.size)
    return (out,labels) if return_labels else out

def assemble(k,axis,side_bc='insulating',max_unknowns=1_500_000):
    k=np.asarray(k,float)
    if k.ndim!=3 or not np.isfinite(k).all() or np.any(k<0) or axis not in [0,1,2]:raise ValueError('Finite nonnegative3D coefficients and valid axis required')
    if side_bc not in ['insulating','periodic']:raise ValueError('Unknown side boundary condition')
    transverse=tuple(a for a in range(3) if a!=axis) if side_bc=='periodic' else ()
    labels,_=component_labels(k>0,transverse);a=np.unique(np.take(labels,0,axis));b=np.unique(np.take(labels,-1,axis));span=np.intersect1d(a[a>0],b[b>0]);keep=np.isin(labels,span) if len(span) else np.zeros(k.shape,bool);n=int(keep.sum())
    meta=dict(shape_zyx=list(k.shape),axis_zyx=axis,side_bc=side_bc,total_accessible_fraction=float((k>0).mean()),spanning_fraction=float(keep.mean()),spanning_components=len(span),unknowns=n,coefficient_volume_mean=float(k.mean()))
    if n==0:return None,meta
    if n>max_unknowns:raise ValueError('Declared linear-unknown budget exceeded')
    indices=np.full(k.shape,-1,np.int32);indices[keep]=np.arange(n,dtype=np.int32);diag=np.zeros(n);rhs=np.zeros(n);edge=[]
    def add(i,j,ka,kb):
        i=i.ravel();j=j.ravel();ka=ka.ravel();kb=kb.ravel();good=(i>=0)&(j>=0)&(i!=j)
        i,j=i[good],j[good];g=2*ka[good]*kb[good]/(ka[good]+kb[good]);edge.append((i,j,g));diag[:]+=np.bincount(i,weights=g,minlength=n)+np.bincount(j,weights=g,minlength=n)
    for ax in range(3):
        left=[slice(None)]*3;right=left.copy();left[ax]=slice(None,-1);right[ax]=slice(1,None);left,right=tuple(left),tuple(right);add(indices[left],indices[right],k[left],k[right])
        if ax in transverse:add(np.take(indices,-1,ax),np.take(indices,0,ax),np.take(k,-1,ax),np.take(k,0,ax))
    boundary=[]
    for face,c in [(0,1.),(-1,0.)]:
        ix=np.take(indices,face,axis).ravel();coeff=np.take(k,face,axis).ravel();good=ix>=0;ix=ix[good];g=2*coeff[good];diag[:]+=np.bincount(ix,weights=g,minlength=n);rhs[:]+=np.bincount(ix,weights=g*c,minlength=n);boundary.append((ix,g,c))
    rows=[];cols=[];weights=[]
    for i,j,g in edge:rows.extend([i,j]);cols.extend([j,i]);weights.extend([-g,-g])
    rows.append(np.arange(n));cols.append(np.arange(n));weights.append(diag)
    matrix=sparse.coo_matrix((np.concatenate(weights),(np.concatenate(rows),np.concatenate(cols))),shape=(n,n)).tocsr();matrix.sum_duplicates()
    return dict(A=matrix,b=rhs,diag=diag,edges=edge,boundaries=boundary,indices=indices,keep=keep),meta

def solve(k,axis,side_bc='insulating',rtol=1e-8,maxiter=3000,max_seconds=90,max_unknowns=1_500_000,return_field=False,direct=False):
    start=time.monotonic();system,meta=assemble(k,axis,side_bc,max_unknowns);meta.update(rtol=rtol,maxiter=maxiter,voxel_geometry='face-connected cubical phases',solver='direct sparse reference' if direct else 'Jacobi-preconditioned CG')
    if system is None:
        return meta|dict(status='disconnected_exact_zero',accepted=True,iterations=0,factor=0.,tau_factor=None,tau_status='infinite for positive porosity;undefined if no accessible phase',flux_balance_relative=0.,energy_flux_relative=0.,linear_residual_relative=0.,seconds=time.monotonic()-start)
    M=LinearOperator(system['A'].shape,matvec=lambda x:x/system['diag']);iterations=0;last=None;timedout=False
    def callback(x):
        nonlocal iterations,last
        iterations+=1;last=x
        if time.monotonic()-start>max_seconds:raise TimeoutError('Declared per-solve wall budget exceeded')
    coord=np.indices(np.asarray(k).shape,sparse=True)[axis];guess=np.broadcast_to(1-(coord+.5)/np.asarray(k).shape[axis],np.asarray(k).shape)[system['keep']]
    with threadpool_limits(limits=1):
        if direct:
            if meta['unknowns']>100_000:raise ValueError('Independent direct reference limited to small systems')
            x=spsolve(system['A'],system['b']);info=0
        else:
            try:x,info=cg(system['A'],system['b'],x0=guess,M=M,rtol=rtol,atol=0.,maxiter=maxiter,callback=callback)
            except TimeoutError:x=last if last is not None else guess;info=-99;timedout=True
    inlet,outlet=system['boundaries'];Qin=float(np.sum(inlet[1]*(1-x[inlet[0]])));Qout=float(np.sum(outlet[1]*x[outlet[0]]));Q=(Qin+Qout)/2;scale=max(abs(Qin),abs(Qout),np.finfo(float).tiny);balance=abs(Qin-Qout)/scale
    energy=sum(float(np.sum(g*(x[i]-x[j])**2)) for i,j,g in system['edges'])
    energy+=sum(float(np.sum(g*(x[i]-c)**2)) for i,g,c in system['boundaries']);energy_error=abs(energy-Q)/scale
    shape=np.asarray(k).shape;factor=Q*shape[axis]/(np.prod(shape)/shape[axis]);residual=np.linalg.norm(system['A']@x-system['b'])/np.linalg.norm(system['b']);binary=bool(np.all(np.isin(np.unique(k),[0.,1.])))
    accepted=bool(info==0 and balance<=2e-5 and energy_error<=2e-5 and -1e-7<=float(x.min())<=float(x.max())<=1+1e-7 and -1e-8<=factor<=meta['coefficient_volume_mean']+2e-5)
    status='converged' if accepted else 'wall_budget_exceeded' if timedout else 'not_accepted_numerically'
    result=meta|dict(status=status,accepted=accepted,CG_info=int(info),iterations=iterations,factor=float(factor),tau_factor=meta['total_accessible_fraction']/factor if binary and factor>0 else None,tau_status='epsilon/factor;common unit intrinsic coefficient' if binary else 'not assigned for heterogeneous intrinsic coefficients',flux_in_dimensionless=Qin,flux_out_dimensionless=Qout,flux_balance_relative=balance,energy_dissipation_dimensionless=energy,energy_flux_relative=energy_error,linear_residual_relative=float(residual),concentration_min=float(x.min()),concentration_max=float(x.max()),seconds=time.monotonic()-start)
    if return_field:
        field=np.full(shape,np.nan);field[system['keep']]=x;result['field']=field
    return result

def rotate_tensor(D,R):
    raw=np.asarray(D);R=np.asarray(R,float)
    if np.iscomplexobj(raw):raise ValueError('Real tensor required')
    D=np.asarray(raw,float)
    if D.shape!=(3,3) or R.shape!=(3,3) or not np.isfinite(D).all() or not np.isfinite(R).all():raise ValueError('Finite3x3 tensor and rotation required')
    scale=max(abs(D).max(),np.finfo(float).tiny)
    if np.max(abs(D-D.T))>1e-12*scale or np.linalg.eigvalsh(D).min()<-1e-12*scale:raise ValueError('Symmetric PSD tensor required')
    if not np.allclose(R@R.T,np.eye(3),rtol=0,atol=1e-10) or not np.isclose(np.linalg.det(R),1,rtol=0,atol=1e-10):raise ValueError('Proper orthogonal crystal-to-particle rotation required')
    return R@D@R.T
