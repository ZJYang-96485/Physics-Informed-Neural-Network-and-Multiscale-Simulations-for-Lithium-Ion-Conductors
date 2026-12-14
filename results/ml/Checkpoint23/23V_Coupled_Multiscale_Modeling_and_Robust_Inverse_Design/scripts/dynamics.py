"""Closed periodic, fixed-volume model stability and residence tests. Staged ASE trajectories."""
from power import *
import torch,ase,ase.io,ase.units as un
from ase.optimize import FIRE
from ase.md.langevin import Langevin
from ase.md.verlet import VelocityVerlet
from ase.md.velocitydistribution import MaxwellBoltzmannDistribution,Stationary
from chgnet.model.dynamics import CHGNetCalculator
import importlib.metadata as im,chgnet,re
from ase import Atoms
def prepare():
 global C,b
 guard();torch.set_num_threads(2)
 wt=next(Path(chgnet.__file__).parent.rglob('chgnet_0.3.0*.tar'))
 assert sha256(wt)==json.loads((S/'MD_environment.json').read_text())['sha256']
 C=CHGNetCalculator(use_device='cuda')
 atomic_json(L/'MD_environment.json',dict(versions={x:im.version(x) for x in ('chgnet','numpy','ase','torch','pymatgen','scipy')},checkpoint=wt.name,sha256=sha256(wt),gpu=torch.cuda.get_device_name(),start=stamp()))
 d=read(F/'vacancy.npz');atom=d['species'].tolist();X=d['initial_A'];Y=d['final_A']
 b=Atoms(atom,positions=X,cell=d['cell_A'],pbc=True)
 rows=[]
 def compare(tag,x,e,txt):
    a=b.copy();a.positions=x;a.calc=C;v=a.get_potential_energy();f=a.get_forces()
    q=dict(label=tag,potential_eV=v,DFT_eV=e,force_max=np.linalg.norm(f,axis=1).max(),stress_GPa=a.get_stress()[:3].mean()/un.GPa)
    if txt is not None:
        h=np.array([np.fromstring(w,sep=' ') for w in re.findall(r'atom +\d+ type +\d+ +force =([^\n]+)',txt)])[-15:]*13.605693123/.52917721
        if len(h)==15:q.update(force_RMSE=np.mean((h-f)**2)**.5,DFT_max=np.linalg.norm(h,axis=1).max())
    rows.append(q)
 for tag,x,e in zip(['vac_relax','vac_bridge','vac_final'],[X,(X+Y)/2,Y],df('Straight_Path').delta_eV):
    compare(tag,x,e,(V/'electronic'/tag/'scf.out').read_text(errors='replace'))
 for k in ['NEB5','CI5','CI5b']:
    if not (F/(k+'.npz')).exists():continue
    z=read(F/(k+'.npz'))
    for i,(x,e) in enumerate(zip(z['X_A'],z['E_eV'])):
        path=V/'electronic'/k/f'u_{i+1}/PW.out'
        compare(f'{k}_{i+1}',x,e,path.read_text(errors='replace') if path.exists() else None)
 a=pd.DataFrame(rows);a['relative_eV']=a.potential_eV-a.potential_eV.iloc[0];a['bias_eV']=a.relative_eV-a.DFT_eV
 tab('Potential_Validation',a)
 P=F/'MD_start.extxyz'
 if not P.exists():
    h=b.copy();h.calc=C;opt=FIRE(h,logfile=str(L/'relax_md.log'))
    assert opt.run(fmax=.04,steps=160)
    h=h.repeat((2,2,2));h.calc=C
    if np.linalg.norm(h.get_forces(),axis=1).max()>.045:
        opt=FIRE(h,logfile=str(L/'relax_md_supercell.log'));assert opt.run(fmax=.045,steps=120)
    ase.io.write(P,h,write_results=False)
 b=ase.io.read(P);assert len(b)==120 and (b.numbers==3).sum()==24
def series(seed,T,dt,frames,stage):
 label=f'{stage}_{seed}_{dt}';root=V/'trajectories'/label;root.mkdir(exist_ok=True,parents=True)
 path=F/f'{label}.npz'
 t=timer();guard()
 if path.exists():return read(path)
 h=b.copy();h.calc=C;eq=2000
 def save_one(file,items):
    x,TK,E,U=map(np.array,zip(*items))
    assert np.isfinite(x).all() and np.isfinite(E).all() and TK.max()<900
    np.savez_compressed(file.with_suffix('.tmp.npz'),xyz_A=x,T_K=TK,total_eV=E,potential_eV=U,vel=h.get_velocities(),pos=h.positions,wall_s=time.perf_counter()-t[0],device='cuda')
    file.with_suffix('.tmp.npz').replace(file)
 def snapshot():return h.get_positions(wrap=True),h.get_temperature(),h.get_total_energy(),h.get_potential_energy()
 # Paired integration test starts from exactly the same thermalized velocities and positions.
 equil=F/f'equil_{seed}.npz'
 if not equil.exists():
    rng=np.random.default_rng(seed)
    MaxwellBoltzmannDistribution(h,temperature_K=T,rng=rng);Stationary(h)
    dyn=Langevin(h,un.fs,temperature_K=T,friction=.02/un.fs,rng=rng,fixcm=False,logfile=None)
    data=[]
    dyn.attach(lambda:data.append(snapshot()),interval=1)
    dyn.attach(guard,interval=25);dyn.run(eq)
    Stationary(h);save_one(equil,data)
 files=sorted(root.glob('part*.npz'));r=read(files[-1] if files else equil)
 h.set_positions(r['pos']);h.set_velocities(r['vel'])
 assert frames%500==0
 for k in range(len(files),frames//500):
    guard();z=timer();dyn=VelocityVerlet(h,dt*un.fs,logfile=None)
    items=[]
    dyn.attach(lambda:items.append(snapshot()),interval=1)
    dyn.attach(guard,interval=25);dyn.run(500)
    part=root/f'part{k:04d}.npz'
    save_one(part,items if k==0 else items[1:]);files.append(part)
    tk=np.mean([row[1] for row in items]);delta=(items[-1][2]-items[0][2])*1.e3/len(h)
    row=dict(label=label,segment=k,start=k*500,steps=500,target=T,dt_fs=dt,temperature=tk,energy_change_meV_atom=delta,seconds=time.perf_counter()-z[0],timestamp=stamp())
    with (L/'MD_segments.jsonl').open('a') as out:out.write(json.dumps(row)+'\n')
    print(row,flush=True)
    assert abs(tk/T-1)<.35 and abs(delta)<4.
 data=[read(f) for f in files]
 traj={k:np.concatenate([q[k] for q in data]) for k in ['xyz_A','T_K','total_eV','potential_eV']}
 assert len(traj['T_K'])==frames+1
 np.savez_compressed(path,**traj,cell_A=b.cell.array,atomic_numbers=b.numbers,dt_fs=dt,seed=seed,Tset=T)
 done(label,t,frames=frames,T=T,dt=dt,label=label,peak_bytes=torch.cuda.max_memory_allocated())
 return read(path)
if __name__=='__main__':
 if '--potential' not in sys.argv:
    while not (L/'Band_Frozen.json').exists():time.sleep(10)
 t=timer();prepare()
 if '--potential' in sys.argv:sys.exit()
 for step in [1.,.5]:
    data=series(271,380,step,int(1000/step),'pilot')
    assert np.ptp(data['total_eV'])*1000/len(b)<3.
 for seed,T in [(272,380),(273,380),(274,380),(275,300)]:
    series(seed,T,1.,20000,'rep')
 done('Dynamics',t,peak_bytes=torch.cuda.max_memory_allocated())
