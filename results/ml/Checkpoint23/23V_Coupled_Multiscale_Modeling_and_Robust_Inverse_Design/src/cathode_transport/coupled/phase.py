"""Closed periodic Li fraction. No clipping, imposed elastic or reaction term."""
import numpy as np
from scipy.fft import rfftn,irfftn
def initial(n,d,seed,mean):
    rng=np.random.default_rng(seed)
    x=(np.indices((n,)*d)+.5)/n
    noise=np.zeros_like(x[0])
    for k in range(10):
        v=rng.integers(-2,3,d)
        if not np.any(v):continue
        noise+=np.cos(2*np.pi*(np.einsum('i,i...->...',v,x)+rng.random()))
    return mean+.038*noise/noise.std()
def evolve(n,d,dt,seed,mean,omega,kappa,T,ratio,axis,kap_a=1.,L_nm=30.,end=.08,guard=lambda:None):
    rho=4/(291.76e-30);theta=8.617333262e-5*T/omega
    kap=kappa/(rho*omega*1.602176634e-19*(L_nm*1e-9)**2)
    x=initial(n,d,seed,mean)
    a=[np.fft.fftfreq(n,1/n)*2*np.pi]*(d-1)+[np.fft.rfftfreq(n,1/n)*2*np.pi]
    k2=[k**2 for k in np.meshgrid(*a,indexing='ij',sparse=True)]
    M=sum(k*(1 if i==axis else ratio) for i,k in enumerate(k2))
    K=kap*sum(k*(kap_a if i==axis else 1) for i,k in enumerate(k2))
    h=rfftn(x);b=3.;den=1+dt*M*(K+b)
    rows=[];out=[];steps=int(round(end/dt));energy=[];mins=[];maxs=[];mass=[]
    for j in range(steps+1):
        if j%100==0:guard()
        assert x.min()>0 and x.max()<1 and np.isfinite(x).all(),(n,j,x.min(),x.max())
        grad=irfftn(K*h,s=x.shape)
        chem=theta*np.log(x/(1-x))+1-2*x
        f=theta*(x*np.log(x)+(1-x)*np.log1p(-x))+x*(1-x)
        E=(f+.5*x*grad).mean()
        energy.append(E);mins.append(x.min());maxs.append(x.max());mass.append(x.mean())
        if j%(steps//8)==0:
            flag=x>.5
            area=sum((flag!=np.roll(flag,1,i)).mean()*n for i in range(d))
            rows.append(dict(t=j*dt,mass=x.mean(),energy=E,interface=.5*(x*grad).mean(),tv_area=area,mixed=((x>.2)&(x<.8)).mean(),rich=flag.mean(),sd=x.std(),lo=x.min(),hi=x.max()))
            out.append([x,chem+grad])
        if j<steps:
            h=(h-dt*M*rfftn(chem-b*x))/den
            x=irfftn(h,s=x.shape)
    summary=dict(n=n,dt=dt,d=d,theta=theta,kap=kap,mass_error=np.max(abs(np.array(mass)-mean)),max_dE=max(np.diff(energy)),min_all=min(mins),max_all=max(maxs),**rows[-1])
    return summary,rows,np.asarray(out)
def block(x,f):
    a=x.reshape(tuple(y for n in x.shape for y in (n//f,f)))
    return a.mean(axis=tuple(np.arange(x.ndim)*2+1))

