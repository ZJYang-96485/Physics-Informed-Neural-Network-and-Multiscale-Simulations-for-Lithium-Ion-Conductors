from qe import *
from scipy.io import FortranFile
from scipy.ndimage import map_coordinates
def density(name):
    p=B/name;txt=(p/'scf.out').read_text(errors='replace')
    assert json.loads((p/'run.json').read_text())['ok']
    shape=tuple(map(int,re.search(r'Dense +grid:.*?dimensions: *\((.*?)\)',txt)[1].split(',')))
    v=float(re.search(r'unit-cell volume += +([\d.]+)',txt)[1]);ne=float(re.search(r'number of electrons += +([\d.]+)',txt)[1])
    with FortranFile(p/'u.save/charge-density.dat','r') as fh:
        gamma,n,spin=fh.read_ints();b=fh.read_reals().reshape(3,3)
        ids=fh.read_ints().reshape(-1,3);rho=fh.read_record(np.complex128)
    assert not gamma and spin==1 and len(ids)==n
    a=np.zeros(shape,complex);a[tuple(ids.T)]=rho
    z=np.fft.ifftn(a)*a.size
    assert abs(z.imag).max()<1e-7 and abs(z.real.mean()*v-ne)<1.e-4
    return z.real/.529177210903**3,v*.529177210903**3,ne
def main():
 t=timer();rows=[]
 for k in [4,6]:
    a,v,ne=density(f'ref_105_{k}');z=dict(rho=a.astype('f'),volume_A3=v,cell=A)
    for axis in ['ab','c']:
        b,vol,n=density(f'{axis}_105_{k}')
        assert a.shape==b.shape and vol==v and n==ne
        dr=b-a;z['delta_'+axis]=dr.astype('f')
        rows.append(dict(cut_Ry=105,k=k,axis=axis,density_e=a.mean()*v,delta_integral_e=dr.mean()*v,redistributed_e=.5*abs(dr).mean()*v,grid=str(a.shape)))
    np.savez_compressed(F/f'charge_105_{k}.npz',**z)
 tab('Charge_Convergence',pd.concat([prev('Local_Charge_Response').query("model=='PBE'"),pd.DataFrame(rows)],ignore_index=True))
 if (B/'vac_bridge/run.json').exists():
    q=[];r={}
    for name in ['vac_final','vac_bridge','vac_relax','saddle90']:
        if not (B/name/'run.json').exists():continue
        x,w,n=density(name)
        if not r:base=x;N=n;V0=w
        assert x.shape==base.shape and w==V0 and n==N
        diff=x-base
        r[name]=x.astype('f')
        q.append(dict(label=name,relative_to='vac_final',ne=n,v_A3=w,delta_e=diff.mean()*w,redistributed_e=.5*abs(diff).mean()*w,grid=str(x.shape)))
    np.savez_compressed(F/'vacancy_charge.npz',**r,cell=read(F/'vacancy.npz')['cell_A'])
    tab('Vacancy_Charge',q)
 done('Charge',t)
if __name__=='__main__':main()
