"""GITT reduction from Chien et al. doi:10.5281/zenodo.5569522 (CC BY 4.0).
Python transcription of functions.R and data_processing.R, Fig. 5 definition. No ICI/EIS labels."""
from pathlib import Path
import numpy as np,pandas as pd,zipfile,hashlib,json,sys,time
from scipy.optimize import linear_sum_assignment
from scipy.stats import linregress
from core import X,D,B,save,sha,stamp,event,A,write
pilot=X/'kit/NMC811_Experimental_Pilot'
sys.path.insert(0,str(pilot))
from benchmark import fit
P='zenodo/ICI_validation/HL_CCI811_'
names={1:['43V_ICI-EIS_3E182_02_MB_C16'],2:['4_02_MB_C02','4-2_02_MB_C02']}
drop={1:[124],2:[65,108,125]}
def extract(cell):
 t=time.time();cpu=time.process_time()
 archive=B/'source/Chien_5569522_v2.zip';h=sha(archive)
 assert h=='caf23e3ab84fff251753678e678bd4b02c8099a50ec58a3ffc0d7e1966633e29'
 if cell==2:
  lock=readlock()
  if (B/'cell2.csv').exists():raise RuntimeError('cell already evaluated')
  event('Cell 2 first raw read after lock '+sha(B/'locked.lock.json'))
 parts=[];records=[]
 for name in names[cell]:
  with zipfile.ZipFile(archive) as z,z.open(P+name+'.mpt') as f:
   f.readline();skip=int(f.readline().split(b':')[-1])-3
   assert skip>=0
   a=pd.read_csv(f,sep='\t',skiprows=skip,encoding='latin1',usecols=['time/s','I/mA','freq/Hz','Ewe/V','Ns'])
  a.columns=[{'time/s':'t','I/mA':'i','freq/Hz':'freq','Ewe/V':'e'}.get(j,j) for j in a.columns]
  records.append(dict(file=name,rows=len(a),removed_ac=int((a.freq!=0).sum())))
  if parts:
   a.t+=parts[0].t.iloc[-1];a=a.iloc[9:].copy()
  parts.append(a)
 q=pd.concat(parts,ignore_index=True).query('freq==0').reset_index(drop=True)
 assert np.isfinite(q[['t','i','e']]).all().all()
 q['sign']=np.sign(q.i)
 q['rest']=1+((q.sign!=0)&(q.sign.shift(1,fill_value=q.sign.iloc[0])==0)).cumsum()
 nz=q.sign[q.sign!=0]
 q['cycle']=((nz.ne(nz.shift(fill_value=nz.iloc[0])).reindex(q.index,fill_value=False).cumsum()//2)+1)
 q['step']=q.t-q.groupby(['rest','sign']).t.transform('first')
 groups=q.groupby('rest',sort=True);prev=np.nan;rows=[]
 last=q.rest.max()
 for rid,g in groups:
  a=g[g.sign!=0];b=g[g.sign==0]
  ch='charge' if len(a) and a.sign.iloc[-1]>0 else 'discharge' if len(a) else 'none'
  cyc=g.cycle.iloc[-1];after=b.e.iloc[-1] if len(b) else np.nan
  f=a[a.step.between(5,40)];tp=a.step.iloc[-1] if len(a) else np.nan
  pre=prev
  if rid not in drop[cell] and len(b):prev=after
  status='accepted';s=se=r2=value=np.nan
  if rid in drop[cell]:status='author exclusion'
  elif not len(a):status='rest only'
  elif rid==1 or not np.isfinite(pre):status='no preceding OCP'
  elif rid==last:status='terminal block excluded by GITT'
  elif not len(b):status='no ending OCP'
  elif a.sign.nunique()!=1:status='mixed current signs'
  elif len(f)<3 or f.step.nunique()<2 or not tp>0:status='insufficient fit data'
  else:
   k=linregress(np.sqrt(f.step),f.e);s=k.slope;se=k.stderr;r2=k.rvalue**2
   value=4/np.pi*(.63056/1.5e4)**2*((after-pre)/(s*tp))**2*1e-4 if s else np.nan
   if not np.isfinite(value) or not 1e-25<=value<=1e-9:status='D invalid or outside input limits'
  rows.append(dict(cell=cell,cycle=cyc,branch=ch,method='GITT',point_id=f'C{cell}R{rid:03}',V=pre,D_m2_s=value,
    rest=rid,I_mA=a.i.iloc[-1] if len(a) else np.nan,E4=after,tp_s=tp,rest_s=b.step.iloc[-1] if len(b) else np.nan,
    nfit=len(f),slope=s,se=se,R2=r2,status=status,scope='other cycle' if cyc!=1 else 'excluded' if status!='accepted' else 'window' if 3.8<=pre<=4.3 else 'outside voltage'))
 tab=pd.DataFrame(rows)
 write(D/f'cell{cell}_ledger.csv',tab.to_csv(index=False))
 out=tab[(tab.status=='accepted')&(tab.cycle==1)].iloc[:,:7].copy()
 write(B/f'cell{cell}.csv',out.to_csv(index=False))
 print(tab.groupby(['cycle','branch','scope']).size(),tab.query('cycle==1').groupby('branch')[['tp_s','rest_s','I_mA']].median())
 save(A/f'GITT{cell}.json',dict(key=f'GITT{cell}',inputs=h,code=sha(Path(__file__)),time=stamp(),cpu=time.process_time()-cpu,wall=time.time()-t,
     records=records,outputs={str(f.relative_to(X)):sha(f) for f in [D/f'cell{cell}_ledger.csv',B/f'cell{cell}.csv']},status='processed'))
 return out
def readlock():
 m=json.loads((B/'locked.lock.json').read_text())
 assert all(sha(B/'locked'/k)==v for k,v in m['files'].items())
 return m
def compare(a):
 t=a[a.V.between(3.8,4.30)];m=pd.read_csv(pilot/'markers.csv').query("method=='GITT' and keep")
 y=[]
 for branch in ['charge','discharge']:
  o=t[t.branch==branch].sort_values('V').reset_index(drop=True)
  r=m[m.branch==branch].sort_values('V').reset_index(drop=True)
  dv=o.V.to_numpy()[:,None]-r.V.to_numpy()
  dd=np.log10(o.D_m2_s.to_numpy()[:,None])-r.log10_D_m2_s.to_numpy()
  # only match if within 2 plotted pixels in V and 4 in log D
  score=np.hypot(dv/.0021,dd/.0065);ij=linear_sum_assignment(np.where((abs(dv)<.0042)&(abs(dd)<.026),score,1e5))
  pairs={i:j for i,j in zip(*ij) if abs(dv[i,j])<.0042 and abs(dd[i,j])<.026}
  for i,u in o.iterrows():
   p=dict(branch=branch,point_id=u.point_id,V=u.V,raw=np.log10(u.D_m2_s))
   if i in pairs:
    j=pairs[i];p.update(Vfig=r.V.iloc[j],fig=r.log10_D_m2_s.iloc[j],dv=dv[i,j],dd=dd[i,j])
   y.append(p)
  for j,u in r.iterrows():
   if j not in pairs.values():y.append(dict(branch=branch,Vfig=u.V,fig=u.log10_D_m2_s))
  print(branch,len(o),len(r),len(pairs))
 df=pd.DataFrame(y);write(D/'fig5_reconciliation.csv',df.to_csv(index=False))
 print(df.groupby('branch')[['dd','dv']].agg(['min','max','median']))
 x=t[t.branch=='charge'].sort_values('V');g=np.linspace(3.8,4.3,501)
 estimates,sd=fit(x.V.to_numpy(),np.log10(x.D_m2_s.to_numpy()),g)
 write(B/'raw_frozen.csv',pd.DataFrame(dict(V=g,**estimates,GP_sd_dex=sd)).to_csv(index=False))
 print('span',x.V.min(),x.V.max())
if __name__=='__main__':
 n=int(sys.argv[1]);a=extract(n)
 if n==1:compare(a)

