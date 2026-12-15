"""Two common high-contrast tensor controls, isolated from the primary cohort."""
from core import *
import numpy as np,pandas as pd
p=X/'alignment'
def stage():
 assert not (p/'logs/Numerical_lock.json').exists()
 for folder in ['data/inputs','scripts','logs','runs','receipts','work']:(p/folder).mkdir(parents=True,exist_ok=True)
 parent=read(L/'Numerical_lock.json')
 for k in list(parent['code'])+['analyse.py','benchmarks.py','axis_jobs.py']:shutil.copyfile(S/k,p/'scripts'/k)
 rows=[]
 for seed,m in [(-2,'A'),(-3,'X')]:
  for i in [9430,9548,12]:
   a=D/'inputs'/f'N_{i}.npz';k=m+'_'+str(i);out=p/'data/inputs'/(k+'.npz')
   with np.load(a) as q:
    r=np.tile(np.eye(3) if m=='A' else np.eye(3)[:,[1,2,0]],(len(q['R']),1,1))
    np.savez(out,labels=q['labels'],R=r,L_um=q['L_um'])
   rows.append(dict(case=k,id=i,seed=seed,group='slow_z' if m=='A' else 'slow_x',sha=sha(out),parent=sha(a)))
 c=p/'data/cases.csv';write(c,pd.DataFrame(rows).to_csv(index=False))
 save(p/'logs/Numerical_lock.json',dict(code=parent['code'],utc=stamp(),case_csv=sha(c),primary_lock=sha(L/'Numerical_lock.json'),rule='Exploratory after seeing provisional fresh reversal. Identical anisotropy across grains. Keep labeled internal resistive and conducting partitions as an idealized limiting experiment. Slow unit eigenvector z or x, ratio eight. Same gates. No physical grain boundary energy interpretation. No changes to confirmatory draws or solver.'))
if __name__=='__main__':stage()

