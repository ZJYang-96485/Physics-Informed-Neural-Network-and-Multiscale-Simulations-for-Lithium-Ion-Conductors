"""Repository-wide citation extraction and cached Crossref/DataCite metadata.

Run --fetch with internet access once, then rerun offline from metadata_cache.json.
No historical files are edited. URL-only sources remain pending unless a named
official repository record has been independently reviewed.
"""
import argparse, concurrent.futures, hashlib, json, re, subprocess, urllib.request, urllib.parse
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'references'
SEEDS={
 '10.1021/acs.chemrev.9b00601':'VanDerVen2020',
 '10.1103/PhysRevB.64.184307':'VanDerVen2001',
 '10.1002/aenm.202302550':'Sotoudeh2024',
 '10.1039/C6CP04802A':'Koettgen2017',
 '10.1016/0022-3697(57)90059-8':'Vineyard1957',
 '10.1002/jcc.26418':'Eisele2020',
 '10.1038/s41598-022-21561-1':'Carvalho2022',
 '10.1038/s41524-025-01571-z':'Dembitskiy2025',
 '10.1038/s41597-025-06196-x':'Devi2025',
 '10.6084/m9.figshare.32221506.v1':'SaravananMoUMA2026',
 '10.57760/sciencedb.j00113.00321':'LianArchive',
 '10.1021/j100540a008':'Gillespie1977',
 '10.1063/1.1329672':'Henkelman2000',
 '10.1145/2939672.2939785':'ChenGuestrin2016',
 '10.1103/PhysRev.37.405':'Onsager1931',
 '10.1002/andp.19053220806':'Einstein1905',
 '10.1103/PhysRevMaterials.1.025402':'Marcolongo2017',
 '10.1021/acs.chemmater.9b02124':'Drozhzhin2019',
 '10.48550/arXiv.1705.07874':'Lundberg2017',
 '10.1111/ecog.02881':'Roberts2017',
 '10.1016/0022-3697(80)90144-5':'HavenVerkerk1980',
}
SOFTWARE={
 'https://github.com/AIRI-Institute/LiTraj':('LiTraj software and dataset repository','E'),
 'https://github.com/sai-mat-group/migration-barrier-dataset':('Migration barrier dataset repository','E'),
 'https://xgboost.readthedocs.io/':('XGBoost documentation','G'),
 'https://scikit-learn.org/stable/':('scikit-learn documentation','G'),
 'https://github.com/dembart/ions':('ions periodic migration tools','E'),
 'https://wiki.fysik.dtu.dk/ase/':('Atomic Simulation Environment','E'),
 'https://numpy.org/':('NumPy scientific array library','G'),
 'https://pandas.pydata.org/':('pandas tabular data library','G'),
 'https://scipy.org/':('SciPy scientific computing library','G'),
 'https://matplotlib.org/':('Matplotlib plotting library','G'),
 'https://jupyter.org/':('Jupyter notebook execution software','G'),
 'https://shap.readthedocs.io/':('SHAP interpretation software; optional dependency','G'),
}

def clean_doi(value):
    value=urllib.parse.unquote(value).strip().rstrip('.,;:]}\\')
    while value.endswith(')') and value.count(')')>value.count('('): value=value[:-1]
    return value.lower()

def checkpoint(path,text):
    match=re.search(r'Checkpoint\s+(\d+[A-B]?)',text[:1500],re.I)
    if match: return 'CP'+match.group(1)
    match=re.search(r'checkpoint(\d+)',str(path),re.I)
    if match: return 'CP'+match.group(1)
    return 'historical_pre_CP_or_unknown'

def scan():
    found={}; inventory=[]
    # Include ignored local source tables as well as all version-controlled text.
    paths=[]
    for p in ROOT.rglob('*'):
        if not p.is_file() or any(part in {'.git','.venv','references','src','tests'} for part in p.relative_to(ROOT).parts): continue
        if p.suffix.lower() not in {'.md','.ipynb','.py','.csv','.json','.bib'} or 'checkpoint17' in p.name: continue
        if p.stat().st_size>60_000_000: continue
        paths.append(p)
    for p in sorted(paths):
        try:
            if p.suffix=='.ipynb':
                nb=json.loads(p.read_text()); chunks=[(f'cell:{i}:{c.get("cell_type")}', ''.join(c.get('source',[]))) for i,c in enumerate(nb['cells'])]
            else: chunks=[('file',p.read_text(errors='replace'))]
        except Exception: continue
        inventory.append({'path':str(p.relative_to(ROOT)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
        for locator,text in chunks:
            cp=checkpoint(p,text); location=f'{p.relative_to(ROOT)}#{locator}'
            dois={clean_doi(x) for x in re.findall(r'10\.\d{4,9}/[^\s<>"\x27`|,\[\]\\]+',text)}
            urls=set(re.findall(r'https?://[^\s<>"\x27`|,\[\]\\]+',text))
            for doi in dois: found.setdefault('doi:'+doi,set()).add((location,cp))
            for url in urls:
                url=url.rstrip('.,;])}')
                if re.search(r'10\.\d{4,9}/',url): continue
                if 'materialsproject.org/materials/' in url:
                    found.setdefault('url:https://materialsproject.org',set()).add((location+'; original_record_url='+url,cp))
                else:
                    found.setdefault('url:'+url,set()).add((location,cp))
    for doi in SEEDS: found.setdefault('doi:'+clean_doi(doi),set()).add(('Checkpoint17 requested seed','CP17'))
    for url in SOFTWARE: found.setdefault('url:'+url,set()).add(('Checkpoint17 software use','CP17'))
    return found,inventory

def fetch_one(doi):
    try:
        request=urllib.request.Request('https://api.crossref.org/works/'+urllib.parse.quote(doi,safe=''),headers={'User-Agent':'SeniorDesignReferenceAudit/1.0'})
        with urllib.request.urlopen(request,timeout=18) as r: m=json.load(r)['message']
        return doi,{'provider':'Crossref','DOI':m.get('DOI'),'title':': '.join(m.get('title',[])+m.get('subtitle',[])),
            'authors':'; '.join(' '.join([x.get('given',''),x.get('family',x.get('name',''))]).strip() for x in m.get('author',[])),
            'year':m.get('published',m.get('issued',{})).get('date-parts',[[None]])[0][0],
            'journal':m.get('container-title',[m.get('publisher','')])[0] if m.get('container-title') else m.get('publisher',''),
            'type':m.get('type'),'volume':m.get('volume',''),'pages':m.get('page',m.get('article-number','')),
            'url':m.get('URL',''),'license':'; '.join(sorted({x['URL'] for x in m.get('license',[]) if 'URL' in x})), 'version':''}
    except Exception as e:
        error=type(e).__name__+': '+str(e)
    try:
        with urllib.request.urlopen('https://api.datacite.org/dois/'+urllib.parse.quote(doi,safe=''),timeout=18) as r: m=json.load(r)['data']['attributes']
        return doi,{'provider':'DataCite','DOI':m.get('doi'),'title':m.get('titles',[{}])[0].get('title',''),
            'authors':'; '.join(x.get('name','') for x in m.get('creators',[])), 'year':m.get('publicationYear'),
            'journal':m.get('publisher',''),'type':m.get('types',{}).get('resourceTypeGeneral',''),
            'volume':'','pages':'','url':m.get('url',''),'license':'; '.join(x.get('rightsUri',x.get('rights','')) for x in m.get('rightsList',[])), 'version':m.get('version','')}
    except Exception as e: return doi,{'provider':'unresolved','error':error+'; '+type(e).__name__+': '+str(e)}

def category(title,doi):
    if not title: return 'pending_verification'
    s=(title+' '+doi).lower()
    if any(x in s for x in ['xgboost','learning','validation','shap','regression','forest','prediction']): return 'G'
    if any(x in s for x in ['monte carlo','gillespie','mocassin']): return 'C'
    if any(x in s for x in ['frequency','transition state','elastic band','vineyard']): return 'B'
    if any(x in s for x in ['diffusion','mobility','einstein','onsager','correlation','haven']): return 'A'
    if any(x in s for x in ['dataset','database','materials project','figshare','sciencedb','litraj']): return 'E'
    if any(x in s for x in ['titration','impedance','gitt','pitt','measurement','experimental']): return 'F'
    return 'D'

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--fetch',action='store_true'); ap.add_argument('--import-seed-json',action='store_true'); args=ap.parse_args()
    found,inventory=scan(); OUT.mkdir(exist_ok=True)
    cache_path=OUT/'metadata_cache.json'; cache=json.loads(cache_path.read_text()) if cache_path.exists() else {}
    reviewed_path=OUT/'reviewed_publisher_metadata.json'
    if reviewed_path.exists(): cache.update(json.loads(reviewed_path.read_text()))
    if args.import_seed_json:
        for filename in ['vineyard','vdv2020','dembitskiy','koettgen_meta','gillespie_meta','xgboost_meta']:
            path=Path('/tmp/checkpoint17_'+filename+'.json')
            if not path.exists(): continue
            m=json.loads(path.read_text())['message']; doi=clean_doi(m['DOI'])
            cache[doi]={'provider':'Crossref','DOI':m['DOI'],'title':': '.join(m.get('title',[])+m.get('subtitle',[])),
                'authors':'; '.join(' '.join([a.get('given',''),a.get('family','')]).strip() for a in m.get('author',[])),
                'year':m.get('published',m.get('issued',{})).get('date-parts',[[None]])[0][0],
                'journal':m.get('container-title',[m.get('publisher','')])[0] if m.get('container-title') else m.get('publisher',''),
                'type':m.get('type'),'volume':m.get('volume',''),'pages':m.get('page',m.get('article-number','')),
                'url':m.get('URL',''),'license':'; '.join(sorted({x['URL'] for x in m.get('license',[]) if 'URL' in x})),'version':''}
        cache_path.write_text(json.dumps(cache,indent=2,sort_keys=True)+'\n')
    dois=[key[4:] for key in found if key.startswith('doi:')]
    if args.fetch:
        pending=[d for d in dois if d not in cache or cache[d].get('provider')=='unresolved']
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
            for doi,meta in executor.map(fetch_one,pending): cache[doi]=meta
        cache_path.write_text(json.dumps(cache,indent=2,sort_keys=True)+'\n')
    seedkeys={clean_doi(d):k for d,k in SEEDS.items()}; rows=[]; audit=[]; bib=[]
    for identifier,locations in sorted(found.items()):
        doi=identifier[4:] if identifier.startswith('doi:') else ''; url=identifier[4:] if not doi else ''
        m=cache.get(doi,{}); verified=m.get('provider') in {'Crossref','DataCite','Publisher reviewed'}
        citekey=seedkeys.get(doi,'ref_'+hashlib.sha256(identifier.encode()).hexdigest()[:12])
        cps=sorted({c for _,c in locations},key=lambda c: int(re.search(r'\d+',c).group()) if re.search(r'\d+',c) else 0)
        row=dict(citekey=citekey,doi=doi,title=m.get('title',SOFTWARE.get(url,('',''))[0]),authors=m.get('authors',''),
            year=m.get('year',''),journal_or_publisher=m.get('journal',''),reference_type=m.get('type','URL source'),
            category=category(m.get('title',''),doi) if doi else SOFTWARE.get(url,('','E'))[1],official_url=m.get('url',url or 'https://doi.org/'+doi),
            dataset_version=m.get('version',''),license=m.get('license',''),first_checkpoint_used=cps[0],
            all_checkpoint_locations='; '.join(sorted(p for p,_ in locations)),verification_status='verified_metadata' if verified else 'pending_verification',
            notes='metadata verification does not verify scientific claims' if verified else m.get('error','URL identity/metadata requires source-specific review'),
            volume=m.get('volume',''),page_or_article=m.get('pages',''),metadata_provider=m.get('provider','none'),citation_location_count=len(locations))
        rows.append(row)
        audit.append(dict(citekey=citekey,doi=doi,doi_resolution_status=m.get('provider','not_checked_URL_only'),
            metadata_completeness='complete core fields' if verified and all(row[k] for k in ['title','authors','year','journal_or_publisher']) else 'incomplete',
            duplicate_detection=f'{len(locations)} locations merged by normalized identifier',missing_metadata=';'.join(k for k in ['title','authors','year','journal_or_publisher','license','dataset_version'] if not row[k]),
            broken_link_status='not independently checked' if not doi else ('registered DOI' if verified else 'resolution_failed_or_pending'),
            unverified_claims='all historical claims require claim-specific review; see evidence matrix',required_corrections=row['notes']))
        if verified:
            def esc(s): return str(s).replace('&',r'\&').replace('_',r'\_').replace('{','').replace('}','')
            kind='article' if m.get('type')=='journal-article' else 'misc'
            fields={'title':row['title'],'author':row['authors'].replace('; ',' and '),'year':row['year'],'doi':doi,'url':row['official_url']}
            if kind=='article': fields.update(journal=row['journal_or_publisher'],volume=row['volume'],pages=row['page_or_article'])
            bib.append('@'+kind+'{'+citekey+',\n'+',\n'.join('  '+k+' = {'+esc(v)+'}' for k,v in fields.items() if v)+'\n}')
    pd.DataFrame(rows).to_csv(OUT/'references_master.csv',index=False)
    pd.DataFrame(audit).to_csv(OUT/'reference_audit.csv',index=False)
    (OUT/'references.bib').write_text('\n\n'.join(bib)+'\n')
    # Keep only identifiers from the corrected extraction. Discard generated
    # failed requests containing old CSV/Markdown delimiter artifacts.
    cache={k:v for k,v in cache.items() if k in set(dois)}
    cache_path.write_text(json.dumps(cache,indent=2,sort_keys=True)+'\n')
    (OUT/'scan_manifest.json').write_text(json.dumps({'scope':'all repository text, notebook source cells, local CSV/JSON; excludes environments, generated CP17, binary archives','files':inventory},indent=2)+'\n')
    print('References:',len(rows),'DOIs:',len(dois),'verified:',sum(r['verification_status']=='verified_metadata' for r in rows))

if __name__=='__main__': main()
