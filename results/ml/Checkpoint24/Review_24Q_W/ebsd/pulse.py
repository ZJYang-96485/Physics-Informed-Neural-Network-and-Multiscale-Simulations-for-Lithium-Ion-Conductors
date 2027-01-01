"""Conditional Site 5 bridge. Forward Butler–Volmer with exact common-voltage elimination."""
from sources import require
import bridge
from bridge import F,C,X,va,B
import numpy as np
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import splu
from texture import tensor

def cell_data(p,texture,level,nz,beta,mode,ratio,stack):
    z=dict(p,rotations=p['permuted' if texture=='permuted' else 'ordered'])
    if stack=='column':
        d=bridge.build(z,level,beta,mode,ratio,nz)
        g=np.searchsorted(z['labels'],z['grain']).repeat(level,0).repeat(level,1)
        d['volume_grain']=np.repeat(g[:,:,None],nz*level,2)
    else:
        from volume import build3
        d=build3(z,stack,level,beta,mode,ratio,nz)
    if texture=='native':
        # Keep the exact grain-boundary trace topology and replace each local material.
        mats=tensor(p['native'],ratio).repeat(level,0).repeat(level,1)
        mats=np.repeat(mats.reshape(-1,3,3),level*nz,0)
        delta=mats-d['mat']
        h=d['h']
        T=d['grad']*h
        R=np.zeros((3,7))
        for axis in range(3):
            R[axis,1+2*axis:3+2*axis]=.5
            R[axis,0]=-1
        change=h*(T.T@delta@T+4*R.T@(delta*np.eye(3))@R)
        nd=d['nd']
        d['K']+=coo_matrix((change.ravel(),(nd.repeat(7,axis=1).ravel(),
            np.tile(nd,(1,7)).ravel())),shape=d['K'].shape).tocsc()
        d['mat']=mats
    require(np.max(abs(d['K']@np.ones(d['K'].shape[0])))<1e-12,'constant state')
    return d

def vectors(d,u):
    return -np.einsum('ijk,ik->ij',d['mat'],u[d['nd']]@d['grad'].T)

def steady(d):
    K=d['K']
    a,b=d['left'],d['right']
    u=np.zeros(K.shape[0])
    u[a]=.55
    u[b]=.45
    free=u==0
    u[free]=splu(K[free][:,free].tocsc()).solve(-(K@u)[free])
    r=K@u
    J=vectors(d,u)
    G=-r[b].sum()/(.1*len(b)*d['h']**2)
    require(max(abs(G-J[:,0].mean()/.1),abs(r.sum()),abs(r[free]).max())<1e-10,'steady')
    return G

def response(A,f,factor):
    lu=splu(A.tocsc())
    rhs=np.zeros((A.shape[0],len(f)),order='F')
    rhs[f,np.arange(len(f))]=factor
    R=lu.solve(rhs)
    Z=R[f]
    require(np.max(abs(Z-Z.T))<1e-10 and np.linalg.eigvalsh(Z)[0]>0,'trace response')
    return lu,R,Z

def bath(base,f,R,Z,target):
    # Exact voltage for any trial surface. Only the surface occupations need Newton.
    d=base[f]-Z.sum(axis=1)*target
    for it in range(10):
        x=X+d
        require(x.min()>0 and x.max()<1,'surface bounds')
        amp=4*np.sqrt(x*(1-x))
        a=(amp*np.cosh(d/B)).mean()
        b=(amp*np.sinh(d/B)).mean()
        v=B*(np.arcsinh(target/np.sqrt(a*a-b*b))-np.arctanh(b/a))
        j=amp*np.sinh((v+d)/B)
        residual=d-base[f]+Z@j
        if np.max(abs(residual))<2e-15: break
        t=amp*np.cosh((v+d)/B)/B
        q=t+j*(1-2*x)/(2*x*(1-x))
        jac=np.eye(len(f))+Z@(np.diag(q)-np.outer(t,q)/t.sum())
        d-=np.linalg.solve(jac,residual)
    else: raise ValueError('surface Newton')
    return base-R@j,j,v,it

def flux_check(d,u,old,mass,j,port,fac):
    # Independent derivative of the cube energy at both traces on every axis.
    h=d['h']
    J=vectors(d,u)
    a=u[d['nd'][:,1:]].reshape(-1,3,2)
    mismatch=a.mean(axis=2)-u[:d['nc'],None]
    pair=h*h*J[:,:,None]*np.array([-1.,1.])-2*h*(
        np.diagonal(d['mat'],axis1=1,axis2=2)*mismatch)[:,:,None]
    err=abs(pair.sum(axis=(1,2))+mass*(u[:d['nc']]-old[:d['nc']])).max() if mass else 0.
    a=pair.reshape(*d['shape'],3,2)
    for i in range(3):
        q=np.moveaxis(a[...,i,:],i,0)
        err=max(err,abs(q[:-1,...,1]+q[1:,...,0]).max(initial=0.))
        for side,name in [(0,'left'),(1,'right')]:
            native=q[-side,...,side].ravel()
            expected=j*fac if i==0 and port==name else 0.
            err=max(err,abs(native-expected).max())
    return err,J

def run(p,texture='ordered',port='right',history='A',nz=2,level=1,dt=.5,
        mode='full',beta=None,ratio=8.,D0=4e-15,trace=False,stack='column'):
    L=len(p['grain'])*50e-9
    if beta is None: beta=.06*bridge.L/L
    d=cell_data(p,texture,level,nz,beta,mode,ratio,stack)
    K,h,nc,f=d['K'],d['h'],d['nc'],d[port]
    N=K.shape[0]
    mass=h**3*L**2/(D0*dt)
    fac=h*h*L/(F*C*D0)
    A=K+diags(np.r_[np.full(nc,mass),np.zeros(N-nc)])
    lu,R,Z=response(A,f,fac)
    G=steady(d)
    area=len(f)*(h*L)**2
    volume=nc*(h*L)**3
    u=np.zeros(N)
    charge=0.
    steps=[(90,.001),(90,.00025)]
    if history=='B': steps.reverse()
    checks=np.zeros(7)
    low=high=X
    events=[]
    fields={}
    t=0.
    timeseries=[]
    for duration,current in steps+[(60,.0005),(0,0.),(120,0.)]:
        frozen=duration==0
        target=current*volume/(area*va)
        for _ in range(max(1,round(duration/dt))):
            old=u
            if frozen:
                # Massless boundary solves alone. Reuse the exact loaded bulk.
                flu,FR,FZ=response(K[nc:,nc:],f-nc,fac)
                base=flu.solve(-(K[nc:,:nc]@old[:nc]))
                uf,j,v,it=bath(base,f-nc,FR,FZ,target)
                u=np.r_[old[:nc],uf]
                require(np.array_equal(old[:nc],u[:nc]),'interruption')
                defect=(K@u)[nc:]
                defect[f-nc]+=fac*j
            else:
                t+=dt
                charge+=dt*current
                rhs=np.zeros(N)
                rhs[:nc]=mass*old[:nc]
                u,j,v,it=bath(lu.solve(rhs),f,R,Z,target)
                defect=A@u-rhs
                defect[f]+=fac*j
            avg=X-charge/(va*F*C)
            low=min(low,X+u.min())
            high=max(high,X+u.max())
            xs=X+u[f]
            inverse=B*np.arcsinh(j/(4*np.sqrt(xs*(1-xs))))-u[f]
            err,J=flux_check(d,u,old,0 if frozen else mass,j,port,fac)
            checks=np.maximum(checks,[abs(X+u[:nc].mean()-avg),abs(j.mean()-target),
                abs(inverse-v).max(),abs(defect).max(),err,it,abs(1e6*(j.sum()*(L*h)**2*va/volume-current))])
            if trace and (frozen or t%2==0): timeseries.append([t,current*1e3,v*1e6])
            if t in (90,180,240,242,250,360):
                J=J*(C*D0/L*1e6)
                ev='zero' if frozen else str(int(t))
                bulk=X+u[:nc]
                uniform=B*np.arcsinh(target/(4*np.sqrt(avg*(1-avg))))+X-avg
                events.append(dict(event=ev,deltaV_uV=v*1e6,above_uniform_uV=(v-uniform)*1e6,
                    mean_occupancy=bulk.mean(),Jx_umol_m2s=J[:,0].mean(),
                    Jy_rms_umol_m2s=np.sqrt(np.mean(J[:,1]**2)),Jz_rms_umol_m2s=np.sqrt(np.mean(J[:,2]**2)),
                    Jy_mean=J[:,1].mean(),Jz_mean=J[:,2].mean(),lag_mol_m3=(bulk.mean()-xs.mean())*C,
                    I_mA=current*1e3,patch_pos_fA=j.clip(min=0).mean()*area*1e15,
                    patch_neg_fA=j.clip(max=0).mean()*area*1e15,
                    patch_net_fA=j.mean()*area*1e15,remaining_mol=bulk.mean()*volume*C,
                    min_X=bulk.min(),max_X=bulk.max(),surface_min_X=xs.min(),surface_max_X=xs.max()))
                if ev in ('240','zero','242','360'):
                    fields[ev]=np.c_[bulk,J].reshape(*d['shape'],4)
                    fields[ev+'_j']=j.reshape(d['shape'][1:])
    require(max(checks[:5])<1e-10 and checks[-1]<1e-8 and low>0 and high<1,'pulse residuals')
    ids=d['volume_grain']
    gb=[np.count_nonzero(np.diff(ids,axis=i))*(L*h*1e6)**2 for i in range(3)]
    audit=dict(gb_um2=sum(gb),gb_z_um2=gb[2],fraction_first=np.mean((ids%len(p['labels']))==0),L_um=L*1e6,beta=beta,depth_um=.05*nz,dt=dt,level=level,ratio=ratio,D0=D0,
        area_um2=area*1e12,volume_um3=volume*1e18,ndof=N,G=G,min_X=low,max_X=high,
        **dict(zip(['inventory_abs','rate_abs_A_m2','kinetic_abs_V','linear_abs',
                    'face_abs','max_updates','source_abs_uA'],checks)))
    return audit,events,fields,np.array(timeseries)

