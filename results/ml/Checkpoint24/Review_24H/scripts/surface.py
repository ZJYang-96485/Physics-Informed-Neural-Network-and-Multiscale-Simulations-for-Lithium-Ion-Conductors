import hashlib,numpy as np
def observe(v,op,bd):
 # Use double solver fields. qex from per-area column in native boundary record. g is voxel-to-trace conductance.
 n=op.n;rows=op.g[3]
 ids=np.concatenate([r[0].cpu().numpy() for r in rows])
 g=np.concatenate([r[5].cpu().numpy() for r in rows])
 trace=v[ids,0]-bd[:,7]/(n*n*g)
 outer=bd[:,5]==0;slot=~outer;wet=bd[:,6]>0
 assert wet[outer].all() and np.isfinite(trace).all() and np.min(trace)>-1e-7 and np.max(trace)<1.0000001
 xyz=4*bd[:,:3]-2
 direction=bd[:,3].astype(int)
 w=np.abs(xyz)**1.4;w[:,0]=0.
 projected=np.ones(len(bd));side=(direction!=0)
 projected[side]=w[side,direction[side]]/np.linalg.norm(w[side],axis=1)
 assert np.all(np.isfinite(projected))
 hs=hashlib.sha256(np.ascontiguousarray(bd[outer,:5]).tobytes()).hexdigest()
 hs2=hashlib.sha256(np.ascontiguousarray(op.lab>=0).tobytes()).hexdigest()
 c=v[:,0];m=c.mean();q=np.percentile(c,[10.,90.])
 return dict(active_lag=(m-trace[wet].mean())*63104,ext_lag=(m-trace[outer].mean())*63104,project_lag=(m-np.average(trace[outer],weights=projected[outer]))*63104,ext_c=trace[outer].mean()*63104,slot_c=trace[slot].mean()*63104 if slot.any() else None,bulk=m*63104,SD=c.std()*63104,p10=q[0]*63104,p90=q[1]*63104,span=(q[1]-q[0])*63104,ext_area=16*outer.sum()/n**2,project_area=16*projected[outer].sum()/n**2,slot_area=16*slot.sum()/n**2,volume=len(c)*64/n**3,ext_hash=hs,mask=hs2)
