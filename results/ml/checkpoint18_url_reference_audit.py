"""Classify literal reference URL roles without opening administrative links.

Repository files, metadata, API navigation and operations are not independent
publications. This audit preserves every raw string; it does not establish a
dataset's scientific content or collapse versions into one physical specimen.
"""
import json,re,sys
from pathlib import Path
from urllib.parse import urlsplit,unquote
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';OUT=ROOT/'references/checkpoint18';sys.path.insert(0,str(R))
from checkpoint18_preflight import verify


def classify_url(raw):
    parsed=urlsplit(raw);domain=parsed.netloc.lower();path=parsed.path;lower=path.lower()
    result=dict(identifier_class='URL_resource_type_pending',canonical_container=raw,
        literal_URL_role='unclassified locator',classification_basis='literal domain/path, not fetched content',
        bibliographic_or_scientific_content_verified=False)
    def finish(kind,role,container=None):
        result.update(identifier_class=kind,literal_URL_role=role)
        if container:result['canonical_container']=container
        return result
    if domain=='zenodo.org':
        image=re.match(r'^/api/iiif/record:(\d+)(.*)$',path)
        if image:
            record,tail=image.groups();result['repository_record_ID']=record
            return finish('repository_image_preview_or_manifest_URL',
                'IIIF thumbnail/image-service derivative or image manifest; not a separate dataset/publication',
                'https://zenodo.org/records/'+record)
        match=re.match(r'^/(?:api/)?records/(\d+)(.*)$',path)
        if match:
            record,tail=match.groups();container='https://zenodo.org/records/'+record
            result['repository_record_ID']=record
            if not tail or tail in ['/latest','/versions/latest']:
                return finish('dataset_repository_record_URL','record or latest-version locator; resource type still needs metadata',container)
            if tail.startswith('/files/'):
                filename=unquote(tail[len('/files/'):]).removesuffix('/content')
                result['referenced_filename']=filename
                if 'ro-crate-metadata' in filename or 'ro-crate-preview' in filename:
                    return finish('repository_metadata_file_URL','RO-Crate metadata or preview; not a publication or data observation',container)
                if re.search(r'\.(png|svg|pdf)$',filename,re.I):
                    return finish('dataset_figure_file_URL','figure contained in a dataset; PDF suffix is not evidence of an article',container)
                if filename.lower().endswith('.flow'):
                    return finish('dataset_workflow_file_URL','plotting/processing workflow within a record',container)
                return finish('dataset_data_file_URL','file within a repository record; no content downloaded here',container)
            administrative=('access','draft','file-modification','quota-increase','request-deletion','requests','communities')
            if any(tail.startswith('/'+prefix) for prefix in administrative):
                return finish('repository_administrative_endpoint_URL','API operation/access/draft/community locator; NOT a citable independent source',container)
            return finish('repository_navigation_or_listing_URL','files/versions/media listing, not an independent source',container)
        if path.startswith('/uploads/'):
            return finish('repository_deposition_interface_URL','deposit user interface, not a published record')
    if domain.endswith('figshare.com'):
        if '/account/' in lower:return finish('repository_account_endpoint_URL','account-scoped API/UI locator; not used or opened')
        if '/articles/' in lower:return finish('dataset_repository_record_URL','public Figshare dataset/metadata record')
        if '/files/' in lower:return finish('dataset_data_file_URL','direct Figshare file locator')
    if domain=='github.com':
        parts=path.strip('/').split('/');repo='/'.join(parts[:2]).lower();container='https://github.com/'+'/'.join(parts[:2])
        if len(parts)>2 and (lower.endswith('.py') or lower.endswith('.ipynb')):
            return finish('software_source_file_URL','source code or executable notebook',container)
        if lower.endswith('/readme.md'):return finish('repository_documentation_URL','repository README',container)
        if repo in ['sai-mat-group/migration-barrier-dataset','shonyeajin/ionical_conductivity_database']:
            return finish('dataset_repository_URL','known dataset repository, not an article',container)
        if repo in ['airi-institute/litraj','nrc-mila/obelix']:
            return finish('dataset_and_software_repository_URL','combined dataset/tools repository',container)
        return finish('software_repository_URL','software repository')
    if domain=='raw.githubusercontent.com':
        parts=path.strip('/').split('/')
        if len(parts)<4:return finish('invalid_or_incomplete_resource_URL','truncated raw-file path; preserve without treating as source data')
        return finish('dataset_data_file_URL' if lower.endswith(('.json','.csv','.xlsx')) else 'repository_raw_file_URL','literal raw repository file')
    if domain=='doi.org' and path in ['','/']:
        return finish('invalid_or_incomplete_resource_URL','DOI resolver root without an identifier')
    if domain=='creativecommons.org':return finish('license_document_URL','license text; not a scientific publication')
    if domain in ['schema.org','w3id.org'] or 'datacite-metadata-schema' in domain:
        return finish('metadata_schema_URL','schema or metadata-vocabulary definition')
    if domain=='app.dimensions.ai' and '/grant/' in path:return finish('grant_record_URL','funding record, not a scientific publication')
    if domain=='huggingface.co' and '/datasets/' in lower:return finish('dataset_repository_URL','Hugging Face dataset repository')
    if 'kadi' in domain:
        match=re.search(r'/records/(\d+)',path)
        return finish('dataset_repository_record_URL' if match else 'data_repository_frontend_URL',
            'Kadi record/description locator' if match else 'data repository landing page',
            'https://'+domain+'/records/'+match.group(1) if match else None)
    if domain=='data.caltech.edu':
        match=re.search('/records/([^/]+)',path);container='https://data.caltech.edu/records/'+match.group(1) if match else None
        return finish('dataset_data_file_URL' if '/files/' in path else 'dataset_repository_record_URL','Caltech data record or contained file',container)
    if domain=='bs3u.obs.ru-moscow-1.hc.sbercloud.ru' and lower.endswith('.zip'):
        return finish('dataset_archive_URL','LiTraj scientific source archive')
    if domain=='www.nature.com' and '/articles/' in path:
        container='https://'+domain+path.removesuffix('.pdf')
        return finish('scientific_publication_URL','publisher article or article PDF locator; content verification is separate',container)
    if domain=='pmc.ncbi.nlm.nih.gov':return finish('publication_repository_record_URL','PMC article locator; exact identity verification remains separate')
    if domain=='chemrxiv.org':return finish('scientific_preprint_URL','preprint file/record, not automatically peer reviewed')
    if domain=='authors.library.caltech.edu':return finish('scholarly_repository_record_URL','institutional scholarly record; bibliographic type not inferred')
    if domain=='perssongroup.lbl.gov' and '/papers/' in path:return finish('scientific_publication_file_URL','author-hosted paper file; exact identity separately reviewed')
    if '/suppdata/' in lower:return finish('supplementary_material_URL','publisher supplementary file')
    if domain=='matsci.org':return finish('scientific_forum_URL','community discussion, not a peer-reviewed article')
    if domain in ['materialsproject.org','www.materialsproject.org']:
        return finish('scientific_database_frontend_URL','MP database/application landing page, not a publication')
    documentation_domains=['docs.materialsproject.org','materialsproject.github.io','jupyter.org','matplotlib.org','numpy.org',
        'pandas.pydata.org','pymatgen.org','scikit-learn.org','scipy.org','shap.readthedocs.io','wiki.fysik.dtu.dk','xgboost.readthedocs.io']
    if domain in documentation_domains:return finish('software_or_methodology_documentation_URL','official documentation/reference page')
    return result


def audit_urls(master):
    rows=[]
    for row in master.fillna('').to_dict('records'):
        if row['doi']:continue
        raw=row['official_url']
        rows.append(dict(original_CP17_citekey=row['citekey'],raw_identifier=raw,**classify_url(raw)))
    table=pd.DataFrame(rows);table.to_csv(OUT/'url_resource_audit.csv',index=False)
    return table


def main():
    verify();OUT.mkdir(parents=True,exist_ok=True)
    table=audit_urls(pd.read_csv(ROOT/'references/references_master.csv'))
    summary=dict(raw_URL_identifiers=len(table),literal_resource_role_counts=table.identifier_class.value_counts().to_dict(),
        Zenodo_record_containers=int(table.get('repository_record_ID',pd.Series(dtype=str)).nunique()),
        administrative_URLs_are_not_publications=True,administrative_endpoints_opened_or_invoked=False,
        original_strings_preserved=True,scientific_content_verification_established_by_URL_parsing=False)
    (OUT/'url_resource_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
