"""Periodic scaled phase dynamics and one-way tensor probes."""
from loading import *
from src.cathode_transport.coupled.phase import block,evolve
def compute(label0,x,seed):
 path=F/(label0+'_phase.npz')
 if seed:
    c,H,Y=evolve(48,3,5e-5,seed,x,.115,5.02e-10,300,.25,1,guard=guard)
    assert c['mass_error']<1e-11 and c['max_dE']<1e-12
    z=Y[:,0];np.savez_compressed(path,states=z,time=np.linspace(0,.08,9),seed=seed,mean=x)
 else:
    path=V/f'fields/{label0}_3D_48_50.npz'
    z=read(path)['states'];s=old('Phase_Field_Simulation_Manifest').query("tag==@path.stem").iloc[0]
    assert s.dissipative;c=s.to_dict();seed=int(s.seed)
 rows=[]
 for step in (0,8):
    for law in ('vacancy','symmetric','constant'):
        if law=='constant' and step==8:continue
        levels=[]
        for n in (24,48):
            g=Geometry(np.arange(n**3).reshape((n,)*3),np.broadcast_to(np.eye(3),(n**3,3,3)),'lfp','A','one-way probe',.030)
            a=block(z[step],48//n).ravel();f=.1+.9*(1-a) if law=='vacancy' else .1+3.6*a*(1-a) if law=='symmetric' else np.ones(len(a))
            op=Hybrid(g,f[:,None,None]*np.diag([.125,1.,.125]),axis=1)
            v=op.steady();levels.append(reduced(op,v,n//24))
            del op,v
        h=assess(*levels)
        rows.append(dict(initial=label0,seed=seed,step=step,t=step*.01,mean=z[step].mean(),sd=z[step].std(),law=law,sha=sha256(path),dm=c['mass_error'],dE=c['max_dE'],**h))
 return dict(rows=rows)
def run(a):return timejob('phase/'+a[0],compute,*a)
if __name__=='__main__':
 t=timer();jobs=[('baseline',.46,None),('lean',.34,None),('texture2',.46,None)]+[(f'm{m}_{seed}',m,seed) for m in [.34,.46,.6] for seed in [37341,37342]]
 with ProcessPoolExecutor(2) as pool:out=list(pool.map(run,jobs))
 rows=[z for v in out for z in v['rows']];tab('Phase_Probes',rows)
 x=pd.DataFrame(rows).query("law!='constant'");a=[]
 for (i,law),g in x.groupby(['initial','law']):
    z=g.set_index('step');a.append(dict(initial=i,law=law,mean=z.loc[0,'mean'],seed=z.loc[0,'seed'],G0=z.loc[0,'fine_G'],G1=z.loc[8,'fine_G'],pct=(z.loc[8,'fine_G']/z.loc[0,'fine_G']-1)*100,all_scalar=g.scalar.all(),all_field=g.field.all()))
 tab('Phase_Dependence',a);done('Phase',t,n=len(rows),worker_cpu_s=sum(g['cpu_s'] for g in out))
