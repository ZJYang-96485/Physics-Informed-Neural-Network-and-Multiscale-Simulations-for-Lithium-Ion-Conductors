"""Two explicitly validated, metadata-only DataCite batches from frozen DOIs.

Crossref is not the registration authority for these repository DOIs. No dataset
file or newly discovered related DOI is downloaded. All raw CP17 strings remain.
"""
import argparse,json,sys,time,urllib.parse,urllib.request
from datetime import datetime,timezone
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';OUT=ROOT/'references/checkpoint18';sys.path.insert(0,str(R))
from checkpoint18_preflight import verify
from checkpoint18_reference_preparation import normalize,valid_doi

BATCHES={
 'existing_electrochem_records':[
  '10.5281/zenodo.15535240','10.5281/zenodo.15535277','10.5281/zenodo.15536917',
  '10.5281/zenodo.15536942','10.5281/zenodo.15537280','10.5281/zenodo.15537281','10.5281/zenodo.15537284'],
 'existing_repository_records':[
  '10.5281/zenodo.15537285','10.5281/zenodo.15537295','10.5281/zenodo.15537299',
  '10.5281/zenodo.6967238','10.6084/m9.figshare.32221506','10.6084/m9.figshare.32221506.v1']}


def validate(name):
    original=set(pd.read_csv(ROOT/'references/references_master.csv').doi.dropna().map(normalize))
    batch=BATCHES[name]
    if not 1<=len(batch)<=8 or len(set(batch))!=len(batch) or not all(valid_doi(d) and normalize(d) in original for d in batch):
        raise ValueError('Batch is not an explicitly validated subset of original literal DOI strings')
    return batch


def local_title(doi):
    for record in ['15537281','15537285']:
        if doi=='10.5281/zenodo.'+record:
            return json.loads((ROOT/f'data/raw/experimental_cathode_transport/zenodo_{record}_record_metadata.json').read_text())['metadata']['title']
    return None


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--validate-batch',choices=list(BATCHES));ap.add_argument('--fetch-batch',choices=list(BATCHES));args=ap.parse_args();verify()
    name=args.validate_batch or args.fetch_batch
    if not name:raise ValueError('Choose a single explicit batch')
    batch=validate(name)
    if args.validate_batch:print(json.dumps(batch,indent=2));return
    OUT.mkdir(parents=True,exist_ok=True);path=OUT/'datacite_metadata_cache.json'
    cache=json.loads(path.read_text()) if path.exists() else {}
    for doi in batch:
        key=normalize(doi)
        if key in cache:
            print('Cached, no resend:',key,cache[key]['registration_status'],flush=True);continue
        url='https://api.datacite.org/dois/'+urllib.parse.quote(doi,safe='')
        record=dict(requested_doi=doi,requested_url=url,batch=name,metadata_provider='DataCite',
            checked_UTC=datetime.now(timezone.utc).isoformat(),scientific_dataset_file_downloaded=False)
        try:
            request=urllib.request.Request(url,headers={'User-Agent':'Checkpoint18SeniorDesignAudit/1.0 (explicit metadata-only batch)'})
            with urllib.request.urlopen(request,timeout=18) as response:
                value=json.load(response)['data']['attributes'];record['http_status']=response.status
            title='; '.join(t['title'] for t in value.get('titles',[]))
            expected=local_title(doi)
            exact=normalize(value.get('doi',''))==key
            expected_ok=expected is None or expected==title
            year=value.get('publicationYear')
            record.update(doi=value.get('doi'),title=title,
                authors='; '.join(c.get('name','') for c in value.get('creators',[])),
                journal_or_publisher=value.get('publisher',''),reference_type=value.get('types',{}).get('resourceTypeGeneral',''),
                resource_type_description=value.get('types',{}).get('resourceType',''),
                source_url=value.get('url',''),issued=[[year]] if year else [],published_online=[],published_print=[],
                registration_state=value.get('state'),DOI_identity_verified=exact,
                version=value.get('version'),related_identifiers=value.get('relatedIdentifiers',[]),
                relationship_field_extracted=True,
                original_local_title=expected,local_title_crosschecked=expected is not None,
                expected_title_verified=expected_ok,rights=[v.get('rights','') for v in value.get('rightsList',[])],
                registration_status='metadata_verified' if exact and title and expected_ok else 'manual_metadata_review_required',
                scientific_claim_status='registration/type verified only; no conductivity, mobility, specimen or transport-conversion claim')
        except Exception as error:
            record.update(registration_status='pending_resolution',error=type(error).__name__+': '+str(error))
        cache[key]=record;path.write_text(json.dumps(cache,indent=2,sort_keys=True)+'\n')
        print(key,record['registration_status'],record.get('reference_type',''),record.get('title','')[:110],flush=True)
        time.sleep(.25)
    (OUT/f'datacite_batch_{name}.json').write_text(json.dumps(dict(explicitly_validated_identifiers=batch,batch_size=len(batch),
        metadata_only=True,results=[cache[normalize(d)] for d in batch]),indent=2)+'\n')
    verify()


if __name__=='__main__':main()
