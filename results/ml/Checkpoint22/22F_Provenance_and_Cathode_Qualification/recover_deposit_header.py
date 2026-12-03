"""Read at most16KiB of the deposited gzip to recover ONLY root metadata.

This never downloads a second complete archive or imports remote path data.
Only leading JSON root fields before `pathways` are retained. The compressed
prefix hash is recorded separately from the unverified full-deposit digest.
"""
import json,zlib,hashlib,urllib.request
from datetime import datetime,timezone
from urllib.parse import urlsplit,urlunsplit
from preservation import OUT,dump

def main():
    output=OUT/'sources/Figshare_v2_recovered_root_metadata.json'
    if output.exists():print('Root metadata cached;no request repeated');return
    metadata=json.loads((OUT/'sources/figshare33332610_metadata.json').read_text())
    file=next(f for f in metadata['files'] if f['name']=='ion_migration_neb_reference.json.gz')
    url=file['download_url'];receipt=dict(requested_URL=url,attempted_UTC=datetime.now(timezone.utc).isoformat(),
      requested_range='bytes=0-16383',maximum_compressed_bytes_read=16384,full_archive_downloaded=False,
      remote_structures_or_targets_imported=False)
    try:
        req=urllib.request.Request(url,headers={'Range':'bytes=0-16383','User-Agent':'SeniorDesign-Provenance-Audit/1.0'})
        with urllib.request.urlopen(req,timeout=30) as r:
            prefix=r.read(16384)
            p=urlsplit(r.url)
            receipt.update(HTTP_status=r.status,Content_Range=r.headers.get('Content-Range'),
                compressed_bytes_read=len(prefix),compressed_prefix_sha256=hashlib.sha256(prefix).hexdigest(),
                resolved_URL_without_temporary_query=urlunsplit((p.scheme,p.netloc,p.path,'','')))
        text=zlib.decompressobj(31).decompress(prefix).decode('utf-8',errors='strict')
        # Parse complete leading root values; never parse the pathways branch.
        decoder=json.JSONDecoder();pos=text.index('{')+1;root={}
        while True:
            while text[pos].isspace() or text[pos]==',':pos+=1
            key,pos=decoder.raw_decode(text,pos)
            if key=='pathways':break
            while text[pos].isspace() or text[pos]==':':pos+=1
            value,pos=decoder.raw_decode(text,pos);root[key]=value
        assert 'dft_calculation_metadata' in root
        output.write_text(json.dumps(root,indent=2)+'\n')
        receipt.update(status='root metadata recovered',leading_root_keys=list(root),
            full_deposit_SHA256_verified=False,local_output=str(output.relative_to(OUT)))
        print(json.dumps(root.get('dft_calculation_metadata'),indent=2))
    except Exception as error:
        receipt.update(status='not recovered',error=str(error),error_type=type(error).__name__)
        print(receipt['error'])
    dump('deposit_header_retrieval.json',receipt)

if __name__=='__main__':main()
