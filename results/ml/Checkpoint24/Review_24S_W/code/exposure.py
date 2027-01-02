from common24 import *
from types import SimpleNamespace
from collections import Counter
import re,gzip
import pulse24s as ps, panel,morphology as mo
def fingerprints(q):
 records=[]
 def one(cohort,seed,kind):
  x=SimpleNamespace(seed=seed,kind=kind,phase=-.25)
  p=ps.specimen(x,q/'ebsd')
  sites=mo.sec.seeds(800,seed); w=mo.weights(800,seed)
  if kind=='uniform':w*=0
  ids=mo.labels(sites,w,-.25)
  crop=ids[34:46,34:46,50:52]
  need(np.array_equal(crop,p['labels'][p['ids']]))
  return dict(parent=seed,kind=kind,cohort=cohort,site_sha=digest(sites.astype('<f8').tobytes()),full_sha=digest(ids.astype('<i4').tobytes()),
              crop_label_sha=digest(p['ids'].astype('<i4').tobytes()),grid_sha=digest(p['ids'].astype('<i4').tobytes()+p['axes'].astype('<f8').tobytes()))
 for s in range(240700,240704):
  for k in ('power','uniform'):records.append(one('exposed',s,k))
 for g,L in panel.GROUPS.items():
  for s in L:records.append(one(g,s,'uniform' if g=='shift' else 'power'))
 for k in ('site_sha','full_sha','grid_sha'):
  need(len({r[k] for r in records})==(44 if k=='site_sha' else 48),'collision '+k)
 # Distinct 9-site control voxelizations.
 z=mo.sec.inputs(q)[0]
 old={str(seed):digest(mo.sec.label(sites,-.25).astype('<i4').tobytes()) for seed,sites in z.items()}
 need(not set(old.values()).intersection(r['full_sha'] for r in records))
 return dict(records=records,prior9=old,repeat_crop_labels=len(records)-len(set(r['crop_label_sha']for r in records)))
def search(rec,paths):
 import stat
 wanted=set(str(s) for v in panel.GROUPS.values()for s in v)
 hashes=set(v[k] for v in rec['records'][8:]for k in ('site_sha','full_sha','crop_label_sha','grid_sha'))
 pattern=re.compile(rb'(?<![0-9.])24530[0-9]{3}(?![0-9.])|[a-fA-F0-9]{64}')
 report=[]
 for root in paths:
  totals=Counter();hits=[]
  if not root.is_dir():continue
  for current,ds,fs in os.walk(root):
   p=Path(current)
   ds[:]=[d for d in ds if d not in ('.git','.venv','env','__pycache__','node_modules','site-packages','temp','tmp','cache','venv') and len(str(p/d))<236 and not (p/d).lstat().st_file_attributes&1024]
   for name in fs:
    f=p/name
    if not name.endswith(('.py','.csv','.json','.md','.jsonl','.csv.gz','.json.gz','.txt','.yaml','.rcpt')):continue
    if len(str(f))>=256 or f.lstat().st_file_attributes & 1024 or f.stat().st_size>4*2**20:totals['size_or_link_skip']+=1;continue
    if not (f.suffix in ['.py','.md'] or any(v in name.lower()for v in ['case','seed','manifest','register','plan','hash','geometry','parent','expos','identit','receipt','ledger','design','input','config','cohort','grain','protocol'])):totals['other_skip']+=1;continue
    try:
     with (gzip.open(f,'rb') if f.suffix=='.gz' else f.open('rb'))as z:b=z.read(8*2**20+1)
     if len(b)>8*2**20:totals['truncated']+=1
     totals['files']+=1;totals['bytes']+=len(b)
     if b'24530' not in b and not any(v in name.lower() for v in ['manifest','seed','plan','register','ledger','hash','grid','parent','expos','geometry','identit','receipt']):continue
     matches=set(v.decode().lower()for v in re.findall(rb'(?<![0-9.])24530[0-9]{3}(?![0-9.])',b))&wanted
     if any(v in name.lower()for v in ['hash','grid','manifest','geometry','identit','ledger','parent','receipt']):
      matches.update(set(k.decode().lower() for k in re.findall(rb'[0-9a-fA-F]{64}',b))&hashes)
     if matches:hits.append([digest(b),sorted(matches)])
    except (OSError,EOFError):totals['errors']+=1
  report.append(dict(scope=root.name,counts=totals,matches=hits))
 return report
if __name__=='__main__':
 q=Path(sys.argv[1]);out=fingerprints(q)
 if len(sys.argv)>2:out['audit']=search(out,[Path(k)for k in sys.argv[2:]])
 emit(out)
