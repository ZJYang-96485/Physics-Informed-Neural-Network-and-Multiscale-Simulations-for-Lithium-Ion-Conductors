from core import *
import requests,zipfile,pandas as pd,re,io
b=B/'xu';p=b/'source.zip';u='https://api.repository.cam.ac.uk/server/api/core/bitstreams/54db44b8-03ce-4792-b397-1774833ee8a1/content'
if not p.exists():
 r=requests.get(u,timeout=35);print(r.status_code,len(r.content),flush=True);r.raise_for_status();assert r.content.startswith(b'PK')
 write(p,r.content)
z=zipfile.ZipFile(p);assert z.testzip() is None
names={};rows=[]
for k in z.infolist():
 assert not re.search(r'(^/|\\|:|(^|/)\.\.(/|$))',k.filename) and k.filename not in names
 names[k.filename]=1
 if not k.is_dir() and '__MACOSX' not in k.filename:rows.append(dict(file=k.filename,size=k.file_size,sha=hashlib.sha256(z.read(k)).hexdigest()))
write(D/'Xu_inventory.csv',pd.DataFrame(rows).to_csv(index=False))
save(A/'Xu.json',dict(source=u,doi='10.17863/CAM.89944',license='CC BY 4.0',utc=stamp(),sha=sha(p),size=p.stat().st_size,count=len(rows)))
print(len(rows),[r['file'] for r in rows][:12])

