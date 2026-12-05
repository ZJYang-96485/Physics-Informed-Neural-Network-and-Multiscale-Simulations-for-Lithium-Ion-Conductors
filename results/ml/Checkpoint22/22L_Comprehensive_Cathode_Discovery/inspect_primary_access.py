"""Bounded access audit for original publisher pages/SI links; no bypass."""
import urllib.request,urllib.parse
from html.parser import HTMLParser
import pandas as pd
from common import *
environment()
PAGES=[('LNMODefects2023','https://pubs.rsc.org/en/content/articlehtml/2023/ta/d3ta00532a'),
       ('Chakrabarty2024','https://pubs.rsc.org/en/content/articlehtml/2024/ta/d4ta03034f'),
       ('Bui2015','https://pubs.rsc.org/en/content/articlelanding/2015/cp/c5cp05323d'),
       ('Song2014','https://pubs.rsc.org/en/content/articlelanding/2014/ta/c4ta00230j'),
       ('Wang2021NAMP','https://www.sciencedirect.com/science/article/abs/pii/S138589472102266X')]
class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[]
    def handle_starttag(self,tag,attrs):
        if tag=='a':
            d=dict(attrs)
            if 'href' in d:self.links.append(d['href'])
def main():
    records=[];links=[];folder=OUT/'runtime/primary_access';folder.mkdir(parents=True,exist_ok=True)
    for rid,url in PAGES:
        result=dict(reference_id=rid,requested_url=url,checked_UTC=now(),status='unavailable',bypass_attempted=False)
        try:
            request=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (CP22L public research source audit)'})
            with urllib.request.urlopen(request,timeout=30) as response:
                data=response.read(3000000);final=response.url;ctype=response.headers.get('Content-Type')
            file=folder/(rid+'.html');file.write_bytes(data);parser=Links();parser.feed(data.decode(errors='replace'))
            result.update(status='page_retrieved',final_url=final,content_type=ctype,payload_bytes=len(data),payload_sha256=sha(file))
            for link in sorted(set(parser.links)):
                if any(x in link.lower() for x in ['suppdata','supplement','mmc','cif','.xyz','.vasp']):
                    links.append(dict(reference_id=rid,source_page_url=url,discovered_url=urllib.parse.urljoin(final,link),
                        retrieved=False,atomic_coordinates_qualified=False))
        except Exception as exc:result['error']=type(exc).__name__+': '+str(exc)
        records.append(result)
    pd.DataFrame(records).to_csv(OUT/'primary_fulltext_access_audit.csv',index=False)
    pd.DataFrame(links,columns=['reference_id','source_page_url','discovered_url','retrieved','atomic_coordinates_qualified']).to_csv(OUT/'primary_SI_link_inventory.csv',index=False)
    print(json.dumps(dict(pages=len(records),retrieved=sum(r['status']=='page_retrieved' for r in records),SI_links=len(links))))
if __name__=='__main__':main()
