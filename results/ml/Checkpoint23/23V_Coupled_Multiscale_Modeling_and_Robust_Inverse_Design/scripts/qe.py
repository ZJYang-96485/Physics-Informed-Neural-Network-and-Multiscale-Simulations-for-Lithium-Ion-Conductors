from power import *
import shutil,re,sys
B=V/'electronic';B.mkdir(exist_ok=True)
if OLD and not (B/'pseudopotentials').exists():shutil.copytree(OLD/'electronic/pseudopotentials',B/'pseudopotentials')
for p in prev('Pseudopotential_Registry').itertuples():assert sha256(B/'pseudopotentials'/p.file)==p.sha256
base=(S/'ref_90_4_scf.in').read_text()
A=np.array([list(map(float,r.split())) for r in base.split('CELL_PARAMETERS angstrom\n')[1].splitlines()[:3]])
def run(name,s,limit=1500,device='gpu',exe='pw.x'):
 guard()
 path=B/name;path.mkdir(exist_ok=True)
 inp=path/'scf.in';out=path/'scf.out';receipt=path/'run.json'
 if inp.exists():assert inp.read_text()==s
 else:inp.write_text(s,newline='\n')
 if receipt.exists() and json.loads(receipt.read_text())['ok']:return out.read_text(errors='replace')
 for q in ('scf.out','run.json','u.EXIT'):
    if (path/q).exists():(path/q).rename(path/(q+'.prior'+str(int(time.time()))))
 wd='/mnt/d/'+path.resolve().as_posix()[3:]
 cmd=('OMP_NUM_THREADS=2 ~/q-e/bin/' if device=='gpu' else 'OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 OMP_STACKSIZE=128M ~/qe23u-cpu/host/bin/')+exe+' -in scf.in'
 start=time.perf_counter();st=stamp();why=''
 with out.open('wb') as stream:
    job=subprocess.Popen(['wsl','-d','Ubuntu','--cd',wd,'--','bash','-lc',cmd],stdout=stream,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
    while job.poll() is None:
        if not power()[0] or time.perf_counter()-start>limit:
            why='power or cost stop';(path/'u.EXIT').touch()
        try:job.wait(timeout=4)
        except subprocess.TimeoutExpired:pass
 txt=out.read_text(errors='replace')
 ok='JOB DONE' in txt and 'convergence NOT achieved' not in txt and 'stopped by user' not in txt and bool(re.findall('! +total energy',txt))
 rec=dict(label=name,device=device,start=st,stop=stamp(),ok=ok,reason=why,rc=job.returncode,seconds=time.perf_counter()-start,input_hash=sha256(inp),output_hash=sha256(out))
 atomic_json(receipt,rec);print(rec,flush=True)
 if not ok:raise RuntimeError(txt[-800:])
 return txt
def numbers(txt):
 force=np.array([np.fromstring(z,sep=' ') for z in re.findall(r'atom +\d+ type +\d+ +force =([^\n]+)',txt)])
 f=force*13.605693123/.529177210903
 return dict(energy_eV=float(re.findall(r'! +total energy += +([-0-9.]+)',txt)[-1])*13.605693123,Fx=f[0,0],Fz=f[0,2],fmax=np.linalg.norm(f,axis=1).max(),iters=int(re.findall(r'convergence has been achieved in +(\d+)',txt)[-1]),pressure_kbar=float(re.findall(r'P= +([-0-9.]+)',txt)[-1]))
def scf(cut,k,axis,step):
 s=base.replace('ecutwfc=90, ecutrho=1080',f'ecutwfc={cut}, ecutrho={12*cut}').replace('4 4 2 0 0 0',f'{k} {k} 2 0 0 0')
 d=np.array([step,0,0] if axis=='ab' else [0,0,step])@np.linalg.inv(A)
 return re.sub(r'(?m)^Li 0\.000000000000 0\.000000000000 0\.000000000000$', 'Li '+' '.join(f'{x:.12f}' for x in d),s)
if __name__=='__main__':
 t=timer();rows=[]
 for cut,k in [(90,4),(105,4),(105,6)]:
    for axis,step in [('ref',0.),('ab',.04),('c',.04)]+([('ab',-.04),('c',-.04),('c',.02),('ab',.02)] if (cut,k)==(105,4) else []):
        name=f'{axis}_{cut}_{k}'+('neg' if step<0 else 'half' if step==.02 else '')
        if cut==90:
            txt=(S/(name+'_scf.out')).read_text()
            sec=prev('Electronic').query('label==@name').seconds.iloc[0]
        else:
            txt=run(name,scf(cut,k,axis,step))
            sec=json.loads((B/name/'run.json').read_text())['seconds']
        v=numbers(txt)
        if step==0:E0=v['energy_eV']
        rows.append(dict(label=name,source='23U' if cut==90 else '23V',cut_Ry=cut,k=k,axis=axis,step_A=step,seconds=sec,**v,dE_meV=1000*(v['energy_eV']-E0),stiffness=-v['Fx' if axis=='ab' else 'Fz']/step if step else None))
        tab('DFT_Calculation_Manifest',rows)
 done('SCF',t)

