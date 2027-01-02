from pathlib import Path
import sys,os,hashlib,time,datetime,io,json,csv,itertools,math
for t in ('OPENBLAS','OMP','MKL','BLIS','NUMEXPR'):os.environ[t+'_NUM_THREADS']='1'
import numpy as np
here=Path(__file__).resolve().parent
review=here.parent
DATA=review/'data'
sys.path.insert(0,str(review/'kit'/'tools' if (review/'kit').is_dir() else review.parent/'kit'/'tools'))
def need(b,msg='scientific check'):
 if not b:raise ValueError(msg)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(b):return hashlib.sha256(b).hexdigest()
def emit(x):print(json.dumps(x,ensure_ascii=True,sort_keys=True,allow_nan=False,separators=(',',':'),default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist()))
def csvout(rows):
 buf=io.StringIO();z=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n');z.writeheader();z.writerows(rows);return buf.getvalue()
def table(p):
 with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def load(p):return json.loads(p.read_text(encoding='utf8'))
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='milliseconds')
