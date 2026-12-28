# Restricted child model

This is the implementation used for the transfer diagnostic in [Methods](Methods.md). It depends on local simulation arrays and the original solver modules. The [scores](../results/fresh_child_scores.csv) and [coefficients](../protocol/transfer_control.json) are included for review.

```python
"""One implicit fine step from coarse history. Does NOT impose or observe child labels of the solution."""
from detail import *
import grid
grid.ROOT=X
th=load(P/'protocol/transfer_control.json')['theta']
bits=np.array(list(np.ndindex(2,2,2)),dtype='i')
xi=bits*.5-.25
def geom(p):
 a=lab(p,64);f=lab(p,128);xyz=np.argwhere(a>=0).astype('i');C=len(xyz)
 fine=np.full(f.shape,-1,'i');fine[f>=0]=np.arange((f>=0).sum())
 ids=np.full(a.shape,-1,'i');ids[a>=0]=np.arange(C);ids=np.pad(ids,1,constant_values=-1)
 same=np.ones(C,bool);child=np.empty((C,8),'i');labs=a[a>=0]
 for j,d in enumerate(bits):
  z=tuple((xyz*2+d).T);child[:,j]=fine[z];same&=f[z]==labs
 keep=same.copy();neighbors=[];f2=np.pad(f,1,constant_values=-1)
 with np.load(X/f'{p}_128.npz')as z:slot=np.pad(z['slot'],1)
 with np.load(X/f'{p}_64.npz')as z:
  slow=z['axis'][labs];slot0=np.pad(z['slot'],1)
 for k in range(3):
  for s in (-1,1):
   y=xyz+1;y[:,k]+=s;y=tuple(y.T);j=ids[y];neighbors.append(j)
   for d in bits[bits[:,k]==(s>0)]:
    v=xyz*2+d+1;v[:,k]+=s;v=tuple(v.T)
    keep&=(f2[v]==np.where(j>=0,labs[j],-1))&(slot[v]==slot0[y])
 idx=np.where(keep)[0];nb=np.asarray(neighbors).T[idx];gb=(nb>=0)&(labs[nb]!=labs[idx,None])
 L=np.full(C,-1,'i');L[idx]=np.arange(len(idx));active=L[nb];active[nb<0]=-1
 A=grid.make(p+'_64',64,.06,'connected',dict(reverse=True,frac=1))
 return dict(p=p,a=a,idx=idx,nb=nb,gb=gb,active=active,child=child[idx],slow=slow[idx],G=A,count=same.sum())
def net(G,q):
 # outward rates per coarse cell, including the two distinct normal sheet contacts
 x=np.full((G['c'],6),np.nan);dest=np.full_like(x,-1,'i');k0=0
 def take(i):
  nonlocal k0
  v=q[k0:k0+len(i)];k0+=len(i);return v
 for i,j,g,k in G['diff']:
  v=take(i);x[i,k*2+1]=v;x[j,k*2]=-v
 for i,j,g,k,s,half in G['jumps']:
  l=k*2+int(s>0);x[i,l]=take(i);dest[i,l]=j
 for i,j,g in G['links']:take(i)
 for i,g,k,s,co,sl,v in G['surf']:
  l=k*2+int(s>0);x[i,l]=take(i);dest[i,l]=np.where(sl,-3,-2)
 assert k0==len(q)and np.isfinite(x).all()
 return x,dest
def inputfield(Z,w,h):
 p=Z['p'];G=Z['G'];idx=Z['idx'];a=Z['a'];c=G['c']
 with np.load(path('low',p,w,h)/'ledger.npz')as z:
  old=z['previous'];q=z['q'];u=z['bulk_sheet'];bath=float(z['bath'])
 x,dst=net(G,q);x=x[idx];dst=dst[idx]
 vel=field(p,w,h,64)[:,1:].astype('d')
 slope=grad(a,vel)
 prev=old[idx,None]+grad(a,old,True)[idx]@xi.T
 scale=abs(x).max();assert abs((u[idx]-old[idx])*800/64**3+x.sum(1)).max()/scale<1e-6
 base=np.zeros((len(idx),8,3));delta=np.zeros_like(base)
 for l in range(6):
  k=l//2;s=2*(l%2)-1
  r=bits[:,k]==l%2;j=Z['nb'][:,l]
  tang=(slope[idx,k]+slope[np.where(j>=0,j,idx),k])*.5
  tang[:,k]=0
  base[:,r,k]=x[:,l,None]/4;delta[:,r,k]=s*(tang@xi[r].T)/128**2
 # Mobility and concentration terms vanish on compatible homogeneous subfaces.
 return old,prev,u,bath,x,dst,base,delta,scale
def solve(Z,w,h,inp,method):
 old,prev,u,bath,x,dst,base,delta,scale=inp
 idx,slow,gb,nb=[Z[k]for k in ['idx','slow','gb','active']]
 fac={'flat':0,'linear':1,'transfer':th[0]}[method]
 mass=800/128**3;out=base+fac*delta;storage=np.zeros_like(prev)
 vec=out*(bits*2-1);res=out.sum(2);u1=np.zeros_like(prev)
 # The same independently reconstructed prior is used across all three methods.
 for axis in range(3):
  sel=slow==axis;K0=np.eye(8)*mass;edges=[]
  for k in range(3):
   g=(.125 if axis==k else 1.)/128
   for i in np.where(bits[:,k]==0)[0]:
    j=i+2**(2-k);K0[i,i]+=g;K0[j,j]+=g;K0[i,j]=K0[j,i]=-g;edges.append((i,j,g,k))
  a=(mass*prev[sel]-res[sel])@np.linalg.inv(K0).T
  u1[sel]=a
  y=vec[sel];r=res[sel]
  for i,j,g,k in edges:
   q=g*(a[:,i]-a[:,j]);r[:,i]+=q;r[:,j]-=q;y[:,i,k]+=q;y[:,j,k]+=q
  res[sel]=r;vec[sel]=y
 storage=mass*(u1-prev);peak=abs(res+storage).max()/scale
 uniform=abs(res+storage.mean(axis=1,keepdims=True)).max()/scale
 assert peak<1e-6 and abs(u1.mean(1)-u[idx]).max()<1e-7
 tests=[];cross=[];outer=[];seams=[];total=0;cancel=0
 for l in range(6):
  k=l//2;sel=bits[:,k]==l%2;other=~sel;rate=out[:,sel,k]
  total=max(total,abs(rate.sum(1)-x[:,l]).max()/scale)
  # Implied face states from each half resistance. Equal paired rates need not give equal states.
  ri=64*np.where(slow==k,8.,1.)
  trace=u1[:,sel]-rate*ri[:,None]
  y=nb[:,l];same=(y>=0)&(~gb[:,l])
  if l%2:
   rev=out[y[same]][:,other,k]
   gap=trace[same]-u1[y[same]][:,other]+rev*ri[same,None]
   tests.append(gap);seams.append(gap[(np.argwhere(Z['a']>=0)[idx[same],k]+1)%8==0])
   cancel=max(cancel,np.max(abs(rate[same]+rev))/scale)
  a=dst[:,l];contact=a>=0;outside=a<=-2
  cross.append(trace[contact]-rate[contact]*(.03*128**2)-u[a[contact],None])
  eta=np.where((a[outside]==-3)&(w=='B'),0.,1.)[:,None]
  outer.append((rate[outside]*128**2-eta*(trace[outside]-bath)))
 def maximum(b):return max([np.max(abs(a),initial=0.)for a in b])
 assert max(cancel,total)<1e-9
 d=dict(p=Z['p'],w=w,h=h,method=method,parents=len(idx),eligible_grain=Z['count'],coarse=Z['G']['c'],fraction=len(idx)*8/1595392,faces=6*len(idx),paired=sum(len(x)for x in tests),contact=sum(len(x)for x in cross),exterior=sum(len(x)for x in outer),old_min=prev.min(),old_max=prev.max(),new_min=u1.min(),new_max=u1.max(),balance=peak,uniform_assumption=uniform,total_error=total,opposite=cancel,through_gap=maximum(tests),seam_gap=maximum(seams),sheet_gap=maximum(cross),outer_gap=maximum(outer),mean_u=abs(u1.mean(1)-u[idx]).max())
 d['qualified']=max(d[k]for k in ['through_gap','sheet_gap','outer_gap','balance','opposite'])<1e-6 and prev.min()>=-1e-7 and u1.min()>=-1e-7 and max(u1.max(),prev.max())<1.0000001
 return vec*(.5*128**2*63.104),d
def predictions(p):
 guard('child '+p,max(400,5400-used()),3150);start=time.perf_counter();Z=geom(p);built=time.perf_counter()
 checks=[];receipt=[];ar={}
 for w in 'BO':
  for h in ('M','Rb'):
   t=time.perf_counter();inp=inputfield(Z,w,h);prep=time.perf_counter()-t
   for m in ['flat','linear','transfer']:
    t=time.perf_counter();vec,d=solve(Z,w,h,inp,m);d.update(sec_geom=built-start,features=prep,solve=time.perf_counter()-t)
    checks.append(d)
    receipt.append(dict(p=p,wall=w,hist=h,method=m,digest=hashlib.sha256(vec.tobytes()).hexdigest(),index=hashlib.sha256(Z['child'].tobytes()).hexdigest()))
    if m not in ar:ar[m]={'H':np.zeros_like(vec)}
    ar[m]['H']+=vec*(1 if (h=='M')==(w=='O') else -1)
    if h=='M'and w=='O':ar[m]['J']=vec
   del inp
 return Z,ar,checks,receipt
def run(p,mode):
 Z,ar,checks,receipt=predictions(p)
 f=P/f'predictions/{p}_children.json'
 if mode=='issue':
  tab(R/f'{p}_conservation.csv',checks)
  write(f,dict(utc=now(),receipt=receipt,source=sha(S/'children.py'),coverage=len(Z['idx'])),'x')
  print(p,len(Z['idx']),checks[0]['through_gap'],checks[0]['sheet_gap']);return
 assert receipt==load(f)['receipt']
 ids=Z['child'].ravel();gb=classify(p)['gb'][ids];flat=Z['idx'].repeat(8)
 assert len(np.unique(ids))==len(ids)
 results=[];hot=[]
 for k in ('J','H'):
  truth=signed(p,128,k)[ids];v=signed(p,64,k)
  models={m:a[k].reshape(-1,3)for m,a in ar.items()}
  models['direct64']=v[flat];sl=grad(Z['a'],v)[Z['idx']]
  models['gradient']=(v[Z['idx'],None,:]+np.einsum('nij,kj->nki',sl,xi)).reshape(-1,3)
  for m,y in models.items():
   for name,mask in [('full',np.ones(len(ids),bool)),('gb',gb),('bulk',~gb)]:
    results.append(dict(p=p,var=k,method=m,region=name,**stats_native(y,truth,mask*(4/128)**3)))
   if k=='J':
    for a in hotspot(y[gb],truth[gb]):hot.append(dict(p=p,method=m,**a))
 tab(R/f'{p}_child_scores.csv',results);tab(R/f'{p}_child_hot.csv',hot)
 print(p,gb.sum(),[(q['method'],round(float(q['relative']),5))for q in results if q['region']=='full'],[round(float(q['overlap']),4)for q in hot if q['f']==.1])
if __name__=='__main__':
 for p in sys.argv[2:]:
  run(p,sys.argv[1]);guard('child end '+p,410)

```
