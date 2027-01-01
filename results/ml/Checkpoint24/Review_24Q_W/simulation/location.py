"""Reacting patch construction and direct 24Q replay. See METHODS.md for units."""
from pathlib import Path
import os,sys,json,hashlib,gzip,io
from functools import partial
import numpy as np
import shape,solver as s
from fv import FV
from importlib import import_module
ROOT=Path(__file__).resolve().parent
PRO=json.loads((ROOT/'protocol.json').read_bytes())
T,V0,SV=74.84315843209741,48.66523462787968,14.978108850165544
VM=s.V
loads=PRO['loads_mA']
times=(90,180,240,'zero',242,250,270,300,360)
def key(seed,mask,orientation,history,n,d,sub,setting='base'):
    return f'{seed}_{mask}{orientation}_{history}_{n}_{d}_{sub}_{setting}'
def describe(a):
    seed,m,h,n,d,sub,tag=a.split('_',6)
    return (int(seed),m[0],m[1],h,int(n),int(d),int(sub),tag)
def patch(n,shift,seed,orient,mask):
    assert mask in ('B','O','S','P','N','H','L','Y','I','X','Z')
    # B and O are exactly the old graph. H, L and Y leave the slot blocked.
    sh=shape.make(n,shift,seed,orient,'B' if mask in ('B','I','X') else 'O')
    owner,A,pt,half,eta,k,slot=sh.ext
    ao=A[~slot].sum();aw=A[slot].sum()
    assert abs(ao*16-T)<1e-8 and abs(aw*16-SV)<1e-8
    phi=np.ones(len(owner));m=~slot
    sh.cap={};sh.geom0=sh.digest;sh.source_area=A.copy();sh.original_owner=owner
    if mask in ('S','Y'):phi[m]=1-aw/ao
    if mask in ('P','N','H','L'):
        sign=1 if mask in ('P','H')else -1
        order=sign*pt[m,0]
        values,inds=np.unique(order,return_inverse=True)
        at=np.bincount(inds,weights=A[m]);cum=np.cumsum(at[::-1])
        i=len(at)-1-int(np.searchsorted(cum,aw))
        removed=(aw-at[i+1:].sum())/at[i]
        assert 0<removed<1
        phi[m]=np.where(inds>i,0.,np.where(inds<i,1.,1-removed))
        # In the threshold ring, exterior area density is uniform in x. The split
        # is represented at the face centroid in both the active and inert paths.
        q=np.flatnonzero(m)[inds==i]
        edges=sh.edges[0];cells=np.unique(sh.ix[owner[q],0])
        assert len(cells)==1 and abs(values[i])<.5
        lo,hi=edges[cells[0]:cells[0]+2]
        cap_x=(hi-(hi-lo)*removed)if sign>0 else (lo+(hi-lo)*removed)
        sh.cap=dict(sign=sign,fraction_off=float(removed),center_um=float(sign*values[i]*4),
                    boundary_um=float(4*cap_x),left_um=float(4*lo),right_um=float(4*hi))
    if mask in ('I','X'):
        phi[m if mask=='X'else slot]=.625
    if mask in ('L','H','Y','Z'):
        eta=eta.copy();eta[slot]=0.
    if mask not in ('B','O'):
        sp=(phi>0)&(phi<1)
        dup=lambda x:np.concatenate((x,x[sp]),axis=0)
        a2=dup(owner);h2=dup(half)
        A2=np.r_[A*np.where(phi==0.,1.,phi),A[sp]*(1-phi[sp])]
        e2=dup(eta);e2[:len(A)][phi==0]=0.
        if mask!='X':e2[len(A):]=0.
        assert (A2>0).all()
        orig=np.bincount(dup(np.arange(len(A))),weights=A2)
        assert np.allclose(orig,A,rtol=1e-14,atol=0.)
        sh.ext=(a2,A2,dup(pt),h2,e2,e2*A2/(1+e2*h2),dup(slot))
        sh.wall=mask;sh.digest=hashlib.sha256(sh.digest.encode()+mask.encode()+A2.tobytes()+e2.tobytes()).hexdigest()
    own,ax,loc,ht,wet,_,sr=sh.ext
    expected=T+SV*(mask=='O')-SV*(mask in ('H','L','Y'))
    sh.active=float(ax[wet>0].sum()*16)
    sh.slotwet=float(ax[(wet>0)&sr].sum()*16)
    assert abs(sh.active-expected)<1e-8 and abs(ax.sum()*16-T-SV)<1e-8
    assert abs(sh.slotwet-SV*(mask in ('S','P','N','O')))<1e-8
    assert abs(sh.vol.sum()*64-V0)<1e-8
    return sh
def build(seed,mask,orient,n,d,tag):
    cfg=s.setting('base' if tag in ('73','tight') else tag)
    if tag=='73':cfg.vol*=73/74
    orig=s.make,s.graph
    # D48 graph asserts the original two areas. Verify all six mask areas in patch instead.
    def make(n,dd,z,f,w):return patch(n,dd,z,f,mask)
    def graph(arm,n,d):
        sh=make(n,.5*d,48,*arm)
        return FV(sh),dict(geometry=sh.digest)
    try:
        s.make=make;s.graph=graph
        return s.Particle(orient+('O' if mask=='O' else 'B'),n,d,'coupled',cfg,seed,strict=(tag=='tight'))
    finally:s.make,s.graph=orig
def qualify(row):
    seed,mask,f,h,n,d,sub,tag=describe(row['id'])
    V=VM*(73/74 if tag=='73'else 1.)
    a=row['audit'];e=row['events']
    assert a['steps']>=720*sub and [u['event']for u in e]==list(times)
    assert a['low']>=-1e-7 and a['high']<=1+1e-7 and max(a[k]for k in ('local','sheet','jump','law','kinetic','inventory','integral'))<1e-6
    assert max(a[k]for k in ('balance','rate','event_current'))<.001 and a['fixed_current_A']<1e-20
    assert abs(row['area']-(T+SV*(mask=='O')-SV*(mask in 'HLY')))<1.e-8
    assert abs(row['slot']-SV*(mask in 'SOPN'))<1e-8 and abs(row['volume']-V0)<1e-8
    q=np.cumsum(np.array(loads[h]+[0.]*6)*np.array([90,90,60,0,2,8,20,30,60])*.001)/(s.C*s.F*V)
    for j,b in enumerate(e):
        assert abs(b['qfrac']-q[j])<1e-12 and b['bv']<1e-6
        assert abs(b['I_A']-(loads[h]+[0.]*6)[j]*.001)<1.e-15
        assert abs(b['particle_A']-b['I_A']*V0*1.e-18/V)<1e-20
        assert abs(b['positive_A']+b['negative_A']-b['particle_A'])<1e-20
        assert b['positive_A']>=0>=b['negative_A']
        if j>=3:assert b['negative_A']<0<b['positive_A']
        if not row['slot']:assert b['slot_A']==0
    assert max(abs(a[k]-q[-1])for k in ('net_extraction','net_storage'))<1e-6
    return row
def summary(p,I,t):
    b=s.state(p,I,t);z=p.fixed(I);flux=p.A*z.j*s.L**2
    b['outer_A']=float(flux[~p.slot].sum())
    b['slot_pos_A']=float(np.maximum(0,flux[p.slot]).sum())
    b['slot_neg_A']=float(np.minimum(0,flux[p.slot]).sum())
    assert abs(b['outer_A']+b['slot_A']-b['particle_A'])<1e-20
    return b
def snap(p):
    # Physical slice at x=0: internal advancing +x face density. At a sheet,
    # preserve the two traces separately as transport can turn laterally.
    sh=p.op.g;xyz=sh.ix;u=p.op.u
    i=np.where(sh.edges[0]==0)[0].item()-1
    ni,nj=len(sh.edges[1])-1,len(sh.edges[2])-1
    out=np.full((5,ni,nj),np.nan)
    mid=np.flatnonzero(xyz[:,0]==i)
    out[0,xyz[mid,1],xyz[mid,2]]=sh.grain[mid]
    out[1,xyz[mid,1],xyz[mid,2]]=s.C*(s.U0-p.op.q+u[mid])
    l,r,k,pt=sh.internal
    q=(xyz[l,0]==i)&(xyz[r,0]==i+1)
    left,right=l[q],r[q];kk=k[q]
    slow=shape.sites(sh.parent)[1][sh.texture][sh.grain[left]]
    A=kk*(sh.coords[right,0]-sh.coords[left,0])*np.where(slow==0,8.,1.)
    f=s.K0*kk*(u[left]-u[right])/A/s.F
    out[2,xyz[left,1],xyz[left,2]]=f;out[3,xyz[left,1],xyz[left,2]]=f
    out[4,xyz[left,1],xyz[left,2]]=A*16
    l,r,k,pt=sh.jump;M=len(sh.gba)
    q=np.flatnonzero((xyz[l[:M],0]==i)&(xyz[l[M:],0]==i+1))
    left=l[q]
    for h,sig in [(0,1),(1,-1)]:
        v=q+M*h
        out[h+2,xyz[left,1],xyz[left,2]]=sig*s.K0*k[v]*(u[l[v]]-u[r[v]])/sh.gba[q]/s.F
    out[4,xyz[left,1],xyz[left,2]]=sh.gba[q]*16
    assert all(np.isfinite(v).sum()==len(mid)for v in out)
    return out
def simulate(id,fields=False):
    seed,mask,f,h,n,d,sub,tag=describe(id)
    p=build(seed,mask,f,n,d,tag);sh=p.op.g;dt=.5/sub
    rows=[];series=[];samples={}
    z=p.fixed(0)
    assert z.net==0 and abs(z.mV-4000)<1e-10 and np.max(abs(z.j))==0
    count=0
    if fields:series.append([0,0,4000,0,0,0,0])
    for dur,I in zip([90,90,60,120],loads[h]+[0.],strict=True):
        I*=.001
        for i in range(round(dur/dt)):
            count+=1;t=count*dt
            p.advance(dt,I*dt/(s.F*s.C*p.cfg.vol))
            if t not in times and not(fields and t%5==0):continue
            def record(v,x):
                b=summary(p,v,x)
                if x in times:rows.append(b)
                if fields:series.append([t,v,b['mV'],b['particle_A'],b['slot_A'],b['lag'],b['positive_A']])
            record(I,t)
            if t==240:
                if fields:samples['plane']=snap(p)
                before=p.op.u.copy()
                record(0.,'zero')
                assert np.array_equal(before,p.op.u)
    if fields:samples['trace']=np.asarray(series)
    result=dict(id=id,source='new',geometry=sh.digest,base_mesh=sh.geom0,cap=sh.cap,area=sh.active,slot=sh.slotwet,
                volume=sh.vol.sum()*64,events=rows,audit=p.audit)
    return qualify(result),samples
def cross(id):
    from independent import calculate
    import independent
    seed,mask,f,h,n,d,sub,tag=describe(id)
    assert d==0 and sub==1 and tag=='base'
    old=independent.make
    try:
        independent.make=lambda n,shift,unused,orient,wall:patch(n,shift,seed,orient,mask)
        return calculate(f+'B',h,n)
    finally:independent.make=old
def compare(a,b,geo=False):
    if geo:assert a['geometry']==b['geometry']
    err={}
    for key,tol in [('mV',1e-6),('lag',1e-4),('particle_A',1e-20)]:
        err[key]=max(abs(x[key]-y[key])for x,y in zip(a['events'],b['events'],strict=True))
        assert err[key]<tol,(key,err)
    return err
def pack(z):
    return gzip.compress(json.dumps(z,allow_nan=False,default=lambda x:x.item(),separators=(',',':')).encode(),compresslevel=6,mtime=0)
def load():
    return json.loads(gzip.decompress((ROOT/'cases.json.gz').read_bytes()))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Use ordinary Python with assertions enabled')
    k=sys.argv[1]
    ref=load()[k]
    row=cross(k) if '--independent'in sys.argv else simulate(k)[0]
    print(k,compare(row,ref),row['events'][2])
