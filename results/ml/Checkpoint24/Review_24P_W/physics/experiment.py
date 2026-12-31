"""Reproduce a paired history, optionally extracting sparse signed 3D events. Runs offline."""
import json,sys,gzip
from pathlib import Path
from solver import *
from shape import sites
ROOT=Path(__file__).resolve().parent
PROTOCOL=json.loads((ROOT.parent/'protocol.json').read_bytes())
ARMS=PROTOCOL['arm']
def snapshot(p,I):
    sh=p.op.g
    a=p.fixed(I)
    _,slow=sites(sh.parent)
    orient=slow[sh.texture][sh.grain]
    # outward surface incl. blocked pixels, full planar end face and a fixed subset of the slot
    m=np.isclose(p.pt[:,0],.5,rtol=0,atol=1e-10)|(p.slot & (np.arange(len(p.pt))%7==0))
    sel=p.a[m]
    outer=np.c_[p.pt[m]*4,p.A[m]*L**2,sh.grain[sel],orient[sel],p.slot[m],
                a.xf[m]*C,a.j[m],a.j[m]/F]
    assert np.all(a.j[~p.op.wet]==0)
    # Bulk interior and sheet samples. Never identify face values with cell centers.
    u=p.op.u
    sel=np.flatnonzero((sh.ix%4==2).all(1))
    bulk=np.c_[sh.coords[sel]*4,sh.grain[sel],orient[sel],sh.vol[sel]*L**3,C*(a.c+u[sel])]
    l,h,w,t=sh.internal
    k=np.flatnonzero((sh.ix[l]%4==2).all(1))
    l,h,w,t=l[k],h[k],w[k],t[k]
    direction=sh.ix[h]-sh.ix[l]
    assert np.all(np.sum(direction,axis=1)==1) and direction.min()==0
    ax=direction.argmax(axis=1)
    A=w*(sh.coords[h,ax]-sh.coords[l,ax])*np.where(orient[l]==ax,8.,1.)
    assert (A>0).all()
    j=K0*w*(u[l]-u[h])/A
    interior=np.c_[t*4,ax,sh.grain[l],A*L**2,j,j/F]
    l,h,w,t=sh.jump
    k=np.arange(0,len(sh.gba),43)
    k=np.r_[k,k+len(sh.gba)]
    A=np.tile(sh.gba,2)[k]
    j=K0*w[k]*(u[l[k]]-u[h[k]])/A
    sheet=np.c_[t[k]*4,sh.grain[l[k]],h[k]-sh.N,A*L**2,C*(a.c+u[l[k]]),C*(a.c+u[h[k]]),j,j/F]
    return dict(outer=outer,bulk=bulk,same=interior,sheet=sheet)
def simulate(arm='FB',law='coupled',n=32,d=0,sub=1,hist='A',parent=48,strict=False,tag='base',snap=False):
    assert not snap or (tag=='base' and n==32 and not d and parent==48 and hist=='A' and sub==1)
    p=Particle(arm,n,d,law,setting(tag),parent,strict=strict)
    assert abs(p.op.V*L**3/4.866523462787968e-17-1)<1e-10
    assert abs(p.op.area*L**2/(7.484315843209741e-11+1.4978108850165544e-11*(arm[1]=='O'))-1)<1.e-10
    dt=.5/sub
    dur=PROTOCOL['duration_s']+[120]
    amps=np.repeat(PROTOCOL['loads_mA'][hist]+[0],np.rint(np.array(dur)/dt).astype(int))*.001
    rows=[];samples={}
    for idx,i in enumerate(amps,1):
        p.advance(dt,i*dt/(F*C*V));t=idx*dt
        if t not in (90,180,240,242,250,270,300,360):continue
        rows.append(state(p,i,t))
        if snap and t in (240,242):
            samples.update({('load' if t==240 else 'two')+'_'+k:v for k,v in snapshot(p,i).items()})
        if t==240:
            old=p.op.u.copy()
            rows.append(state(p,0.,'zero'))
            if snap:samples['zero_outer']=snapshot(p,0.)['outer']
            assert np.array_equal(old,p.op.u)
            if law=='coupled':assert rows[-1]['negative_A']<0<rows[-1]['positive_A']
    assert abs(p.op.q-.1425/(F*C*V))<1.e-12
    return dict(arm=arm,law=law,n=n,d=d,sub=sub,hist=hist,parent=parent,strict=bool(strict),events=rows,geometry=p.info['geometry'],audit=p.audit,tag=tag),samples
def compare(z,q,geometry=True):
    if geometry: assert z['geometry']==q['geometry']
    assert [r['event']for r in z['events']]==[r['event']for r in q['events']]
    errors={}
    for k,tol in [('mV',1e-6),('lag',1e-4),('particle_A',1e-20)]:
        errors[k]=max(abs(i[k]-j[k])for i,j in zip(z['events'],q['events']))
        assert errors[k]<tol, (k,errors[k],tol)
    return errors
def check_sample(a,m):
    assert np.all(np.isfinite(m)) and len(m)>0
    if a.endswith('bulk'):
        assert m[:,-1].min()>0 and m[:,-1].max()<C
    else:
        assert np.allclose(m[:,-2],F*m[:,-1],rtol=3e-14,atol=1e-18)
def replay(arms=('FB','RB'),cross=False):
    expected=load()
    print('Two-volume manufactured check',manufactured()['ratio_error'],flush=True)
    for arm in arms:
        z=expected[f'48_{arm}_coupled_32_0_1_A_0']
        if cross:
            from independent import calculate
            q=calculate(arm,'A')
        else:
            q,m=simulate(arm,snap=True)
            with np.load(ROOT/(arm+'.npz'),allow_pickle=False)as g:
                assert set(g.files)==set(m)
                for k,v in m.items():
                    check_sample(k,v)
                    np.testing.assert_allclose(v,g[k],rtol=3e-9,atol=1.e-10)
        print('Rank-one' if cross else 'Coupled',arm,compare(z,q,geometry=False),'inventory',q['audit' if not cross else 'inventory'] if cross else q['audit']['inventory'],flush=True)
def load():
    return json.loads(gzip.decompress((ROOT/'cases.json.gz').read_bytes()))
if __name__=='__main__':
    if '--case' in sys.argv:
        key=sys.argv[sys.argv.index('--case')+1]
        ref=load()[key]
        q,_=simulate(**{k:ref[k]for k in ('arm','law','n','d','sub','hist','parent','strict','tag')})
        print(key,compare(ref,q,False),q['audit'])
    else:replay(ARMS if '--all-arms'in sys.argv else ('FB','RB'),'--independent'in sys.argv)
