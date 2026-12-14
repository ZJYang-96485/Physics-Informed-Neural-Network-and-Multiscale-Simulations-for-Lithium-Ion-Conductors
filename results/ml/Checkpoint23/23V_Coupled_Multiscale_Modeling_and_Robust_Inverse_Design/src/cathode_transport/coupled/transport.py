"""Reusable scored steady and finite-exchange studies on fixed parent grains."""
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.ndimage import label
from ..design.reference import system,refine,check,reduced,assess,save
from ..design.library import design,descriptors
from ..fields.geometry import spanning
from ..fields.contract import Geometry
def family(g,case):
    """Rotations act in the laboratory and loading directions never change."""
    p=case.get('tilt',0.)
    if not p:return g
    axis=np.random.default_rng(972).normal(size=(len(g.R),3));axis/=np.linalg.norm(axis,axis=1)[:,None]
    R=Rotation.from_rotvec(np.deg2rad(p)*axis).as_matrix()@g.R
    return Geometry(g.labels.copy(),R,g.parent,g.evidence,g.source,g.L_um)
def principal(config):
    r=config['ratio']
    return np.diag([1.,1.,1./r] if config.get('law','basal')=='basal' else [1/r,1.,1/r])
def operator(g,config,**kw):
    return system(g,g.tensors(principal(config)),config['beta'],config['tau'],**kw)
def metrics(op,f):
    j=f['norm']; c=f['c']
    vol=op.h**3;active=len(j)*vol
    x=op.geo.labels.copy()
    x[x>=0]=np.where(op.D[:,op.axis,op.axis]>.75,0,-1)
    p=np.quantile(j,.9);mask=j>=p
    cc,_=label(op.geo.labels>=0)
    connected=(set(cc[0].flat)&set(cc[-1].flat))-{0}
    pair=op.pair[op.F];qq=f['q'];fg=op.gb[op.F]
    gb_bulk=np.sum(abs(qq)*fg)*.5
    return dict(solid=active,mean=c.mean(),sd=c.std(),p90=p,hot_share=j[mask].sum()/j.sum(),low_share=(j<.1*j.mean()).mean(),flux_cv=j.std()/j.mean(),
                sheet_L1=np.sum(abs(f['sheet_q']))*op.h,gb_incident=gb_bulk,fast_path=spanning(x,op.axis),surface=op.h**2*op.access.sum(),
                isolated=1-np.isin(cc[cc>0],list(connected)).mean() if op.axis==0 else np.nan)
def steady(g,config,levels=(2,4),axis=0,path=None):
    for j,k in enumerate(levels):
        op=operator(refine(g,k),config,axis=axis)
        f=op.steady()
        if j==0:
            a=reduced(op,f)
            if path is not None:save(path,op,f)
        else:
            v=assess(a,reduced(op,f,k//levels[0]))
            return dict(**v,**metrics(op,f),n=op.n)
def tensor(g,config):
    op=operator(g,config,bc='manufactured')
    Z=[];bounds=[]
    for d in range(3):
        op.bval=1-op.fc[:,d];op.rhs()
        z=op.solve();Z.append(z)
        f=op.recover(z);bounds.append(check(op,f)['strict'])
    z=np.column_stack(Z);K=z.T@(op.M@z)
    return K,np.all(bounds)
def pulse(g,p,dt=.01,wet=1.,duration=2.,save_frames=None,details=False):
    def inner(v):
        a=v*8
        return (a[:,0]>4)&(a[:,0]<5)&(a[:,1]>1)&(a[:,1]<7)&(a[:,2]>2)
    if p.get('native_crack',0):
        d=int(p['native_crack'])-1
        def inner(v):
            return (v[:,d]>.5)&(v[:,d]<.625)&(v[:,2]>.5)&(abs(v[:,1-d]-.5)<.33)
    op=operator(g,p,dt=dt,bc='reservoir',exchange=p['exchange'],wet=wet,wet_region=inner)
    old=np.zeros(len(op.g));series=[];frames=[];release=False
    bound=0.;balance=0.;local=0.;max_const=0.;rtime=None
    for step in range(1,1+round(duration/dt)):
        op.rhs(old,0 if release else 1)
        f=op.recover(op.solve('direct'));c=f['c']
        z=check(op,f)
        balance=max(z['balance'],balance);local=max(local,z['local']);max_const=max(max_const,z['constitutive']);bound=max(bound,-z['low'],z['high']-1)
        if save_frames and (step==1 or step%max(1,round(.04/dt))==0):
            frames.append((step*dt,float(release),*(f[k] for k in ['c','mu','J','norm','q','sheet_q','trace','outward','cell_residual','face_residual'])))
        st=(step*dt,c.mean(),c.std(),c.sum()*op.h**3,f['uptake'],(c<.2).mean(),f['storage'],float(release))
        series.append(st);old=c
        if details and step==round(.6/dt):release=True
        elif not details and c.mean()>.92:break
    H=np.array(series);u=H[H[:,7]==0]
    t80=np.interp(.8,np.r_[0,u[:,1]],np.r_[0,u[:,0]],right=np.nan)
    if details:
        h=H[H[:,7]==1];rtime=np.interp(-.2*u[-1,1],-h[:,1],h[:,0],right=np.nan)-u[-1,0]
    if save_frames:
        save(save_frames,op,f,**dict(zip(['time','release','C','Mu','J','mag','Q','surface_Q','Z','external_Q','cell_res','face_res'],[np.asarray(y) for y in zip(*frames)])))
    return dict(t80=t80,peak_sd=max(u[:,2]),sd80=np.interp(.8,u[:,1],u[:,2]),intake25=np.interp(.25,u[:,0],u[:,3]),area_exchange=op.rate.sum()/p['exchange'],weak10=np.interp(.1,u[:,0],u[:,5]),
        release80=rtime,pulse_balance=balance,pulse_local=local,pulse_bound=bound,pulse_law=max_const,pulse_pass=bool(bound<=1e-7 and balance<.001 and local<1.e-6 and max_const<1e-6 and np.isfinite(t80))),H

