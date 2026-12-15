"""Recover face and sheet currents for the qualified 50% state by a separate fixed-cell solve.
Eliminating cell storage at a prescribed c is valid on the linear, diagonal, storage-free sheet."""
from quality import *
from stencilw import laplacian
def recover(r):
 n=r.n;h=1/n;src=R/r.source;p=src/'tenth_full.npz'
 with np.load(p) as q:metadata={a:q[a] for a in ['ix','x','fc','adj','F','gb','access','sheet','beta','tau','labels','R','slot']}
 mat=np.load(src/'fill50.npy');c=mat[:,0];F=metadata['F'];beta=metadata['beta'];ix=metadata['ix']
 rot=metadata['R'];lab=metadata['labels'];K=rot@np.diag([1,1,.125])@rot.transpose(0,2,1)
 assert abs(K*(1-np.eye(3))).max()<1.e-12
 k=np.repeat(2*h*np.diagonal(K,axis1=1,axis2=2)[lab[tuple(ix.T)]],2,axis=1)
 nf=len(beta);half=beta[F]/(2*h**2);w=1/(1/k+half);rate=metadata['access']*r.bi*h*h
 den=scat(nf,F,w)+rate;rhs=scat(nf,F,w*c[:,None])+rate;trace=rhs/den
 gb=metadata['gb'];ids=np.flatnonzero(gb);sheet=metadata['sheet'];tau=metadata['tau']
 mp=np.cumsum(gb)-1
 M=laplacian(len(ids),*mp[sheet].T,tau)+sparse.diags(den[ids])
 trace[ids]=sparse.linalg.spsolve(M.tocsc(),rhs[ids])
 q=w*(c[:,None]-trace[F]);wall=trace[F]+q*half;J=q@N/(2*h*h);m=np.linalg.norm(J,axis=1)
 sheetcurrent=-tau*np.diff(trace[sheet]).ravel();jump=wall-trace[F]
 a,b=metadata['adj'][gb].T;i=(F[a]==ids[:,None]).argmax(1);j=(F[b]==ids[:,None]).argmax(1)
 jumpfull=wall[a,i]-wall[b,j];qavg=(q[a,i]-q[b,j])*.5
 residual=scat(nf,F,q)-rate*(trace-1);residual-=np.bincount(sheet[:,0],weights=sheetcurrent,minlength=nf)
 residual+=np.bincount(sheet[:,1],weights=sheetcurrent,minlength=nf)
 err=abs(J-mat[:,1:]).max();fb=abs(residual).max()/abs(q).max();law=abs(q-k*(c[:,None]-wall)).max()/abs(q).max()
 assert abs(c.mean()-.5)<1e-12 and err<1.e-9 and fb<1e-6 and law<1e-6 and abs(jumpfull-qavg*r.beta/h**2).max()<1e-10
 assert r.qualified and r.local_map and min(trace.min(),wall.min(),c.min())>=-1e-7 and max(wall.max(),trace.max(),c.max())<=1+1.e-7
 dest=X/'fields'/f'{r.key}_{r.internal_exchange}_half.npz'
 np.savez_compressed(dest,**metadata,x_um=metadata['x']*r.box_um,fc_um=metadata['fc']*r.box_um,L_um=r.box_um,time_star=r.t_star,time_star_L2_um2=r.t_L2,c=c,Jx=J[:,0],Jy=J[:,1],Jz=J[:,2],Jmag=m,face_flow=q,trace=trace,wall=wall,half_jump=jump,gb_faces=ids,gb_jump=jumpfull,gb_through_current=qavg,sheet_current=sheetcurrent,external=rate*(trace-1),Bi=r.bi,rate=rate,description='X,Y,Z in um with star coordinates x and fc. c,J,flows,jumps normalized as in field dictionary. Linear interpolation at 50 percent mean.')
 return dict(case=r.case_id,filename=dest.name,sha256=sha(dest),src=p.relative_to(X).as_posix(),source_hash=sha(p),state_hash=sha(src/'fill50.npy'),error=err,balance=fb,law=law,peak=m.max(),t=r.t_star)
if __name__=='__main__':
 t=time.time();a=time.process_time()
 z=pd.read_csv(D/'bench_quality.csv').query("block=='S01' and state=='fill50'")
 v=[]
 for r in z.itertuples():
  guard(3.5);v.append(recover(r))
 p=pd.DataFrame(v);p.to_csv(D/'field_recovery.csv',index=False)
 print(p[['filename','error','balance','peak']])
 save(L/'field_recovery.json',dict(utc=stamp(),cpu=time.process_time()-a,wall=time.time()-t,src=sha(Path(__file__)),peak_MB=psutil.Process().memory_info().peak_wset/1e6))
