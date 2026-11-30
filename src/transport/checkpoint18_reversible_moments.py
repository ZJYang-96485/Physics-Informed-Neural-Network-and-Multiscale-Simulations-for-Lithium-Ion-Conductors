"""Finite-time moments of a small reversible periodic jump process.

For S=diag(sqrt(pi)) Q diag(1/sqrt(pi)), -S=U lambda U.T and
B=U.T diag(sqrt(pi)) b, equilibrium detailed balance gives
D(t)=D_inf + sum B_m outer B_m (1-exp(-lambda_m*t))/(n*lambda_m²*t).
Here n is an explicitly chosen current normalization, not a fitted parameter.
All supplied rates must already be physical/accepted for material use. This
checkpoint uses the solver ONLY for synthetic algorithm validation.
"""
import numpy as np


def reversible_finite_time(network,stationary_probability,times_s,normalization_count=1):
    network.validate();source,target,d=network.arrays() # ExplicitNetwork returns meters.
    pi=np.asarray(stationary_probability,float);times=np.asarray(times_s,float)
    N=len(network.fractional_sites);rates=np.asarray(network.rates_s,float)
    if N>1024 or pi.shape!=(N,) or not np.isfinite(pi).all() or np.any(pi<=0) or not np.isclose(pi.sum(),1.,rtol=0,atol=1e-12):
        raise ValueError('Small process and explicit normalized positive equilibrium probabilities required')
    if times.ndim!=1 or not len(times) or not np.isfinite(times).all() or np.any(times<=0):
        raise ValueError('Finite positive observation times required')
    if isinstance(normalization_count,bool) or int(normalization_count)!=normalization_count or normalization_count<1:
        raise ValueError('Positive integer current normalization required')
    lookup={e:i for i,e in enumerate(network.edges)}
    for index,e in enumerate(network.edges):
        reverse=lookup.get(e.reverse())
        if reverse is None or not np.isclose(pi[e.source]*rates[index],pi[e.target]*rates[reverse],rtol=1e-10,atol=0):
            raise ValueError('Explicit reverse-event equilibrium balance required')
    Q=np.zeros((N,N));b=np.zeros((N,3));D0=np.zeros((3,3))
    for i,j,k,jump in zip(source,target,rates,d):
        Q[i,j]+=k;Q[i,i]-=k;b[i]+=k*jump;D0+=pi[i]*k*np.outer(jump,jump)/(2*normalization_count)
    root=np.sqrt(pi);S=root[:,None]*Q/root[None,:]
    if not np.allclose(S,S.T,rtol=1e-10,atol=1e-12*max(rates)):
        raise ValueError('Generator does not satisfy the reversible equilibrium transform')
    lam,U=np.linalg.eigh(-S);threshold=1e-11*max(rates)
    if np.any(lam< -threshold) or np.count_nonzero(lam<=threshold)!=1:
        raise ValueError('Single connected, numerically resolved stationary mode required')
    if np.linalg.norm(pi@b)>1e-10*max(rates)*max(np.linalg.norm(d,axis=1)):
        raise ValueError('Nonzero equilibrium drift')
    positive=lam>threshold;lam=lam[positive];B=U[:,positive].T@(root[:,None]*b)
    outer=np.einsum('mi,mj->mij',B,B)/normalization_count
    Dinf=D0-np.einsum('m,mij->ij',1/lam,outer)
    tensors=[]
    for t in times:
        weights=-np.expm1(-lam*t)/(lam**2*t)
        tensors.append(Dinf+np.einsum('m,mij->ij',weights,outer))
    return dict(times_s=times,finite_time_D_tensors_m2_s=np.array(tensors),
        asymptotic_D_tensor_m2_s=Dinf,uncorrelated_jump_D_tensor_m2_s=D0,
        slowest_relaxation_time_s=1/float(lam.min()),normalization_count=int(normalization_count),
        equilibrium_probability=pi,primary_material_label=False,
        scope='exact finite-time equilibrium moments for a declared complete reversible periodic rate graph; no rates inferred from geometry')
