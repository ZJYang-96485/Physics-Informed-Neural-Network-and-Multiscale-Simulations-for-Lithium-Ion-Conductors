from quality import *
if __name__=='__main__':
 cases=['F03_9548','F03_12','R06_12']
 specs=[job(k,32,dt,raw=True) for k in cases for dt in [.00125,.000625]]
 run('raw_control',specs,2)
 records=[]
 for a in specs:
  b=job(a['key'],32,a['dt']);x=row(a);y=row(b)
  for st in ['peak','start','early','ten','fill20','fill50','fill80']:
   t='sd_'+st
   records.append(dict(key=a['key'],dt=a['dt'],raw_pass=x['passed'],corrected_pass=y['passed'],raw_peak=x[t],corrected_peak=y[t],delta=y[t]-x[t],raw_min=x['low'],corrected_min=y['low'],**compare(a,b,st)))
 pd.DataFrame(records).to_csv(D/'correction_effect.csv',index=False)
