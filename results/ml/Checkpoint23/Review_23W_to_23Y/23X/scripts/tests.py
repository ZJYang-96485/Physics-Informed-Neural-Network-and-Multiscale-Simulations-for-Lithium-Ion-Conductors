from solver import *
from controls import patch
from scipy.optimize import brentq
import pandas as pd
def slab(n,kind):
 g=SimpleNamespace(labels=np.zeros((n,)*3,int))
 dt=.04/(2*n)
 op=rw.system(g,np.eye(3)[None],0.,0.,rule='spectral',bc='reservoir',dt=dt)
 x=op.x[:,0];a=0*x
 if kind=='closed':
  a=.5+.3*np.cos(np.pi*x)
  ref=.5+.3*np.cos(np.pi*x)*np.exp(-np.pi**2*.04)
 else:
  # Finite Robin bath at x=0, insulated at x=1. Deficiency cosine modes.
  bi=2.
  op.rate[op.lo]=op.h**2*bi;op.M+=sparse.diags(op.rate);rw.reset(op)
  mu=np.array([brentq(lambda u:u*np.tan(u)-bi,j*np.pi,(j+.5)*np.pi-1e-8) for j in range(18)])
  A=4*np.sin(mu)/(2*mu+np.sin(2*mu))
  ref=1-np.cos((1-x[:,None])*mu)@(A*np.exp(-.04*mu**2))
 fact=Factor(op.M);net=a.mean();err=loc=0.;applied=0
 for k in range(2*n):
  f,w,d=solve_step(op,a,fact)
  a=f['c'];net+=dt*f['uptake'];err=max(err,abs(a.mean()-net));loc=max(loc,d['local'],d['sheet'],d['law'],d['external'],d['ordinary']);applied+=d['corrections']
  assert min(a.min(),w.min(),f['trace_min'])>=-1e-7 and max(a.max(),w.max(),f['trace_max'])<=1+1e-7
 fact.close()
 return dict(control=kind,n=n,dt=dt,max_error=np.max(abs(a-ref)),inventory=err,local=loc,applied=applied)
def layers(beta):
 n=8;g=SimpleNamespace(labels=(np.indices((n,)*3)[0]>=n//2).astype(int))
 op=rw.system(g,np.array([np.eye(3),.125*np.eye(3)]),beta,.003,rule='spectral')
 f=op.steady();w=walls(op,f);i,j=op.adj[op.gb].T
 G=1/(.5+4+beta)
 return dict(control='jump',n=n,beta=beta,G=f['G'],max_error=max(abs(f['G']-G),abs(w[i,1]-w[j,0]-beta*G).max()),**rw.check(op,f))
def rotate():
 op=make('R00_12',16);f=op.steady();g=SimpleNamespace(labels=op.geo.labels.transpose(2,0,1))
 r=op.geo.R[:,[2,0,1],:];b=rw.system(g,r@np.diag([1.,1.,.125])@r.transpose(0,2,1),axis=1,rule='spectral')
 h=b.steady();idx=np.argsort(np.ravel_multi_index(op.ix[:,[2,0,1]].T,(16,)*3))
 return dict(control='rotation',n=16,G=f['G'],max_error=max(abs(h['G']-f['G']),abs(h['c']-f['c'][idx]).max(),abs(h['J']-f['J'][idx][:,[2,0,1]]).max()))
def limiter(n):
 op=make('R00_12',n,.00125)
 # Check elimination for all corrected cells, trace M-matrix and positive row sums.
 ids=np.arange(len(op.g));P,o=stabilize(op,ids);m=op.M.tocoo()
 return dict(control='global graph proof',n=n,nonpositive=m.data[m.row!=m.col].max()<=1e-13,min_w=op.w.min(),min_row=np.asarray(m.sum(axis=1)).min(),max_error=abs(P.sum(axis=2)).max())
if __name__=='__main__':
 t=time.time();a=time.process_time()
 data=[slab(n,k) for k in ['robin','closed'] for n in (4,8,16)]+[layers(b) for b in [0.,.06,100.]]+[rotate(),limiter(16)]
 p=[patch(n,k,'spectral') for k in ['perfect','inclined','oblique','aligned'] for n in [4,8]]
 for name,z in [('Analytical',data),('Tetrahedra',p)]:write(D/(name+'.csv'),pd.DataFrame(z).to_csv(index=False))
 print(pd.DataFrame(data)[['control','max_error','local']]);print(pd.DataFrame(p)[['scenario','n','J_err','fem_error']])
 for i in [0,3]:assert data[i+2]['max_error']<data[i+1]['max_error']<data[i]['max_error'] and data[i+2]['max_error']<.006
 assert all(q['local']<1.e-6 and q['inventory']<1.e-9 and q['applied']==0 for q in data[:6])
 assert all(q['max_error']<1e-8 for q in data[6:]) and data[-1]['nonpositive'] and min(data[-1]['min_w'],data[-1]['min_row'])>0
 assert all(q['strict'] and max(q.get(m,0.) for m in ['fem_J','fem_local','fem_error','J_err','c_err','jump_error','sheet_error'])<1.e-8 for q in p)
 save(A/'controls.json',dict(utc=stamp(),status='pass',solver=sha(S/'solver.py'),code=sha(__file__),outputs={j:sha(D/(j+'.csv')) for j in ['Analytical','Tetrahedra']},wall_s=time.time()-t,cpu_s=time.process_time()-a))

