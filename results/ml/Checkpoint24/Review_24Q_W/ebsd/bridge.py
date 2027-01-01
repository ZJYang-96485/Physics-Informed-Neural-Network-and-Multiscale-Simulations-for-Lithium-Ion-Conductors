"""Full-tensor Site 5 patch. Requires Python 3.10+, NumPy, SciPy, archived 24F section."""
import os
for k in ('OPENBLAS','MKL','OMP','BLIS','NUMEXPR'):
    os.environ[k+'_NUM_THREADS']='1'
import numpy as np
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import splu
from pathlib import Path
import argparse,hashlib,json,sys
from itertools import product
def check(b,s):
    if not b: raise ValueError(s)
def read(path):
    check(hashlib.sha256(Path(path).read_bytes()).hexdigest()=='ead9588f53cf97cd2d8d3024bc7b72c10423d57a501cb2e4ab9f6c4b5b6e81e8','Expected the original 24F 06_Section.npz')
    z=np.load(path,allow_pickle=False)
    R=z['rotations']
    check(np.allclose(R.transpose(0,2,1)@R,np.eye(3),atol=2e-7) and np.allclose(np.linalg.det(R),1),'rotation')
    check(np.array_equal(np.unique(z['grain']),z['labels']),'grain order')
    return z
def build(z,level=1,beta=.06,mode='full',ratio=8.,nz=2):
    # x is array dimension zero. Isotropic-grid cube side h in units of the crop width.
    g=np.searchsorted(z['labels'],z['grain']).repeat(level,0).repeat(level,1)
    g=np.repeat(g[:,:,None],nz*level,2)
    shape=g.shape
    n=shape[0];h=1/n;nc=g.size
    a=z['rotations'][:,:,2].copy()
    if mode=='nearest':
        a=np.eye(3)[np.argmax(abs(a),axis=1)]
    D=np.eye(3)-(1-1/ratio)*a[:,:,None]*a[:,None,:]
    if mode=='diag': D*=np.eye(3)
    check(np.linalg.eigvalsh(D).min()>0,'tensor positivity')
    # Hybrid cell + six facet potentials. Share traces unless there is a resistive interface.
    c=np.arange(nc).reshape(shape)
    ids=[c];count=nc;edges=[]
    for d in range(3):
        m=list(shape);m[d]+=1
        faces=np.arange(count,count+np.prod(m)).reshape(m);count+=faces.size
        lo=np.moveaxis(faces,d,0)[:-1].copy()
        hi=np.moveaxis(faces,d,0)[1:].copy()
        grain=np.moveaxis(g,d,0)
        jumps=grain[1:]!=grain[:-1]
        if beta>0:
            u=lo[1:][jumps]
            v=np.arange(count,count+len(u));count+=len(u)
            lo[1:][jumps]=v
            edges.extend(zip(u,v))
        ids.extend((np.moveaxis(lo,0,d),np.moveaxis(hi,0,d)))
    nd=np.stack(ids,axis=-1).reshape(-1,7)
    G=np.zeros((3,7));P=np.zeros((3,7))
    for d in range(3):
        G[d,2*d+1:2*d+3]=[-1,1]
        P[d,2*d+1:2*d+3]=[.5,.5];P[d,0]=-1
    local=h*(G.T@D@G+4*P.T@(D*np.eye(3))@P)
    K=coo_matrix((local[g.ravel()].ravel(),(nd.repeat(7,axis=1).ravel(),np.tile(nd,(1,7)).ravel())),shape=(count,count)).tocsc()
    if edges:
        u,v=np.array(edges).T
        K+=coo_matrix((np.repeat([1.,-1.,-1.,1.],len(u))*h*h/beta,(np.r_[u,u,v,v],np.r_[u,v,u,v])),shape=K.shape).tocsc()
    K.eliminate_zeros()
    check(max(abs(K@np.ones(count)))<1.e-12,'constant state')
    return dict(n=n,h=h,nc=nc,shape=shape,left=ids[1][0].ravel(),right=ids[2][-1].ravel(),K=K,mat=D[g.ravel()],grad=G/h,nd=nd)
def steady(z,level=1,beta=.06,mode='full',ratio=8.,nz=2):
    d=build(z,level,beta,mode,ratio,nz)
    K=d['K'];u=np.zeros(K.shape[0]);u[d['left']]=.55;u[d['right']]=.45
    free=u==0
    u[free]=splu(K[free][:,free].tocsc()).solve(-(K@u)[free])
    J=-np.einsum('ijk,ik->ij',d['mat'],u[d['nd']]@d['grad'].T)
    out=np.c_[u[:d['nc']],J].reshape(*d['shape'],4)
    G=J[:,0].mean()/.1
    res=K@u
    check(max(abs(res[free]))<1e-10 and abs(res.sum())<1e-9,'steady residual')
    return dict(mode=mode,level=level,beta=beta,ratio=ratio,ndof=len(u),G=G,Jy_rms=np.sqrt(np.mean(J[:,1]**2)),Jz_rms=np.sqrt(np.mean(J[:,2]**2))),out
F=96485.33212; C=63104.; X=.7949617296261753
L=.8e-6; va=np.pi*.009**2*74e-6*.77*.92
B=2*8.31446261815324*298.15/F
def pulse(z,level=1,beta=.06,mode='full',ratio=8.,nz=2,dt=.5,history='A',D0=4e-15):
    """24F extruded section with 24P current per active volume on the x+ face only.
    Normalized unknowns are stored relative to the initial filling X.
    K maps occupancy to integrated outward-current constraints on a unit-width patch.
    """
    d=build(z,level,beta,mode,ratio,nz)
    K=d['K'];h=d['h'];nc=d['nc'];f=d['right'];N=K.shape[0];n=len(f)
    mass=h**3*L**2/(D0*dt)
    A=(K+diags(np.r_[np.full(nc,mass),np.zeros(N-nc)])).tocsc()
    lu=splu(A)
    Jscale=F*C*D0/L
    rhs=np.zeros((N,n));rhs[f,np.arange(n)]=h*h/Jscale
    response=lu.solve(rhs)
    Z=response[f]
    check(np.allclose(Z,Z.T,atol=1e-10) and np.linalg.eigvalsh(Z)[0]>0,'boundary response')
    eye=np.eye(n);u=np.zeros(N);q=0.;t=0.;maxinv=maxbv=maxeq=maxrate=0.
    records=[];payload={}
    check(history in ['A','B'],'unknown loading')
    steps=[(90,.001),(90,.00025)]
    if history=='B':steps.reverse()
    for duration,current in steps+[(60,.0005),(120,0.)]:
        check(abs(duration/dt-round(duration/dt))<1e-10,'time step does not divide block')
        # Area n h^2 L^2, volume nc h^3 L^3. The x+ face is the sole reacting surface.
        target=current/va*L*nc*h/n
        for k in range(round(duration/dt)):
            t+=dt;q+=current*dt/(va*F*C)
            b=np.zeros(N);b[:nc]=mass*u[:nc]
            base=lu.solve(b)
            # V - 4 = B asinh(j/(4 sqrt(Xf (1-Xf)))) - (Xf - X), i0=1, slope=1
            j=np.full(n,target)
            for it in range(12):
                xf=X+base[f]-Z@j
                check(xf.min()>0 and xf.max()<1,'surface bounds')
                amp=4*np.sqrt(xf*(1-xf))
                v=B*np.arcsinh(j/amp)-(xf-X)
                if np.ptp(v)<1e-13:break
                a=B/np.hypot(j,amp)
                de=1+a*j*(1-2*xf)/(2*xf*(1-xf))
                mat=np.empty((n+1,n+1));mat[:n,:n]=a[:,None]*eye+de[:,None]*Z
                mat[:n,n]=-1;mat[n,:n]=1/n;mat[n,n]=0
                j+=np.linalg.solve(mat,np.r_[v.mean()-v,target-j.mean()])[:n]
            else:raise ValueError('kinetic iteration')
            u=base-response@j
            check((X+u).min()>0 and (X+u).max()<1,'global bounds')
            maxinv=max(maxinv,abs(u[:nc].mean()+q))
            maxbv=max(maxbv,np.ptp(v));maxrate=max(maxrate,abs(j.mean()-target))
            y=A@u-b;y[f]+=j*h*h/Jscale
            maxeq=max(maxeq,np.abs(y).max())
            if t in [90,180,240,242,250,360]:
                J=-np.einsum('ijk,ik->ij',d['mat'],u[d['nd']]@d['grad'].T)*C*D0/L*1e6
                us=X+u[:nc];avg=X-q
                uniform=B*np.arcsinh(target/(4*np.sqrt(avg*(1-avg))))+q
                records.append(dict(time_s=t,deltaV_uV=1e6*v.mean(),above_uniform_uV=1e6*(v.mean()-uniform),
                                 mean_occupancy=us.mean(),Jx_umol_m2s=J[:,0].mean(),Jy_rms_umol_m2s=np.linalg.norm(J[:,1])/np.sqrt(nc),
                                 Jz_rms_umol_m2s=np.linalg.norm(J[:,2])/np.sqrt(nc)))
                if t==240:
                    payload['flux']=J.reshape(*d['shape'],3);payload['X']=us.reshape(d['shape'])
    check(maxinv<1e-10 and maxrate<1e-10 and maxbv<1e-10 and maxeq<1e-10,'conservation or BV failure')
    return dict(level=level,beta=beta,mode=mode,ratio=ratio,depth_um=.05*nz,dt=dt,history=history,D0=D0,
                inventory_abs=maxinv,kinetic_spread_V=maxbv,rate_abs_A_m2=maxrate,linear_abs=maxeq,events=records),payload
def replay(z):
    rows=[]
    for level,beta,m in [(1,0,'full'),(1,0,'diag'),(1,.06,'full'),(1,.06,'diag'),(2,.06,'full')]:
        k,x=steady(z,level,beta,m)
        diff=float(abs(z[f'{m}_{level}_{beta}']-x).max())
        check(diff<1e-9,'24F field replay')
        rows.append(dict(**k,max_archived_field_difference=diff))
    return rows
cases={'A':{},'A_dt':dict(dt=.25),'A_refined':dict(level=2),'B':dict(history='B'),
       'no_resistance':dict(beta=0),'isotropic':dict(ratio=1),'weak':dict(ratio=1.5),
       'half_D':dict(D0=2e-15),'double_D':dict(D0=8e-15),'thin':dict(nz=1),'thick':dict(nz=4)}
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--section',required=True,help='24F figures/data/06_Section.npz')
    parser.add_argument('--case',choices=['all','replay']+list(cases),default='A')
    args=parser.parse_args()
    z=read(args.section)
    if args.case in ['all','replay']:
        print(json.dumps(dict(case='replay',fields=replay(z)),allow_nan=False),flush=True)
    for key,kw in cases.items():
        if args.case not in [key,'all']:continue
        for mode in ('full','diag','nearest'):
            r,_=pulse(z,mode=mode,**kw)
            print(json.dumps(dict(case=key,**r),allow_nan=False),flush=True)
if __name__=='__main__':main()
