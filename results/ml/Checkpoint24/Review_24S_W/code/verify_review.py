"""Compact Windows replay. Run from a fresh Python process with -B."""
from common24 import *
import run_panel as rp,panel,paired_ml
from reduce import freeze,fields,arm
from verify import pin_solver,manifest
from exposure import fingerprints
from postmortem import post
def verify(do_hash=True,all_networks=False):
 started=time.perf_counter();elapsed={}
 plan=load(review/'plan.json')
 need(sha(review/'plan.json')=='a749bd5538050e5ff83b18fd892916b398ca13f9e5b621e7abc33b9e46fd98e2','plan bytes')
 if do_hash:
  n=manifest(review)
  names={l.split('  ',1)[1] for l in (review/'SHA256SUMS.txt').read_text().splitlines()}
  need(names=={x.relative_to(review).as_posix()for x in review.rglob('*') if x.is_file()and x!=review/'SHA256SUMS.txt'},'unexpected content')
 else:n=None
 kit=review/'kit';f=review/'receipts';q=review/'seed24Q'
 manifest(kit)
 for path,key in ((kit,'kit'),(here,'analysis_before_panel')):
  for k,h in plan[key].items():need(sha(path/k)==h,k)
 need(sha(here/'instrument.py')==plan['coordinator']['instrument.py'])
 pin_solver(q);need(sha(DATA/'exposure.json')==plan['exposure_sha'])
 need(len(list(f.glob('*.rcpt')))==83)
 lock=freeze(f)
 need(lock=='3a00b604ee9a7deae39ff5efb5671dd15ab624dbc5a2a5f6c9e70d8150313d9d')
 need(panel.GROUPS==plan['splits'])
 exp=load(DATA/'exposure.json')
 if all_networks:
  for k,v in fingerprints(q).items():need(v==exp[k],k)
 done=[];seen=[];train=[]
 for group,seeds in panel.GROUPS.items():
  for p in seeds:
   coarse,b=[rp.read(f,f'{p}_{j}.rcpt')for j in ('coarse','fine')]
   need(coarse['grid_sha']==b['grid_sha']==next(x['grid_sha']for x in exp['records']if x['parent']==p))
   done.append(coarse['ended_utc'])
   if group!='train':need(b['predictions_locked']==lock);seen.append(b['started_utc'])
   else:train.append(b['ended_utc'])
 need(max(done)<min(seen) and max(train)<min(seen))
 args=sys.argv
 try:
  for k,mode in [('tests','test'),('solves','audit')]:
   sys.argv=['reduce',str(f),mode]
   need(fields(f)[k]==(review/'tables'/('field_'+k+'.csv')).read_text(),k)
 finally:sys.argv=args
 for k,s in post(f).items():need(s==(review/'tables'/('post_'+k+'.csv')).read_text(),k)
 need(len([p for p in DATA.glob('case_*.json')if 'history_s_mA_uV' in load(p)])==2)
 d=load(DATA/'dft.json')
 need(len(d['scores'])==867 and d['features_accepted']==1681)
 forms={}
 for w in d['scores']:need(forms.setdefault(w['formula'],w['fold'])==w['fold'])
 need(len(forms)==651)
 for key,z in d['overall']['metrics'].items():
  need(abs(z['mae']-np.mean([abs(w['target']-w[key])for w in d['scores']]))<1e-12)
 elapsed['checks_s']=time.perf_counter()-started
 t=time.perf_counter()
 seed=24530100
 compare=[]
 for stage in ('coarse','fine'):
  actual=panel.worker(q,seed,stage);prev=rp.read(f,f'{seed}_{stage}.rcpt')
  need(actual['grid_sha']==prev['grid_sha'])
  if stage=='coarse':need(actual['features']==prev['features'])
  for h in 'AB':
   for k in ('coarse','fine','half') if stage=='fine' else ('coarse',):
    a=actual['arms'][h][k];b=prev['arms'][h][k]
    arm(str(seed),h,'replay',{k:a},{})
    def walk(x,y):
     if type(x)==dict:
      need(x.keys()==y.keys());return max(walk(x[k],y[k])for k in x)
     x=np.array(x,float);y=np.array(y,float)
     np.testing.assert_allclose(x,y,atol=1e-12,rtol=1e-9)
     return float(abs(x-y).max())
    compare.append(walk(a['events'],b['events']))
 elapsed['replay_s']=time.perf_counter()-t
 return dict(verified_files=n,accepted_receipts=83,lock=lock,seed=seed,last_train=max(train),first_held=min(seen),
    maximum_event_delta=max(compare),new_integrations=len(compare),full_geometry_check=all_networks,**elapsed)
if __name__=='__main__':emit(verify('--draft' not in sys.argv,'--all' in sys.argv))