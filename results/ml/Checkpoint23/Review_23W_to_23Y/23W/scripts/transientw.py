"""Post-lock diagnosis of the transient bound failure. No change to primary admissions."""
from designw import *
from orientw import violations
from acquirew import freeze
def first(i,r,k,dt):
 g=base(i);g.R=rotations(list(map(int,r['draw'].split())))
 p=parameters(r)
 op=op_for(refine(g,k),p,dt=dt,bc='reservoir',exchange=p['exchange'])
 z=np.zeros(len(op.g));out=[]
 for j in (1,2):
    op.rhs(z,1.);f=op.recover(op.solve());z=f['c']
    s=rw.check(op,f);wall=f['trace'][op.F]+f['q']*op.beta[op.F]/(2*op.h**2)
    ind,side=np.unravel_index(wall.argmin(),wall.shape);face=op.F[ind,side]
    out.append(dict(id=i,key=r['key'],seed=r['seed'],ratio=p['ratio'],mesh=k*8,dt=dt,dt_h2=(8*k)**2*dt,step=j,min_cell=f['minimum'],min_trace=f['trace_min'],min_wall=wall.min(),cell=ind,face=face,side=side,grain=op.g[ind],GB=op.gb[face],surface=op.ext[face],x=op.fc[face,0],y=op.fc[face,1],z=op.fc[face,2],**s))
 return dict(rows=out)
def run(x):
 _,r,i,_=x;key=r['key']+'_'+str(i);g=base(i);g.R=rotations(list(map(int,r['draw'].split())))
 p=parameters(r);extra=[];cost=0.
 for k,step in [(2,.01),(2,.005),(3,.01),(3,.005)]+([(3,.0025),(4,.0025),(4,.00125)] if p['ratio']==8 else []):
    d=timejob(f'early/{key}_{k}_{step}',first,i,r,k,step);extra+=d['rows'];cost+=d['cpu_s']
 # New independent diagnostic with a fixed time step at 16 to 24, then halving on 24.
 response=timejob('bath24/'+key,bath,refine(g,3),p,.01)
 return dict(key=r['key'],id=i,seed=r['seed'],ratio=p['ratio'],**response,diagnostics=extra,early_cpu=cost)
def report(rows):
 X=pd.DataFrame([s for t in rows for s in t['diagnostics']]);tab('First_Two_Steps',X)
 tab('Step_Qualification',X.groupby(['ratio','mesh','dt','dt_h2','step']).agg(n=('id','size'),admitted=('strict','sum'),c_min=('min_cell','min'),wall_min=('min_wall','min'),trace_min=('min_trace','min')).reset_index())
 tab('Additional_Time_Test',[{k:v for k,v in a.items() if k!='diagnostics'} for a in rows])
 if (D/'Texture.csv').exists():
    from decisionsw import theme,pair
    a=theme('Texture',df('Texture'))
    assert len(a)==72
    v=df('Additional_Time_Test').set_index('key');a['primary_ok']=a.pulse_pass_1&a.pulse_pass_2&a.pulse_pass_3
    for k in ['peak_sd','t80','sd80','sd10','inventory10','pulse_pass']:
        a[k+'_2']=a.key.map(v[k])
    # pulse_test assumes 1 -> 2 is temporal for the primary block. Exchange the component labels after evaluation.
    a['study']='Alternate';y,z=pair(a);y=y[y.quantity!='G'].copy()
    for prefix in ['budget','change','plus','minus']:
        a0,b0=prefix+'_time',prefix+'_space';y[a0],y[b0]=y[b0].copy(),y[a0].copy()
    tab('Alternate_Pulse',y);tab('Alternate_Tradeoff',z)
if __name__=='__main__':
 t=timer();jobs=proposed('Texture')
 freeze(L/'Time_Diagnostic_Lock.json',dict(time=stamp(),code=sha256(Path(__file__)),pilot='A reserved high contrast pulse failed at step 1, n=16, dt=.005. Test all 72, two steps by CG. Add 24/.01 for a separate mesh and timestep diagnostic. No replacement of any failed primary.'))
 with ProcessPoolExecutor(1) as pool:out=list(pool.map(run,jobs))
 report(out);done('TimeDiagnostic',t,n=len(out),worker_cpu=sum(a['cpu_s']+a['early_cpu'] for a in out))
