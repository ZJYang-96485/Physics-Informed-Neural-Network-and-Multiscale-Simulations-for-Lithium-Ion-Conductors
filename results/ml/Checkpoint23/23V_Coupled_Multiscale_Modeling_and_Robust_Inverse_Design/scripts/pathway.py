from vacancy import *
def path_input(images,ci=False,count=5,thr=.06,nstep=16):
 s=header().replace("disk_io='nowf'","disk_io='low'").replace("tstress=.true.","tstress=.false.").replace("ATOMIC_SPECIES","&IONS\n/\nATOMIC_SPECIES")
 # Avoid spurious k-mesh reduction differences between images. Treat every image identically.
 s=s.replace("ibrav=0","nosym=.true., ibrav=0")
 return f"""BEGIN
BEGIN_PATH_INPUT
&PATH
 restart_mode='from_scratch',string_method='neb',nstep_path={nstep},
 ds=1.0,opt_scheme='broyden',num_of_images={count},k_max=0.3,k_min=0.2,
 CI_scheme='{'auto' if ci else 'no-CI'}',path_thr={thr},first_last_opt=.false.,minimum_image=.false.
/
END_PATH_INPUT
BEGIN_ENGINE_INPUT
{s}BEGIN_POSITIONS
{images}END_POSITIONS
K_POINTS automatic
2 2 2 0 0 0
{cell()}END_ENGINE_INPUT
END
"""
def launch(name,s,limit=6700):
 guard();b=B/name;b.mkdir(exist_ok=True)
 inp=b/'neb.in';out=b/'neb.out';record=b/'run.json'
 if inp.exists():assert inp.read_text()==s
 else:inp.write_text(s,newline='\n')
 if not record.exists() or not json.loads(record.read_text())['ok']:
    for q in ('neb.out','run.json','u.EXIT'):
        if (b/q).exists():(b/q).rename(b/(q+'.prior'+str(int(time.time()))))
    wd='/mnt/d/'+b.resolve().as_posix()[3:];t=timer();start=stamp()
    with out.open('wb') as stream:
        job=subprocess.Popen(['wsl','-d','Ubuntu','--cd',wd,'--','bash','-lc','OMP_NUM_THREADS=2 ~/qe23v-neb/bin/neb.x -inp neb.in'],stdout=stream,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
        while job.poll() is None:
            if not power()[0] or time.perf_counter()-t[0]>limit:(b/'u.EXIT').touch()
            try:job.wait(timeout=5)
            except subprocess.TimeoutExpired:pass
    txt=out.read_text(errors='replace')
    ok='JOB DONE' in txt and (b/'u.dat').exists() and 'Error in routine' not in txt
    atomic_json(record,dict(label=name,device='gpu',start=start,stop=stamp(),ok=ok,rc=job.returncode,seconds=time.perf_counter()-t[0],input_hash=sha256(inp),output_hash=sha256(out)))
    if not ok:raise RuntimeError(txt[-800:])
 return summarize(name)
def summarize(name):
 b=B/name
 txt=(b/'neb.out').read_text(errors='replace')
 z=(b/'u.crd').read_text()
 assert 'angstrom' in z
 x=np.array([[np.fromstring(l[5:],sep=' ')[:3] for l in piece.splitlines()[1:16]] for piece in z.split('ATOMIC_POSITIONS')[1:]])
 a=np.loadtxt(b/'u.dat')
 assert len(a)==len(x)
 conv='convergence achieved' in txt.lower()
 np.savez_compressed(F/(name+'.npz'),X_A=x,cell_A=H,atom=atom,s=a[:,0],E_eV=a[:,1],err=a[:,2])
 tab(name,[dict(image=j+1,s=s,eV=e,error=err,converged=conv,**dict(zip(['x_A','y_A','z_A'],p[0])),**local(p)) for j,((s,e,err),p) in enumerate(zip(a,x))])
 print(name,conv,a,flush=True)
 return z,x,a,conv
if __name__=='__main__':
 t=timer();d=read(F/'vacancy.npz');x=d['initial_A'];y=d['final_A']
 z,X,a,ok=launch('NEB5',path_input('FIRST_IMAGE\n'+textpos(x)+'LAST_IMAGE\n'+textpos(y)))
 if (ok or max(a[1:-1,2])<.16) and np.argmax(a[:,1]) in [1,2,3]:
    launch('CI5',path_input(z,True,5,.025,14))
 done('NEB',t)
