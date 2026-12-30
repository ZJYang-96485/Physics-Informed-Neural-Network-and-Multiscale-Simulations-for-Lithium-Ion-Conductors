"""Deterministic calibration and causal CC-CV model for the 24O MJ1 test.

This module implements the common 24N cell README specification. All learned
quantities depend exclusively on the development arrays passed into calibrate.
The recorded evaluation prefix is used only by predict.
"""
from dataclasses import dataclass
import math
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import brentq, lsq_linear
from scipy.signal import lfilter
from records import PLAN, AMP, REGIMES, TRAIN, T0, T1, require, payload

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

def normalized(defs,times):
    tau=np.array([times(v) for v in defs.values()])
    b=np.array([v['b'] for v in defs.values()])
    require(len(tau)==4 and np.all(tau==tau[0]) and np.all(b>=0) and np.all(b.sum(1)>0),'Mode support')
    return tau[0],(b/b.sum(1,keepdims=True)).mean(0,keepdims=True)

def bases(arms,coeff,kit):
    omega=math.exp(float(np.mean(np.log([v['omega_per_s'] for v in arms.values()]))))
    lam=np.array([brentq(lambda x:math.tan(x)-x,j*math.pi,(j+.5)*math.pi-1e-7) for j in range(1,65)])
    w=10/lam**2
    old=normalized(arms,lambda v:np.array(v['tau_star'])*4000)
    new=normalized(coeff,lambda v:v['tau_s'])
    require(len(old[0])==7 and len(new[0])==37 and np.allclose(new[0],kit['tau_s'],atol=1e-12,rtol=1e-14)
            and np.allclose(new[1][0],kit['terminal_weights'],atol=1e-14,rtol=1e-14),'Weights do not match the kit')
    return {'area':Modes(np.empty(0),np.empty((0,0))),
            'sphere':Modes(np.r_[1/(lam**2*omega),0],np.r_[w,1-w.sum()][None,:]),
            'electrical':Modes(np.array([20.,200.]),np.eye(2)),
            'kernel':Modes(*old), 'be37':Modes(*new,True),'exp37':Modes(*new)}

def base(y):
    i=y[:,1]
    x=(y[:,3]-y[0,3])/3
    return np.column_stack([np.ones(len(y)),x,i*(1-x),i*x,np.arcsinh(i/3.5),y[:,4]-25])

def regression(x,y):
    n=x.shape[1]-6
    r=lsq_linear(x,y,bounds=(F['lo']+[0.]*n,F['hi']+[.2]*n),tol=1e-12)
    require(r.success,'Calibration failed')
    return r

def rms(y):
    return float(np.mean(y**2)**.5)

def calibrate(dev,reference,regime,basis):
    """Fit from a restricted training dictionary, including the thermal model."""
    train=REGIMES[regime]['train']
    require(list(dev)==[(c,s) for c in TRAIN for s in train],'Unexpected calibration data')
    U=np.maximum.accumulate(gaussian_filter1d(reference,3.))
    X,Y,heat,rates=[],[],[],[]
    dynamic={name:[] for name in basis}
    temperatures,currents,capacities=[],[],[]
    for y in dev.values():
        select=slice(5,None,5)
        q=y[:,3]-y[0,3]
        require(q.min()>=0 and q.max()<=3,'Calibration beyond C/20 grid')
        X.append(base(y)[select])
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
    info=dict(training_steps=train,thermal=thermal.x,thermal_bounds=thermal.active_mask,thermal_rows=len(thermal.fun),
              thermal_rmse_K_s=rms(thermal.fun),rows=len(Y),reference_sha256=payload(U),
              I_A=[min(currents),max(currents)],T_C=[min(temperatures),max(temperatures)],
              q_Ah=[min(capacities),max(capacities)],fits={})
    profiles,columns,pairs=[],[],[]
    all_features={}
    area_error=None
    for name,m in basis.items():
        H=np.vstack(dynamic[name])
        M=np.column_stack([X,H])
        r=regression(M,Y)
        if name=='area':
            area_error=M@r.x-Y
        info['fits'][name]=dict(beta=r.x,active_bounds=r.active_mask,rank=int(np.linalg.matrix_rank(M)),
            ncols=M.shape[1],condition=float(np.linalg.cond(M)),train_rmse_mV=1e3*rms(M@r.x-Y),
            projected_optimality=r.optimality)
        for j,h in enumerate(H.T):
            label=f'{name}_{j+1}'
            all_features[label]=h
            residual=h-X@np.linalg.lstsq(X,h,rcond=None)[0]
            columns.append(dict(regime=regime,feature=label,rms_A=rms(h),residual_rms_A=rms(residual),
                      R2_base=1-(rms(residual)/np.std(h))**2,gain_mohm=1e3*r.x[6+j],
                      bound=int(r.active_mask[6+j]),area_gradient_mV2_per_mohm=2*np.mean(h*area_error*1e3)))
        if H.shape[1]==1:
            for g in F['gain_profile_mohm']:
                fit=regression(X,Y-H[:,0]*(g*.001))
                profiles.append(dict(regime=regime,model=name,fixed_mohm=g,train_rmse_mV=1e3*rms(fit.fun),
                                     active_base=int(np.count_nonzero(fit.active_mask))))
    for j,(name,h) in enumerate(all_features.items()):
        for other,z in list(all_features.items())[:j]:
            pairs.append(dict(regime=regime,first=other,second=name,correlation=np.corrcoef(h,z)[0,1]))
    templates={}
    if regime=='all':
        for s in REGIMES[regime]['test']:
            team=[]
            for c in TRAIN:
                z=dev[c,s][T0:,1:].copy()
                z[:,[2,4]]-=z[0,[2,4]]
                team.append(z)
            templates[s]=np.mean(team,axis=0)
    return (U,info,basis,templates),(profiles,columns,pairs)

def prefix(raw):
    y=raw[raw[:,0]<=T0]
    require(np.array_equal(y[:,0],np.arange(T0+1)) and np.isfinite(y).all(),'Bad prefix')
    require(np.max(y[:,2])<4.1995,'Already voltage limited')
    return y

def area_offset(y,U,info):
    q=y[:,3]-y[0,3]
    require(q.min()>=0 and q.max()<=3,'Prefix beyond C/20 grid')
    v=np.interp(q,GRID,U)+base(y)@info['fits']['area']['beta']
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
    gain=params[6:]@modes.weights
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
            v=u+b0+bq*charge/3+i*(rl+(rh-rl)*charge/3)+ba*math.asinh(i/3.5)+bt*(temp-25)+bias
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
