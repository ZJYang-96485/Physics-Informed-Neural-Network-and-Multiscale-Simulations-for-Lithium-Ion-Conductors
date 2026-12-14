from common import *
from scipy.optimize import brentq
from scipy.linalg import eigh_tridiagonal
from src.cathode_transport.fields.contract import Quantity,nondimensional
from src.cathode_transport.design.reference import system,check
from scipy.special import erfc
kb=8.617333262e-5
def slab(q):
    a=np.atleast_1d(q)
    # Semi-infinite short-time limit, exponentially small omitted terms.
    y=4*np.sqrt(a/np.pi);m=a>.008
    k=np.arange(1,43,2)
    y[m]=1-8/np.pi**2*(np.exp(-np.outer(a[m],(np.pi*k)**2))@(k**-2.))
    return y
def discrete(n,q):
    d=np.full(n,2.);d[[0,-1]]=3.
    w,Z=eigh_tridiagonal(d,-np.ones(n-1))
    return 1-np.exp(-q*n*n*w)@(Z.sum(0)**2/n)
def measure():
 t=timer();x=prev('Intrinsic_Parameter_Sources').query("material=='LiCoO2'").copy();assert len(x)==7
 x['s']=x.uncertainty.str.split().str[2].astype(float)
 x['held']=((x.direction=='ab')&(x.T_low==573.15))|((x.direction=='c')&(x.T_low==773.15))
 tab('Tracer_Allocation',x)
 rows=[]
 for d in ['ab','c']:
    q=x.query('direction==@d and not held')
    T=q.T_low.to_numpy();l=np.log(q.reported_value_low.to_numpy());sigma=(q.s/q.reported_value_low).values
    A=np.c_[np.ones(len(T)),-1/(kb*T)]
    cov=np.linalg.inv(A.T@(A/sigma[:,None]**2));b=cov@A.T@(l/sigma**2)
    p=x.query('direction==@d and held').iloc[0];w=np.array([1,-1/(kb*p.T_low)])
    r=np.exp(w@b);sd=(w@cov@w)**.5
    rows.append(dict(axis=d,k=len(q),test_K=p.T_low,E_eV=b[1],formal_se=cov[1,1]**.5,prefactor_m2_s=np.exp(b[0]),pred_m2_s=r,lower_fit=r*np.exp(-1.96*sd),upper_fit=r*np.exp(1.96*sd),meas_m2_s=p.reported_value_low,reported_error=p.s,ratio=r/p.reported_value_low,log_error=np.log10(r/p.reported_value_low)))
 tab('Tracer_Holdout',rows)
 z=x.query('T_low==673.15').set_index('direction')
 ab,c=z.loc['ab'].reported_value_low,z.loc['c'].reported_value_low
 state='O3_LCO_near1_tracer_673.15K'
 def qty(key,v,unit):
    return Quantity(key,v,unit,'reported' if key=='D_tracer' else 'sensitivity','Table 2 or design setting','10.1021/acs.chemmater.3c00359' if key=='D_tracer' else 'V slab','crystal',state)
 D=qty('D_tracer',np.diag([ab,ab,c]),'m2/s')
 try:D.require('D_chemical',state);raise AssertionError
 except ValueError:pass
 target=brentq(lambda q:slab(q)[0]-.8,.01,1.)
 rng=np.random.default_rng(678)
 rows=[];checks=[];projection=[]
 for length in [0.25,1.,2.,4.,6.,8.]:
    L=length*1.e-6
    d,R,P,clock=nondimensional(D,qty('L',L,'m'),qty('normal_resistance',0,'s/m'),qty('sheet_product',0,'m3/s'),'D_tracer',state)
    for axis,k in [('ab',0),('c',2)]:
        D0=d[k,k]*ab
        trial=D0*np.exp(rng.normal(0,z.loc[axis].s/D0,10000))
        t80=target*L**2/trial
        u=slab(900*trial/L**2)
        q=900*D0/L**2
        rows.append(dict(axis=axis,L_um=length,T_K=673.15,D_m2_s=D0,t80_s=target*clock/d[k,k],tlo=np.quantile(t80,.025),thi=np.quantile(t80,.975),uptake900=slab(q)[0],ulo=np.quantile(u,.025),uhi=np.quantile(u,.975),Fo=q,L80_um=1.e6*np.sqrt(900*D0/target)))
        if length==4:
            for n in [128,512,2048]:
                f=discrete(n,q)
                checks.append(dict(axis=axis,n=n,analytic=slab(q)[0],FV=f,abs_error=abs(f-slab(q)[0])))
 tab('Tracer_Slab',rows);tab('Tracer_Slab_Checks',checks)
 for kind in ['basal','axial','series','parallel']:
    for n in [6,12]:
        labels=np.zeros((n,n,n),int)
        if kind=='axial':labels[:]=1
        if kind=='series':labels[n//2:]=1
        if kind=='parallel':labels[:,n//2:]=1
        g=Geometry(labels,np.stack([np.eye(3),np.eye(3)[:,[1,2,0]]]),kind,'A','ideal twin-block control',4.)
        op=system(g,g.tensors(d),0,0);f=op.recover(op.solve('direct'))
        expected={'basal':ab,'axial':c,'series':2/(1/c+1/ab),'parallel':(ab+c)/2}[kind]
        projection.append(dict(kind=kind,n=n,expected=expected,computed=f['G']*ab,rel_error=abs(f['G']*ab/expected-1),**check(op,f)))
 tab('Tracer_3D',projection)
 tab('Experimental_Evidence_Registry',prev('Experimental_Evidence_Registry'))
 done('Experiment',t,uptake80_Fo=target)
if __name__=='__main__':measure()
