"""Versioned identifier audit with small prespecified metadata batches.

Never resends the full unresolved DOI list. Metadata registration and scientific
claim review are different columns. Original CP17 identifier strings are kept.
No scientific dataset is downloaded by this script.
"""
import argparse, hashlib, html, json, re, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]; R = ROOT/'results/ml'; OUT = ROOT/'references/checkpoint18'
sys.path.insert(0, str(R))
from checkpoint18_preflight import verify
from checkpoint18_url_reference_audit import classify_url,audit_urls

# Every literal identifier/title pair was selected from a primary source or the
# already reviewed CP17 bibliography. These are explicit review batches, not
# keyword searches or an automatic resend of 858 identifiers.
BATCHES = {
 'foundations': [
  ('10.1016/0022-3697(57)90059-8', 'frequency factors'),
  ('10.1103/PhysRevB.64.184307', 'nondilute carriers'),
  ('10.1021/j100540a008', 'stochastic simulation'),
  ('10.1039/C6CP04802A', 'attempt frequency'),
  ('10.1063/1.1329672', 'climbing image'),
  ('10.1103/PhysRevMaterials.1.025402', 'ionic correlations')],
 'pilot_and_data': [
  ('10.1038/s41524-025-01571-z', 'lithium ion migration'),
  ('10.1038/s41597-025-06196-x', 'migration barriers'),
  ('10.1107/S1600536812035040', 'single-crystal'),
  ('10.1016/j.jssc.2007.01.001', 'monoclinic'),
  ('10.1021/acs.inorgchem.8b02894', 'ionic conductivity'),
  ('10.1039/D1RA00642H', 'surfaces')],
 'measurements': [
  ('10.1039/C8RA00624E', 'ITO-compounded'),
  ('10.1002/cphc.202001025', 'GITT'),
  ('10.1149/1.2133112', 'mixed'),
  ('10.1149/1945-7111/ab9404', 'GITT'),
  ('10.1038/s41467-023-37989-6', 'intermittent'),
  ('10.1038/s41598-022-21561-1', 'ionic mobility')],
 'structure_and_review': [
  ('10.3390/en12020224', 'polymorphs'),
  ('10.1039/C4TA04063E', 'local scale'),
  ('10.1021/acs.chemrev.9b00601', 'alkali-ion'),
  ('10.1002/aenm.202302550', 'ion mobility'),
  ('10.1149/2.0131608jes', 'electronic and ionic transport')],
 'recovered_raw_identifiers': [
  ('10.1002/1521-3765(20020118)8:2<349::aid-chem349>3.0.co;2-5', ''),
  ('10.1002/1521-3749(200208)628:8<1765::AID-ZAAC1765>3.0.CO;2-E', '')],
 'methodology_fallback': [
  ('10.1002/ejic.201000671','nitridosilicates'),
  ('10.1016/j.jssc.2014.04.028','magnetic topology'),
  ('10.1016/0167-2738(82)90050-9','haven ratio'),
  ('10.1103/PhysRevB.76.174302','mechanisms'),
  ('10.1002/jcc.26418','mocassin'),
  ('10.1021/acs.chemmater.8b01504','meyer')],
 'legacy_identifier_review': [
  ('10.1016/0022-3697(80)90144-5','')],
 'olivine_provenance': [
  ('10.1149/1.1633511','olivine'),
  ('10.1038/nmat2251','diffusion'),
  ('10.1149/2.029305jes','insertion')],
 'correlated_transport': [
  ('10.1039/TF9565200786','correlation factors'),
  ('10.1016/0375-9601(81)90251-6','chemical diffusion'),
  ('10.1103/PhysRev.116.819','correlation effects'),
  ('10.1166/jnn.2011.3151','nanofilms')],
 'periodic_transport_and_cathode_carriers': [
  ('10.1103/PhysRevLett.121.235901','variational principle'),
  ('10.1088/0305-4470/32/44/303','arbitrary periodic systems'),
  ('10.1149/1.2839626','defect chemistry'),
  ('10.1149/1.2388240','anisotropy'),
  ('10.1016/j.ssi.2008.01.079','optical floating'),
  ('10.1016/j.ssi.2008.06.028','single crystal'),
  ('10.1021/ic00205a014','lithium insertion')],
 'practical_scope_and_uncertainty': [
  ('10.1021/nl1023595','particle size'),
  ('10.1038/s41524-022-00837-0','exchange-correlation'),
  ('10.1002/jcc.27090','statistical error')],
 'stannoferrite_phase_identity': [
  ('10.1016/0022-4596(81)90401-1','polymorphous lithium stannoferrites')],
 'sodium_transport_and_ordering': [
  ('10.1103/PhysRevLett.110.266401','structural transitions'),
  ('10.1038/s41598-018-21354-5','diffusion mechanism')],
 'cathode_magnetic_protocol': [
  ('10.1021/jp905611s','structural and electrochemical'),
  ('10.1038/srep03452','polymorphism and magnetic')],
 'geometric_path_initialization': [
  ('10.1063/1.4878664','improved initial guess')],
 'cathode_phase_SOC_protocol': [
  ('10.1039/C2TA01363K','theoretical investigation')],
 'open_reservoir_stability': [
  ('10.1021/cm702327g','phase diagram from first principles')],
 'tracer_drift_experiment': [
  ('10.1111/j.1151-2916.1975.tb11438.x','sodium silicate glass')],
 'CV_uncertainty_scope': [
  ('10.1080/01621459.2023.2197686','cross-validation')],
}


def normalize(value):
    value = str(value).strip()
    value = re.sub(r'^https?://(?:dx\.)?doi\.org/(?=10\.)', '', value, flags=re.I)
    # DOI names are case-insensitive. Arbitrary URL paths/citation keys are not.
    return value.lower() if value.startswith('10.') else value


def readable_title(value):
    # Preserve raw registry metadata in the cache/title column. Mathematical
    # wrappers need word boundaries; subscripts inside formulas remain joined.
    value=re.sub(r'</?(?:mml:)?math\b[^>]*>',' ',str(value),flags=re.I)
    return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',value))).strip()


def valid_doi(doi):
    return (bool(re.fullmatch(r'10\.\d{4,9}/\S+', doi)) and doi.count('(') == doi.count(')')
            and doi.count('<') == doi.count('>') and not any(c in doi for c in ['"', '\n', '\r']))


def validate_batch(name):
    batch = BATCHES[name]
    if not 1 <= len(batch) <= 8:
        raise ValueError('Explicit batch size must be 1–8')
    if len({normalize(d) for d, k in batch}) != len(batch) or not all(valid_doi(d) for d, k in batch):
        raise ValueError('Malformed/duplicate prespecified DOI; no requests sent')
    return batch


def fetch_batch(name):
    OUT.mkdir(parents=True, exist_ok=True)
    batch = validate_batch(name); cache_path = OUT/'metadata_cache.json'
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    log = []
    for doi, keyword in batch:
        key = normalize(doi)
        if key in cache:
            print('Cached, no resend:', key, cache[key]['registration_status'], flush=True)
            continue
        url = 'https://api.crossref.org/works/'+urllib.parse.quote(doi, safe='')
        record = dict(requested_doi=doi, requested_url=url, batch=name,
            checked_UTC=datetime.now(timezone.utc).isoformat(), expected_title_fragment=keyword)
        try:
            request = urllib.request.Request(url, headers={'User-Agent':'Checkpoint18SeniorDesignAudit/1.0 (small prespecified DOI batch)'})
            with urllib.request.urlopen(request, timeout=18) as response:
                message = json.load(response)['message']; record['http_status'] = response.status
            title = ': '.join(message.get('title', [])+message.get('subtitle', []))
            identity_ok = normalize(message.get('DOI', '')) == key
            title_ok = not keyword or keyword.lower() in re.sub('<[^>]+>', '', title).lower()
            record.update(doi=message.get('DOI'), title=title,
                authors='; '.join(' '.join([a.get('given',''), a.get('family', a.get('name',''))]).strip() for a in message.get('author', [])),
                journal_or_publisher='; '.join(message.get('container-title', [])) or message.get('publisher',''),
                reference_type=message.get('type'), volume=message.get('volume',''), issue=message.get('issue',''),
                pages=message.get('page',message.get('article-number','')), source_url=message.get('URL',''),
                published_online=message.get('published-online',{}).get('date-parts',[]),
                published_print=message.get('published-print',{}).get('date-parts',[]),
                issued=message.get('issued',{}).get('date-parts',[]),
                DOI_identity_verified=identity_ok, expected_title_verified=title_ok,
                registration_status='metadata_verified' if identity_ok and title_ok else 'manual_metadata_review_required',
                scientific_claim_status='not established by DOI registration')
        except Exception as error:
            record.update(registration_status='pending_resolution', error=type(error).__name__+': '+str(error))
        cache[key] = record; log.append(record)
        cache_path.write_text(json.dumps(cache, indent=2, sort_keys=True)+'\n')
        print(key, record['registration_status'], record.get('title','')[:100], flush=True)
        time.sleep(.25)
    (OUT/f'batch_{name}.json').write_text(json.dumps({'explicitly_validated_identifiers':[d for d,k in batch],
        'batch_size':len(batch), 'results':[cache[normalize(d)] for d,k in batch]}, indent=2)+'\n')


def classify(raw, previous_type, verified):
    normalized = normalize(raw)
    if normalized.startswith('10.'):
        if not valid_doi(normalized) or normalized.endswith(':8') or normalized.endswith(':2'):
            return 'invalid_or_potentially_truncated_DOI'
        if previous_type.lower() == 'dataset':return 'dataset_DOI'
        if previous_type.lower() == 'software':return 'software_DOI'
        if previous_type.lower() == 'collection':return 'repository_collection_DOI'
        if previous_type.lower() == 'workflow':return 'workflow_DOI'
        if re.search(r'(figshare|zenodo|sciencedb|10\.22002/|10\.5281/)', normalized):
            return 'repository_DOI_resource_type_pending'
        return 'scientific_publication_DOI' if verified else 'DOI_registration_and_type_pending'
    if raw.startswith(('https://','http://')):return classify_url(raw)['identifier_class']
    lower = raw.lower()
    if re.fullmatch(r'mp-[a-z0-9]+', lower): return 'Materials_Project_identifier'
    if re.fullmatch(r'(?:icsd[:\s-]*)?\d+', lower) and 'icsd' in lower: return 'ICSD_identifier'
    if any(s in lower for s in ['suppdata/', 'supplement', 'suppl', 'supporting-information']): return 'supplementary_material_URL'
    if any(s in lower for s in ['github.com/', 'readthedocs.', 'pypi.org/', 'wiki.fysik.dtu.dk', 'numpy.org', 'scipy.org', 'matplotlib.org', 'jupyter.org', 'pandas.pydata.org']):
        return 'software_repository_or_documentation_URL'
    if lower.startswith(('https://','http://')): return 'URL_source_type_pending'
    if re.fullmatch(r'[A-Za-z][A-Za-z0-9_:-]+', raw): return 'internal_citation_key'
    return 'invalid_or_unclassified_identifier'


def build_audit():
    OUT.mkdir(parents=True, exist_ok=True)
    master = pd.read_csv(ROOT/'references/references_master.csv').fillna('')
    cache_path = OUT/'metadata_cache.json'; cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    datacite_path=OUT/'datacite_metadata_cache.json'
    datacite=json.loads(datacite_path.read_text()) if datacite_path.exists() else {}
    cache={**datacite,**cache}
    rows = []
    for row in master.to_dict('records'):
        raw = row['doi'] or row['official_url']; doi = normalize(row['doi']) if row['doi'] else ''
        metadata = cache.get(doi, {})
        verified = metadata.get('registration_status') == 'metadata_verified' or row['verification_status'] == 'verified_metadata'
        rows.append(dict(original_CP17_citekey=row['citekey'], raw_identifier_CP17=raw, raw_doi_CP17=row['doi'],
            raw_official_url_CP17=row['official_url'], normalized_identifier=normalize(raw),
            identifier_class=classify(raw,metadata.get('reference_type',row['reference_type']),verified),
            origin='frozen_CP17_index', previous_metadata_status=row['verification_status'],
            metadata_status_CP18=metadata.get('registration_status','inherited_CP17_metadata' if verified else 'pending_not_requested'),
            registered_resource_type=metadata.get('reference_type',row['reference_type']),
            title=metadata.get('title',row['title']), authors=metadata.get('authors',row['authors']),
            journal_or_publisher=metadata.get('journal_or_publisher',row['journal_or_publisher']),
            issued=json.dumps(metadata.get('issued',[])), published_print=json.dumps(metadata.get('published_print',[])),
            published_online=json.dumps(metadata.get('published_online',[])), previous_year=row['year'],
            volume=metadata.get('volume',row['volume']), pages=metadata.get('pages',row['page_or_article']),
            scientific_claim_status='see separate equation/evidence registry; metadata is not claim validation',
            original_locations=row['all_checkpoint_locations'], notes=row['notes']))
    seen = {r['normalized_identifier'] for r in rows}
    for key, metadata in sorted(cache.items()):
        if key in seen: continue
        rows.append(dict(original_CP17_citekey='',raw_identifier_CP17='',raw_doi_CP17='',raw_official_url_CP17='',
            normalized_identifier=key, raw_new_identifier=metadata['requested_doi'],
            identifier_class=classify(key,metadata.get('reference_type',''),metadata['registration_status']=='metadata_verified'),
            origin='CP18_prespecified_batch', metadata_status_CP18=metadata['registration_status'],
            registered_resource_type=metadata.get('reference_type',''),
            title=metadata.get('title',''),authors=metadata.get('authors',''),journal_or_publisher=metadata.get('journal_or_publisher',''),
            issued=json.dumps(metadata.get('issued',[])),published_print=json.dumps(metadata.get('published_print',[])),
            published_online=json.dumps(metadata.get('published_online',[])),volume=metadata.get('volume',''),pages=metadata.get('pages',''),
            scientific_claim_status='see separate equation/evidence registry; metadata is not claim validation'))
    audit = pd.DataFrame(rows)
    audit['title_readable']=audit.title.fillna('').map(readable_title)
    audit_urls(master)
    audit.to_csv(R/'checkpoint18_reference_audit.csv',index=False)
    audit.to_csv(OUT/'reference_master_v18.csv',index=False)
    # Recover the literal full Wiley strings rather than guessing missing suffixes.
    obelix = pd.read_csv(ROOT/'data/raw/obelix_all.csv').fillna('')
    recovered = []
    for column in ['DOI','close match DOI']:
        for i, value in obelix[column].items():
            if str(value).lower().startswith('10.1002/1521'):
                prefix = str(value).split('<')[0].lower()
                recovered.append(dict(source_file='data/raw/obelix_all.csv',source_row=int(i),source_column=column,
                    source_raw_identifier=value, truncated_CP17_identifier=prefix,
                    correction_basis='literal full source CSV field, not inferred suffix',
                    registration_status=cache.get(normalize(value),{}).get('registration_status','pending_not_requested')))
    pd.DataFrame(recovered).to_csv(OUT/'recovered_raw_identifiers.csv',index=False)
    # Material/database/citation keys are identity records, never publications.
    ids = []
    parents = pd.read_csv(R/'checkpoint18_parent_structure_crosswalk.csv')
    for mid in parents.material_id:
        ids.append(dict(raw_identifier=mid, identifier_class='Materials_Project_identifier',source='LiTraj exact parent crosswalk',publication=False))
    leads = pd.read_csv(ROOT/'data/processed/cathode_migration_barrier_leads.csv')
    for key in sorted(leads.source_bibtex_key.dropna().unique()):
        ids.append(dict(raw_identifier=key,identifier_class='internal_citation_key',source='Devi source_bibtex_key',publication=False))
    pool = pd.read_csv(ROOT/'data/processed/cathode_mp_design_pool_eda.csv').fillna('')
    for column in ['charge_icsd_ids','discharge_icsd_ids']:
        for value in sorted(set(pool[column].astype(str))-{''}):
            tokens=re.findall(r'icsd-\d+',value,flags=re.I)
            if not tokens:
                ids.append(dict(raw_identifier=value,raw_source_field=value,identifier_class='unparsed_ICSD_field_requires_review',source=column,publication=False))
            for token in tokens:
                ids.append(dict(raw_identifier=token,raw_source_field=value,identifier_class='ICSD_identifier',source=column,publication=False))
    pd.DataFrame(ids).to_csv(OUT/'nonpublication_identity_registry.csv',index=False)
    combined=set(normalize(d) for d in master.loc[master.verification_status=='verified_metadata','doi'] if d)
    combined.update(d for d,m in cache.items() if m['registration_status']=='metadata_verified')
    counts = {'frozen_CP17_identifiers':len(master),'CP17_verified_bibliographic_metadata':int((master.verification_status=='verified_metadata').sum()),
        'combined_distinct_metadata_verified_DOIs':len(combined),
        'CP18_explicit_metadata_requests':len(cache),'CP18_metadata_verified':sum(m['registration_status']=='metadata_verified' for m in cache.values()),
        'CP17_identifier_class_counts':audit[audit.origin=='frozen_CP17_index'].identifier_class.value_counts().to_dict(),
        'raw_Wiley_identifiers_recovered':len(recovered), 'classification_note':'DOI-shaped entries are not automatically publications; MP/ICSD/internal keys indexed separately'}
    (OUT/'audit_summary.json').write_text(json.dumps(counts,indent=2)+'\n')
    # A versioned bib containing only the explicit, identity-checked batches.
    bib=[]
    for key,m in sorted(cache.items()):
        if m['registration_status']!='metadata_verified': continue
        kind='article' if m.get('reference_type')=='journal-article' else 'misc'
        citekey='CP18_'+hashlib.sha256(key.encode()).hexdigest()[:10]
        issued=m.get('published_print') or m.get('issued') or m.get('published_online')
        fields={'title':readable_title(m.get('title','')),'author':m.get('authors','').replace('; ',' and '),
            'journal':m.get('journal_or_publisher',''),'year':issued[0][0] if issued else '',
            'volume':m.get('volume',''),'pages':m.get('pages',''),'doi':key,'url':m.get('source_url','')}
        def escape(v):return re.sub('<[^>]+>','',str(v)).replace('&',r'\&').replace('{','').replace('}','')
        bib.append('@'+kind+'{'+citekey+',\n'+',\n'.join('  '+k+' = {'+escape(v)+'}' for k,v in fields.items() if v)+'\n}')
    (OUT/'references_v18.bib').write_text('\n\n'.join(bib)+'\n')
    print(json.dumps(counts,indent=2))


def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--fetch-batch',choices=sorted(BATCHES));ap.add_argument('--validate-batch',choices=sorted(BATCHES));args=ap.parse_args()
    verify()
    if args.validate_batch:
        print(json.dumps(validate_batch(args.validate_batch),indent=2));return
    if args.fetch_batch: fetch_batch(args.fetch_batch)
    build_audit();verify()


if __name__=='__main__':main()
