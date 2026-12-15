"""Two layers, through-current and open tangential sheet. Independent tetrahedral heat balance."""
from loading import *
from scipy import sparse
from itertools import permutations,product
def fem(n,D,beta,tau,grad,q,mid):
 # Four-node linear tetrahedra, mass-lumped exchange to an independent 2D trace.
 # Each row conserves net current on its nodal dual. Both layers split at midplane.
 ids={};xyz=[];val=[];fixed=[];I=[];J=[];A=[]
 def node(side,t):
    tag=(side,tuple(t))
    if tag in ids:return ids[tag]
    idx=len(xyz);ids[tag]=idx
    x=np.array(t)/n;xyz.append(x);val.append(mid(x) if side==2 else mid(x)+(.5-x[0])*(-grad[side,0])+(1-2*side)*beta*q/2)
    fixed.append(bool(((x==0)|(x==1)).any()))
    return idx
 def add(ids,a):
    I.extend(np.repeat(ids,len(ids)));J.extend(np.tile(ids,len(ids)));A.extend(a.ravel())
 cells=[]
 for t in product(range(n),repeat=3):
    side=int(t[0]>=n//2)
    for p in permutations(range(3)):
        v=np.vstack([np.zeros(3,int),np.cumsum(np.eye(3,dtype=int)[list(p)],axis=0)])+t
        u=[node(side,x) for x in v];B=np.linalg.inv(np.c_[np.ones(4),v/n])[1:]
        add(u,B.T@D[side]@B/(6*n**3));cells.append((u,side,B))
 for j,k in product(range(n),repeat=2):
    for p in [(1,2),(2,1)]:
        v=np.vstack([np.zeros(3,int),np.cumsum(np.eye(3,dtype=int)[list(p)],axis=0)])+[n//2,j,k]
        u=[node(2,x) for x in v];B=np.linalg.inv(np.c_[np.ones(3),v[:,1:]/n])[1:]
        add(u,tau*B.T@B/(2*n**2))
        for side in (0,1):
            for a,x in zip(u,v):add([a,node(side,x)],np.array([[1.,-1],[-1,1]])/(3*n**2*beta))
 K=sparse.coo_matrix((A,(I,J)),shape=(len(xyz),)*2).tocsr()
 unknown=~np.array(fixed);z=np.array(val);z[unknown]=0.
 z[unknown]=sparse.linalg.spsolve(K[unknown][:,unknown],-(K@z)[unknown])
 return dict(fem_error=max(abs(z-val)),fem_J=max(np.linalg.norm(D[s]@(b@z[v]-grad[s])) for v,s,b in cells),fem_local=max(abs((K@z)[unknown])),fem_balance=abs((K@z).sum()))
def patch(n,scenario,rule):
 t=timer()
 rot=Rotation.from_euler('zyx',[31,24,-12],degrees=True).as_matrix() if scenario=='inclined' else np.eye(3)
 U=np.array([np.eye(3)]*2) if scenario=='aligned' else Rotation.from_euler('zyx',[[23,37,12],[-15,24,43]],degrees=True).as_matrix()
 lab=rot@U;Dl=lab@np.diag([1.,.7,.125])@lab.transpose(0,2,1)
 D=rot.T@Dl@rot;beta=0. if scenario=='perfect' else .14;tau=.02;q=.085
 b=np.array([0.,.10,-.06]);grad=np.array([b+np.array([(-q-d[0]@b)/d[0,0],0.,0.]) for d in D])
 tangent=rot@b
 def mid(x):return .5+((x-.5)@rot.T)@tangent
 g=Geometry((np.indices((n,)*3)[0]>=n//2).astype(int),U,'jump','A','two rotated slabs',4)
 op=rw.system(g,D,beta,tau,bc='manufactured',rule=rule)
 def exact(x,s):return mid(x)+(x[...,0]-.5)*grad[s,0]+(.5-s)*beta*q
 e=np.flatnonzero(op.ext);op.bval[e]=exact(op.fc[e],op.g[np.max(op.adj[e],axis=1)])
 rhs=np.zeros(op.nf)
 for j in [1,2]:
    for sign in [0,1]:
        ids=np.flatnonzero(op.gb&np.isclose(op.fc[:,j],abs(sign-.5/n)))
        points=op.fc[ids].copy();points[:,j]=sign
        op.rate[ids]+=2*tau;rhs[ids]+=2*tau*mid(points)
 op.res=rhs/np.maximum(op.rate,1e-20);op.M+=sparse.diags(op.rate);rw.reset(op)
 f=op.steady();ref=exact(op.x,op.g);J=-np.einsum('nij,nj->ni',op.D,grad[op.g])
 wall=f['trace'][op.F]+f['q']*op.beta[op.F]/(2*op.h**2)
 a,bidx=op.adj[op.gb].T;delta=wall[a,1]-wall[bidx,0]
 tgt=-tau*((op.fc[op.sheet[:,1]]-op.fc[op.sheet[:,0]])@b)
 res=dict(scenario=scenario,n=n,rule=rule,beta=beta,tau=tau,normal_flux=q,jump=beta*q,normal_x=rot[0,0],normal_y=rot[1,0],normal_z=rot[2,0],c_err=max(abs(f['c']-ref)),J_err=np.max(abs(f['J']@rot.T-J@rot.T)),trace_err=max(abs(f['trace'][op.gb]-mid(op.fc[op.gb]))),jump_error=max(abs(delta-beta*q)),sheet_error=max(abs(tgt-f['sheet_q'])),**rw.check(op,f))
 if scenario=='inclined' and rule=='spectral':res.update(fem(n,D,beta,tau,grad,q,mid))
 return dict(**res,wall_s=time.perf_counter()-t[0],cpu_s=time.process_time()-t[1])
if __name__=='__main__':
 t=timer();rows=[]
 for n,s,l in product([4,8,16],['aligned','perfect','oblique','inclined'],['legacy','spectral']):
    guard();rows.append(patch(n,s,l))
 tab('Manufactured',rows);v=pd.DataFrame(rows)
 print(v.select_dtypes('number').max());assert v.strict.all() and v.J_err.max()<1e-8 and v.fem_error.max()<1e-8
 done('Manufactured',t,n=len(rows))
