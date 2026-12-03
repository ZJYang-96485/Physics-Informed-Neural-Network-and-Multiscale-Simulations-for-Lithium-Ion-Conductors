"""Bounded public qualification evidence retrieval;no installations or DFT."""
import json,urllib.request,hashlib
from pathlib import Path
from common import OUT,now,sha,dump
TARGETS=[
 ('PSlibrary_home.html','https://dalcorso.github.io/pslibrary/',1000000),
 ('PSlibrary_selection.html','https://dalcorso.github.io/pslibrary/pslibrary_help.html',1000000),
 ('GBRV_home.html','https://www.physics.rutgers.edu/gbrv/',2000000),
 ('SSSP_record_latest.json','https://archive.materialscloud.org/api/records/rcyfm-68h65',2000000),
 ('SSSP_record_v130.json','https://archive.materialscloud.org/api/records/gvag2-y0636',2000000)]
def fetch(name,url,limit=5000000,folder='sources',license_basis=None):
    log=OUT/'retrieval_receipts.json';rows=json.loads(log.read_text()) if log.exists() else []
    previous=[x for x in rows if x['URL']==url]
    if previous:return previous[-1]
    p=OUT/folder/name;p.parent.mkdir(exist_ok=True,parents=True)
    r=dict(URL=url,path=str(p.relative_to(OUT)),attempted_UTC=now(),license_basis=license_basis)
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'SeniorDesign-QE-Qualification/1.0'}),timeout=25) as response:
            b=response.read(limit+1);r.update(HTTP_status=response.status,content_type=response.headers.get('Content-Type'))
        assert len(b)<=limit,'file-size bound exceeded'
        assert not any(t in b[:2000].lower() for t in [b'checking your browser',b'just a moment...',b'captcha']),'access challenge'
        if name.endswith('.json'):json.loads(b)
        if name.lower().endswith('.upf'):assert b'<UPF' in b[:1000] or b'<PP_HEADER>' in b[:15000],'not a recognized UPF'
        p.write_bytes(b);r.update(status='retrieved',sha256=sha(p),bytes=len(b))
    except Exception as ex:r.update(status='not recovered',error_type=type(ex).__name__,error=str(ex),sha256=None,bytes=0)
    rows.append(r);dump(log.name,rows);return r
def main():
    for name,url,limit in TARGETS:
        r=fetch(name,url,limit);print(name,r['status'],flush=True)
if __name__=='__main__':main()
