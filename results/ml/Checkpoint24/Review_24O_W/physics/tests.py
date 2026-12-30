"""Causal and conservation challenges on unmodified production functions."""
from run_particle import *
from features import *
from legacy import hashf
def challenges(out):
 rs=records()
 from copy import deepcopy
 from shape import sites
 y=rs[0];a=deepcopy(y);b=deepcopy(y)
 at=34;a['i'][at:]*=.74
 # Keep the common prefix bit-identical and re-integrate signed suffix.
 z=at-1
 a['q'][at:]=a['q'][z]+np.cumsum(np.diff(a['t'][z:])*(a['i'][z:-1]+a['i'][at:])*.5/3.6)
 a['qzero']=a['q'][-1]+.5*(a['zero']-a['t'][-1])*a['i'][-1]/3.6
 b['final']=b['zero']+1987.
 ch=[make_clock(x)for x in (y,a,b)]
 # Stepper sees only total charge of a completed interval and never future rest observations.
 proof={}
 for key in ('dt','instant','dq','q'):
  x=getattr(ch[0],key)
  for i,t in [(1,y['t'][at-1]),(2,y['zero']+120.)]:
   last=ch[0].step_t<=t
   assert np.array_equal(x[last],getattr(ch[i],key)[:sum(last)]),key
 for mode in ('robin','coupled'):
  arr=[];ret=[]
  for clock in ch:
   p=Particle('FB',32,0,mode)
   excess,lag,peaks=history(p,clock)
   arr.append(np.column_stack([excess,lag,peaks])[clock.hold])
   ret.append(p.op.u.copy())
  assert np.array_equal(arr[0][:at+1],arr[1][:at+1])
  assert np.array_equal(arr[0],arr[2])
  assert peak(ret[0]-ret[2])>0
  assert peak(arr[1][at+1:]-arr[0][at+1:])>1e-5
  proof[mode]=dict(rows=len(arr[0]),n_common=at+1,early_peak=peak(arr[0][:at+1]-arr[1][:at+1]),rest_change_peak=peak(arr[0]-arr[2]),positive_control=peak(ret[0]-ret[2]))
 for arm in ('FB','FO'):
  c=make_clock(y);cfg=setting('base');v,ar=geo(arm)
  for name,rad in [('m37',None),('sphereA',3*v/ar),('sphereV',(3*v/(4*np.pi))**(1/3))]:
   values=[lag_response([cc],cfg,rad,arm)[0][cc.hold]for cc in ch]
   assert np.array_equal(values[0][:at+1],values[1][:at+1])
   assert np.array_equal(values[0],values[2])
   assert peak(values[0]-values[1])>1e-9
 one=[make_clock(r)for r in rs];half=[make_clock(r,2)for r in rs]
 consistency={}
 for tag,cl in [('base',one),('half',half)]:
  iq=np.concatenate([c.dq for c in cl])
  assert abs(iq.sum()-rs[-1]['qzero']*3.6)<1.e-9
  change=max(peak(a.q[a.take]-a.readQ[a.selected[1:]])for a in cl)
  consistency[tag]=dict(steps=len(iq),signed_total_C=iq.sum(),max_event_error_C=change)
 for a,b in zip(one,half):
  assert peak(a.dq-b.dq.reshape((-1,2)).sum(axis=1))<1.e-9
  assert np.array_equal(a.selected,b.selected)
 counts={}
 for parent in (48,57,240415):
  ctr,axes=sites(parent);g=make(32,0.,parent,'F','O')
  counts[str(parent)]=dict(center_sha256=hashlib.sha256(ctr.tobytes()).hexdigest(),axes={k:[int(a)for a in t]for k,t in axes.items()},grains=np.bincount(g.grain).tolist(),geometry=g.digest)
 assert len({v['center_sha256']for v in counts.values()})==3
 assert len({v['geometry']for v in counts.values()})==3
 root256=lag_response(one,setting('base'),3*v/ar,m=256)
 root512=lag_response(one,setting('base'),3*v/ar,m=512)
 tail=max(peak(i-j) for i,j in zip(root256,root512))*1000.
 print(proof,consistency,'sphere truncation mV',tail)
 guard_write()
 dump(out,dict(production_suffix=proof,forcing=trajectory_sha(rs),history=consistency,secondary_parents=counts,root_sensitivity_mV=tail,script=hashf(__file__)))
if __name__=='__main__':challenges(sys.argv[1])
