"""Independent forward BV tangent solve, rank-one bath elimination, signed interface check.
Uses only the pinned geometric generator from 24N. No production solver imports.
"""
from pathlib import Path
import os,sys,hashlib,json,time
import numpy as np
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import cg,LinearOperator
loc=Path(__file__).resolve().parent
n24=Path(os.environ.get('N24_ROOT','N_W'))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert digest(n24/'SHA256SUMS.txt')==json.loads((loc.parent/'lock.json').read_bytes())['reference']
assert digest(n24/'solver/shape.py')==next(l[:64] for l in (n24/'SHA256SUMS.txt').read_text().splitlines()if l.endswith('  solver/shape.py'))
sys.path.insert(0,str(n24/'solver'))
from shape import make
def peak(x):return np.max(np.abs(x))
def calculate(arm,hist,n=32):
 z=make(n,0.,48,*arm);sz=z.M;ns=z.N
 vv=np.zeros(sz);vv[:ns]=z.vol;vp=vv.sum()
 ia,ib,wt=(np.concatenate(q)for q in zip(z.internal[:3],z.jump[:3],z.lateral[:3]))
 k=np.arange(len(wt))
 B=coo_matrix((np.r_[np.ones(len(k)),-np.ones(len(k))],(np.r_[k,k],np.r_[ia,ib])),shape=(len(wt),sz)).tocsr()
 h=.5;L=4e-6;F=96485.33212;C=63104.;V=np.pi*.009**2*.000074*.77*.92
 K=F*C*4.e-15/L;beta=2*8.31446261815324*298.15/F
 wet=z.ext[4]>0;ix=z.ext[0][wet];area=z.ext[1][wet];r=z.ext[3][wet]
 stiffness=B.T@diags(wt)@B+diags(vv*4000/h)
 prev=np.zeros(sz);w=np.zeros(len(ix));pot=0.;q=0.;result=[];worst=0.;mass=0.
 def gather(a):return np.bincount(ix,weights=a,minlength=sz)
 for second in np.r_[np.arange(1,481)*h,240.,np.arange(481,721)*h]:
  event=second
  frozen=second==240 and len(result)==3
  current=0 if frozen or second>240 else .0005 if second>180 else .001 if (second<=90)==(hist=='A')else .00025
  target=vp*current*4000/(V*F*C)
  change=current*h/(V*F*C) if not frozen else 0
  q+=change;c=.7949617296261753-q
  rhs=vv*(prev+change)*4000/h
  u=prev
  for iteration in range(20):
   face=u[ix]-r*w
   xf=c+face
   assert xf.min()>0 and xf.max()<1
   zeta=(face-pot)/beta
   scale=4*np.sqrt(xf*(1-xf))/K
   f=scale*np.sinh(zeta)
   J=scale*np.cosh(zeta)/beta
   den=area/(1+r*J)
   coeff=den*J;source=den*(f-J*(face-pot))
   weight=gather(coeff);total=coeff.sum()
   if not frozen:
    b=rhs-gather(source)+weight*((source.sum()-target)/total)
    diag=stiffness.diagonal()+weight
    mat=LinearOperator((sz,sz),matvec=lambda x:stiffness@x+weight*(x-(weight@x)/total))
    pre=LinearOperator((sz,sz),matvec=lambda x:x/diag)
    u,flag=cg(mat,b,x0=u,rtol=3e-13,M=pre,maxiter=1800)
    if flag:raise RuntimeError(flag)
   pot=(weight@u+source.sum()-target)/total
   w=(coeff*(u[ix]-pot)+source)/area
   face=u[ix]-r*w;xf=c+face
   defect=peak(area*(4*np.sqrt(xf*(1-xf))*np.sinh((face-pot)/beta)/K-w))/max(peak(w*area),1.e-14)
   if defect<2e-10:break
  else:raise ArithmeticError('nonconvergence')
  worst=max(worst,defect);mass=max(mass,abs(vv@u)/vp)
  assert abs(area@w-target)<1e-11
  prev=u
  if second in (90,180,240,242,250,270,300,360):
   result.append(dict(event='zero' if frozen else second,mV=4000+1000*(q-pot),lag=-C*(area@face)/area.sum(),particle_A=K*L**2*(area@w)))
 assert len(result)==9 and mass<1e-6
 return dict(events=result,inventory=mass,forward_residual=worst,geometry=z.digest)
def replay(ref):
 a=json.loads(Path(ref).read_bytes())
 b=calculate(a['arm'],a['hist'],a['n'])
 assert b['geometry']==a['geometry']
 check={}
 for k,limit in [('mV',1.e-6),('lag',1.e-4),('particle_A',1e-20)]:
  assert [r['event']for r in a['events']]==[r['event']for r in b['events']]
  err=max(abs(r[k]-s[k])for r,s in zip(a['events'],b['events']))
  assert err<limit,(k,err)
  check[k]=err
 return dict(max_difference=check,reference=digest(Path(ref)),**b)
if __name__=='__main__':
 result=replay(sys.argv[1]);print(result['max_difference'],result['inventory'])
 if len(sys.argv)>2:
  with open(sys.argv[2],'x',encoding='utf8')as f:json.dump(result,f,indent=1,allow_nan=False)
