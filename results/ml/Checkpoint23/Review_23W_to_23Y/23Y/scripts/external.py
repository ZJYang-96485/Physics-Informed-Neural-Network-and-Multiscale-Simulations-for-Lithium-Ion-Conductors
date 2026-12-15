from core import *
import numpy as np,pandas as pd,zipfile,re
Z=B/'source'
def inventory():
 files=[]
 with zipfile.ZipFile(Z/'Pandya.zip') as q:
  for k in q.namelist():
   if k.endswith('.npy'):
    with q.open(k) as t:
     fmt=np.lib.format.read_magic(t)
     shape,order,dtype=np.lib.format._read_array_header(t,fmt)
     files.append(dict(filename=k,shape=str(shape),dtype=str(dtype),fort=order))
   if 'Figure 4/figure' in k or ('Figure 3/fig' in k and 'nmc' in k):
    t=q.read(k).decode(errors='replace').splitlines();t=[a for a in t if a.strip()]
    files.append(dict(filename=k,shape=str((len(t),len(t[0].split()))),dtype='text'))
   if k.endswith('.DTA') and 'NMC811' in k:
    h=q.read(k).decode('latin1',errors='replace').splitlines()
    files.append(dict(filename=k,shape=len(h),dtype='Gamry',protocol=' / '.join(u[:70] for u in h if u.startswith(('TITLE','DATE','TIME','AREA','VINIT','VFINAL','ISTEP','ICTRL','IAPPL','VSTEP','ITOTAL')))[:450]))
   if k.endswith('.mat'):
    import io
    from scipy.io import whosmat
    files.append(dict(filename=k,dtype='MATLAB',shape=str(whosmat(io.BytesIO(q.read(k))))))
 pd.DataFrame(files).to_csv(D/'Pandya_files.csv',index=False)
 p=read(Z/'bil_data.json')
 rows=[]
 for a in p:
  if a['scanModality'] not in ['EBSD','S3DXRD']:continue
  r={k:a[k] for k in ['scanID','sampleID','sampleName','chemistry','sampleDescription','scanModality','pixelSize_µm','dataDimensions_px','licence','contributors']}
  for k,v in a['zenodoLinks'].items():
   if k.endswith('Links'):r[k]=' '.join(v)
  rows.append(r)
 pd.DataFrame(rows).to_csv(D/'BIL_index.csv',index=False)
def forward():
 # Limiting mechanism test. beta is dimensionless a priori. A common material scale cancels.
 rows=[];obs=pd.read_csv(D/'Raju_contrasts.csv')
 for n in [1,2,4]:
  for b in [.02,.06,.18]:
   for diff in [.125,1]:
    for ds in [.125,1]:
     # D_PC /D0 equals reciprocal bulk + n interface penalties. D_SC /D0 = ds.
     p=1/(1/diff+n*b);log=np.log10(ds/p)
     rows.append(dict(contacts=n,beta=b,D_PC_bulk=diff,D_SC_bulk=ds,D_PC_eff=p,SC_minus_PC=log,matches=int((obs.difference_dex*log>0).sum()),total=len(obs)))
 pd.DataFrame(rows).to_csv(D/'SC_PC_mechanism.csv',index=False)
def ledger():
 entries=[
 ['Chien Cell 1','10.1038/s41467-023-37989-6','10.5281/zenodo.5569522','CC BY 4.0','NMC811, 3E182','seen, 1 training cell','Modified GITT, first cycle after formation. Li reference, 22 °C nominal, 600 s pulse, 1 h rest before EIS. BET 1.5 m²/g, 5–40 s slope.','charge log10 Dapp in m²/s conditional on relaxed 3.80–4.30 V','Only voltage. No registered microstructure.'],
 ['Chien Cell 2','10.1038/s41467-023-37989-6','10.5281/zenodo.5569522','CC BY 4.0','NMC811, 4 + 4-2','seen, 1 test cell','As Cell 1, both directions separately. Clock offset and author exclusions retained.','32 score rows including full and in-span results, both training arms','No recalibration. Pulses within a cell are repeated.'],
 ['Raju Fig 3c','10.1149/1945-7111/ad6378','https://eprints.whiterose.ac.uk/id/eprint/216250/','CC BY 4.0 article','NMC811 SC and PC, 25% porosity, 70 vs 80 µm electrode','retrospective, two plotted class curves, independent cell count unknown','Li voltage axis, C/10 20 mA/g, 30 min pulses, 12 h rest. No matched pulse-level OCP, fit, area, cycle and GITT temperature record verified.','Within-branch log ordinate difference at near-matched x removed only. 5 percentage point bins.','No clean absolute transfer. Left scale carries an apparent diffusivity label but numerical scale and effective area unresolved.'],
 ['Pandya Fig 4a','10.1038/s41565-023-01466-4','10.17863/CAM.96940','CC BY 4.0 data','NMC811 agglomerate, Li half-cell','one object at three rates after first cycle','Normalized central confocal depth/time profiles, varying column counts, 10 depth bins. 2, 1, 0.5 C. No registered EBSD or unique .DTA mapping.','Zero crossings by region. Failed primary sign retained. Published-axis correction is exploratory.','3D acquisition, reduced profiles. No absolute local concentration, vector flux or orientation.'],
 ['Pandya other files','10.1038/s41565-023-01466-4','10.17863/CAM.96940','CC BY 4.0 data','Mixed LCO and NMC811','no additional identifiable paired object','Fig 2 nominal 11 × 32 × 400 × 400 stack is packaged as one byte-string scalar rather than a loadable numeric volume. No decoder or registration identified. Fig 5 xyz and signal channels, Fig 6 electrolyte fluorescence.','Inventory only. No specimen linkage inferred from filenames.','Fig 3 flat text streams and example DTA files are not assigned to the Fig 4 object. Separate velocity array shape (3,3) conflicts with README.'],
 ['Xu 23X','10.1016/j.joule.2022.09.008','10.17863/CAM.89944','CC BY 4.0','LiNi0.87Mn0.05Co0.08O2 Cell F','seen','Projected optical comparison, different chemistry and dataset.','No pooled score','No common specimen identifiers.'],
 ['Gott, BIL Site 5','Battery Imaging Library','10.5281/zenodo.18037703','CC BY 4.0','NMC811, sample 48','one 2D bank','Registered 2D EBSD, untruncated orientation frames','288 unused frame IDs sampled for matched perturbations','Simulated texture perturbations are not measured 3D geometries.'],
 ['BIL scan 98','Battery Imaging Library','10.5281/zenodo.18556042','CC BY 4.0 (100 records)','NREL pristine NMC811, sample 52','one serial section stack','512 × 512 × 100, 0.1 µm pitch. 20 kV, 12.8 nA. No processed link.','One raw UP2 file in each of 100 ZIP directories. Index and orientation axes not established.','No calibrated Euler registration, missing voxel flags or grain connectivity. No matched transport test.'],
 ['BIL scan 47','Battery Imaging Library','10.5281/zenodo.19461798','BIL listing CC-4.0','NMC811, sample 21','one cross-section','S3DXRD, 50 × 50, 0.125 µm sampling','No stack admitted','47 raw links do not establish 47 independent particles.'],
 ['Min et al.','10.1039/D3EE00953J','https://pubs.rsc.org/en/content/articlehtml/2023/ee/d3ee00953j','literature only','NMC532','different chemistry','Single-particle PITT, 1 h rest then −15 mV step, current relaxation.','Crack access mechanism only','No conversion to normalized bath uptake or NMC811 interface kinetics.']]
 pd.DataFrame(entries,columns=['study','article','data','license','specimen','independence','conditions','use','exclusions']).to_csv(D/'experimental_ledger.csv',index=False)
if __name__=='__main__':inventory();forward();ledger()
