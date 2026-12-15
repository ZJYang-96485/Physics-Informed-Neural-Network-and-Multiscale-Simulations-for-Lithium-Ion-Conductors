from independent import *
rows=[];summ=[];times=0;ar=[]
for i in [9548,12]:
 code=f'N_{i}';paths=[R/resname(code),out/f'{code}_fv_32_12500',R/resname(code,48,.000625),out/f'{code}_fv_64_6250',out/f'{code}_fv_64_3125']
 tests=[]
 for j,path in enumerate(paths):
  u=read((log if path.parent==out else A)/(path.name+'.json'));v=u['result'];tests.append(v)
  if path.parent==out:
   assert u['status']=='complete' and checkfiles(u,path) and u['revision']==sha(S/'independent.py') and u['input']==sha(D/'inputs'/(code+'.npz'))
   times+=u['cpu_s']
  summ.append(dict(key=code,source=path.name,**{k:v[k] for k in ['peak_sd','t80','sd80','steps','passed']}))
 for j,m,n,kind in [(1,32,32,'assembly'),(3,48,64,'mesh'),(4,64,64,'time')]:
  for state in ['time','fill']:
   def data(p):
    with np.load(p/(state+'.npz')) as f:return np.column_stack((f['c'],f['J'] if 'J' in f else np.column_stack([f['J'+a] for a in 'xyz'])))
   u=data(paths[j-1]);v=restrict(data(paths[j]),code,m,n)
   d=measure(u,v)
   r=tests[j-1];s=tests[j]
   ok=bool(r['passed'] and s['passed'] and d['field'] and d['hotspot'] and abs(r['peak_sd']/s['peak_sd']-1)<.1 and abs(r['t80']/s['t80']-1)<.05)
   if kind=='assembly':ok=ok and abs(u-v).max()<1.e-8
   rows.append(dict(key=code,before=paths[j-1].name,after=paths[j].name,kind=kind,state=state,absolute_max=abs(u-v).max(),qualified=ok,**d))
 ar.append([v['peak_sd'] for v in tests[2:]])
table('FV_states',pd.DataFrame(summ));table('FV_changes',pd.DataFrame(rows))
a,b=np.array(ar);g=a-b;mv=float(np.abs(np.diff(ar,axis=1)).sum());pg=abs(np.diff(g)).sum()
good=bool(all(r['qualified'] for r in rows))
res=dict(gap48=g[0],gap64=g[1],gap64half=g[2],allowance=mv,paired=pg,qualified=good,decision='unqualified' if not good else 'positive' if min(g)>0 and g[2]>mv else 'negative' if max(g)<0 and g[2]<-mv else 'unresolved',cpu_s=times)
table('FV_contrast',pd.DataFrame([res]));print(res)

