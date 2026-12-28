"""3D synthetic control on physically nonuniform tensor-product blocks. Standalone for offline replay."""
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu,LinearOperator,cg
from itertools import combinations
from types import SimpleNamespace
from collections import defaultdict
import time
CS=63104.;L=4e-6;D0=4e-15;Q0=L*D0*CS;JS=1e6*D0*CS/L
def peak(a):return np.max(abs(a),initial=0.)
def lattice(parts=1,shift=0,style='inclined',partial=False):
 # Old raster is fixed. Selective splitting changes only the numerical mesh.
 if np.ndim(parts)==0:parts=[int(parts)]*8
 ends=np.r_[0,np.cumsum(parts)]
 parent=np.repeat(np.arange(8),parts);n=len(parent)
 widths=[1/(8*np.array(parts)[parent])for k in range(3)]
 if partial:
  widths[0]=widths[0].copy();widths[0][parent==7]*=.45
 x,y,z=np.indices((8,)*3)
 base=np.where(y+z>=9,2,np.where(2*x+z>9,1,0)).astype('i')
 if style=='plane':base=(x>=4).astype('i')
 if style=='homogeneous':base=np.zeros((8,)*3,'i')
 # 1-cell synthetic slot. It intersects the inclined contacts at the tip.
 slot=(x>0)&(x<7)&(y>=3)&(z==4)
 if style=='plane':slot[:]=False
 base[slot]=-1;idx=np.ix_(parent,parent,parent)
 return base[idx],slot[idx],np.array(widths),parent
def graph(parts=1,wall='O',style='inclined',partial=False,custom=None):
 if custom is None:a,slot,widths,parent=lattice(parts,style=style,partial=partial);axis=np.array([1,0,2])
 else:a,slot,widths,parent,axis=custom
 n=len(a);pos=np.argwhere(a>=0);N=len(pos);ids=np.full(a.shape,-1,'i');ids[a>=0]=np.arange(N)
 edges=[];xyz=(2*pos+1).tolist();inc=defaultdict(list);vol=widths[0,pos[:,0]]*widths[1,pos[:,1]]*widths[2,pos[:,2]]
 def add(i,j,ri,rj,k,sg,typ,area,center):
  edges.append((i,j,ri,rj,k,sg,typ,area,*center))
 for i,p in enumerate(pos):
  x,y,z=p
  for k in range(3):
   di=.125 if axis[a[x,y,z]]==k else 1.
   A=vol[i]/widths[k,p[k]];ri=.5*widths[k,p[k]]/(A*di)
   for sign in [-1,1]:
    t=p.copy();t[k]+=sign;inside=0<=t[k]<n;j=ids[tuple(t)] if inside else -1
    face=2*p+1;face[k]+=sign
    if j<0:
     sl=inside and slot[tuple(t)]
     eta={'B':0,'Q':.25,'O':1}[wall] if sl else 1.
     if style=='plane'and custom is None and k!=0:eta=0.
     add(i,-1,ri,1/(A*eta)if eta else np.inf,k,sign,4 if sl else 3,A,face)
    elif sign>0:
     dj=.125 if axis[a[tuple(t)]]==k else 1.
     rj=.5*widths[k,t[k]]/(A*dj)
     if a[tuple(t)]==a[x,y,z]:add(i,j,ri,rj,k,sign,0,A,face)
     else:
      sh=len(xyz);xyz.append(face.tolist())
      add(i,sh,ri,.03/A,k,1,1,A,face);add(j,sh,rj,.03/A,k,-1,1,A,face)
      for d in (0,1,2):
       if k==d:continue
       # From sheet center to edge. Eliminate the common edge potential analytically.
       half_g=.006*widths[3-k-d,p[3-k-d]]/widths[d,p[d]]
       for sign1 in (-1,1):
        b=face.copy();b[d]+=sign1;inc[tuple(b)].append((sh,half_g))
 degree=0
 for key,items in inc.items():
  degree=max(degree,len(items));total=sum(v for _,v in items)
  for (i,g),(j,h) in combinations(items,2):
   add(i,j,total/(2*g*h),total/(2*g*h),-1,0,2,0,key)
 arr=np.array(edges);M=len(xyz);i,j,k,s,kind=arr[:,[0,1,4,5,6]].T.astype('i');ext=j<0;j[ext]=M
 l,r=arr[:,2:4].T;g=1/(l+r)
 return SimpleNamespace(a=a,slot=slot,xyz=np.array(xyz),pos=pos,parent=parent,n=n,N=N,M=M,i=i,j=j,ext=ext,l=l,r=r,g=g,area=arr[:,7],k=k,s=s,kind=kind,vol=vol,degree=degree,face=arr[:,8:].astype('i'),axis=axis)
def matrix(G,dt):
 M=G.M+1;v=sparse.csr_matrix((G.g,(G.i,G.j)),shape=(M,M));v=v+v.T
 mass=G.vol*4000/dt
 return (sparse.diags(v.sum(1).A1+np.r_[mass,np.zeros(M-G.N)])-v).tocsc(),mass
def rhs(G,m,prev,dq):return np.r_[m*prev[:G.N],np.zeros(G.M-G.N),-m.sum()*dq]
def schur(G,A,shift=0,overlap=0):
 cut=G.n+2*shift;xx=G.xyz[:,0]
 parts=[np.where(xx<cut-2*overlap)[0],np.where(xx>cut+2*overlap)[0]]
 # Keep both crossing endpoints and an overlap collar on the shared skeleton.
 allx=np.r_[xx,cut];i,j=G.i,G.j
 crosses=((allx[i]<cut)&(allx[j]>cut))|((allx[i]>cut)&(allx[j]<cut))
 side=np.unique(np.r_[i[crosses],j[crosses]])
 parts=[np.setdiff1d(x,side)for x in parts]
 assert A[parts[0]][:,parts[1]].nnz==0
 s=np.setdiff1d(np.arange(len(allx)),np.concatenate(parts))
 fact=[(q,splu(A[q][:,q].tocsc()),A[q][:,s].tocsr())for q in parts if len(q)]
 As=A[s][:,s].tocsr()
 def action(v):
  z=As@v
  for q,f,W in fact:z-=W.T@f.solve(W@v)
  return z
 k=len(s);S=LinearOperator((k,k),matvec=action,dtype=float)
 # Use the restricted inverse to scale the bath and zero-capacity nodes.
 solve=splu(As.tocsc());pre=LinearOperator((k,k),matvec=solve.solve,dtype=float)
 def step(b):
  y=b[s].copy();its=[]
  for q,f,W in fact:y-=W.T@f.solve(b[q])
  x,err=cg(S,y,rtol=2e-14,atol=1e-17,M=pre,callback=lambda v:its.append(1),maxiter=500)
  assert err==0
  v=np.empty_like(b);v[s]=x
  for q,f,W in fact:v[q]=f.solve(b[q]-W@x)
  return v,len(its)
 return step,k
def flux(G,u):return G.g*(u[G.i]-u[G.j])
def cart(G,q):
 take=G.k>=0;through=G.kind==0
 i=np.r_[3*G.i[take]+G.k[take],3*G.j[through]+G.k[through]]
 v=np.r_[q[take]*G.s[take]/G.area[take],q[through]/G.area[through]]
 return np.bincount(i,v,minlength=3*G.N).reshape(-1,3)*(.5*JS)
def audit(G,u,old,dt,dq,q,wrongarea=False):
 # Independent SI incidence. Endpoint j uses a half-resistance trace distinct from endpoint i's tally.
 i,j,ext=G.i,G.j,G.ext;a=~ext;b=G.kind==1;l=G.kind==2
 c=u*CS;flow=q*Q0;mass=G.vol*L**3*(c[:G.N]-old[:G.N]*CS)/dt
 prescribed=dq*CS*L**3*G.vol.sum()/dt;trace=c[i]-flow*G.l/(D0*L)
 counter=(c[j[a]]-trace[a])*D0*L/G.r[a]
 res=np.bincount(i,flow,minlength=G.M)+np.bincount(j[a],counter,minlength=G.M)
 res[:G.N]+=mass
 sc=max(peak(flow[~l]),1e-12*Q0)
 outer=G.ext&(G.g>0);area=G.area[outer]*L**2
 if wrongarea:area*=.5
 expected=(trace[outer]-c[-1])*area*D0/L*(1/(G.r[outer]*G.area[outer]))
 drop=peak((trace[b]-c[j[b]])*D0*L*G.area[b]/.03-flow[b])/sc
 gap=peak(trace[a]-(c[j[a]]-counter*G.r[a]/(D0*L)))/CS
 # Also compute a second face trace independently from endpoints alone.
 mid=(G.r[a]*c[i[a]]+G.l[a]*c[j[a]])/(G.r[a]+G.l[a])
 gap=max(gap,peak(trace[a]-mid)/CS)
 z=dict(local=peak(res[:G.N])/sc,sheet=peak(res[G.N:])/sc,opposite=peak(flow[a]+counter)/sc,half=drop,trace=gap,lateral=peak((c[i[l]]-c[j[l]])*G.g[l]*D0*L-flow[l])/sc,outer=peak(expected-flow[outer])/sc,sealed=peak(flow[ext&(G.g==0)])/sc,
  law=peak(flow-(c[i]-c[j])*G.g*L*D0)/sc,inventory=abs(mass.sum()+prescribed)*dt/(G.vol.sum()*L**3*CS),balance=abs(mass.sum()+flow[ext].sum())/max(abs(mass).sum(),abs(flow[ext]).sum(),1e-12*Q0),
  rate_error=abs(flow[ext].sum()-prescribed)/max(abs(prescribed),1e-12*Q0),minimum=min(u.min(),trace.min()/CS),maximum=max(u.max(),trace.max()/CS),slot_mol_s=flow[G.kind==4].sum(),net_mol_s=flow[ext].sum(),peak_mol_s=sc,inventory_rate=mass.sum())
 z['pass_all']=bool(max(z[k]for k in ['local','sheet','opposite','half','trace','lateral','outer','sealed','law','inventory'])<1e-6 and max(z['balance'],z['rate_error'])<.001 and z['minimum']>=-1e-7 and z['maximum']<=1.0000001)
 return z
def aggregate(G,q):
 p=G.parent;z=G.pos;v=defaultdict(float);areas=defaultdict(float)
 for e in np.where(G.kind!=2)[0]:
  k=G.k[e];x=z[G.i[e]];y=x.copy();y[k]+=G.s[e];a=tuple(p[x])
  if G.kind[e]==0 and p[x[k]]==p[y[k]]:continue
  key=(*a,k,G.s[e],G.kind[e]);v[key]+=q[e];areas[key]+=G.area[e]
 return v,areas
def fault(G,u,old,dt,dq):
 q=flux(G,u);i,j=G.i,G.j
 ids=np.where(G.kind==0)[0];pairs={(i[e],j[e]):e for e in ids}
 ix=np.full_like(G.a,-1);ix[G.a>=0]=np.arange(G.N);cycle=[]
 for x,y,z in G.pos:
  if x==G.n-1 or y==G.n-1:continue
  a,b,c,d=[ix[x+l,y+m,z] for l,m in [(0,0),(1,0),(1,1),(0,1)]]
  if all(k in pairs for k in [(a,b),(b,c),(d,c),(a,d)]):
   cycle=[pairs[k]for k in [(a,b),(b,c),(d,c),(a,d)]];break
 assert len(cycle)==4
 for kind in ('cycle','stale_neighbor','reversed','missing_area'):
  bad=q.copy()
  if kind=='cycle':bad[cycle]+=max(abs(q))*np.array([.1,.1,-.1,-.1])
  if kind=='stale_neighbor':
   sel=(G.kind==0)&(G.k==0)&(G.pos[G.i.clip(max=G.N-1),0]==G.n//2-1)
   bad[sel]=G.g[sel]*(u[i[sel]]-old[j[sel]])
  if kind=='reversed':bad[np.argmax(abs(q))]*=-1
  d=audit(G,u,old,dt,dq,bad,kind=='missing_area')
  # Pure incidence, using only the submitted edge totals.
  r=np.bincount(i,bad,minlength=G.M+1)-np.bincount(j,bad,minlength=G.M+1);r[:G.N]+=(u[:G.N]-old[:G.N])*G.vol*4000/dt
  d.update(fault=kind,incidence=peak(r[:-1])/peak(q));assert not d['pass_all']
  if kind=='cycle':assert d['incidence']<1e-6 and d['law']>.05
  yield d
