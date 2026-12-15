from pathlib import Path
import os,sys,datetime,time,hashlib,ctypes,subprocess,shutil,json,psutil,csv,traceback
X=Path(__file__).resolve().parents[1];CP=X.parents[1];ROOT=CP.parents[2]
W=next(CP.glob('23W_*'),None);V=next(CP.glob('23V_*'),None)
OLD=CP/'23X_Experimental_Transport_and_Bounded_3D_Flux'/'run_20261215_032938';K=X/'locks'
D=X/'data';L=X/'logs';B=X/'work';S=X/'scripts';R=X/'runs';A=X/'receipts'
START=datetime.datetime.fromisoformat('2026-12-15T19:36:42+00:00').timestamp()
END=START+8*3600;STOP=END-4500
def stamp():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,b):
 p=Path(p);p.parent.mkdir(exist_ok=True,parents=True);t=p.with_name(p.name+str(os.getpid())+'.pending')
 t.write_bytes(b if isinstance(b,bytes) else b.encode('utf8'));os.replace(t,p)
def save(p,o):write(p,json.dumps(o,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x),allow_nan=False))
def read(p):return json.loads(Path(p).read_text(encoding='utf8'))
def state():
 a=(ctypes.c_ubyte*12)();ok=ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(a))
 return dict(utc=stamp(),elapsed_s=round(time.time()-START,1),AC=bool(ok and a[0]==1),battery=int(a[2]),GiB=round(psutil.virtual_memory().available/2**30,2),disk=round(shutil.disk_usage(X).free/2**30,2),cpu_pct=psutil.cpu_percent())
def guard(gb=4,seconds=30):
 if os.getenv('REPRO_23Y')=='1':return
 while time.time()+seconds<STOP:
  m=state()
  if m['AC'] and m['GiB']>=gb and m['disk']>12:return
  time.sleep(8)
 raise TimeoutError('Deadline reserve')
def git(*args):return subprocess.check_output(['git','--no-optional-locks',*args],cwd=ROOT,encoding='utf8')
def event(msg):
 p=L/'events.log';write(p,(p.read_text(encoding='utf8') if p.exists() else '')+stamp()+' '+msg+'\n')
def monitor():
 while time.time()<END and not (L/'stop').exists():
  a=state();a['receipts']=len(list(A.rglob('*.json')))
  try:
   a['gpu']=subprocess.check_output(['nvidia-smi','--query-gpu=utilization.gpu,memory.used,temperature.gpu','--format=csv,noheader,nounits'],text=True,creationflags=subprocess.CREATE_NO_WINDOW,timeout=8).strip()
  except Exception:a['gpu']='unavailable'
  p=L/'progress.jsonl';write(p,(p.read_text() if p.exists() else '')+json.dumps(a)+'\n')
  for j in range(30):
   if (L/'stop').exists():return
   time.sleep(2)
def history(tag):
 a=time.process_time();t=time.time();pre=state()
 import importlib.metadata as im
 z=dict(machine=pre,start='2026-12-15T19:36:42Z',deadline='2026-12-16T03:36:42Z',python=sys.version,CPU=psutil.cpu_count(),ram=psutil.virtual_memory().total,
   packages={k:im.version(k) for k in ['scipy','pandas','numpy','matplotlib','psutil','Pillow','scikit-learn','nbclient']},
   git_head=git('rev-parse','HEAD'),branch=git('branch','--show-current'),tracked=git('status','--porcelain','-uno'))
 write(L/(tag+'_git.txt'),git('status','--porcelain'))
 save(L/(tag+'_startup.json'),z)
 I=next(CP.glob('23I_*'));T=next(CP.glob('23T_*'));M=next(CP.glob('23S_*'))
 def rows(p):return list(csv.DictReader(p.open(encoding='utf8')))
 p=rows(I/'data/Protected_File_Manifest.csv');f=read(M/'sources/Frozen_23R_Replay.json')
 expect={r['path']:r['sha256'] for r in p}|f['models_23J']|f['friday']|f['experimental_frozen']|read(T/'logs/Historical_Fingerprints.json')
 files={ROOT/r['path'] if r['path'].startswith('src/') else T/r['path']:r['sha256'] for r in rows(T/'data/Provenance_Manifest.csv')}
 files[T/'bundle/Checkpoint23T_Portable_Reproduction.zip']='81cbce129c67fe45373e0ca8cc208f802e0f07fdb8ec0869952a156632fdb314'
 files.update({ROOT/k:v for k,v in expect.items()})
 bad=[];res={}
 for k,v in files.items():
  if not state()['AC']:guard()
  h=sha(k) if k.is_file() else 'MISSING';res[str(k.relative_to(ROOT))]=h
  if h!=v:bad.append(str(k))
 extra={};issues=[]
 for dr in [V,W]:
  for row in rows(dr/('data/Bundle_Manifest.csv' if dr==W else 'data/Provenance_Manifest.csv')):
   k=(ROOT if dr==W or row['path'].startswith('src/') else dr)/row['path'];h=sha(k) if k.is_file() else 'MISSING'
   extra[k.relative_to(ROOT).as_posix()]=h
   if h!=row['sha256']:issues.append(row['path'])
 for k in list(W.rglob('*'))+list((ROOT/'src/cathode_transport').rglob('*.py')):
  if k.is_file() and k.relative_to(ROOT).as_posix() not in extra:extra[k.relative_to(ROOT).as_posix()]=sha(k)
 for k in OLD.rglob('*'):
  if k.is_file():extra[k.relative_to(ROOT).as_posix()]=sha(k)
 save(L/(tag+'_hashes.json'),res|extra)
 z.update(files=len(files),bad=bad,extra=len(extra),additional_issues=issues,wall=time.time()-t,cpu=time.process_time()-a)
 if tag=='post':
  first=read(L/'pre_hashes.json');z['changed']=[k for k in set(first)|set(res|extra) if first.get(k)!=(res|extra).get(k)]
 save(L/(tag+'_history.json'),z);print(str(z)[:1900])
if __name__=='__main__':
 if sys.argv[1]=='monitor':monitor()
 else:history(sys.argv[1])

