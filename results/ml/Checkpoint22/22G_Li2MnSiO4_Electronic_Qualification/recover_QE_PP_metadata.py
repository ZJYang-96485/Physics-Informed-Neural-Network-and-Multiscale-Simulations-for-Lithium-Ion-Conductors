"""Read at most16KiB of each official public UPF;retain header metadata only.

Not an installation,not a PP payload archive,not approval or a calculation.
Prefix hashes must never be presented as full-UPF identities.
"""
import json,re,urllib.request,hashlib
from common import OUT,now,dump,sha
import pandas as pd
def main():
    file=OUT/'sources/QE_candidate_UPF_header_metadata.json'
    if file.exists():print('Reusing extracted candidate metadata;no network.');return
    rows=[]
    # Filenames and URLs are taken from previously verified official catalog.
    candidates=pd.read_csv(OUT/'QE_pseudopotential_candidate_registry.csv')
    for row in candidates.itertuples():
        url=row.linked_public_file_URL
        assert isinstance(url,str) and url.startswith('https://pseudopotentials.quantum-espresso.org/upf_files/')
        r=dict(element=row.element,filename=row.candidate_filename,URL=url,attempted_UTC=now(),maximum_bytes_read=16384)
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'Range':'bytes=0-16383','User-Agent':'SeniorDesign-PP-Metadata-Audit/1.0'}),timeout=20) as response:
                b=response.read(16384);r.update(HTTP_status=response.status,Content_Range=response.headers.get('Content-Range'))
            text=b.decode('utf-8');m=re.search(r'<PP_HEADER\s+(.*?)/>',text,re.S);assert m is not None,'complete PP_HEADER absent from bounded prefix'
            attrs=dict(re.findall(r'(\w+)="(.*?)"',m.group(1),re.S))
            r.update(status='header recovered',compressed_or_raw_prefix_sha256=hashlib.sha256(b).hexdigest(),bytes_read=len(b),
              header=attrs,header_text_sha256=hashlib.sha256(m.group(0).encode()).hexdigest(),
              full_UPF_sha256=None,full_payload_downloaded_or_saved=False,approved_for_execution=False)
        except Exception as e:r.update(status='not recovered',error_type=type(e).__name__,error=str(e))
        rows.append(r);dump(file.relative_to(OUT),rows)
        print(row.element,r['status'],flush=True)
if __name__=='__main__':main()
