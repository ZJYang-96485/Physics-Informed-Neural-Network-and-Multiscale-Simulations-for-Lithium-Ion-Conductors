"""Matched c-spacing sensitivity under a fixed macroscopic strain. No equilibrium pressure assumed."""
from vacancy import *
def solve(e,kind):
 label='dense_'+kind
 pin=kind=='bridge'
 B0=H*np.array([1.,1.,1+e])
 X=read(F/(label+'.npz'))['X_A']*np.array([1.,1.,1+e])
 if e:
    label+=('_cplus' if e>0 else '_cminus')
    s=setup(X,True,k=4).replace('nstep=32','nstep=18').replace("disk_io='nowf'","disk_io='low'")
    s=s.replace(cell(),'CELL_PARAMETERS angstrom\n'+''.join(' '.join(map(str,r))+'\n' for r in B0))
    if pin:
        z=textpos(X).splitlines()[1];s=s.replace(z,z+' 0 0 0')
    data=run(label,s,limit=8400,device='cpu')
 else:data=(B/label/'scf.out').read_text(errors='replace')
 x=finish(data);q=numbers(data)
 f=np.array([np.fromstring(w,sep=' ') for w in re.findall(r'atom +\d+ type +\d+ +force =([^\n]+)',data)])[-15:]*13.605693123/.52917721
 zz=np.array([float(v.split()[-1]) for v in re.split(r'total\s+stress.+?\n',data)[-1].splitlines()[:3]])[-1]
 if e:np.savez_compressed(F/(label+'.npz'),X_A=x,cell_A=B0,species=atom,forces=f)
 d=np.array([np.linalg.norm(x[0]-p-np.array(l)@B0) for p in x[atom=='O'] for l in itertools.product(range(-2,3),repeat=3)])
 return dict(c_strain=e,c_A=B0[2,2]*3,kind=kind,label=label,pinned=pin,E_eV=q['energy_eV'],k=4,cut=90,press_kbar=q['pressure_kbar'],sigma_zz_QE_kbar=zz,max_free_F=np.linalg.norm(f[int(pin):],axis=1).max(),steps=data.count('!    total energy'),min_O_A=d.min(),n_O_2p45=sum(d<2.45))
if __name__=='__main__':
 t=timer();rows=[]
 for e in (0.,.02,-.02):
    for kind in ('minimum','bridge'):
        row=solve(e,kind)
        if not e and not rows:print(row)
        if kind=='bridge':row['delta_eV']=row['E_eV']-rows[-1]['E_eV']
        rows.append(row);tab('Layer_Spacing',rows)
 done('Strain',t)
