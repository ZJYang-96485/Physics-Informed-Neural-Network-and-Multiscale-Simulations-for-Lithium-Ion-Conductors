"""Bounded, cache-aware retrieval of specifically requested public evidence.

No calculation jobs or repository writes outside CP22F. Never downloads the
already cached FP-DeErr reference, model results, or a whole scientific dataset.
Failed public requests are recorded once rather than retried in a loop.
"""
from pathlib import Path
from datetime import datetime,timezone
import argparse,json,hashlib,urllib.request,urllib.error
from preservation import OUT,sha,dump

TARGETS=[
 ('figshare_metadata','https://api.figshare.com/v2/articles/33332610','figshare33332610_metadata.json',1_000_000),
 ('arxiv_supplement_inventory','https://arxiv.org/src/2609.05714v3','FPDeErr_arxiv_source_v3.tar',8_000_000),
 ('Li6CuB4O10_primary','https://pubs.rsc.org/en/content/articlehtml/2016/cp/c6cp01581f','Strauss2016_primary.html',2_000_000),
 ('Li6CuB4O10_SI','https://www.rsc.org/suppdata/c6/cp/c6cp01581f/c6cp01581f1.pdf','Strauss2016_SI.pdf',2_000_000),
 ('LiVOPO4_SI','https://pubs.acs.org/doi/suppl/10.1021/acs.chemmater.5b02609/suppl_file/cm5b02609_si_001.pdf','LiVOPO4_2015_SI.pdf',2_000_000),
 ('Li6CuB4O10_crystallography_SI','https://pubs.acs.org/doi/suppl/10.1021/ic4015724/suppl_file/ic4015724_si_001.pdf','CuBorates2013_SI.pdf',3_000_000),
 ('Li6VCl8_thermal_battery','https://research-repository.st-andrews.ac.uk/bitstream/handle/10023/16485/Irvine_2018_JES_TransitionMetals_CCBY_VoR.pdf?sequence=1','Giagloglou2018_thermal_battery.pdf',3_000_000),
 ('Li2VSiO5_SI','https://pubs.acs.org/doi/suppl/10.1021/acs.chemmater.3c00395/suppl_file/cm3c00395_si_001.pdf','Li2VSiO5_2023_SI.pdf',8_000_000),
 ('LiTiPO5_framework_paper','https://ceder.berkeley.edu/publications/2022_kyujung_NatureMaterials_cornersharng_conductors.pdf','He2022_frameworks.pdf',6_000_000),
 ('Li2MnSiO4_experimental_CIF','https://journals.iucr.org/e/issues/2012/09/00/wm2658/wm2658sup1.cif','Sato2012_original.cif',500_000),
 ('RSC_author_manuscript','https://pubs.rsc.org/en/content/getauthorversionpdf/C6CP01581F','Strauss2016_author_manuscript.pdf',4_000_000),
 ('RSC_repository_discovery','https://api.openalex.org/works/https://doi.org/10.1039/C6CP01581F','Strauss2016_publication_metadata.json',1_000_000),
 ('COD_CuBorates2013','https://www.crystallography.net/cod/result?doi=10.1021%2Fic4015724&format=json','COD_ic4015724.json',1_000_000),
 ('COD_CuBorate2006','https://www.crystallography.net/cod/result?doi=10.1021%2Fja0633114&format=json','COD_ja0633114.json',1_000_000),
 ('COD_LiVOPO4_2015','https://www.crystallography.net/cod/result?doi=10.1021%2Facs.chemmater.5b02609&format=json','COD_5b02609.json',1_000_000),
 ('COD_Li2VSiO5_2023','https://www.crystallography.net/cod/result?doi=10.1021%2Facs.chemmater.3c00395&format=json','COD_3c00395.json',1_000_000),
 ('COD_Sato2012','https://www.crystallography.net/cod/result?doi=10.1107%2FS1600536812035040&format=json','COD_Sato2012.json',1_000_000),
 ('LiVOPO4_institutional_manuscript','https://www.osti.gov/servlets/purl/1265668','He2015_LiVOPO4_manuscript.pdf',5_000_000),
 ('RSC_HAL_catalog','https://api.archives-ouvertes.fr/search/?q=halId_s%3Ahal-01348686&fl=title_s,uri_s,fileMain_s,doiId_s&wt=json','Strauss2016_HAL_metadata.json',1_000_000),
]

def fetch(kind,url,name,max_bytes):
    folder=OUT/'sources';folder.mkdir(exist_ok=True);path=folder/name
    row=dict(source_kind=kind,requested_URL=url,local_path='sources/'+name,attempted_UTC=datetime.now(timezone.utc).isoformat())
    if path.exists():return row|dict(status='cached',sha256=sha(path),bytes=path.stat().st_size)
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'SeniorDesign-Provenance-Audit/1.0','Accept':'*/*'})
        with urllib.request.urlopen(req,timeout=25) as response:
            data=response.read(max_bytes+1)
            from urllib.parse import urlsplit,urlunsplit
            final=response.url;temporary_query='X-Amz-' in final
            if temporary_query:
                parts=urlsplit(final);final=urlunsplit((parts.scheme,parts.netloc,parts.path,'',''))
            row.update(final_URL=final,temporary_redirect_query_redacted=temporary_query,HTTP_status=response.status,content_type=response.headers.get('Content-Type'),
                       ETag=response.headers.get('ETag'),Last_Modified=response.headers.get('Last-Modified'))
        if len(data)>max_bytes:raise ValueError('explicit evidence file-size bound exceeded')
        if name.endswith('.pdf') and not data.startswith(b'%PDF'):raise ValueError('response is not PDF;no challenge/error page retained as evidence')
        if name.endswith('.cif') and b'data_' not in data[:12000]:raise ValueError('response is not a crystallographic file')
        if name.endswith('.json'):json.loads(data)
        if name.endswith('.tar'):
            import tarfile,io
            with tarfile.open(fileobj=io.BytesIO(data),mode='r:*') as archive:
                members=archive.getmembers();row['archive_file_names']=[m.name for m in members]
                # Only inventory is needed; no untrusted extraction/execution.
                row['contains_named_VASP_run_files']=any(m.name.rsplit('/',1)[-1] in ['INCAR','OUTCAR','vasprun.xml','KPOINTS'] for m in members)
        path.write_bytes(data);row.update(status='retrieved',sha256=sha(path),bytes=len(data))
    except Exception as error:
        row.update(status='failed',error_type=type(error).__name__,error=str(error),sha256=None,bytes=0)
    return row

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--fetch',action='store_true')
    parser.add_argument('--retry-environment-failures',action='store_true',help='one retry only for earlier sandbox DNS failures after network permission changes')
    a=parser.parse_args()
    if not a.fetch:
        print('Dry run: '+str(len(TARGETS))+' targeted metadata/paper/CIF requests. No duplicate reference archive.');return
    receipts=[]
    existing=OUT/'http_retrieval_receipts.json'
    if existing.exists():receipts=json.loads(existing.read_text())
    seen={r['requested_URL'] for r in receipts}
    if a.retry_environment_failures:
        for url in list(seen):
            history=[r for r in receipts if r['requested_URL']==url]
            if len(history)==1 and history[0].get('error_type')=='URLError' and 'nodename nor servname' in history[0].get('error',''):seen.remove(url)
    for target in TARGETS:
        if target[1] in seen:continue
        row=fetch(*target);receipts.append(row);dump('http_retrieval_receipts.json',receipts)
        print(row['source_kind'],row['status'],row.get('HTTP_status',row.get('error','')) ,flush=True)
    # The deposit README may provide authoritative scope/checksum details.
    # Only small text supporting files are admitted;the reference gz is skipped.
    metadata=OUT/'sources/figshare33332610_metadata.json'
    if metadata.exists():
        d=json.loads(metadata.read_text())
        for f in d.get('files',[]):
            name=f['name'];url=f.get('download_url','')
            if name.lower().endswith(('.txt','.md')) and f.get('size',10**9)<100000 and url and url not in seen:
                row=fetch('figshare_supporting_text',url,'Figshare33332610_'+name,100000);receipts.append(row)
        dump('http_retrieval_receipts.json',receipts)
    print('Attempts',len(receipts),'successes',sum(r['status'] in ['retrieved','cached'] for r in receipts))

if __name__=='__main__':main()
