"""Post-plan voltage accounting, no fitted parameters and no tests of significance."""
from location import *
from assessment import check,format_table
import csv
from surface import recover
def component(r):
    p,m,f,h,n,d,ss,tag=describe(r['id'])
    assert tag=='base'
    e=r['events'][2];bulk=s.U0-e['qfrac']
    x=bulk-e['lag']/s.C
    # Reference at uniform current density on the true active area.
    j=e['particle_A']*1e12/r['area'];B=s.setting('base').B
    uniform=1.e6*((s.U0-bulk)+B*np.arcsinh(j/(2*s.g(bulk))))
    assert abs(uniform-1e3*(e['uniform']-4000))<1e-6
    lag=1.e6*(bulk-x)
    kinetic=1.e6*B*(np.arcsinh(j/(2*s.g(x)))-np.arcsinh(j/(2*s.g(bulk))))
    v=1.e3*(e['mV']-4000)
    return np.array([uniform,lag,kinetic,v-uniform-lag-kinetic,v])
def components(data):
    out=[]
    for k,r in sorted(data.items()):
        p,m,f,h,n,d,ss,tag=describe(k)
        if (n,ss,tag)!=(64,1,'base') or f!='F' or m not in 'SOPN':continue
        keys=[key(p,a,b,h,n,d,ss)for a in [m,'B']for b in 'FR']
        if not all(name in data for name in keys):continue
        F,R,bF,bR=[component(data[name])for name in keys]
        for tex,q in zip(('F','R','F-R'),(F-bF,R-bR,(F-R)-(bF-bR))):
            assert abs(q[:4].sum()-q[4])<1.e-7
            if m!='O' or tex=='F-R':assert abs(q[0])<1.e-6
            out.append(dict(parent=p,history=h,placement=d,mask=m,texture=tex,uniform_uV=q[0],lag_uV=q[1],
               exchange_shift_uV=q[2],heterogeneous_uV=q[3],total_uV=q[4]))
    return out
def accounting(data,faces):
    out=[]
    for p in (48,240416):
        def read(m):
            k=key(p,m,'F','A',64,0,1)
            return recover(k,faces[k],data[k]['events'][2])[1:]
        P,b,A,j,c,t=read('B');Q,slot,Z,r,g,u=read('S')
        f=Z[slot].sum()/Z.sum();assert abs(f-SV/T)<1e-12
        np.testing.assert_allclose(P,Q[~slot],rtol=1e-14,atol=1e-14)
        np.testing.assert_allclose(A*(1-f),Z[~slot],rtol=1e-13,atol=1e-25)
        ext=np.average(g[~slot],weights=Z[~slot])
        wall=np.average(g[slot],weights=Z[slot])
        mu=t['weighted_mean_c']
        first=(1-f)*(ext-mu);second=f*(wall-mu)
        assert abs(first+second-u['weighted_mean_c']+mu)<1e-8
        out.append(dict(parent=p,reference_outer_mol_m3=mu,swap_outer_mol_m3=ext,swap_slot_mol_m3=wall,slot_share_area=f,
          slot_share_current=u['slot_fraction'],current_enrichment=u['slot_fraction']/f,retained_term_uV=-first/s.C*1e6,
          new_area_term_uV=-second/s.C*1.e6,mean_term_uV=-(first+second)/s.C*1e6,total_uV=(u['mV']-t['mV'])*1000,
          fraction_retained_surface_lower_j=A[r[~slot]<j].sum()/sum(A)))
    return out
def result():
    data=load()
    with np.load(ROOT/'faces.npz',allow_pickle=False)as f:return {'components':components(data),'partition':accounting(data,f)}
if __name__=='__main__':
    for k,v in result().items():
        check(csv.DictReader((ROOT/(k+'.csv')).read_text().splitlines()),v)
        print(k,len(v))
