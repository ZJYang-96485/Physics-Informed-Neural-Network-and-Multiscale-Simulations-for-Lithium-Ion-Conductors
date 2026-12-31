"""Dimensionless cuboid/superellipse cut volumes. Nodal grain identity at the centroid."""
import numpy as np
from scipy.spatial import cKDTree
from scipy import sparse
from types import SimpleNamespace as NS
import hashlib
from functools import lru_cache
R=1.94/4
def lim(t):return np.maximum(0,R**2.4-abs(t)**2.4)**(1/2.4)
def sites(parent):
 x=(np.arange(16)+.5)/16-.5
 y,z=np.ix_(x,x)
 inside=np.broadcast_to(abs(y)**2.4+abs(z)**2.4<R**2.4,(16,)*3)
 rng=np.random.default_rng(24160000+parent)
 centers=x[np.argwhere(inside)][rng.choice(inside.sum(),9,replace=False)]*4+rng.uniform(-.09,.09,(9,3))
 return centers/4,dict(F=np.argmin(abs(centers),axis=1),R=np.random.default_rng(24170000+parent).integers(0,3,9))
def axis(n,d,anchor):
 q=np.unique(np.r_[(np.arange(n+1)+d)/n-.5,-.5,.5,anchor])
 return q[(q>=-.5)&(q<=.5)]
def arc(y,z):
 # Split the smooth outline exactly at every mesh intersection and quadrant.
 ang=[0,np.pi/2,np.pi,1.5*np.pi,2*np.pi]
 for a,b in [(y,0),(z,1)]:
  for t in a[abs(a)<R]:
   for s in (-1,1):
    u=[t,s*lim(t)]
    ang.append(np.arctan2(*u[::1 if b else -1])%(2*np.pi))
 a=np.array(sorted(set(ang)))
 lo=a[:-1];hi=a[1:]
 x,w=np.polynomial.legendre.leggauss(32)
 t=(lo+hi)[:,None]/2+(hi-lo)[:,None]/2*x;w=w*(hi-lo)[:,None]/2
 c,s=np.cos(t),np.sin(t);f=abs(c)**2.4+abs(s)**2.4;r=R/f**(1/2.4)
 dr=r*s*c*(abs(c)**.4-abs(s)**.4)/f
 Y,Z=r*c,r*s
 ny,nz=(dr*s+r*c)*w,(-dr*c+r*s)*w
 ds=np.hypot(ny,nz)
 idx=(np.searchsorted(y,Y[:,16])-1,np.searchsorted(z,Z[:,16])-1)
 return idx,np.array([v.sum(1) for v in [ds,Y*ds,Z*ds,ny,nz,Y*ny,.5*Y**2*ny,.5*Z**2*nz]])
def section(y,z):
 sh=(len(y)-1,len(z)-1);d=np.zeros((8,*sh));idx,g=arc(y,z)
 for a,b in zip(d,g):np.add.at(a,idx,b)
 arcL,ay,az,ny,nz,area,my,mz=d
 def clip(q,u):
  h=lim(q)[:,None];a=np.maximum(-h,u[:-1]);b=np.minimum(h,u[1:])
  return np.maximum(0,b-a),(a+b)*.5
 Y,ycenter=clip(y,z);Z,zcenter=clip(z,y);Z=Z.T;zcenter=zcenter.T
 area+=np.diff(y[:,None]*Y,axis=0)
 my+=np.diff(y[:,None]**2*Y/2,axis=0)
 mz+=np.diff(z[None,:]**2*Z/2,axis=1)
 valid=area>0
 cy=np.divide(my,area,out=np.zeros(sh),where=valid);cz=np.divide(mz,area,out=np.zeros(sh),where=valid)
 assert np.min(area)>=0 and np.all(cy[valid]>np.broadcast_to(y[:-1,None],sh)[valid]) and np.all(cz[valid]<np.broadcast_to(z[None,1:],sh)[valid])
 return NS(**locals())
def make(n,shift,parent,texture,wall):
 assert wall in ('I','O','Q','B','P')
 x=axis(n,shift,[-.375,.375]);y=axis(n,shift,[-.0625]);z=axis(n,shift,[-.03125,.03125])
 edges=[x,y,z];dx,dy,dz=map(np.diff,edges)
 limits=[(q[1:]+q[:-1])/2 for q in edges]
 sx,sy,sz=np.ix_(*limits)
 sl=(abs(sx)<.375)&(sy>-.0625)&(abs(sz)<.03125)&(wall!='I')
 s=section(y,z)
 valid=(s.area>0)[None,:,:]&~sl
 ix=np.argwhere(valid).astype('i');N=len(ix)
 ids=np.full(valid.shape,-1,'i');ids[valid]=np.arange(N)
 i,j,k=ix.T
 coords=np.column_stack([limits[0][i],s.cy[j,k],s.cz[j,k]])
 vol=dx[i]*s.area[j,k];centers,axes=sites(parent)
 grain=cKDTree(centers*[.45,1,1]).query(coords*[.45,1,1])[1].astype('i')
 slow=axes[texture][grain];assert len(set(grain))==9
 area=[];external=[];sheets=[];through=[];cnt=N
 def surface(a,A,pt,half,slot):
  assert np.all(half>0)
  eta=np.ones(len(a))
  if slot:
   if wall=='P':eta=(pt[:,0]>0).astype(float)
   else:eta.fill(dict(B=0,Q=.25,O=1,I=0)[wall])
  g=eta*A/(1+eta*half)
  external.append((a,A,pt,half,eta,g,np.full(len(a),slot)))
 for ax in range(3):
  for sign in (-1,1):
   q=ix.copy();q[:,ax]+=int(sign>0)
   r,u,v=q.T
   if ax==0:A=s.area[u,v];pt=np.column_stack([x[r],s.cy[u,v],s.cz[u,v]])
   elif ax==1:A=dx[r]*s.Y[u,v];pt=np.column_stack([limits[0][r],y[u],s.ycenter[u,v]])
   else:A=dx[r]*s.Z[u,v];pt=np.column_stack([limits[0][r],s.zcenter[u,v],z[v]])
   neigh=ix.copy();neigh[:,ax]+=sign
   inner=(neigh[:,ax]>=0)&(neigh[:,ax]<valid.shape[ax])
   other=np.full(N,-1,'i');other[inner]=ids[tuple(neigh[inner].T)]
   good=A>0
   dist=(pt[:,ax]-coords[:,ax])*sign
   ri=dist*np.where(slow==ax,8,1)
   assert np.all(ri[good]>0)
   for slot in [True,False]:
    a=np.flatnonzero(good&(other<0)&(inner==slot)).astype('i')
    if len(a):surface(a,A[a],pt[a],ri[a],slot)
   if sign<0:continue
   a=np.flatnonzero(good&(other>=0)).astype('i');b=other[a]
   rj=(coords[b,ax]-pt[a,ax])*np.where(slow[b]==ax,8,1);assert (rj>0).all()
   same=grain[a]==grain[b]
   l=a[same];through.append((l,b[same],A[l]/(ri[l]+rj[same]),pt[l]))
   l=a[~same];h=b[~same];sheet=np.arange(cnt,cnt+len(l),dtype='i');cnt+=len(l)
   sheets.append((l,h,sheet,A[l],ri[l],rj[~same],pt[l],ax))
 # Curved exterior normal and centroid averaged over each exact intercepted arc.
 a=np.flatnonzero(s.arcL[j,k]>0).astype('i');u,v=j[a],k[a];ell=s.arcL[u,v]
 pt=np.column_stack([coords[a,0],s.ay[u,v]/ell,s.az[u,v]/ell])
 norm=np.column_stack([np.zeros(len(u)),s.ny[u,v],s.nz[u,v]])
 norm/=np.linalg.norm(norm,axis=1)[:,None]
 half=np.sum((pt-coords[a])*norm,axis=1)/(1-.875*norm[np.arange(len(a)),slow[a]]**2)
 surface(a,dx[i[a]]*ell,pt,half,False)
 # Exact incident lengths along coordinate edges. Approximate tangential width by the full host width for clipped sheets.
 inc=[]
 for l,h,node,A,ri,rj,pt,ax in sheets:
  for tang in range(3):
   if tang==ax:continue
   e=3-ax-tang
   for b in (0,1):
    pos=ix[l].copy();pos[:,ax]+=1;pos[:,tang]+=b
    edgeid=pos*2;edgeid[:,e]+=1
    name=np.ravel_multi_index(edgeid.T,tuple(2*np.array(valid.shape)+1))
    a0,a1,a2=pos.T
    length=[np.where(abs(y[a1])**2.4+abs(z[a2])**2.4<R**2.4,dx[np.minimum(a0,len(dx)-1)],0),
     s.Z[np.minimum(a1,len(dy)-1),a2],s.Y[a1,np.minimum(a2,len(dz)-1)]][e]
    posi=length>0
    inc.append((name[posi],node[posi],.006*length[posi]/[dx,dy,dz][tang][pos[posi,tang]-b]))
 keys,nodes,ht=[np.concatenate(zs)for zs in zip(*inc)]
 order=np.argsort(keys);keys=keys[order];nodes=nodes[order];ht=ht[order]
 st=np.r_[0,np.flatnonzero(np.diff(keys))+1];deg=np.diff(np.r_[st,len(keys)])
 total=np.add.reduceat(ht,st);links=[]
 for h in range(1,int(deg.max())):
  sel=deg>h;t=st[sel]
  for l in range(h):links.append((nodes[t+l],nodes[t+h],ht[t+h]*ht[t+l]/total[sel]))
 def cat(rows):return tuple(np.concatenate(t) for t in zip(*rows))
 l,h,node,A,ri,rj,pt=cat([q[:7]for q in sheets])
 lateral=cat(links);internal=cat(through)
 jump=(np.r_[l,h],np.r_[node,node],np.r_[A/(ri+.03),A/(rj+.03)],np.vstack([pt,pt]))
 ext=cat(external)
 assert np.all(vol>0)
 tag=hashlib.sha256()
 for arr in [*edges,centers,axes[texture],grain,vol,*ext]:
  tag.update(np.ascontiguousarray(arr).tobytes())
 return NS(n=n,shift=shift,parent=parent,texture=texture,wall=wall,vol=vol,coords=coords,ix=ix,edges=edges,
  N=N,M=cnt,grain=grain,internal=internal,jump=jump,lateral=lateral,ext=ext,gba=A,gbhalf=np.r_[ri,rj],digest=tag.hexdigest())
