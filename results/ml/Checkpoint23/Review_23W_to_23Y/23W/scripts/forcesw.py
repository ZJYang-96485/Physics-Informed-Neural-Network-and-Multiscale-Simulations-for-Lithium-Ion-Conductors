from powerw import *
import re
if __name__=='__main__':
 t=timer();guard()
 from ase import Atoms
 import chgnet,torch
 from chgnet.model.dynamics import CHGNetCalculator
 wt=next(Path(chgnet.__file__).parent.rglob('chgnet_0.3.0*.tar'))
 assert sha256(wt)==json.loads((V/'sources/MD_environment.json').read_text())['sha256']
 torch.set_num_threads(2);calc=CHGNetCalculator(use_device='cuda')
 rows=[];records=[];yield_rows=[]
 for folder in sorted((V/'electronic').glob('curv_*')):
    if not (folder/'scf.out').exists():continue
    text=(folder/'scf.in').read_text();s=(folder/'scf.out').read_text(errors='replace')
    assert 'JOB DONE' in s and 'convergence NOT achieved' not in s
    lines=text.split('ATOMIC_POSITIONS angstrom')[1].strip().splitlines()[:15]
    cell=np.loadtxt(text.split('CELL_PARAMETERS angstrom')[1].strip().splitlines()[:3])
    a=Atoms([l.split()[0] for l in lines],positions=np.loadtxt(lines,usecols=(1,2,3)),cell=cell,pbc=True)
    a.calc=calc;e=a.get_potential_energy();f=a.get_forces()
    y=np.array([np.fromstring(v,sep=' ') for v in re.findall(r'atom +\d+ type +\d+ +force =([^\n]+)',s)])[-15:]*13.605693123/.52917721
    DFT=float(re.findall(r'!\s+total energy\s+=\s+([-\d.]+)',s)[-1])*13.605693123
    assert y.shape==f.shape
    rows.append(dict(case=folder.name,E_PBE=DFT,E_model=e,RMSE=np.sqrt(np.mean((y-f)**2)),max_norm=np.max(np.linalg.norm(y-f,axis=1)),max_PBE=np.max(np.linalg.norm(y,axis=1)),input_hash=sha256(folder/'scf.in'),output_hash=sha256(folder/'scf.out')))
    for j in range(len(f)):
        for k in range(3):records.append(dict(case=folder.name,atom=j,species=a[j].symbol,axis=k,PBE_eV_A=y[j,k],CHGNet_eV_A=f[j,k],difference=f[j,k]-y[j,k]))
 assert len(rows)==12
 tab('Force_Audit',rows);tab('Force_Components',records)
 B0=0.6633777543
 for r in old('MD_Exposure').itertuples():
    for nu in (1.,10.):
        for mult in [1,6]:
            rate=mult*nu*np.exp(-B0/(8.617333262e-5*r.actual_K))
            yield_rows.append(dict(T=r.T,T_mean_K=r.actual_K,ion_ps=r.ion_ps,observed=r.hops,prefactor_THz=nu,directions=mult,hypothetical_events=rate*r.ion_ps,p0=np.exp(-rate*r.ion_ps),ion_ps_for_10=10/rate,upper95_ps=-np.log(.05)/r.ion_ps))
 tab('Exposure',yield_rows)
 done('Forces',t,weights=sha256(wt),device=torch.cuda.get_device_name(),force_RMSE=float(np.mean([q['difference']**2 for q in records])**.5),n=len(rows))
