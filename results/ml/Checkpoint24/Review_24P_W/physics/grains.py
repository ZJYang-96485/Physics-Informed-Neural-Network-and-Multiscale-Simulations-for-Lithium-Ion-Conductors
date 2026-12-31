"""Post hoc attribution of the prescribed F-R change. Single-threaded per process."""
import math
import shape
from experiment import *
from reduce import encoded
PARENTS=(48,240415,240416,240417)
def group(p):
    _,axes=sites(p)
    return [int(j) for j in np.flatnonzero(axes['F']!=axes['R'])]
def jobs():
    for p in PARENTS:
        size=2**len(group(p))
        for m in range(size):
            for wall in 'BO':yield p,wall,m
def run(p,wall,m):
    changed=group(p)
    assert m in range(2**len(changed)) and wall in ('B','O')
    x,t=sites(p)
    gr=np.where([(m>>i)&1 for i in range(len(changed))])[0]
    axes=t['R'].copy()
    for i in gr:axes[changed[i]]=t['F'][changed[i]]
    # Scoped reassignment at construction only. The solver does not change.
    shape.sites=lambda parent:(x,dict(F=axes,R=t['R']))
    try:z=Particle('F'+wall,32,0,'coupled',parent=p)
    finally:shape.sites=sites
    amp=np.repeat([.001,.00025,.0005],[180,180,120])
    for i in amp:z.advance(.5,.5*i/(V*C*F))
    event=state(z,.0005,240)
    assert abs(event['qfrac']-.1425/(V*C*F))<1.e-12
    return dict(parent=p,wall=wall,mask=m,geometry=z.info['geometry'],audit=z.audit,event=event)
def geo(p,wall):
    # Areas in square micrometres. Surface normal matches the forward operator on each face.
    _,axes=sites(p)
    sh=make(32,0,p,'R',wall)
    own,area,pt,_,eta,_,slot=sh.ext
    gi=sh.grain[own]
    norm=np.zeros((len(own),3))
    normal=np.isclose(np.abs(pt[:,0]),.5,atol=1e-12,rtol=0)
    norm[normal,0]=1
    for k,q in enumerate([.375,.0625,.03125]):
        sel=slot & np.isclose(abs(pt[:,k]),q,atol=1e-12,rtol=0)
        norm[sel,k]=1
    sel=~normal & ~slot
    s=shape.section(*sh.edges[1:])
    j,k=sh.ix[own[sel],1:].T
    v=np.c_[s.ny[j,k],s.nz[j,k]]
    norm[sel,1:]=v/np.linalg.norm(v,axis=1)[:,None]
    assert np.allclose((norm**2).sum(1),1)
    area=area*16*eta
    assert abs(area.sum()-74.84315843209741-14.978108850165544*(wall=='O'))<1e-8
    rows=[]
    for gr in group(p):
        keep=gi==gr
        ar=area[keep]
        orig=axes['R'][gr];end=axes['F'][gr]
        penalty=ar@(norm[keep,end]**2-norm[keep,orig]**2)
        rows.append(dict(parent=p,wall=wall,grain=gr,axis_R='xyz'[orig],axis_F='xyz'[end],
            volume_um3=64*sh.vol[sh.grain==gr].sum(),wet_um2=ar.sum(),slow_projection_change_um2=penalty))
    return rows
def evaluate(data):
    lut={(r['parent'],r['wall'],r['mask']):r for r in data}
    assert set(lut)==set(jobs()) and len(data)==len(lut)
    for key,r in lut.items():
        c=r['audit'];e=r['event']
        assert c['steps']>=480 and c['low']>=-1e-7 and c['high']<=1.0000001
        assert max(c['inventory'],c['sheet'],c['local'],c['kinetic'],c['jump'],c['law'],c['integral'],e['bv'])<1e-6
        assert max(c['balance'],c['rate'],c['event_current'])<.001 and c['fixed_current_A']<1e-20
        assert abs(e['qfrac']-.1425/(V*C*F))<1e-12 and abs(e['particle_A']-.0005*4.866523462787968e-17/V)<1e-20
        if key[1]=='B':assert e['slot_A']==0
    details=[];sums=[];digest=load()
    for p in PARENTS:
        for wall in 'BO':
            grains=geo(p,wall)
            k=len(grains)
            val=np.array([lut[p,wall,j]['event']['mV']for j in range(1<<k)])*1000
            if p==48:
                for i,t in [(0,'R'),(-1,'F')]:
                    assert abs(val[i]-digest[f'48_{t}{wall}_coupled_32_0_1_A_0']['events'][2]['mV']*1000)<.001
            pieces=[]
            for i,row in enumerate(grains):
                lo=[j for j in range(1<<k) if not (j>>i)&1]
                diff=[val[j+(1<<i)]-val[j] for j in lo]
                avg=sum(y/(k*math.comb(k-1,j.bit_count())) for j,y in zip(lo,diff))
                details.append(dict(**row,phi_uV=avg,min_marginal_uV=min(diff),max_marginal_uV=max(diff)))
                pieces.append(avg)
            res=val[-1]-val[0]-sum(pieces)
            assert abs(res)<1e-7
            sums.append(dict(parent=p,wall=wall,changed=k,positive_uV=sum(max(x,0)for x in pieces),negative_uV=sum(min(x,0)for x in pieces),total_uV=val[-1]-val[0],residual_uV=res,slow_projection_change_um2=sum(r['slow_projection_change_um2'] for r in grains)))
    return dict(grains=details,attribution=sums)
if __name__=='__main__':
    data=json.loads(gzip.decompress((ROOT/'marginals.json.gz').read_bytes()))
    if len(sys.argv)==4:
        p,wall,m=sys.argv[1:]
        rec=run(int(p),wall,int(m))
        src=next(x for x in data if (x['parent'],x['wall'],x['mask'])==(int(p),wall,int(m)))
        assert abs(rec['event']['mV']-src['event']['mV'])<1e-6
        print('PASS',rec['event']['mV'],'mV')
    else:
        for n,r in evaluate(data).items():
            text=encoded(r)
            if text!=(ROOT/(n+'.csv')).read_bytes():
                import csv
                old=list(csv.DictReader((ROOT/(n+'.csv')).open()))
                assert len(old)==len(r)
                for i,j in zip(old,r):
                    for k,v in j.items():
                        if isinstance(v,str):assert i[k]==v
                        else:assert abs(float(i[k])-v)<1e-6
            print(n,len(r),'rows validated')
