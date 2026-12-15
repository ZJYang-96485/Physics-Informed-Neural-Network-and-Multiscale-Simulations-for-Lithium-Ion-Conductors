from cases import *
import referencew as rw
from scipy.ndimage import binary_fill_holes
def op_for(g,p,**kw):
 return rw.system(g,g.tensors(principal(p)),p['beta'],p['tau'],rule=p.get('rule','legacy'),**kw)
def caps(g,p,levels=(2,4),save_as=None):
 A=[]
 for k in levels:
    op=op_for(refine(g,k),p);f=op.steady();a=rw.reduced(op,f,k//levels[0])
    A.append(a)
    if k==levels[1] and save_as is not None:rw.save(save_as,op,f,stab=op.stab)
 return dict(**assess(*A),**metrics(op,f),n=op.n)
def bath(g,p,dt,save_as=None,hist=None):
 op=op_for(g,p,bc='reservoir',exchange=p['exchange'],dt=dt)
 prev=np.zeros(len(op.g));line=[];frames=[];prevf=None
 bound=balance=local=constit=0.;filled=False
 fields=['c','J','q','trace','sheet_q','outward','cell_residual','face_residual']
 for step in range(1,1+round(2.5/dt)):
    if step%50==0:guard()
    t=step*dt;op.rhs(prev,1.);f=op.recover(op.solve('direct'));c=f['c']
    z=rw.check(op,f)
    balance=max(balance,z['balance']);local=max(local,z['local']);constit=max(constit,z['constitutive'])
    bound=max(bound,-z['low'],z['high']-1)
    row=(t,c.mean(),c.std(),op.h**3*c.sum(),f['uptake'],f['storage'])
    line.append(row)
    if save_as:
        if step==round(.1/dt):frames.append(dict(state='time',t=t,**{k:f[k] for k in fields}))
        if not filled and c.mean()>=.8:
            a=(.8-prev.mean())/(c.mean()-prev.mean());filled=True
            frames.append(dict(state='fill',t=t-dt+a*dt,**{k:f[k]*a+prevf[k]*(1-a) for k in fields}))
    prev=c;prevf=f
    if row[1]>.92 and t>=.1:break
 A=np.array(line);t80=np.interp(.8,np.r_[0,A[:,1]],np.r_[0,A[:,0]],right=np.nan)
 if save_as and len(frames)==2:
    extra={k:np.array([a[k] for a in frames]) for k in frames[0]}
    extra['norm']=np.linalg.norm(extra['J'],axis=-1)
    np.savez_compressed(save_as,labels=g.labels,ix=op.ix,R=g.R,faces=op.F,fc=op.fc,gb=op.gb,sheet=op.sheet,tau=op.tau,access=op.access,beta=op.beta,**extra)
 if hist:np.savez_compressed(hist,series=A,n=len(g.labels),dt=dt)
 void=g.labels<0
 isolated=binary_fill_holes(~void)&void
 cc,n=label(~void);ids=np.unique(cc[tuple(op.ix[op.adj[op.access].max(axis=1)].T)])
 closed=((cc>0)&~np.isin(cc,ids)).mean()
 return dict(t80=t80,peak_sd=A[:,2].max(),peak_time=A[A[:,2].argmax(),0],sd80=np.interp(.8,A[:,1],A[:,2]),inventory80=.8*len(op.g)*op.h**3,inventory10=np.interp(.1,A[:,0],A[:,3]),sd10=np.interp(.1,A[:,0],A[:,2]),final_inventory=A[-1,3],capacity=len(op.g)*op.h**3,area_exchange=op.rate.sum()/p['exchange'],closed_pores=isolated.mean(),inaccessible_active=closed,uptake_integral=dt*A[:,4].sum(),inventory_error=abs(dt*A[:,4].sum()-A[-1,3]),pulse_balance=balance,pulse_local=local,pulse_bound=bound,pulse_law=constit,pulse_pass=bool(bound<=1e-7 and balance<.001 and local<1.e-6 and constit<1e-6 and np.isfinite(t80)))
def study(key,g,p,stage,path,fields,force=False):
 if stage==0:
    v=caps(g,p,save_as=(path/(key+'_cap.npz')) if fields else None)
    return dict(**v,**{f'm_{k}':v for k,v in descriptors(op_for(g,p)).items()},mesh=32,dt=0.)
 k,dt={1:(2,.01),2:(2,.005),3:(3,.005),4:(3,.0025),5:(4,.0025),6:(4,.00125)}[stage]
 v=bath(refine(g,k),p,dt,(path/(key+f'_bath{stage}.npz')) if fields and stage in (3,6) else None,path/(key+f'_history{stage}.npz'))
 return dict(mesh=k*8,dt=dt,**v)
def stages(group,r,g,p,i,seq,fields):
 key=r['key']+'_'+str(i);path=F/group;path.mkdir(exist_ok=True)
 out=dict({**r,**p},id=i,digest=g.digest(),wall_s=0.,cpu_s=0.)
 for stage in seq:
    v=timejob(group+'/'+key+'_'+str(stage),study,key,g,p,stage,path,fields,need=5 if stage>=4 else 3)
    for col,x in v.items():
        if col in ['wall_s','cpu_s']:out[col]+=x
        else:out[col+('_'+str(stage) if stage else '')]=x
 return out
