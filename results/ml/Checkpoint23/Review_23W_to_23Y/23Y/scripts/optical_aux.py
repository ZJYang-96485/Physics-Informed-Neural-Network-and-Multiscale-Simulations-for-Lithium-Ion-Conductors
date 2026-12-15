"""Retrospective source audit only. Do not assign example currents to particles."""
from core import *
import pandas as pd,numpy as np,zipfile,io,re
def main():
 rows=[]
 with zipfile.ZipFile(B/'source/Pandya.zip') as z:
  for name in z.namelist():
   if not (name.endswith('.DTA') and 'NMC811' in name):continue
   b=z.read(name);lines=b.decode('latin1').splitlines()
   row=dict(path=name,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),assignment='unlinked example',folder=name.split('/')[3],file=Path(name).name)
   try:
    i=next(i for i,v in enumerate(lines) if v.startswith('CURVE\tTABLE'))
    n=int(lines[i].split()[2]);cols=lines[i+1].split();units=lines[i+2].split('\t');a=np.array([v.split() for v in lines[i+3:i+3+n]])
    assert len(a)==n
    if not {'T','Vf','Im'}.issubset(cols):
     row.update(note='different channels',columns=str(cols));rows.append(row);continue
    t,V,I=[a[:,cols.index(c)].astype(float) for c in ('T','Vf','Im')]
    assert np.min(np.diff(t))>=0
    row.update(n=n,seconds=t[-1]-t[0],dt_s=np.median(np.diff(t)),V0=V[0],V1=V[-1],I50_uA=1e6*np.median(I),Q_mAh=np.trapezoid(I,t)/3.6,columns=str(cols),note='electrical channels, no optical timestamp key')
   except StopIteration:row.update(note='no CURVE table')
   except Exception as e:row.update(note='parse exclusion '+str(e))
   rows.append(row)
  spectra=np.loadtxt(io.BytesIO(z.read('Raw data/Figure 1/figure1_aii.txt')))
  npair=np.isclose(spectra[:,-1],spectra[:,-2]).sum()
  s=dict(shape=spectra.shape,near800=spectra[np.argmin(abs(spectra[:,0]-800))].tolist(),matching_last_two=npair)
 v=pd.DataFrame(rows);v.to_csv(D/'current_audit.csv',index=False)
 f=[]
 for run,p in [('registered','predicted_delay'),('post_exposure','retrospective_delays')]:
  u=pd.read_csv(D/(p+'.csv')).query('shift==0 and rim==2 and D_um2_s==0.01')
  for (rate,br),g in u.groupby(['rate','branch']):
   ref=g.query('n==160 and fwhm_um==.841').delay_min.iloc[0]
   f.append(dict(run=run,rate=rate,branch=br,central_delay_min=ref,blur_min=g[g.n==160].delay_min.min(),blur_max=g[g.n==160].delay_min.max(),double_diff_min=abs(g[g.n==320].delay_min.iloc[0]-ref)))
 df=pd.DataFrame(f);df.to_csv(D/'optical_resolution.csv',index=False)
 print(v.note.value_counts());print(v[v.folder=='2C'][['file','seconds','I50_uA']]);print(s);print(df.groupby('run').agg({'double_diff_min':'max','blur_min':'min','blur_max':'max'}))
 save(L/'optical_aux.json',dict(utc=stamp(),source=sha(B/'source/Pandya.zip'),code=sha(Path(__file__)),spectra=s))
if __name__=='__main__':main()

