"""Review from a clean extraction. No private paths or project imports required."""
from pathlib import Path
import json,csv,hashlib,statistics,gzip
root=Path(__file__).resolve().parents[1]
data=root/'results'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def read(name):return json.loads((root/name).read_text(encoding='utf8'))
def rows(name):
 with (gzip.open(data/name,'rt',encoding='utf8') if name.endswith('.gz') else (data/name).open(encoding='utf8')) as stream:return list(csv.DictReader(stream))
def checks():
 for lock in (root/'protocol').glob('*.sha256'):
  assert sha(lock.with_suffix('.json'))==lock.read_text().strip()
 issue=read('protocol/issued.json')
 for rel,value in issue['files'].items():
  if rel!='protocol/locked_plan.json':assert sha(root/rel)==value
 plan=read('protocol/review_plan.json')
 assert plan['parents']==list(range(27,33)) and issue['n_core']==144 and issue['n_extra']==72
 assert sha(data/'Delta_issued.csv')==read('protocol/voltage_issue.json')['sha']
 print('Forecast issue',sha(root/'protocol/issued.json'))
def lag():
 source=rows('Levels.csv')
 ref={(r['stage'],r['code'],r['event'],int(r['n']),float(r['dt'])):r for r in source}
 truth={(r['code'],r['event']):r for r in rows('Reference.csv')}
 forecasts={(r['code'],r['event']):r for r in rows('Forecasts.csv')}
 cert=rows('Certificates.csv')
 for role in ('core','extra','seen'):
  x=[q for q in cert if q['cohort']==role]
  print(role,len(x),'initial, final, usable',*[sum(q[k]=='True' for q in x) for k in ['original','final','complete']])
 it=rows('Interactions.csv')
 for h in ['Rb','N2','N1']:
  sub=[r for r in it if r['cohort']!='seen' and r['event']=='deadline' and r['hist']==h and r['target']=='ext_lag']
  assert len(sub)==6
  positive=0;I=[];errors=[]
  for x in sub:
   b=x['b'];keys=[f'D{b}{t}_{a}_1_{h}' for t in 'RF' for a in 'bo']
   n=int(x['ref_n']);ev='deadline';stage=x['stage']
   sets=[[ref[stage,k,ev,grid,step] for k in keys] for grid,step in [(n,5),(n-32,5),(n-32,2.5)]]
   for z in sets:
    for key in ['ext_hash','mask','volume','ext_area']:assert len({r[key] for r in z})==1
    loss=[float(r['loss']) for r in z];assert max(loss)-min(loss)<1e-8
    assert max(abs(float(r['bulk'])-float(r['ext_c'])-float(r['ext_lag'])) for r in z)<1e-7
   assert all(truth[k,ev]['complete']=='True' for k in keys)
   def effect(z):
    rb,ro,fb,fo=[float(r['ext_lag']) for r in z]
    return (fo-ro)-(fb-rb)
   v=effect(sets[0]);p=effect([forecasts[k,ev] for k in keys])
   a=sum(abs(float(row['ext_lag'])-float(low['ext_lag']))+abs(float(half['ext_lag'])-float(low['ext_lag'])) for row,low,half in zip(*sets))
   assert abs(float(x['I'])-v)<1e-8 and abs(float(x['allow'])-a)<1e-8
   positive+=v>a;I.append(v);errors.append(p-v)
   print(f'D{b} {h}   I {v:7.2f}   allowance {a:6.2f}   forecast {p:7.2f}')
  print(f'{h}   mean {statistics.mean(I):.2f}   positive {positive}/6   MAE {statistics.mean(map(abs,errors)):.2f}   bias {statistics.mean(errors):+.2f} mol/m3')
def audit():
 for path in ['Shared.csv','Junction.csv','Patch.csv']:
  d=rows(path);k={'Shared.csv':'physical','Junction.csv':'analytic','Patch.csv':'G_passes'}[path]
  print(path,k,sum(r[k]=='True' for r in d),'of',len(d))
 z=rows('Balance.csv')
 err=max(abs(float(r['current_0'])+float(r['current_1'])-float(r['divergence'])) for r in z)
 assert err<1e-12
 print('Face balance at n=8',format(err,'.4g'))
 a=rows('Partial_traces.csv.gz')
 for pg in ['sequence','dynamic']:
  for model in ['particle','rate']:
   part=[r for r in a if r['model']==model and r['program']==pg and float(r['assumed_offset_Ah'])==0]
   v=[]
   for ix in sorted({r['id'] for r in part}):
    r=[x for x in part if x['id']==ix]
    assert len(r)==30
    z=[abs(float(x['delta_mV'])-1000*(float(x['V_measured_V'])-float(r[0]['V_measured_V']))) for x in r]
    v.append(sum((a+b)/2 for a,b in zip(z[1:],z[:-1]))/29)
   u=next(r for r in rows('Voltage_summary.csv') if r['program']==pg and r['model']==model and r['stop']=='300' and float(r['offset_Ah'])==0)
   assert abs(statistics.mean(v)-float(u['MAE']))<1e-8
   print(pg,model,len(v),'files. Conditional voltage change MAE',round(statistics.mean(v),2),'mV')
if __name__=='__main__':checks();lag();audit()
