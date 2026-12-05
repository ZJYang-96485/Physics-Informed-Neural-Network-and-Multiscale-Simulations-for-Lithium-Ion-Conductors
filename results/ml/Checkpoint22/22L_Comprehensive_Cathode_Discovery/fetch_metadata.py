"""Fetch public Crossref bibliographic metadata only; no articles or models."""
import argparse,urllib.request,urllib.parse,urllib.error
from common import *
from literature_curations import all_dois
environment()
def fetch(doi,refresh=False):
    destination=OUT/'literature/metadata'/(doi.replace('/','__')+'.json')
    if destination.exists() and not refresh:return js(destination)
    url='https://api.crossref.org/works/'+urllib.parse.quote(doi,safe='')
    result=dict(doi_requested=doi,metadata_source_url=url,retrieved_UTC=now(),status='unavailable')
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'CP22L-Cathode-Research/1.0 (public bibliographic metadata verification)'})
        with urllib.request.urlopen(req,timeout=30) as response:data=json.load(response)['message']
        result.update(status='verified',doi_registered=data.get('DOI'),title=data.get('title',[]),authors=data.get('author',[]),
            journal=data.get('container-title',[]),publisher=data.get('publisher'),issued=data.get('issued'),published_online=data.get('published-online'),
            published_print=data.get('published-print'),volume=data.get('volume'),issue=data.get('issue'),page=data.get('page'),
            article_number=data.get('article-number'),type=data.get('type'),registered_url=data.get('URL'),
            metadata_verification_is_full_text_access=False,abstract_or_article_text_saved=False)
    except urllib.error.HTTPError as exc:result.update(error=type(exc).__name__+': '+str(exc),http_status=exc.code,retry_after=exc.headers.get('Retry-After'))
    except Exception as exc:result.update(error=type(exc).__name__+': '+str(exc))
    dump(str(destination.relative_to(OUT)),result);return result
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--refresh',action='store_true');parser.add_argument('--retry-failed',action='store_true');args=parser.parse_args()
    started=now();tick=time.monotonic()
    rows=[]
    for doi in all_dois():
        path=OUT/'literature/metadata'/(doi.replace('/','__')+'.json')
        cached=js(path) if path.exists() else None
        refresh=args.refresh or (args.retry_failed and cached and cached['status']!='verified')
        needs_request=not cached or refresh
        if needs_request:time.sleep(1.25)
        row=fetch(doi,refresh);rows.append(row)
        if needs_request and row.get('http_status')==429:
            pause=float(row.get('retry_after') or 5)
            time.sleep(min(max(pause,5),45))
    dump('literature_metadata_fetch.json',dict(started_UTC=started,finished_UTC=now(),actual_seconds=time.monotonic()-tick,
        DOIs=len(rows),verified=sum(r['status']=='verified' for r in rows),failed=[r['doi_requested'] for r in rows if r['status']!='verified'],
        content='Public DOI-registration metadata only; no full papers, dataset archives, calculations or models downloaded.',
        rerun='Cached metadata are reused unless --refresh is explicitly supplied.'))
    print(json.dumps(dict(DOIs=len(rows),verified=sum(r['status']=='verified' for r in rows),seconds=round(time.monotonic()-tick,2))))
if __name__=='__main__':main()
