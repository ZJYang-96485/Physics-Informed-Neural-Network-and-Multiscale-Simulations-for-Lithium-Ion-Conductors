"""Local historical selection audit. Supply user root and 24N/24O/24P roots as described in REPRODUCE.md."""
from pathlib import Path
import sys,re,json,gzip,hashlib
import numpy as np
def sha(b):return hashlib.sha256(b).hexdigest()
def search(u,n,o,p,solver):
 sys.path.insert(0,str(solver))
 from shape import sites,make
 names={'E':'run_20261217_115949','F':'run_20261217_211407','G':'run_20261219_125107','H':'run_20261219_192323','I':'run_20261220_011710','J':'run_20261220_134917','KB0':'run_20261220_225632','KB':'run_20261221_014115','MW':'run_20261228_171038'}
 roots={k:u/f'24{k}_Work'/v for k,v in names.items()}
 roots.update(K8=u/'24KB_8h/run_20261227_180152',LW=u/'24LW/run_20261227_222819',MI=u/'MIW/run_20261228_141819/MI_W',N=n)
 paths=set()
 rx=re.compile('roster|lineage|candidates|expos|prior_geometry|geometry_lineage|manifest|sha256|cohort|protocol|seed|parent|split|registr|source_ledger|screen|admission|methods|decisions',re.I)
 for k,base in roots.items():
  for sub in ('','results','protocol','receipts','checks','src','scripts','scripts/kernel','history','reports','review','solver','numerics'):
   folder=base/sub
   if not folder.is_dir():continue
   for f in folder.iterdir():
    if f.is_file() and not f.is_symlink() and f.stat().st_size < 3*2**20 and (f.suffix=='.py' or (f.suffix.lower() in ('.md','.csv','.json','.txt','.sha256') and rx.search(f.name))):
     paths.add((k,f.relative_to(base).as_posix(),f))
 cat=hashlib.sha256()
 for k,key,f in sorted(paths):cat.update(f'{k}/{key} {sha(f.read_bytes())}\n'.encode())
 prev=json.loads((p/'physics/exposure.json').read_bytes())['240415']
 print(len(paths),cat.hexdigest(),prev['prior_sha'])
 assert len(paths)==prev['prior_catalog'] and cat.hexdigest()==prev['prior_sha']
 basecount=len(paths)
 for k,base in [('O',o/'O_W'),('P',p)]:
  for f in base.rglob('*'):
   if f.is_file() and f.suffix.lower() in ['.py','.md','.json','.csv','.txt'] and f.stat().st_size<3*2**20:
    paths.add((k,f.relative_to(base).as_posix(),f))
  paths.add((k,'jobs',base.parent/'log/ledger.jsonl'))
 prior=json.loads(gzip.decompress((p/'physics/cases.json.gz').read_bytes()))
 priorids=set(r['parent'] for r in prior.values())
 priorgeom=set(r['geometry'] for r in prior.values())
 txt={}
 for k,key,f in sorted(paths):
  b=f.read_bytes()
  if key=='jobs':b='\n'.join(json.loads(l)['name'] for l in b.splitlines()).encode()
  txt[k+'/'+key]=b.decode('utf8',errors='replace')
 dig=sha(''.join(k+' '+sha(v.encode())+'\n'for k,v in txt.items()).encode())
 ids=[]; candidates=[];used=set()
 for seed in range(240418,240440):
  pts,axes=sites(seed);g=make(32,0,seed,'F','O')
  hp=sha(pts.tobytes())
  pat=re.compile(fr'(?<![a-z0-9])(?:D?0*{seed}(?:[RF][OB]?)?|{seed+24160000}|{seed+24170000})(?![a-z0-9])',re.I)
  hits=[k for k,v in txt.items() if pat.search(k)or pat.search(v)or g.digest in v or hp in v]
  if seed in priorids or g.digest in priorgeom or hp in used:hits.append('matching ID, center or geometry')
  if not hits:ids.append(seed)
  used.add(hp)
  candidates.append(dict(id=seed,sha_sites=hp,geometry=g.digest,grain_cells=np.bincount(g.grain).tolist(),axes={k:v.tolist()for k,v in axes.items()},matches=hits))
  print(seed,hits[:12],len(hits))
  if len(ids)==4:break
 assert len(ids)==4
 return dict(earlier_method_files=basecount,earlier_digest=cat.hexdigest(),through_24P_files=len(paths),through_24P_digest=dig,prior_24P_cases=len(prior),prior_24P_parents=sorted(priorids),selected=ids,candidates=candidates)
if __name__=='__main__':print(json.dumps(search(*map(Path,sys.argv[1:])),indent=2))
