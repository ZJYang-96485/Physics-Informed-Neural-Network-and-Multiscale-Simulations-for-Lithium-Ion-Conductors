"""Stream one canonical SSSP archive;retain only two requested GPL UPFs.

No tar extraction to arbitrary paths. All other members are discarded. Full
archive checksum is verified from streamed bytes;no archive file is retained.
No scientific calculation is run.
"""
import io,tarfile,urllib.request,hashlib,json
from common import OUT,now,dump,sha
class CheckedReader:
    def __init__(self,raw,limit):self.raw=raw;self.limit=limit;self.count=0;self.md5=hashlib.md5();self.h=hashlib.sha256()
    def read(self,n=-1):
        if n<0:n=65536
        b=self.raw.read(min(n,65536));self.count+=len(b)
        if self.count>self.limit:raise ValueError('bounded PP archive size exceeded')
        self.md5.update(b);self.h.update(b);return b
def main():
    done=OUT/'SSSP_exact_member_recovery.json'
    if done.exists():print('Canonical member recovery cached;no repeat transfer.');return
    record=json.loads((OUT/'sources/SSSP_record_latest.json').read_text());entry=record['files']['entries']['SSSP_1.3.0_PBE_efficiency.tar.gz']
    info=json.loads((OUT/'sources/SSSP_1.3.0_PBE_efficiency.json').read_text())
    wanted={info[e]['filename']:dict(element=e,md5=info[e]['md5']) for e in ['Si','O']}
    folder=OUT/'local_upf_cache/SSSP_1p3p0';folder.mkdir(exist_ok=True,parents=True)
    result=dict(archive_URL=entry['links']['content'],attempted_UTC=now(),published_archive_checksum=entry['checksum'],
      license_basis='SSSP family LICENSE.txt;GPLPSlibrary;retain only requested local research copies',archive_saved=False,members=[])
    with urllib.request.urlopen(urllib.request.Request(entry['links']['content'],headers={'User-Agent':'SeniorDesign-SSSP-Identity-Audit/1.0'}),timeout=45) as response:
        stream=CheckedReader(response,max(50000000,int(entry['size'])+1048576))
        with tarfile.open(fileobj=stream,mode='r|gz') as archive:
            for member in archive:
                basename=member.name.rsplit('/',1)[-1]
                if basename not in wanted or not member.isfile():continue
                assert member.size<=6000000
                b=archive.extractfile(member).read();assert len(b)==member.size
                assert hashlib.md5(b).hexdigest()==wanted[basename]['md5'],basename
                p=folder/basename;p.write_bytes(b)
                result['members'].append(dict(filename=basename,element=wanted[basename]['element'],
                  source_member_name=member.name,path=str(p.relative_to(OUT)),bytes=len(b),sha256=sha(p),
                  MD5=hashlib.md5(b).hexdigest(),published_MD5_match=True))
        while stream.read(65536):pass
        result.update(compressed_bytes_read=stream.count,archive_MD5=stream.md5.hexdigest(),archive_sha256=stream.h.hexdigest())
    assert 'md5:'+result['archive_MD5']==entry['checksum']
    assert {r['filename'] for r in result['members']}==set(wanted)
    result.update(archive_checksum_verified=True,completed_UTC=now())
    dump(done.name,result);print('Two exact SSSP members recovered;fullstreamMD5 verified;no archive retained.')
if __name__=='__main__':main()
