"""Bounded public-source metadata and representative-file verification only.

No complete microstructure libraries,raw EBSD stacks or model code execution.
All original bytes are preserved with response status,type,size and checksums.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys,json,time,hashlib,shutil,argparse
import requests
OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT))
from repository_audit import verify,event,sha
SOURCES=[
 ('A_paper','https://www.nature.com/articles/s43246-024-00728-5','A_paper.html',2_000_000),
 ('A_library','https://batterydata.energy.gov/dataset/nmc811-3d-particle-grain-geometries-virtual-library','A_library.html',2_000_000),
 ('A_library_API','https://batterydata.energy.gov/api/3/action/package_show?id=nmc811-3d-particle-grain-geometries-virtual-library','A_library_API.json',2_000_000),
 ('NLR_page','https://www.nlr.gov/transportation/battery-microstructure-library-data','NLR_page.html',2_000_000),
 ('NLR_terms','https://www.nlr.gov/disclaimer','NLR_terms_original.html',2_000_000),
 ('NLR_representative_3phase','https://www.nlr.gov/media/docs/libraries/tsdc/caebat/nmc-1-uncal-withcbd-w001-binarized.tif','nmc-1-uncal-withcbd-w001-binarized.tif',25_000_000),
 ('NLR_representative_2phase','https://www.nlr.gov/media/docs/libraries/tsdc/caebat/nmc-1-uncal-blackisporepluscbd.tif','nmc-1-uncal-blackisporepluscbd.tif',25_000_000),
 ('BIL_EBSD14_metadata','https://zenodo.org/api/records/17944360','BIL_EBSD14_record.json',2_000_000),
 ('BIL_EBSD_general_metadata','https://zenodo.org/api/records/18556042','BIL_EBSD_general_record.json',2_000_000),
 ('BIL_EBSD2D_processed_metadata','https://zenodo.org/api/records/18037702','BIL_EBSD2D_processed_record.json',2_000_000),
 ('D_Crossref_metadata','https://api.crossref.org/works/10.1016%2Fj.jpowsour.2026.240694','D_Crossref_record.json',2_000_000),
 ('E_UCL4D_metadata','https://api.figshare.com/v2/articles/22120061','E_UCL4D_record.json',2_000_000),
 ('BIL_paper_metadata','https://api.crossref.org/works/10.1039%2Fd6dd00321d','BIL_Crossref_record.json',2_000_000),
 ('E_EBSDstrain_metadata','https://api.figshare.com/v2/articles/30879488','E_EBSDstrain_record.json',2_000_000),
 ('D_publisher','https://www.sciencedirect.com/science/article/pii/S0378775326014448','D_publisher.html',2_000_000),
 ('BIL_EBSD2D_representative','https://zenodo.org/api/records/18037703/files/EBSD_processed_area2.7z/content','EBSD_processed_area2.7z',3_000_000),
]

def retrieve(entry):
    key,url,name,limit=entry;dest=OUT/'sources'/name;row=dict(source_id=key,requested_url=url,max_bytes=limit,download_scope='bounded metadata or representative image only',retrieved_UTC=__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat())
    if dest.exists():return row|dict(status='cached_original',path=str(dest.relative_to(OUT)),bytes=dest.stat().st_size,sha256=sha(dest))
    try:
        with requests.get(url,stream=True,timeout=(12,30),headers={'User-Agent':'SeniorDesignDatasetAudit/22A','Accept':'application/json,text/html,image/tiff,*/*'}) as r:
            row.update(http_status=r.status_code,resolved_url=r.url,content_type=r.headers.get('Content-Type'),advertised_bytes=r.headers.get('Content-Length'),ETag=r.headers.get('ETag'))
            if r.status_code!=200:return row|dict(status='http_error')
            if int(r.headers.get('Content-Length') or 0)>limit:return row|dict(status='not_downloaded_exceeds_bounded_limit')
            parts=[];size=0
            for chunk in r.iter_content(65536):
                size+=len(chunk)
                if size>limit:return row|dict(status='not_saved_stream_exceeds_limit')
                parts.append(chunk)
            data=b''.join(parts)
            if name.endswith('.json'):
                try:json.loads(data)
                except Exception:return row|dict(status='non_JSON_response_not_saved',response_prefix=data[:80].decode(errors='replace'))
            if name.endswith('.tif') and data[:4] not in [b'II*\x00',b'MM\x00*',b'II+\x00',b'MM\x00+']:return row|dict(status='non_TIFF_response_not_saved')
            if name.endswith('.7z') and data[:6]!=b'7z\xbc\xaf\x27\x1c':return row|dict(status='non_7z_response_not_saved')
            dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data);return row|dict(status='downloaded',path=str(dest.relative_to(OUT)),bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    except Exception as e:return row|dict(status='request_failed',error=str(e))

def main():
    verify();started=time.monotonic();free=shutil.disk_usage(OUT).free
    if free<2_000_000_000:raise RuntimeError('Insufficient reserve disk space for bounded acquisition')
    (OUT/'sources').mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as pool:result=list(pool.map(retrieve,SOURCES))
    report=dict(version='bounded_source_verification_v1',disk_free_before_bytes=free,raw_EBSD_or_full_library_downloaded=False,NLR_license_url='https://www.nlr.gov/disclaimer',NLR_attribution='DOE / National Laboratory of the Rockies / Alliance for Energy Innovation;original complete notice preserved beside representative source data',sources=result,seconds=time.monotonic()-started)
    (OUT/'metadata_acquisition_manifest.json').write_text(json.dumps(report,indent=2)+'\n');event('bounded_metadata_acquisition',seconds=report['seconds'],outcomes={r['source_id']:r['status'] for r in result});verify();print(json.dumps([{k:r[k] for k in ['source_id','status','bytes','http_status'] if k in r} for r in result],indent=2))
if __name__=='__main__':main()
