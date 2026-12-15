from core import *
import numpy as np,pandas as pd
def tab(k):return pd.read_csv(D/(k+'.csv'))
def summarize():
 u=tab('solver_receipts')
 q=tab('states');s=tab('load_status');z=tab('loads')
 assert len(z)==len(s)==len(s.case_id.unique())==657
 assert s.predicted.all() and s.source.notna().all()
 assert q.groupby('case_id').size().value_counts().to_dict()=={4:342,1:315}
 j=set(q.source)|set(q.time_name.dropna())|set(q.coarse_name)
 used=u[u.name.isin(j)].copy();assert len(j)==len(used)
 tab('second_margins')
 # Recheck signed decisions and numeric predicates independently.
 for fn in ['margins','second_margins','resolution_pairs']:
  t=tab(fn);stable=(t.gap*t.space_gap>0)&(t.gap*t.time_gap>0)
  assert np.array_equal(stable,t.stable)
  total=t[['mesh_plus','mesh_minus','time_plus','time_minus']].abs().sum(axis=1)
  assert (abs(t.movement-total)<1.e-11).all()
  assert np.array_equal(t.decision.isin(['positive','negative']),stable&t.qualified&(t.gap.abs()>total))
 for fn in ['states','resolution_values','pilot64_quality','hold64_quality']:
  a=tab(fn)
  assert (a.qualified<=a.all_steps).all()
 for r in tab('field_recovery').itertuples():
  row=q.query("case_id==@r.case and state=='fill50'").iloc[0]
  assert row.qualified and row.local_map
 # Verify the histories directly for every primary job, against the same tolerances.
 out=[];bad=[];start=time.time()
 for r in used.itertuples():
  p=R/r.name/'history.csv';h=pd.read_csv(p)
  assert len(h)==r.steps
  key='low' if 'low' in h else 'cell_min'
  assert 'passed' in h
  low=h[key].min() if key in h else r.low
  row=dict(name=r.name,steps=len(h),method=r.method,low=min(low,r.low),high=r.high,passed=bool(h.passed.all()),global_max=max(h[k].abs().max() for k in ['step_error','inventory_error','balance'] if k in h),constitutive_max=max(h[k].abs().max() for k in ['local','ordinary','sheet','law','external','jump'] if k in h),modified=h.original_law.abs().max() if 'original_law' in h else None)
  if not (row['passed'] and row['low']>=-1.e-7 and row['high']<=1+1.e-7 and row['global_max']<.001 and row['constitutive_max']<1e-6):bad.append(r.name)
  out.append(row)
 v=pd.DataFrame(out);v.to_csv(D/'primary_step_checks.csv',index=False)
 z=tab('input_parameters');z=z[z.key.str.startswith('S')]
 z.groupby(['L','design']).agg(grains=('ng','mean'),grains_min=('ng','min'),grains_max=('ng','max'),solid=('solid','mean'),solid_sd=('solid','std'),diam=('dmean','mean'),diam_sd=('dmean','std'),area=('area_um2','mean'),slot=('internal_um2','mean'),dist_sealed=('sealed_p95_um','mean'),dist_access=('nearest_p95_um','mean')).to_csv(D/'family_statistics.csv')
 scenarios=tab('all_access_checks')
 assert len(scenarios)==116
 p=tab('second_margins')
 b=p[p.phase=='reserved'].pivot(index='block',columns='rn_level',values='decision')
 u64=p[p.phase=='reserved'].copy();tex=tab('texture_effects').query("phase=='reserved'")
 u64=u64.merge(tex[['block','level','projection']],left_on=['block','rn_level'],right_on=['block','level'])
 from scipy.stats import spearmanr
 rho={k:float(spearmanr(g.projection,g.gap).statistic) for k,g in u64.groupby('rn_level')}
 a=dict(utc=stamp(),primary_jobs=len(j),checks=int(v.steps.sum()),reference_steps=int(used[used.name.isin(s.source)].steps.sum()),failures=bad,min=v.low.min(),max=v.high.max(),global_max=v.global_max.max(),constitutive_max=v.constitutive_max.max(),original_max=v.modified.max(),primary_qualified=int(q.qualified.sum()),primary_states=len(q),eligible_local_maps=int(q.local_map.sum()),min_rms={key:min(tab(k+'_changes')[key].min() for k in ['pilot','size','hold','option']) for key in ['J_rms','c_rms']},primary_CPU_h=used.cpu_s.sum()/3600,primary_GPU_h=used.gpu_s.sum()/3600,wall=time.time()-start,steady64_positive=(b=='positive').all(axis=1).sum(),steady64_negative=(b=='negative').all(axis=1).sum(),steady64_switch=(b.eq('positive').any(axis=1)&b.eq('negative').any(axis=1)).sum(),rank_texture64=rho)
 save(L/'detail.json',a);print(a)
if __name__=='__main__':summarize()

