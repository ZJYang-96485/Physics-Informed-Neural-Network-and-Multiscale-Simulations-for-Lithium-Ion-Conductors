"""Retain one x=0 plane and a sparse trace per case, with separate GB fluxes."""
from location import *
import csv
from assessment import check,format_table
cases=[key(p,m,f,'A',64,0,1)for p in (48,240416)for f in 'FR'for m in 'BS']
def inspect(data,fields):
    rows=[]
    for k in cases:
        ref=data[k];event=ref['events'];p,m,f,h,n,d,sub,t=describe(k)
        plane=fields[k+'_plane'];trace=fields[k+'_trace']
        sh=patch(n,0,p,f,m);x,y,z=sh.edges
        assert plane.shape==(5,len(y)-1,len(z)-1)
        g,c,j1,j2,A=plane;valid=np.isfinite(g)
        assert np.all(np.isfinite(plane)==valid)
        mid=np.flatnonzero(sh.ix[:,0]==np.searchsorted(x,0)-1)
        assert valid.sum()==len(mid) and np.array_equal(g[tuple(sh.ix[mid,1:].T)],sh.grain[mid])
        assert np.nanmin(c)>0 and np.nanmax(c)<s.C
        assert np.nanmin(A)>0 and abs(np.nansum(A)-(V0-(4-3)*np.sum(shape.section(y,z).area)*16)/3)<1.e-9
        assert np.isfinite(trace).all() and np.all(np.diff(trace[:,0])>=0)
        assert np.array_equal(trace[:,0],np.sort(np.r_[np.arange(0,361,5),240,242]))
        for j,b in enumerate(event):
            t=b['event'];t=240 if t=='zero'else t
            r=trace[trace[:,0]==t][int(j==3)]
            for i,name in enumerate(['I_A','mV','particle_A','slot_A','lag','positive_A'],1):
                assert abs(r[i]-b[name])<dict(mV=1e-6,lag=1e-4,I_A=1e-12).get(name,1e-20)
        if m=='B':assert np.nanmax(abs(trace[:,4]))==0.
        assert trace[-1,1]==0. and abs(trace[-1,3])<1e-20
        assert np.array_equal(g,fields[k.replace('_S','_B')+'_plane'][0],equal_nan=True)
        rows.append(dict(id=k,solid_faces=valid.sum(),section_um2=np.nansum(A),min_c_mol_m3=np.nanmin(c),
            max_c_mol_m3=np.nanmax(c),min_Jx_umol_m2_s=np.nanmin(j1)*1e6,max_Jx_umol_m2_s=np.nanmax(j1)*1e6,
            mean_abs_Jx_umol_m2_s=np.nansum(A*abs(j1))/np.nansum(A)*1e6,
            positive_area_fraction=np.nansum(A[j1>0])/np.nansum(A),
            neg_to_face_pA=np.nansum(A*j1)*s.F,face_to_pos_pA=np.nansum(A*j2)*s.F,
            loaded_mV=event[2]['mV'],I_pA=event[2]['particle_A']*1e12))
    return rows
def main():
    data=load()
    with np.load(ROOT/'planes.npz',allow_pickle=False)as fields:
        if '--case'in sys.argv:
            k=sys.argv[sys.argv.index('--case')+1];assert k in cases
            z,samples=simulate(k,True);print(compare(z,data[k],True))
            for name,v in samples.items():
                m=fields[k+'_'+name]
                scales=[1,1e5,1.e-4,1.e-4,1] if name=='plane'else [360,1e-3,4e3,1e-11,1.e-11,1.e3,1.e-11]
                for a,b,scale in zip(*(u if name=='plane'else u.T for u in (v,m)),scales,strict=True):
                    np.testing.assert_allclose(a,b,atol=1e-8*scale,rtol=1e-8,equal_nan=True)
            print('plane and trace replay',k);return
        check(csv.DictReader((ROOT/'planes.csv').read_text().splitlines()),inspect(data,fields))
        print('8 signed slices, complementary sheet traces and loaded/rest events verified')
if __name__=='__main__':main()
