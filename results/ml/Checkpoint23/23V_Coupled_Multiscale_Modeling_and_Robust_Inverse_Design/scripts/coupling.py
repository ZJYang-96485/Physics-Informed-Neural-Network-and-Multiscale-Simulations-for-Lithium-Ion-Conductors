from evolution import *
from src.cathode_transport.coupled.transport import *
from src.cathode_transport.design.reference import reduced,assess
from scipy.ndimage import label
def probe(c,axis,fast_axis,path=None,law='vacancy'):
 n=len(c);shape=c.shape;ix=np.arange(c.size).reshape(shape)
 # One single crystal. Unique coefficient indices carry local tensors, with no sheet terms.
 g=Geometry(ix,np.broadcast_to(np.eye(3),(c.size,3,3)),'LFP','A','periodic cell cut for tracer probe',.030)
 p=np.full(3,.125);p[fast_axis]=1.
 a=.1+.9*(1-c) if law=='vacancy' else .1+.9*4*c*(1-c)
 op=Hybrid(g,a.reshape(-1,1,1)*np.diag(p),axis=axis)
 f=op.steady();j=f['norm'];mask=a>.55
 phase=label(mask)[0];conn=set(phase.take(0,axis).flat)&set(phase.take(-1,axis).flat)-{0}
 sd=np.std(f['c']);hot=j>=np.quantile(j,.9)
 if path is not None:np.savez_compressed(path,composition=c,tag=mask,crystal=np.eye(3),principal=p,mobility=a,fast_axis=fast_axis,axis=axis,probe=f['c'].reshape(shape),J=f['J'].reshape((*shape,3)),norm=j.reshape(shape),G=f['G'],q=f['q'].reshape((*shape,6)),trace=f['trace'],ix=op.ix,F=op.F)
 return op,f,dict(n=n,G=f['G'],probe_sd=sd,flux_cv=j.std()/j.mean(),hot_share=j[hot].sum()/j.sum(),low_share=(j<.1*j.mean()).mean(),connects=bool(conn),connected_fraction=np.isin(phase,list(conn)).mean(),field_sd=c.std(),mass=c.mean(),**check(op,f))
def run(q):
 k,step,axis,law=q;tag=f'probe_{k}_{step}_{axis}_{law}';file=L/(tag+'.json')
 if file.exists():return json.loads(file.read_text())
 guard();t=timer();x=read(F/f'{k}_3D_48_50.npz');c=x['states'][step];fa=int(x['fast_axis'])
 rows=[];last=None
 for n in [8,12,24]+([48] if law=='vacancy' and step in [0,4,8] and axis==fa else []):
    field=block(c,48//n)
    assert abs(c.mean()-field.mean())<1.e-12
    op,f,m=probe(field,axis,fa,F/(tag+'.npz') if n==24 and axis==fa else None,law)
    v=assess(last,reduced(op,f,2)) if n>=24 else {}
    rows.append(dict(case=k,step=step,t=x['time'][step],axis=axis,fast_axis=fa,law=law,**{**v,**m}))
    last=reduced(op,f);del op,f
 out=dict(rows=rows,wall_s=time.perf_counter()-t[0],cpu_s=time.process_time()-t[1])
 atomic_json(file,out);return out
if __name__=='__main__':
 t=timer();a=df('Phase_Field_Convergence').query('d==3')
 assert a.passed.all()
 jobs=[(k,s,d,'vacancy') for k in a.case.unique() for s in range(9) for d in range(3)]+[('baseline',s,1,'symmetric') for s in range(9)]
 rows=[];cpu=0.
 with ProcessPoolExecutor(2) as pool:
    for result in pool.map(run,jobs):
        rows.extend(result['rows']);cpu+=result['cpu_s']
        if len(rows)%32<4:tab('Coupled_Probe',rows)
 tab('Coupled_Probe',rows);done('Coupling',t,cpu_workers=cpu)
