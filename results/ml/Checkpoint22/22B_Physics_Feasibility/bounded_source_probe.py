"""One same-condition CBD variant and <=2MiB EBSD ZIP-directory probe.

No full EBSD archive,no pattern-indexing installation,no additional populations.
Reuses CP6's seekable reader with strict per-request/total byte safeguards.
"""
from pathlib import Path
import sys,json,urllib.request,zipfile,time,shutil
sys.dont_write_bytecode=True
from preflight import OUT,ROOT,A,verify,log,sha
sys.path.insert(0,str(ROOT))
from results.ml.checkpoint6_litraj_feature_audit import HTTPRangeReader

class BoundedRange(HTTPRangeReader):
    def __init__(self,url,block_size=65536):
        # The original Zenodo metadata supplies a verified file length. Some
        # servers omit Accept-Ranges on HEAD but honor GET ranges;verify the
        # actual206/Content-Range response rather than infer lack of support.
        self.url=url;self.block_size=block_size;self.pos=0;self.cache={}
        self.length=1706587959
        self.accept_ranges='actual GET206 validation required'
    def _block(self,index):
        if index not in self.cache:
            if self.fetched_bytes+self.block_size>2*1024*1024:raise RuntimeError('EBSD byte budget reached')
            start=index*self.block_size;end=min(start+self.block_size,self.length)-1
            request=urllib.request.Request(self.url,headers={'Range':f'bytes={start}-{end}','User-Agent':'CP22B-bounded-feasibility'})
            with urllib.request.urlopen(request,timeout=20) as response:
                if response.status!=206:raise RuntimeError('Byte ranges not honored;full download refused')
                expected=f'bytes {start}-{end}/{self.length}'
                if response.headers.get('Content-Range')!=expected:raise RuntimeError('Unexpected byte range')
                b=response.read(end-start+2)
                if len(b)!=end-start+1:raise RuntimeError('Wrong range size')
                self.cache[index]=b
        return self.cache[index]

def small_file(url,dest,limit):
    if dest.exists():return dict(status='cached_original',url=url,path=str(dest.relative_to(OUT)),bytes=dest.stat().st_size,sha256=sha(dest))
    req=urllib.request.Request(url,headers={'User-Agent':'CP22B-bounded-feasibility'})
    with urllib.request.urlopen(req,timeout=25) as r:
        if int(r.headers.get('Content-Length',0))>limit:raise RuntimeError('Advertised file exceeds bounded budget')
        b=r.read(limit+1)
        if len(b)>limit:raise RuntimeError('Response exceeds bounded budget')
        if b[:4] not in [b'II*\x00',b'MM\x00*']:raise RuntimeError('Expected original TIFF')
        dest.write_bytes(b);return dict(status='downloaded',url=url,resolved_url=r.url,http_status=r.status,content_type=r.headers.get('Content-Type'),path=str(dest.relative_to(OUT)),bytes=len(b),sha256=sha(dest))

def main():
    verify();(OUT/'sources').mkdir(exist_ok=True);assert shutil.disk_usage(OUT).free>2*1024**3
    report=dict(scope='single1-UNCAL reconstruction plus bounded existing EBSD source-directory audit',started_UTC=__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),no_full_EBSD_archive=True)
    url='https://www.nlr.gov/media/docs/libraries/tsdc/caebat/nmc-1-uncal-withcbd-w099-binarized.tif'
    try:report['CBD_variant']=small_file(url,OUT/'sources'/url.split('/')[-1],6_000_000)
    except Exception as e:report['CBD_variant']=dict(status='not_acquired',url=url,error=str(e))
    raw=json.loads((A/'sources/BIL_EBSD14_record.json').read_text());url=raw['files'][0]['links']['self'];reader=None
    directory=OUT/'sources/EBSD14_archive_directory.json'
    if directory.exists() and json.loads(directory.read_text()).get('status')=='directory_inspected':report['EBSD_probe']=json.loads(directory.read_text())
    else:
        try:
            reader=BoundedRange(url,block_size=65536)
            with zipfile.ZipFile(reader) as z:
                members=[dict(name=i.filename,uncompressed_bytes=i.file_size,compressed_bytes=i.compress_size,CRC32=f'{i.CRC:08x}') for i in z.infolist()]
                candidates=[m for m in members if m['uncompressed_bytes']<=100_000 and Path(m['name']).suffix.lower() in ['.txt','.ang','.ctf','.xml','.json','.ini','.cfg']]
                selected=[]
                for m in candidates[:3]:
                    data=z.read(m['name']);name='EBSD14_metadata_'+str(len(selected))+Path(m['name']).suffix;f=OUT/'sources'/name;f.write_bytes(data);selected.append(dict(original_member=m['name'],path=str(f.relative_to(OUT)),sha256=sha(f),bytes=len(data)))
            report['EBSD_probe']=dict(status='directory_inspected',url=url,full_archive_bytes=reader.length,fetched_bytes=reader.fetched_bytes,members=members,small_metadata_extracted=selected)
        except Exception as e:report['EBSD_probe']=dict(status='range_probe_blocked',url=url,error=str(e),fetched_bytes=reader.fetched_bytes if reader is not None else 0,interpretation='No conclusion that calibration is absent from the uninspected raw source')
        directory.write_text(json.dumps(report['EBSD_probe'],indent=2)+'\n')
    (OUT/'bounded_source_probe_manifest.json').write_text(json.dumps(report,indent=2)+'\n');log('bounded_source_probe',CBD_status=report['CBD_variant']['status'],EBSD_status=report['EBSD_probe']['status']);verify();print(json.dumps(report,indent=2)[:5000])
if __name__=='__main__':main()
