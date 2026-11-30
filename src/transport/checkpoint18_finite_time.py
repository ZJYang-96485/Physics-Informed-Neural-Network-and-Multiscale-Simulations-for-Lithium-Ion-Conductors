"""Exact finite-time moments for a small reversible SYNTHETIC vacancy model.

For uniform stationary weights, -Q=U diag(lambda) U.T and B=U.T*b/sqrt(N).
D(t)=D(infinity)+sum_m B_m outer B_m * (1-exp(-lambda_m*t))/(lambda_m²*t).
The correction is positive semidefinite. This follows from the backward first/
second-moment equations; the asymptotic corrector is the Trinkle2018 variational
solution. No finite-time value is treated as a real-material transport label.
"""
import numpy as np
from .checkpoint18_vacancy_corrector import single_vacancy_relative_diffusion


def single_vacancy_finite_time(shape,rate_by_axis,times_s,spacing_A=1.):
    if len(shape)!=3 or any(int(L)!=L or L<1 or L==2 for L in shape):
        raise ValueError('Three sizes, active axes at least3 required')
    shape=tuple(int(L) for L in shape);M=int(np.prod(shape));N=M-1
    rates=np.asarray(rate_by_axis,float);times=np.asarray(times_s,float)
    if not 2<=N<=511 or rates.shape!=(3,) or not np.isfinite(rates).all() or np.any(rates<=0):
        raise ValueError('Small finite synthetic quotient and positive finite rates required')
    if times.ndim!=1 or not len(times) or not np.isfinite(times).all() or np.any(times<=0) or not np.isfinite(spacing_A) or spacing_A<=0:
        raise ValueError('Finite positive observation times and spacing required')
    coordinates=np.array(list(np.ndindex(shape)),int)[1:];Q=np.zeros((N,N));drift=np.zeros((N,3));second=np.zeros((3,3))
    for i,r in enumerate(coordinates):
        for axis,L in enumerate(shape):
            if L==1:continue
            for sign in [-1,1]:
                delta=np.zeros(3,int);delta[axis]=sign;destination=(r+delta)%shape;jump=np.zeros(3)
                if np.all(destination==0):destination=(-r)%shape;jump[axis]=-sign*spacing_A*1e-10
                j=int(np.ravel_multi_index(destination,shape)-1);rate=float(rates[axis])
                Q[i,j]+=rate;Q[i,i]-=rate;drift[i]+=rate*jump;second+=rate*np.outer(jump,jump)/N
    if np.max(abs(Q-Q.T))>1e-12*rates.max() or np.max(abs(drift.mean(axis=0)))>1e-12*rates.max()*spacing_A*1e-10:
        raise AssertionError('Relative process is not uniform reversible equilibrium')
    eigenvectors_values=np.linalg.eigh(-Q);eigenvalues,U=eigenvectors_values
    positive=eigenvalues>1e-11*rates.max()
    if sum(~positive)!=1:raise ValueError('Exactly one stationary mode required; disconnected or ill-conditioned process')
    lam=eigenvalues[positive];B=(U[:,positive].T@drift)/np.sqrt(N)
    outer=np.einsum('mi,mj->mij',B,B);uncorrelated=second/2
    asymptotic=uncorrelated-np.einsum('m,mij->ij',1/lam,outer)
    independent=single_vacancy_relative_diffusion(shape,rates,spacing_A=spacing_A)
    if not np.allclose(asymptotic,independent['D_tracer_tensor_m2_s'],rtol=1e-9,atol=1e-32):
        raise AssertionError('Spectral and independent Poisson limits differ')
    tensors=[]
    for t in times:
        weights=-np.expm1(-lam*t)/(lam**2*t)
        tensors.append(asymptotic+np.einsum('m,mij->ij',weights,outer))
    return dict(times_s=times,D_tracer_finite_time_tensors_m2_s=np.array(tensors),
        D_tracer_asymptotic_tensor_m2_s=asymptotic,D_tracer_uncorrelated_tensor_m2_s=uncorrelated,
        D_charge_tensor_m2_s=independent['D_charge_tensor_m2_s'],
        slowest_relaxation_time_s=1/float(lam.min()),relative_states=N,
        primary_material_label=False,provenance='synthetic finite-canonical single-vacancy relative process; exact spectral moment calculation',
        definition='E[dr_tag outer dr_tag]/(2t) in stationary equilibrium; not the instantaneous derivative MSD/2')
