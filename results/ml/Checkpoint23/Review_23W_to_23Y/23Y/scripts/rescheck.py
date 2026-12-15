from quality import *
def oldcheck():
 z=pd.read_csv(OLD/'data/run_ledger.csv')
 rr=z.query("group=='reserve' and n==32 and dt==.00125 and kind=='bath'")
 steady=pd.read_csv(OLD/'data/steady_controls.csv')
 pp=pd.read_csv(OLD/'data/paired_design.csv').query("group=='fresh' and seed==230813 and quantity=='peak_sd' and beta==.06 and stage=='fine'").iloc[0]
 u=pd.read_csv(OLD/'data/FV_changes.csv')
 assert set(u.state)=={'time','fill'}
 q=rr.iloc[rr.max_fraction.argmax()]
 audit=dict(original_steps=int(rr.steps.sum()),accepted=rr.passed.sum(),steady=len(steady),control_pass=int(steady['pass'].sum()),peak_first=rr.t_peak.min(),peak_last=rr.t_peak.max(),first_independent_field='t*=.1 and separately 80% filling',worst=q.key,corrected_fraction=q.max_fraction,unresolved_seed=int(pp.seed),name=pp.plus_source,gap=pp.gap,movement=pp.movement,decision=pp.decision)
 save(D/'carry_forward.json',audit)
def early():
 out=[];changes=[]
 for k in ['F03_9548','F03_12','R06_12']:
  fine=job(k,64,.0003125,end=.01)
  time=job(k,64,.000625,end=.01 if k=='R06_12' else 0)
  for n,dt in [(32,.00125),(32,.000625),(32,.0003125),(64,.0003125)]:
   for raw in [True,False]:
    j=job(k,n,dt,end=.01,raw=raw)
    if not path(j).exists():continue
    r=row(j)
    for s in ['start','early','ten']:
     comp=compare(j,fine,s)
     out.append(dict(key=k,n=n,dt=dt,raw=raw,min_c_trace_wall=r['low'],passed=r['passed'],corrected=r['fraction'],t=r['time_'+s],intake=r['mean_'+s]*r['capacity'],intake_rel=r['mean_'+s]/row(fine)['mean_'+s]-1,**comp))
  if path(time).exists():
   for s in ['start','early','ten']:
    for label,j in [('mesh',job(k,32,.0003125,end=.01)),('time',time)]:
     changes.append(dict(key=k,axis=label,t=row(fine)['time_'+s],both=row(j)['passed'] and row(fine)['passed'],**compare(j,fine,s)))
 pd.DataFrame(out).to_csv(D/'early_comparison.csv',index=False)
 pd.DataFrame(changes).to_csv(D/'startup_resolution.csv',index=False)
def compute():
 rows=[];checks=[];comp=[]
 def add(group,key,n,co,f,time=None):
  if any(not path(j).exists() for j in [co,f,time] if j):return
  case=group+'_'+key+'_'+str(n)+'_'+str(f['dt'])
  spec=dict(case_id=case,phase=group,block=f'{n}.{f["dt"]}',rn_level='reference',box_um=f['L_um'],internal_exchange=f['ex'],design_template={9430:'V9430',9548:'V9548',12:'U12'}[int(key.split('_')[-1].lstrip('UV'))])
  rows.extend(states(spec,(co,f,time),checks))
 # Inter-code comparisons on identical grids
 pairs=[(job('N_9430',32),job('N_9430',32,method='fv')),(job('N_9548',32),cuda('N_9548',32)),(job('N_9548',32,.00125),cuda('N_9548',32,.00125)),(job('S01_4_V9430',32,.00125,.06,'sealed','fv',full=True),cuda('S01_4_V9430',32,.00125,.06,'sealed'))]
 for key in ['N_9430','N_9548']:pairs.append((job(key,64),cuda(key,64)))
 for a,b in pairs:
  for s in (['cap'] if not a['dt'] else ['peak','fill20','fill50','fill80']):
   u=row(a);v=row(b);k='G' if s=='cap' else 'sd_'+s
   comp.append(dict(target=k,gap=u[k]-v[k],passed=u['passed'] and v['passed'],**compare(a,b,s)))
 for key in ['N_9430','N_9548']:
  for n,m in [(32,64),(32,96),(64,128)]:add('nominal',key,m,job(key,n) if n==32 else cuda(key,n),cuda(key,m))
 for key in ['N_9548','N_12','F03_9548','F03_12']:
  if key.startswith('F'):
   add('F03',key,64,job(key,32,.000625),job(key,64,.000625),job(key,64,.00125))
  else:
   for n,m in [(32,64),(32,96),(64,128)]:
    add('nominal',key,m,job(key,n,.000625) if n==32 else cuda(key,n,.000625),cuda(key,m,.000625),cuda(key,m,.00125))
 for r in cases('bench').query("block=='S01'").itertuples():
  n=16*r.box_um;f=build(r,'fine')
  high=lambda dt:cuda(r.key,n,dt,r.beta,r.internal_exchange)
  if r.load=='directional':add('62.5nm',r.key,n,f,high(0))
  else:
   # Compare against same dt at half grid and doubled dt at the finest grid.
   half=job(r.key,n//2,.000625,r.beta,r.internal_exchange,'fv')
   add('62.5nm',r.key,n,half,high(.000625),high(.00125))
 df=pd.DataFrame(rows);df.to_csv(D/'resolution_values.csv',index=False)
 pd.DataFrame(checks).to_csv(D/'resolution_fields.csv',index=False);pd.DataFrame(comp).to_csv(D/'same_grid.csv',index=False)
 out=decisions(df[df.phase!='62.5nm'])
 out.to_csv(D/'resolution_pairs.csv',index=False)
 print(out[out.state.isin(['cap','peak'])][['phase','block','state','gap','movement','decision']].round(6).to_string(index=False))
if __name__=='__main__':
 oldcheck();early();compute()
