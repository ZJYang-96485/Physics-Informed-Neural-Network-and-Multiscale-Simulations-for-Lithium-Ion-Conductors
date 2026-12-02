"""Acquire only requested LiTraj BVSE bundle and primary open-access papers."""
from pathlib import Path
import urllib.request,json,time,sys
OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT))
from preflight import initialize,verify,log,sha
DOWNLOADS=[
 ('Data/sources/nebBVSE122k.zip','https://bs3u.obs.ru-moscow-1.hc.sbercloud.ru/litraj/nebBVSE122k.zip',512*1024**2),
 ('Literature/sources/LiTraj2025.pdf','https://www.nature.com/articles/s41524-025-01571-z.pdf',20*1024**2),
 ('Literature/sources/SmallData2023.pdf','https://www.nature.com/articles/s41524-023-01000-z.pdf',20*1024**2)]
def main():
    initialize();records=[]
    for name,url,cap in DOWNLOADS:
        destination=OUT/name;destination.parent.mkdir(exist_ok=True,parents=True);started=time.monotonic()
        if destination.exists():
            records.append(dict(path=name,url=url,status='existing_preserved',sha256=sha(destination),bytes=destination.stat().st_size));continue
        partial=destination.with_suffix(destination.suffix+'.partial')
        try:
            request=urllib.request.Request(url,headers={'User-Agent':'MSE404-Checkpoint21/1.0'})
            with urllib.request.urlopen(request,timeout=45) as response,partial.open('wb') as stream:
                count=0
                while True:
                    block=response.read(1024**2)
                    if not block:break
                    count+=len(block)
                    if count>cap:raise ValueError('Acquisition exceeds explicit size cap')
                    stream.write(block)
                    if count%(20*1024**2)==0:print(name,count//1024**2,'MiB',flush=True)
            head=partial.open('rb').read(8)
            if destination.suffix=='.pdf' and not head.startswith(b'%PDF'):raise ValueError('Publisher returned non-PDF content')
            if destination.suffix=='.zip' and not head.startswith(b'PK'):raise ValueError('Source returned non-ZIP content')
            partial.rename(destination);records.append(dict(path=name,url=url,status='acquired',sha256=sha(destination),bytes=count,seconds=time.monotonic()-started))
        except Exception as error:
            records.append(dict(path=name,url=url,status='unavailable',error=str(error),seconds=time.monotonic()-started))
            if partial.exists():partial.unlink()
        (OUT/'source_acquisition.json').write_text(json.dumps(records,indent=2)+'\n')
    log('requested_source_acquisition',command=' '.join(sys.argv),records=records,whole_MPLiTrj_downloaded=False);verify();print(json.dumps(records,indent=2))

if __name__=='__main__':main()
