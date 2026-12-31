"""Deterministic calibration and causal CC-CV model for the 24P MJ1 test.

Adapted from 24O/cell/model.py. A single nested quadratic alternative is provided. All learned
quantities depend exclusively on the development arrays passed into calibrate.
The recorded evaluation prefix is used only by predict.
"""
from dataclasses import dataclass
import math
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import brentq, lsq_linear
from scipy.signal import lfilter
from common import *
PLAN=read(DATA/"base.json")

F=PLAN['fit']
LIMIT=PLAN['forecast']['criteria']
GRID=np.arange(3001)*.001

@dataclass
class Modes:
    tau: np.ndarray
    weights: np.ndarray
    be: bool=False

    def attenuation(self,h):
        if self.be:
            return self.tau/(self.tau+h)
        return np.array([math.exp(-h/t) if t else 0. for t in self.tau])

    def history(self,y):
        if not len(self.tau):
            return np.empty((len(y),0))
        forcing=.5*(y[:-1,1]+y[1:,1])
        return np.column_stack([np.r_[0.,lfilter([1-a],[1,-a],forcing)] for a in self.attenuation(1.)])

    def terms(self,y):
        return self.history(y)@self.weights.T

def bases():
    return {k:Modes(np.asarray(v['tau']), np.asarray(v['weights']).reshape(len(v['weights']),len(v['tau'])), v['be'])
            for k,v in read(DATA/'basis.json').items()}

def base(y,form):
    i=y[:,1]
    x=(y[:,3]-y[0,3])/3
    X=[np.ones(len(y)),x,i*(1-x),i*x,np.arcsinh(i/3.5),y[:,4]-25]
    if form=='quadratic':
        X[2:4]=[i*(1-x)**2,i*x*x]
        X.append(2*i*x*(1-x))
    return np.column_stack(X)

def regression(x,y,form):
    lo=list(F['lo'])
    hi=list(F['hi'])
    if form=='quadratic':
        lo.append(.001)
        hi.append(.2)
    n=x.shape[1]-len(lo)
    r=lsq_linear(x,y,bounds=(lo+[0.]*n,hi+[.2]*n),tol=1e-12)
    require(r.success,'Calibration failed')
    return r

def rms(y):
    return float(np.mean(y**2)**.5)

def calibrate(dev,reference,regime,basis,form,trim):
    """Fit from a restricted training dictionary, including the thermal model."""
    train=REGIMES[regime]['train']
    require(all(c in TRAIN and s in train for c,s in dev),'Production data in development fit')
    require(len(dev)==4*len(train)-(2 if trim else 0),'Missing calibration rows')
    U=np.maximum.accumulate(gaussian_filter1d(reference,3.))
    X,Y,heat,rates=[],[],[],[]
    dynamic={name:[] for name in basis}
    temperatures,currents,capacities=[],[],[]
    for y in dev.values():
        select=slice(5,None,5)
        q=y[:,3]-y[0,3]
        require(q.min()>=0 and q.max()<=3,'Calibration beyond C/20 grid')
        X.append(base(y,form)[select])
        Y.append((y[:,2]-np.interp(q,GRID,U))[select])
        for name,m in basis.items():
            dynamic[name].append(m.terms(y)[select])
        i=(y[:-1,1]+y[1:,1])*.5
        t=(y[:-1,4]+y[1:,4])*.5
        heat.append(np.column_stack([i*i,i,25-t]).reshape(-1,20,3).mean(axis=1))
        rates.append(np.diff(y[::20,4])/20)
        temperatures.extend(y[:,4])
        currents.extend(y[:,1])
        capacities.extend(q)
    X,Y=np.vstack(X),np.hstack(Y)
    thermal=lsq_linear(np.vstack(heat),np.hstack(rates),bounds=(F['thermal_lo'],F['thermal_hi']))
    require(thermal.success,'Thermal fit failed')
    info=dict(form=form,trim=trim,training_steps=train,thermal=thermal.x,thermal_bounds=thermal.active_mask,thermal_rows=len(thermal.fun),
              thermal_rmse_K_s=rms(thermal.fun),rows=len(Y),reference_sha256=payload(U),
              I_A=[min(currents),max(currents)],T_C=[min(temperatures),max(temperatures)],
              q_Ah=[min(capacities),max(capacities)],fits={})
    p=X.shape[1]
    info['base_rank']=int(np.linalg.matrix_rank(X))
    info['training_inputs']={f'{c}_{s}':payload(y) for (c,s),y in dev.items()}
    for name,m in basis.items():
        H=np.vstack(dynamic[name])
        M=np.column_stack([X,H])
        r=regression(M,Y,form)
        info['fits'][name]=dict(beta=r.x,active_bounds=r.active_mask,rank=int(np.linalg.matrix_rank(M)),
            ncols=M.shape[1],condition=float(np.linalg.cond(M)),train_rmse_mV=1e3*rms(M@r.x-Y),
            projected_optimality=r.optimality)
        info['fits'][name]['memory_R2_base']=[float(1-np.var(h-X@np.linalg.lstsq(X,h,rcond=None)[0])/np.var(h)) for h in H.T]
    templates={}
    if regime=='all':
        for s in REGIMES[regime]['test']:
            team=[]
            for c in TRAIN:
                if (c,s) not in dev:
                    continue
                z=dev[c,s][T0:,1:].copy()
                z[:,[2,4]]-=z[0,[2,4]]
                team.append(z)
            templates[s]=np.mean(team,axis=0)
    return U,info,basis,templates

def prefix(raw):
    y=raw[raw[:,0]<=T0]
    require(np.array_equal(y[:,0],np.arange(T0+1)) and np.isfinite(y).all(),'Bad prefix')
    require(np.max(y[:,2])<4.1995,'Already voltage limited')
    return y

def area_offset(y,U,info):
    q=y[:,3]-y[0,3]
    require(q.min()>=0 and q.max()<=3,'Prefix beyond C/20 grid')
    v=np.interp(q,GRID,U)+base(y,info['form'])@info['fits']['area']['beta']
    return float(np.median((y[:,2]-v)[180:]))

def predict(raw,s,name,h,calibration,rc=False,probe=False):
    """Each immutable trial uses only the committed state and candidate endpoint I."""
    y=prefix(raw)
    command=AMP[s]
    require(abs(np.median(y[5:25,1])-command)<.01,'Command mismatch')
    U,info,basis,templates=calibration
    I,V,_,T,_=y[-1,1:]
    q0=y[-1,3]-y[0,3]
    q=q0
    energy=0.
    pred=[[I,V,0.,T,0.]]
    summary=dict(offset_mV=None,cv_s=None,stop_s=None,q_start_Ah=q0,roots=0,commits=0,
                 root_error_V=None,heat_error_K=None,charge_error_Ah=None,work_error_Wh=None)
    if name=='rate':
        result=templates[s].copy()
        result[0]=pred[0]
        return result,summary
    bias=area_offset(y,U,info)
    params=info['fits'][name]['beta']
    b0,bq,rl,rh,ba,bt=params[:6]
    modes=basis[name]
    a,k,l=info['thermal']
    decay=math.exp(-l*h)
    exposure=-math.expm1(-l*h)/l
    quadratic=info['form']=='quadratic'
    gain=params[7 if quadratic else 6:]@modes.weights
    if probe:
        gain=.001*modes.weights[0]
    if rc:
        require(name=='be37','RC identity only applies to BE37')
        # Store voltage in each RC branch. Update the 240 s prefix without lfilter.
        branch=np.zeros_like(gain)
        for mid in (y[:-1,1]+y[1:,1])*.5:
            branch=(modes.tau*branch+gain*mid)/(modes.tau+1)
        ref=modes.history(y)[-1]*gain
        require(np.max(abs(branch-ref))<1e-11,'Independent prefix RC mismatch')
    else:
        state=modes.history(y)[-1].copy()
        atten=modes.attenuation(h)
        new_gain=float(gain@(1-atten))
    heat_error=root_error=0.
    charges=[]
    works=[]
    for j in range(1,int((T1-T0)/h)+1):
        tick=T0+j*h
        if not rc:
            old=state*atten
            old_gain=float(gain@old)
        def trial(i):
            mid=.5*(I+i)
            charge=q+mid*h/3600
            r=charge*1000
            idx=int(r)
            require(0<=r<3000,'Outside reference domain')
            u=U[idx]+(r-idx)*(U[idx+1]-U[idx])
            temp=25+(T-25)*decay+exposure*(a*mid**2+k*mid)
            if quadratic:
                x=charge/3
                resistance=rl*(1-x)**2+2*params[6]*x*(1-x)+rh*x*x
            else:
                resistance=rl+(rh-rl)*charge/3
            v=u+b0+bq*charge/3+i*resistance+ba*math.asinh(i/3.5)+bt*(temp-25)+bias
            if rc:
                v+=float(np.sum((modes.tau*branch+h*gain*mid)/(modes.tau+h)))
            else:
                v=v+old_gain+new_gain*mid
            return v,temp,charge,mid
        if summary['stop_s'] is not None:
            i=0.
        elif trial(command)[0]<=4.2:
            i=command
        else:
            if summary['cv_s'] is None:
                summary['cv_s']=tick
            require(trial(0.)[0]<=4.2,f'No endpoint bracket at step {s}, {tick} s')
            i=brentq(lambda z:trial(z)[0]-4.2,0.,command,xtol=1e-10)
            summary['roots']+=1
            root_error=max(root_error,abs(trial(i)[0]-4.2))
            if i<=.175:
                summary['stop_s']=tick
        v,temp,charge,mid=trial(i)
        require(0<=i<=command and v<=4.2+LIMIT['root_residual_V'],'Infeasible controller')
        heat_error=max(heat_error,abs((temp-T)-exposure*(a*mid**2+k*mid-l*(T-25))))
        energy+=(I*V+i*v)*h/7200
        charges.append((I+i)*.5)
        works.append((I*V+i*v)*.5)
        if rc:
            branch=(modes.tau*branch+h*gain*mid)/(modes.tau+h)
        else:
            state=old+(1-atten)*mid
        I,V,q,T=i,v,charge,temp
        summary['commits']+=1
        if float(tick).is_integer():
            pred.append([I,V,q-q0,T,energy])
    dq=abs(math.fsum(charges)*h/3600-(q-q0))
    de=abs(math.fsum(works)*h/3600-energy)
    require(dq<LIMIT['charge_residual_Ah'] and de<LIMIT['energy_residual_Wh'] and
            heat_error<LIMIT['thermal_residual_K'] and root_error<LIMIT['root_residual_V'],'Controller closure')
    summary.update(offset_mV=bias*1e3,root_error_V=root_error,heat_error_K=heat_error,charge_error_Ah=dq,work_error_Wh=de)
    return np.array(pred),summary
