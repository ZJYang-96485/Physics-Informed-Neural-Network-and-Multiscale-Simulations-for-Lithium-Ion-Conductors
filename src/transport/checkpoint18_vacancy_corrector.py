"""Independent relative-coordinate solution for a SYNTHETIC single vacancy.

For a homogeneous periodic lattice, the vacancy position relative to one tagged
ion is a Markov chain with M-1 states. A vacancy exchange with the tag changes
that relative vector to its negative and moves the tag in the opposite vacancy
direction. This translation reduction avoids enumerating M*(M-1) tagged states.
The Poisson corrector gives asymptotic tracer diffusion without Monte Carlo
sampling. No real-material rates, labels or ML models are generated.
"""
import numpy as np
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import LinearOperator,cg


def single_vacancy_relative_diffusion(shape=(4,4,4),rate_by_axis=(1.,1.,1.),
                                     spacing_A=1.,rtol=1e-12,max_sites=300000):
    if len(shape)!=3 or any(int(L)!=L or L<1 or L==2 for L in shape):
        raise ValueError('Active periodic axes require integer size at least three')
    shape=tuple(int(L) for L in shape);M=int(np.prod(shape));N=M-1
    rates_axis=np.asarray(rate_by_axis,float)
    if M<3 or M>max_sites or rates_axis.shape!=(3,) or not np.isfinite(rates_axis).all() or np.any(rates_axis<=0):
        raise ValueError('Nontrivial lightweight synthetic cell and positive finite rates required')
    if not np.isfinite(spacing_A) or spacing_A<=0 or not 0<rtol<1:
        raise ValueError('Positive spacing and meaningful solver tolerance required')
    coordinates=np.array(list(np.ndindex(shape)),int)[1:]
    rows=[];columns=[];rates=[];jumps=[]
    for axis,L in enumerate(shape):
        if L==1:continue
        for sign in [-1,1]:
            delta=np.zeros(3,int);delta[axis]=sign
            dest=(coordinates+delta)%shape
            exchange=np.all(dest==0,axis=1)
            dest[exchange]=(-coordinates[exchange])%shape
            index=np.ravel_multi_index(dest.T,shape)-1
            if np.any(index<0):raise RuntimeError('Relative vacancy coincided with the tag')
            displacement=np.zeros((N,3));displacement[exchange,axis]=-sign*spacing_A*1e-10
            rows.extend(range(N));columns.extend(index.tolist())
            rates.extend([rates_axis[axis]]*N);jumps.extend(displacement)
    row=np.array(rows,int);col=np.array(columns,int);rate=np.array(rates,float);jump=np.array(jumps,float)
    off=coo_matrix((rate,(row,col)),shape=(N,N)).tocsr()
    Q=off-diags(np.asarray(off.sum(axis=1)).ravel())
    if abs(Q-Q.T).max()>1e-13*rate.max():raise RuntimeError('Uniform-equilibrium relative chain lost reversibility')
    drift=np.zeros((N,3));np.add.at(drift,row,rate[:,None]*jump)
    reference_rate=float(rates_axis.max())
    operator=LinearOperator((N,N),matvec=lambda x:-Q@x+reference_rate*x.mean(),dtype=float)
    diagonal=-Q.diagonal()+reference_rate/N
    preconditioner=LinearOperator((N,N),matvec=lambda x:x/diagonal,dtype=float)
    corrector=np.zeros((N,3));iterations=[]
    for axis in range(3):
        if shape[axis]==1:iterations.append(0);continue
        counter=[0]
        def count(_):counter[0]+=1
        solution,status=cg(operator,drift[:,axis],M=preconditioner,rtol=rtol,atol=0,
                           maxiter=max(1000,20*max(shape)),callback=count)
        if status!=0:raise RuntimeError(f'Relative vacancy Poisson solve did not converge: {status}')
        corrector[:,axis]=solution-solution.mean();iterations.append(counter[0])
    corrected=jump+corrector[col]-corrector[row]
    tensor=np.einsum('e,ei,ej->ij',rate,corrected,corrected)/(2*N)
    charge=np.diag([rates_axis[a]*spacing_A**2*1e-20/N if shape[a]>1 else 0. for a in range(3)])
    haven=np.full(3,np.nan)
    active=np.diag(charge)>0;haven[active]=np.diag(tensor)[active]/np.diag(charge)[active]
    return dict(D_tracer_tensor_m2_s=tensor,D_charge_tensor_m2_s=charge,Haven_ratio_by_axis=haven,
        relative_states=N,explicit_ion_count=N,vacancy_count=1,total_sites=M,
        vacancy_fraction=1/M,configuration_events=len(rate),CG_iterations_by_axis=iterations,
        Poisson_residual_m_s=float(np.max(abs(Q@corrector+drift))),
        provenance='synthetic homogeneous single-vacancy periodic lattice; independent relative-coordinate corrector',
        material_prediction=False,
        caveat='finite canonical periodic cell; do not equate every finite-cell Haven ratio with a bulk dilute-vacancy correlation factor')
