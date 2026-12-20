"""Hybrid finite volume on convex polyhedra. Unknowns are cell and face concentrations."""
import numpy as np,itertools
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from functools import lru_cache
norm=np.linalg.norm
eye=np.eye(3);normals=np.repeat(eye,2,axis=0)*np.tile([[-1],[1]],(3,1))
def tensor(a):
 a=np.asarray(a,float);a=a/norm(a)
 return eye-.875*np.outer(a,a)
def local(center,vol,fp,normals,area,D):
 # Derivatives of a linear-exact discrete energy give oriented integrated fluxes.
 A=(normals*area[:,None]).T
 G=A/vol
 W=np.eye(len(fp))-(fp-center)@G
 normalK=np.einsum('ik,kl,il->i',normals,D,normals)
 height=np.sum(normals*(fp-center),axis=1)
 H=G.T@D@G*vol+W.T@((area*normalK/height)[:,None]*W)
 M=np.column_stack([-np.ones(len(fp)),np.eye(len(fp))])
 return M.T@H@M,G@M
def periodic(n,d,k):
 h=1/n
 H,G=local(np.zeros(3),h**3,normals*h/2,normals,np.full(6,h*h),d)
 # Condense the three periodic face amplitudes against exact cell-center c.
 Z=np.zeros((7,4),complex);Z[0,0]=1
 for i in range(3):Z[2*i+1,i+1]=np.exp(-1j*k[i]*h);Z[2*i+2,i+1]=1
 A=Z.conj().T@H@Z;z=Z@np.r_[1,np.linalg.solve(A[1:,1:],-A[1:,0])]
 q=-H@z
 return -d@G@z,q[0]/h**3,max(abs(q[1::2]+q[2::2]*np.exp(-1j*k*h)))
def wave(n,d,shift,case):
 k=2*np.pi*np.array([[1,2,1],[-2,1,1],[1,-1,2]])
 a=np.array([.13,-.09,.07])*np.exp(-.002*np.sum((k@d)*k,1))
 num=np.diag(np.diag(d)) if case in ('omit','old') else d
 v=[];r=[];bal=[]
 for w in k:
  j,t,m=periodic(n,num,w)
  if case=='old':j=-1j*num@(n*np.sin(w/n));t=-np.sum(4*n*n*np.diag(num)*np.sin(w/2/n)**2)
  v.append(j);r.append(t);bal.append(m)
 true=-1j*k@d;rate=-np.sum((k@d)*k,1)
 # Parseval identity on the three non-aliased harmonics. Shift carries phase.
 phase=a*np.exp(1j*(np.array([.12,.48,-.3])+k[:,1]*shift/n))
 err=np.abs((np.array(v)-true)*phase[:,None]);ref=abs(true*phase[:,None])
 return dict(case=case,n=n,translation=shift,J=norm(err)/norm(ref),div=norm((np.array(r)-rate)*phase)/norm(rate*phase),face=max(bal),net=0.,cmin_bound=.5-sum(abs(a)),cmax_bound=.5+sum(abs(a)),**dict(zip(['Jx','Jy','Jz'],norm(err,axis=0)/norm(ref,axis=0))))
corners=np.array(list(itertools.product([0.,1.],repeat=3)))
faces=[]
for i,ne in enumerate(normals):
 p=corners[corners[:,i//2]==i%2]
 faces.append(p[[0,1,3,2]])
def poly(p):
 ar=norm(np.cross(p[1:-1]-p[0],p[2:]-p[0]),axis=1)/2
 return ar.sum(),np.average((p[0]+p[1:-1]+p[2:])/3,weights=ar,axis=0)
def clipped(origin,h,n,off,side):
 out=[];cross=[]
 for fid,vertices in enumerate(faces):
  p=origin+h*vertices;sg=side*(p@n-off);res=[]
  for a,b,x,y in zip(p,np.roll(p,-1,0),sg,np.roll(sg,-1)):
   if x>=0:res.append(a)
   if x*y<0:
    v=a+x/(x-y)*(b-a);res.append(v);cross.append(v)
  if len(res)>=3:out.append((fid,*poly(np.array(res))))
 edge=np.unique(np.round(cross,13),axis=0);c=edge.mean(0)
 u=edge[0]-c;w=np.cross(n,u);q=edge[np.argsort(np.arctan2((edge-c)@w,(edge-c)@u))]
 out.append((6,*poly(q)))
 ids=np.array([v[0] for v in out]);area=np.array([v[1] for v in out]);fp=np.array([v[2] for v in out])
 nr=np.vstack([normals,-side*n])[ids];ref=fp.mean(0);vols=area*((fp-ref)*nr).sum(1)/3
 vol=vols.sum();center=np.average(.25*ref+.75*fp,weights=vols,axis=0)
 return ids,area,fp,nr,vol,center
def solve(N,material,bc,plane=None,resistance=0.,grainR=0.,data=False):
 dims=np.broadcast_to(N,3);h=1./max(dims);offset=-dims*h/2
 faceidx={};ii=[];jj=[];vv=[];known={};cells=[];freeid=0;pair={};cache={}
 def insert(ids,K):
  ii.extend(np.repeat(ids,len(ids)));jj.extend(np.tile(ids,len(ids)));vv.extend(K.ravel())
 for index in np.ndindex(tuple(dims)):
  ij=np.array(index);org=offset+ij*h
  if plane is None:sides=[0]
  else:
   n,b=plane;sg=(org+h*corners)@n-b;sides=[1] if sg.min()>=0 else ([-1] if sg.max()<=0 else [-1,1])
  for side in sides:
   if len(sides)==2:ids,areas,fp,nr,vol,c=clipped(org,h,n,b,side)
   else:
    c=org+h/2;vol=h**3;nr=normals;ids=range(6);areas=np.ones(6)*h*h;fp=c+nr*h/2
   d,lab=material(index,side);nodes=[freeid];freeid+=1
   for fid,area,pos,ns in zip(ids,areas,fp,nr):
    if fid==6:key=('cut',index);cut=True;ext=False;rr=resistance
    else:
     key=(tuple(ij*2+ns.astype(int)),side)
     nbr=ij+ns.astype(int);ext=(nbr<0).any() or (nbr>=dims).any()
     cut=not ext and grainR>0 and lab!=material(tuple(nbr),side)[1];rr=grainR
    if cut and rr>0:
     node=freeid;freeid+=1
     if key in pair:
      prev=pair.pop(key);insert([node,prev],(area/rr)*np.array([[1.,-1.],[-1.,1.]]))
     else:pair[key]=node
    else:
     if key not in faceidx:faceidx[key]=freeid;freeid+=1
     node=faceidx[key]
    nodes.append(node)
    if ext:
     val=bc(pos,side,ns)
     if val is not None:known[node]=val
   if len(sides)==2:H,G=local(c,vol,fp,nr,areas,d)
   else:
    if lab not in cache:cache[lab]=local(c,vol,fp,nr,areas,d)
    H,G=cache[lab]
   insert(nodes,H);cells.append((index,side,nodes,H,G,c,d,vol,areas,nr,fp))
 assert not pair
 K=coo_matrix((vv,(ii,jj)),(freeid,freeid)).tocsr()
 C=np.zeros(freeid);C[list(known)]=list(known.values());free=np.ones(freeid,bool);free[list(known)]=False
 if data:return K,free,cells,C
 C[free]=spsolve(K[free][:,free],-(K@C)[free])
 residual=K@C;asym=K-K.T
 info=dict(n=max(dims),res=max(abs(residual[free])),symmetry=abs(asym).max(),cmin=C.min(),cmax=C.max(),net=abs(residual[~free].sum()),ndof=freeid)
 out=[]
 for idx,sg,nodes,H,G,c,d,v,area,ns,fp in cells:
  y=C[nodes];q=-(H@y)[1:]/area
  out.append((idx,sg,c,v,y,-d@(G@y),q,area,ns,fp))
 return info,out
