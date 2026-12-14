"""Denser-grid reoptimization. A constrained bridge is a symmetry check only."""
from vacancy import *
def relax(name,X,pin=False):
 s=setup(X,True,k=4).replace('nstep=32','nstep=18').replace("disk_io='nowf'","disk_io='low'")
 if pin:
    z=textpos(X).splitlines()[1];s=s.replace(z,z+' 0 0 0')
 data=run(name,s,limit=9600,device='cpu')
 x=finish(data);q=numbers(data)
 f=np.array([np.fromstring(w,sep=' ') for w in re.findall(r'atom +\d+ type +\d+ +force =([^\n]+)',data)])[-15:]*13.605693123/.52917721
 np.savez_compressed(F/(name+'.npz'),X_A=x,cell_A=H,species=atom,forces=f)
 return dict(label=name,frozen=pin,energy=q['energy_eV'],k=4,cut=90,press=q['pressure_kbar'],max_move=np.linalg.norm(X-x,axis=1).max(),rms_move=np.mean((X-x)**2)**.5,mobile_force=np.linalg.norm(f[0]),unconstrained_max=np.linalg.norm(f[int(pin):],axis=1).max(),steps=data.count('!    total energy'),**local(x))
if __name__=='__main__':
 t=timer();d=read(F/'vacancy.npz')
 r=[relax('dense_minimum',d['initial_A'])]
 tab('Dense_Check',r)
 if '--endpoint' in sys.argv:done('DenseEndpoint',t);sys.exit()
 z=read(F/(json.loads((L/'Band_Frozen.json').read_text())['selected']+'.npz'))
 x=z['X_A'][int(np.argmax(z['E_eV']))].copy()
 x[0]=target*.5
 # Symmetrize inversion partners to suppress the finite precision of the GGA optimizer.
 x0=.5*(d['initial_A']+d['final_A'])
 pair=np.array([np.argmin(np.linalg.norm(mic(x0+y-target),axis=1)+100*(atom!=a)) for a,y in zip(atom,x0)])
 assert np.array_equal(pair[pair],np.arange(len(pair)))
 x-=.5*mic(x+x[pair]-target)
 r.append(relax('dense_bridge',x,True));tab('Dense_Check',r)
 done('Dense',t)
