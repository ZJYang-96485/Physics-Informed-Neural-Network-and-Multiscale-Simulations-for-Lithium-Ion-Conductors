"""Controlled CP19 bibliography: inherited metadata plus small new DOI batches.

Default is offline rebuild. No bulk resend, dataset acquisition or overwriting
of prior reference files. Metadata verification and scientific evidence review
are separate fields. A failed lookup is retained and never silently retried.
"""
from __future__ import annotations
import argparse,html,json,re,sys,urllib.parse,urllib.request
from datetime import datetime,timezone
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';OUT=ROOT/'references/checkpoint19'
sys.path.insert(0,str(R))
from checkpoint19_preflight import verify,sha

# Key, DOI, expected title fragment, exact source reviewed, scope of evidence.
SOURCES=[
 ('Devi2025','10.1038/s41597-025-06196-x','literature-derived dataset','https://pmc.ncbi.nlm.nih.gov/articles/PMC12680656/','Data Records/Table1; source structure and DFT-label definitions; distributed619 vs published621 retained'),
 ('Devi2022','10.1038/s41524-022-00837-0','exchange-correlation','https://www.nature.com/articles/s41524-022-00837-0','Inherited CP18 protocol evidence; re-review required before any quantitative protocol-error claim'),
 ('Henkelman2000','10.1063/1.1329672','climbing image','https://doi.org/10.1063/1.1329672','NEB/saddle definition; inherited verified paper, no new NEB calculation'),
 ('Vineyard1957','10.1016/0022-3697(57)90059-8','frequency factors','https://doi.org/10.1016/0022-3697(57)90059-8','Activated-rate context only; barrier labels are not conductivity'),
 ('Jalem2012','10.1021/cm3000427','multivariate method-assisted','https://pubs.acs.org/doi/abs/10.1021/cm3000427','Publisher abstract: M-cation-associated octahedral/local distortion contributes to Li hopping-energy differences; not proof of causation in this dataset'),
 ('Jalem2015','10.1021/ci500752n','informatics-aided','https://pubs.acs.org/doi/abs/10.1021/ci500752n','Publisher abstract/identity reviewed; tavorite physical-descriptor context, not transferred model performance'),
 ('Baur1974','10.1107/S0567740874004560','geometry of polyhedral distortions','https://journals.iucr.org/paper?buy=yes&cnor=a11025','Publisher identity verified; full text inaccessible. Historical context only; no exact paper equation claimed reviewed'),
 ('Steinhardt1983','10.1103/PhysRevB.28.784','bond-orientational order','https://journals.aps.org/prb/abstract/10.1103/PhysRevB.28.784','Publisher abstract: angular invariants quantify cluster symmetry; implemented Q4 addition theorem independently checked, full paper body not claimed reviewed'),
 ('Ward2017','10.1103/PhysRevB.96.024104','voronoi tessellations','https://journals.aps.org/prb/abstract/10.1103/PhysRevB.96.024104','Publisher abstract: composition plus Voronoi structural attributes for formation-energy ML; migration-barrier utility remains our hypothesis'),
 ('Morgan2004','10.1149/1.1633511','li conductivity','https://doi.org/10.1149/1.1633511','Inherited CP18 primary olivine pathway Table; no barriers or structures transferred into the71-path cohort'),
 ('Nishimura2008','10.1038/nmat2251','experimental visualization','https://doi.org/10.1038/nmat2251','Inherited CP18 primary diffraction/olivine-channel evidence; experimental paths are not new training labels'),
 ('Lin2017','10.1039/C7TA04558A','comparison of the polymorphs','https://pubs.rsc.org/en/content/articlelanding/2017/ta/c7ta04558a','Publisher abstract: Li/Na kinetic differences track VOPO4 framework; source paper supplies dominant connected group'),
 ('Drozhzhin2019','10.1021/acs.chemmater.9b02124','superior electrode material','https://pubs.acs.org/doi/10.1021/acs.chemmater.9b02124','Inherited CP15 corrected source Sections3.1–3.2/Fig2; β-NaVP2O7 pair confirmed, individual upstream labels unresolved'),
 ('ChenGuestrin2016','10.1145/2939672.2939785','scalable tree boosting','https://www.kdd.org/kdd2016/papers/files/rfp0697-chenAemb.pdf','Primary methods Sections2–3; additive trees and regularized second-order objective'),
 ('Lundberg2020','10.1038/s42256-019-0138-9','from local explanations','https://www.nature.com/articles/s42256-019-0138-9','Publisher abstract/Figs1,4 descriptions: local tree attributions aggregated globally; no causal interpretation'),
 ('Roberts2017','10.1111/ecog.02881','cross-validation strategies','https://nsojournals.onlinelibrary.wiley.com/doi/full/10.1111/ecog.02881','Publisher blocking argument plus inherited CP18 review; dependent groups require blocked evaluation'),
 ('VarmaSimon2006','10.1186/1471-2105-7-91','bias in error estimation','https://bmcbioinformatics.biomedcentral.com/counter/pdf/10.1186/1471-2105-7-91','Primary abstract and CV results: all tuning belongs inside resampling; nested assessment avoids selection leakage'),
 ('Bates2024','10.1080/01621459.2023.2197686','cross-validation','https://doi.org/10.1080/01621459.2023.2197686','Inherited CP18 publisher abstract: correlated CV errors and uncertainty limitations; no project CI coverage guarantee'),
 ('Devi2026','10.1038/s41524-026-01972-8','leveraging transfer learning','https://arxiv.org/abs/2508.06436','Primary author preprint/related final DOI verified: path-specific representation on619 barriers; a different model/split/population, not a comparable performance benchmark'),
 ('Strobl2008','10.1186/1471-2105-9-307','conditional variable importance','https://bmcbioinformatics.biomedcentral.com/articles/10.1186/1471-2105-9-307','Primary methodological correlation/permutation issue; quantitative claims await full review'),
]
BATCHES={
 'structural_descriptors':['Jalem2012','Baur1974','Steinhardt1983','Ward2017'],
 'validation_and_modern_context':['Jalem2015','VarmaSimon2006','Lundberg2020','Devi2026'],
 'correlated_importance':['Strobl2008'],
 'framework_sources':['Lin2017','Drozhzhin2019'],
}

QUERIES=[
 ('Migration physics','lithium migration barrier local coordination polyhedral distortion geometric bottleneck descriptors machine learning cathode DFT','Jalem2012;Jalem2015','Broad discovery; exclude conductivity-only, target-TS-input and secondary summaries as direct model evidence'),
 ('Dataset/context','2025 migration barrier dataset 619 lithium sodium Devi local structural descriptors XGBoost','Devi2025;Devi2026','Source definition and current path-specific model context'),
 ('Physical descriptors','Nakayama migration barrier olivine 42 structural descriptors partial least squares 2012','Jalem2012','Follow primary publisher source, not the review performance number'),
 ('Physical descriptors','tavorite migration machine learning descriptors 2012','Jalem2015','Resolve actual publication to2015; no invented year'),
 ('Angular invariants','Steinhardt Nelson Ronchetti 1983 bond orientational order liquids glasses DOI','Steinhardt1983','Verify APS title/abstract; primary mathematical metric, not a cathode performance result'),
 ('Distortion','Robinson Gibbs Ribbe 1971 quadratic elongation quantitative measure distortion DOI','Baur1974','Distinguish quadratic elongation from our normalized radial absolute deviation; do not substitute definitions'),
 ('Distortion','Jalem 2012 olivine migration descriptors','Jalem2012','Primary ACS publication'),
 ('XGBoost','XGBoost scalable tree boosting system Chen Guestrin 2016 doi 10.1145 2939672','ChenGuestrin2016','Primary ACM/KDD paper'),
 ('Distortion','Jalem LiMXO4 2012; olivine partial least squares migration; local migration tavorite Jalem','Jalem2012;Jalem2015','Publisher-domain-constrained searches (ACS/Nature/ScienceDirect)'),
 ('Descriptor verification','10.1103/PhysRevB.28.784 site:aps.org','Steinhardt1983','Primary APS abstract, no full-text access claim'),
 ('Descriptor verification','10.1107/S0567740874004560','Baur1974','IUCr bibliographic identity; full text behind subscription'),
 ('Nested validation','Bias in error estimation when using cross-validation for model selection site:biomedcentral.com','VarmaSimon2006','Primary methodological article'),
 ('Tree explanations','From local explanations to global understanding with explainable AI for trees site:nature.com','Lundberg2020','Primary publisher abstract and figure descriptions'),
 ('Voronoi descriptors','Ward 2017 Voronoi 024104 site:aps.org','Ward2017','Formation-energy descriptor method; do not claim proven barrier improvement'),
 ('NEB','10.1063/1.1329672 Henkelman','Henkelman2000','Primary method context'),
 ('Dependence-aware validation','cross-validation ecog.02881 Roberts','Roberts2017','Primary blocking argument'),
 ('Framework scope','migration spinel barrier Van der Ven site:aps.org; Li spinel tetrahedral migration site:pubs.acs.org/doi/10.1021','', 'Screened spinel/phase-transformation papers for context; no new labels or unrelated phase-specific rate claims'),
 ('Current model context','Leveraging transfer learning for accurate estimation of ionic migration barriers in solids site:arxiv.org','Devi2026','Primary preprint; final journal DOI verified separately'),
 ('Framework chemistry','Comparison of the polymorphs of VOPO4 site:pubs.rsc.org','Lin2017','Directly relevant dominant primary-data paper'),
 ('Na provenance','2019 9b02124 sodium','Drozhzhin2019','Exclude ACS Omega/JOC suffix collisions; exact ACS Chem Mater DOI and title required'),
 ('Primary source access','Steinhardt 784 pdf site:physics.harvard.edu','Steinhardt1983','No author full text located; retain abstract-only scope'),
 ('Current publication verification','10.1038/s41524-026-01972-8 2026 Devi','Devi2026','PubMed links final2026 article and primary preprint'),
]


def normalize(doi):return doi.strip().lower()
def plain(text):return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]*>','',str(text)))).strip()


def inherited_metadata():
    result={}
    master=pd.read_csv(ROOT/'references/checkpoint18/reference_master_v18.csv').fillna('')
    for row in master.itertuples():
        if row.previous_metadata_status=='verified_metadata' or row.metadata_status_CP18=='metadata_verified':
            key=normalize(row.normalized_identifier)
            if not key.startswith('10.'):continue
            issued=(json.loads(row.published_print or '[]') or json.loads(row.published_online or '[]')
                    or json.loads(row.issued or '[]'))
            year=issued[0][0] if issued else (int(float(row.previous_year)) if str(row.previous_year) not in {'','nan'} else '')
            result[key]=dict(doi=key,title=plain(row.title),authors=row.authors,journal=row.journal_or_publisher,
                year=year,volume=str(row.volume).removesuffix('.0'),pages=str(row.pages),
                status='verified_metadata',verification_source='frozen CP18 master; no metadata resend',
                official_url='https://doi.org/'+key)
    return result


def fetch(batch):
    verify();selected=BATCHES[batch]
    if not 1<=len(selected)<=4 or len(set(selected))!=len(selected):raise ValueError('Batch must contain1–4 distinct prescribed records')
    OUT.mkdir(parents=True,exist_ok=True)
    cp=OUT/'metadata_cache.json';cache=json.loads(cp.read_text()) if cp.exists() else {}
    inherited=inherited_metadata();lookup={row[0]:row for row in SOURCES};logs=[]
    for key in selected:
        _,doi,fragment,url,evidence=lookup[key];norm=normalize(doi)
        if norm in inherited:
            logs.append(dict(key=key,doi=norm,action='inherited_verified_no_resend'));continue
        if norm in cache:
            logs.append(dict(key=key,doi=norm,action='cached_no_resend'));continue
        rec=dict(key=key,requested_doi=norm,checked_UTC=datetime.now(timezone.utc).isoformat(),status='pending_verification')
        endpoint='https://api.crossref.org/works/'+urllib.parse.quote(norm,safe='')
        try:
            request=urllib.request.Request(endpoint,headers={'User-Agent':'CP19SeniorDesign/1.0 (small validated DOI batches)'})
            with urllib.request.urlopen(request,timeout=18) as response:message=json.load(response)['message']
            title=plain(' '.join(message.get('title',[])+message.get('subtitle',[])))
            if normalize(message.get('DOI',''))!=norm or fragment.lower() not in title.lower():raise ValueError('DOI/title identity check failed')
            dates=message.get('published-print',message.get('published-online',message.get('issued',{}))).get('date-parts',[[]])[0]
            rec.update(doi=norm,title=title,authors='; '.join(' '.join([a.get('given',''),a.get('family','')]).strip() for a in message.get('author',[])),
                year=dates[0] if dates else '',journal='; '.join(message.get('container-title',[])),
                volume=message.get('volume',''),pages=message.get('page',message.get('article-number','')),
                official_url=message.get('URL','https://doi.org/'+norm),status='verified_metadata',
                verification_source='Crossref exact DOI and expected title fragment',raw_crossref=message)
        except Exception as error:rec['error']=type(error).__name__+': '+str(error)
        cache[norm]=rec;cp.write_text(json.dumps(cache,indent=2,allow_nan=False)+'\n')
        logs.append(dict(key=key,doi=norm,action='single_new_request',status=rec['status']))
        print(key,rec['status'],rec.get('title','')[:100],flush=True)
    (OUT/f'batch_{batch}.json').write_text(json.dumps(dict(batch=batch,explicit_keys=selected,results=logs),indent=2)+'\n')
    verify()


def rebuild():
    verify();OUT.mkdir(parents=True,exist_ok=True)
    inherited=inherited_metadata();cp=OUT/'metadata_cache.json';cache=json.loads(cp.read_text()) if cp.exists() else {}
    rows=[];evidence=[]
    for key,doi,fragment,url,location in SOURCES:
        meta=cache.get(normalize(doi),inherited.get(normalize(doi),{}))
        status=meta.get('status','pending_verification')
        title=plain(meta.get('title',''))
        if status=='verified_metadata' and fragment.lower() not in title.lower():status='pending_verification'
        rows.append(dict(citekey=key,doi=normalize(doi),title=title,authors=meta.get('authors',''),
            year=meta.get('year',''),journal=meta.get('journal',''),volume=meta.get('volume',''),pages=meta.get('pages',''),
            official_url=url,DOI_url='https://doi.org/'+doi,verification_status=status,
            verification_source=meta.get('verification_source','not_requested'),evidence_location=location,
            metadata_is_not_scientific_claim_verification=True))
        evidence.append(dict(citekey=key,doi=normalize(doi),exact_evidence_and_limit=location,
            source_review_url=url,notebook_sections='Highlights3,5,6,8,10,12,16;AppendixF,S,T',
            supports='descriptor hypothesis' if key in {'Jalem2012','Jalem2015','Baur1974','Steinhardt1983','Ward2017'} else 'methods/provenance/limits',
            verification_status=status,
            claim_limit='Abstract/identity only where stated; do not transfer published accuracy, conductivity labels or causal claims.'))
    rows.append(dict(citekey='CawleyTalbot2010',doi='',title='On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation',
        authors='Gavin C. Cawley; Nicola L. C. Talbot',year=2010,journal='Journal of Machine Learning Research',volume='11',pages='2079–2107',
        official_url='https://www.jmlr.org/papers/v11/cawley10a.html',DOI_url='',verification_status='verified_publisher_record',
        verification_source='Publisher article page and full primary PDF',evidence_location='Abstract; Section1 and model-selection/performance-evaluation discussion',metadata_is_not_scientific_claim_verification=True))
    evidence.append(dict(citekey='CawleyTalbot2010',doi='',exact_evidence_and_limit='Primary abstract/Section1: optimizing a noisy validation criterion can itself overfit; independent/nested assessment needed.',source_review_url='https://www.jmlr.org/papers/volume11/cawley10a/cawley10a.pdf',notebook_sections='Highlights10;AppendixJ,O,S,T',supports='selection leakage control',verification_status='verified_publisher_record',claim_limit='Does not guarantee small-sample generalization or CI coverage.'))
    master=pd.DataFrame(rows);ev=pd.DataFrame(evidence)
    log=pd.DataFrame([dict(search_date_local='2026-11-30',timezone='America/Chicago',topic=t,query=q,
        databases='Web search; primary publisher/author repository; Crossref metadata',selected_papers=keys,
        inclusion='Relevant primary method, source dataset or material-specific evidence; exact DOI/title required',
        exclusion='Unrelated title/DOI suffix matches; conductivity-only evidence for barrier claims; full-text claims from abstract-only sources',screening_decision=note)
        for t,q,keys,note in QUERIES])
    for path,frame in [(OUT/'reference_master.csv',master),(OUT/'reference_search_log.csv',log),
                       (OUT/'citation_evidence_matrix.csv',ev),(OUT/'reference_verification_audit.csv',master),
                       (ROOT/'references/checkpoint19_reference_search_log.csv',log),
                       (ROOT/'references/checkpoint19_reference_evidence_matrix.csv',ev),
                       (ROOT/'references/checkpoint19_reference_audit.csv',master)]:frame.to_csv(path,index=False)
    entries=[]
    for row in master.itertuples():
        if row.verification_status not in {'verified_metadata','verified_publisher_record'}:continue
        fields=dict(title=row.title,author=row.authors.replace('; ',' and '),year=str(row.year),journal=row.journal,
                    volume=row.volume,pages=row.pages,doi=row.doi,url=row.official_url)
        kind='article'
        if row.citekey=='ChenGuestrin2016':
            kind='inproceedings';fields['booktitle']=fields.pop('journal')
        entries.append('@'+kind+'{'+row.citekey+',\n'+',\n'.join('  '+k+' = {'+plain(v)+'}' for k,v in fields.items() if str(v))+'\n}\n')
    bib='\n'.join(entries)
    (OUT/'references.bib').write_text(bib);(ROOT/'references/checkpoint19_references.bib').write_text(bib)
    (OUT/'README.md').write_text('# Checkpoint 19 literature record\n\nPrimary-source searches inform specific physical hypotheses and validation decisions. Search queries and screening outcomes are in reference_search_log.csv; exact evidence scope is separate from DOI metadata verification. Abstract-only and inaccessible full-text cases are labeled. Prior Checkpoint18 records are read-only. New DOI requests use named batches of at most four and are never automatically resent.\n\nThe comparison model paper uses another data population and split; its reported accuracy is not a direct baseline for this61-path cathode task. The Baur source is bibliographic context only until its full-text equation is checked. Native XGBoost contribution output is documented at https://xgboost.readthedocs.io/en/stable/prediction.html (consulted3.4.2; installed3.4.1 API and additivity checked locally).\n')
    summary=dict(selected_records=len(master),verified_records=int(master.verification_status.isin(['verified_metadata','verified_publisher_record']).sum()),
        pending=master.loc[master.verification_status=='pending_verification','citekey'].tolist(),
        inherited_records=int(master.verification_source.str.contains('frozen CP18').sum()),
        search_log_rows=len(log),no_CP18_reference_changes=True,model_fit_calls=0,
        source_script_sha256=sha(Path(__file__)))
    (R/'checkpoint19_literature_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--fetch-batch',choices=list(BATCHES));args=parser.parse_args()
    if args.fetch_batch:fetch(args.fetch_batch)
    else:rebuild()
