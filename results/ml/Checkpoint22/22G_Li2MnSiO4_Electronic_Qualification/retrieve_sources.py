"""Retrieve only primary papers and official documentation;no PP payloads/jobs."""
import urllib.request,json,hashlib
from common import OUT,now,sha,dump
TARGETS=[
 ('Saracibar2015.pdf','https://smeng.ucsd.edu/wp-content/uploads/New-insights-into-the-electrochemical-performance-of-Li2MnSiO4_-effect-of-cationic-substitutions.pdf',5000000),
 ('Zhao2017_strain.pdf','https://pubs.rsc.org/en/content/articlepdf/2017/ra/c7ra03528d',4000000),
 ('Bini2013_magnetism.html','https://www.nature.com/articles/srep03452',1500000),
 ('LMS2021_surface.pdf','https://pubs.rsc.org/en/content/articlepdf/2021/ra/d1ra00642h',5000000),
 ('Sato2012_phase.html','https://journals.iucr.org/e/issues/2012/09/00/wm2658/index.html',1500000),
 *[(f'PSlibrary_{e}.html',f'https://pseudopotentials.quantum-espresso.org/legacy_tables/ps-library/{e}',1000000) for e in ['li','mn','si','o']]]
def main():
    log=OUT/'retrieval_receipts.json';rows=json.loads(log.read_text()) if log.exists() else []
    seen={r['URL'] for r in rows};(OUT/'sources').mkdir(exist_ok=True)
    for name,url,limit in TARGETS:
        if url in seen:continue
        p=OUT/'sources'/name;r=dict(URL=url,path=str(p.relative_to(OUT)),attempted_UTC=now())
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'SeniorDesign-DFT-Preparation/1.0'}),timeout=20) as response:
                b=response.read(limit+1);r.update(HTTP_status=response.status,content_type=response.headers.get('Content-Type'))
            assert len(b)<=limit,'size bound'
            if name.endswith('.pdf'):assert b.startswith(b'%PDF'),'not a PDF'
            assert not any(t in b[:1500].lower() for t in [b'checking your browser',b'just a moment...',b'captcha']),'access challenge'
            p.write_bytes(b);r.update(status='retrieved',sha256=sha(p),bytes=len(b))
        except Exception as ex:r.update(status='not recovered',error_type=type(ex).__name__,error=str(ex),sha256=None,bytes=0)
        rows.append(r);dump(log.name,rows);print(name,r['status'],flush=True)
    print('No pseudopotential payloads or software downloaded;no physical jobs.')
if __name__=='__main__':main()
