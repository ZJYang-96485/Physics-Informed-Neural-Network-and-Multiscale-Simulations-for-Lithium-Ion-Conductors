"""Bounded public reading copies only; full article payloads stay ignored."""
import urllib.request,urllib.error
from common import *
environment()
SOURCES={
 'Flack2022':'https://orca.cardiff.ac.uk/id/eprint/151729/1/acs.jpcc.2c02013.pdf',
 'LNMODefects2023':'https://pure-oai.bham.ac.uk/ws/portalfiles/portal/211633684/d3ta00532a.pdf',
 'Quinzeni2022':'https://pdfs.semanticscholar.org/b3d4/33ab0866bfd51e6801f2811234ffe4d48f91.pdf',
 'NMCCracks2020':'https://discovery.ucl.ac.uk/id/eprint/10114068/1/Heenan_aenm.202002655%28ed%29.pdf',
 'NMCParticle2021':'https://d-nb.info/1372186662/34'}
if __name__=='__main__':
    folder=OUT/'runtime/reading';folder.mkdir(parents=True,exist_ok=True);rows=[]
    for reference,url in SOURCES.items():
        tick=time.monotonic();path=folder/(reference+'.pdf')
        try:
            if not path.exists():
                req=urllib.request.Request(url,headers={'User-Agent':'Academic research reading; Python urllib'})
                with urllib.request.urlopen(req,timeout=12) as response:payload=response.read(12_000_001)
                assert payload.startswith(b'%PDF') and len(payload)<=12_000_000
                path.write_bytes(payload)
            rows.append(dict(reference_id=reference,url=url,status='public reading copy retrieved',local_file=str(path.relative_to(OUT)),sha256=sha(path),seconds=time.monotonic()-tick,redistributed=False))
        except Exception as exc:rows.append(dict(reference_id=reference,url=url,status=type(exc).__name__+': '+str(exc),seconds=time.monotonic()-tick,redistributed=False))
    dump('reading_copy_access.json',dict(retrieved_UTC=now(),purpose='private figure/caption/method inspection; no figure copied or traced',sources=rows))
    print(json.dumps(rows,indent=2))
