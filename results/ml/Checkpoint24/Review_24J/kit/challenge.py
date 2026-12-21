"""24J geometry-only orientation contrast selection. No transport outcomes.

Call choose(base, panels, direction). base holds 9 cardinal axes, one per grain.
panels is a list of (volume, exterior, slot), one tuple for each geometry grid.
volume is length 9. Each area table is 9 x 3, summed by grain and UNsigned
Cartesian face-normal axis under the 24I staircase convention. Direction
is fixed before generating a network. None means no admissible alternative.
"""
import itertools
import numpy as np

def choose(base, panels, direction):
    if direction not in (1,-1) or len(panels)<2:raise ValueError('Need a fixed sign and at least two panels')
    base=np.asarray(base)
    if base.shape!=(9,) or base.dtype.kind not in 'iu' or not np.isin(base,[0,1,2]).all():
        raise ValueError('Expected nine integer slow axes')
    # Enumerate all distinct permutations of this multiset in fixed order.
    configs=np.array(list(itertools.product(range(3),repeat=9)),dtype=np.int8)
    configs=configs[np.all(np.sort(configs,axis=1)==np.sort(base),axis=1)]
    A=np.eye(3)[configs]-np.eye(3)[base]
    valid=np.ones(len(A),dtype=bool)
    margins=[];stats=[]
    for v,E,S in panels:
        v,E,S=[np.asarray(t,dtype=float) for t in (v,E,S)]
        if v.shape!=(9,) or E.shape!=(9,3) or S.shape!=(9,3):raise ValueError('Check array shapes')
        if any(not np.isfinite(t).all() or (t<0).any() or t.sum()<=0 for t in (v,E,S)) or (v<=0).any():
            raise ValueError('Require all grains present and positive total areas')
        normal=lambda area:-.875*np.einsum('ijk,jk->i',A,area)/area.sum()
        e=normal(E);s=normal(S)
        mismatch=.875*np.max(abs(np.einsum('ijk,j->ik',A,v/v.sum())),axis=1)
        valid &= (mismatch<=.05)&(direction*e>=.01)&(direction*s>=.01)
        margins.append(np.minimum(direction*e,direction*s))
        stats.append(np.column_stack((e,s,mismatch)))
    if not valid.any():return None
    j=int(np.argmax(np.where(valid,np.min(margins,axis=0),-np.inf)))
    return dict(alternate=configs[j].astype(int).tolist(),eligible=int(valid.sum()),
                changes_E_S_max_volume_shift=[v[j].tolist() for v in stats])

def wave(t,q):
    """Alternative cumulative history W from Rb sampled on the solver schedule."""
    t=np.asarray(t,float);q=np.asarray(q,float)
    if t.ndim!=1 or q.shape!=t.shape or t.size<4 or not np.isfinite(t+q).all():
        raise ValueError('Bad input shape or values')
    if t[0]!=0 or q[0]!=0 or t[-1]!=900 or 800 not in t or min(np.diff(t))<=0 or min(np.diff(q))<0:
        raise ValueError('Check origin, order and join')
    end=q[t==800][0]
    if end<=0:raise ValueError('No loss before join')
    a=t<800;x=q[a]/end
    w=q.copy()
    w[a]+=end*1.6*x*x*(1-x)**2*(1-2*x)
    if not (np.all(np.diff(w)>=0) and np.any(w>q) and np.any(w<q)):raise ValueError('Check signed lobes')
    if not np.array_equal(np.diff(w)[t[:-1]>=800],np.diff(q)[t[:-1]>=800]):raise ValueError('Tail mismatch')
    return w

def signed_score(pred,ref,vol,allowance):
    """Score N x 3 aligned contrast vectors. Qualify geometry and contributors upstream.
    allowance is the nonnegative RMS bound in the same physical units as ref.
    """
    p,r,w=[np.asarray(v,float) for v in (pred,ref,vol)]
    if p.shape!=r.shape or p.shape!=(w.size,3) or w.ndim!=1 or not w.size:
        raise ValueError('Check dimensions')
    if not all(np.isfinite(a).all() for a in (p,r,w)) or min(w)<=0 or allowance<0 or not np.isfinite(allowance):
        raise ValueError('Need finite data and positive weights')
    def ip(a,b):return float(np.einsum('ij,ij,i->',a,b,w)/w.sum())
    norm=lambda a:float(np.sqrt(ip(a,a)))
    err=norm(p-r);den=norm(r);npred=norm(p);ok=den>allowance
    return dict(abs_rms=err,ref_rms=den,relative=err/den if ok else None,
                cosine=ip(p,r)/(den*npred) if ok and npred>0 else None,
                conservative_upper=(err+allowance)/(den-allowance) if ok else None,
                min_gain_vs_zero=den-err-2*allowance if ok else None)

if __name__=='__main__':
    base=[0,1,2]*3;v=np.ones(9);E=np.eye(3)[base]
    a=choose(base,[(v,E,E)]*2,1)
    assert a and choose(a['alternate'],[(v,E,E)]*2,-1)
    assert choose(base,[(v,E,1-E)]*2,1) is None
    t=np.unique(np.r_[np.arange(0,901,5),144])
    q=t/3200
    assert np.array_equal(wave(t,q)[t>=800],q[t>=800])
    J=np.array([[2,3,0],[0,-2,3.]])
    assert signed_score(-J,J,[2,1],0)['relative']==2
    assert signed_score(0*J,J,[2,1],0)['relative']==1
    assert signed_score(J,0*J,[2,1],0)['relative'] is None
    assert signed_score(J,J,[2,1],.01)['abs_rms']==0
    print('Synthetic selection, waveform and signed-score checks passed')
