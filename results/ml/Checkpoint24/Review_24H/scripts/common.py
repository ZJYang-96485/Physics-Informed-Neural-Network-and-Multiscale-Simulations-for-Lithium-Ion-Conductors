from pathlib import Path
import os,sys,csv,json,hashlib,shutil,datetime as dt,time
F=Path(__file__).resolve().parents[1]
R=F/'results'
B=F/'protocol'
S=F/'scripts'
def now():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  while b:=f.read(2**20):h.update(b)
 return h.hexdigest()
def write(p,x):
 p=Path(p);t=p.with_suffix('.tmp'+str(os.getpid()));t.write_text(json.dumps(x,indent=1,default=str,ensure_ascii=False),encoding='utf8');t.replace(p)
def lock(p,x):
 with p.open('x',encoding='utf8') as f:json.dump(dict(time=now(),**x),f,indent=1,default=str)
 p.with_suffix('.sha256').write_text(sha(p),encoding='ascii')
def verify(p):assert sha(p)==p.with_suffix('.sha256').read_text().strip(),p
def rows(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def table(p,a):
 with p.open('w',encoding='utf8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in a for k in row)));w.writeheader();w.writerows(a)

