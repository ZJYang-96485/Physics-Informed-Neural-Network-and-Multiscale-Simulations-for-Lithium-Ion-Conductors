"""Offline provenance relationships: versions, parts, workflows and software.

Uses already cached DataCite metadata and frozen Zenodo record metadata only.
No metadata resend, scientific dataset acquisition, or administrative request.
"""
import json,sys
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';OUT=ROOT/'references/checkpoint18'
sys.path.insert(0,str(R));from checkpoint18_preflight import verify
from checkpoint18_reference_preparation import normalize


def main():
    verify();cache=json.loads((OUT/'datacite_metadata_cache.json').read_text());rows=[]
    for doi,metadata in cache.items():
        for relation in metadata.get('related_identifiers',[]):
            rows.append(dict(source_identifier=normalize(doi),relation=relation['relationType'],
                target_identifier=normalize(relation['relatedIdentifier']),
                target_identifier_type=relation['relatedIdentifierType'],
                target_resource_type=relation.get('resourceTypeGeneral',''),
                evidence_file='references/checkpoint18/datacite_metadata_cache.json',
                evidence_scope='registered relationship, not independent physical specimen or label proof'))
    for path in sorted((ROOT/'data/raw/experimental_cathode_transport').glob('zenodo_*_record_metadata.json')):
        record=json.loads(path.read_text());doi=record.get('doi');concept=record.get('conceptdoi')
        if doi and concept:
            rows.append(dict(source_identifier=normalize(doi),relation='IsVersionOf',
                target_identifier=normalize(concept),target_identifier_type='DOI',target_resource_type='Dataset',
                evidence_file=str(path.relative_to(ROOT)),
                evidence_scope='literal frozen record doi/conceptdoi fields; no new request'))
        for relation in record.get('metadata',{}).get('related_identifiers',[]):
            value=relation.get('identifier','')
            if value:
                rows.append(dict(source_identifier=normalize(doi),relation=relation.get('relation',''),
                    target_identifier=normalize(value),target_identifier_type=relation.get('scheme',''),
                    target_resource_type=relation.get('resource_type',''),evidence_file=str(path.relative_to(ROOT)),
                    evidence_scope='literal frozen record related_identifiers; original relation spelling preserved'))
    table=pd.DataFrame(rows).drop_duplicates()
    table.to_csv(OUT/'reference_relationships_v18.csv',index=False)
    parent={}
    def find(x):
        parent.setdefault(x,x)
        if parent[x]!=x:parent[x]=find(parent[x])
        return parent[x]
    def union(a,b):
        a,b=find(a),find(b)
        if a!=b:parent[max(a,b)]=min(a,b)
    same={'isversionof','hasversion','isidenticalto'}
    for row in table.itertuples(index=False):
        if row.relation.lower() in same:union(row.source_identifier,row.target_identifier)
    groups=pd.DataFrame([dict(identifier=key,resource_version_component=find(key),
        grouping_basis='explicit version/identity relation only; no union across parts, workflow continuations or supplements') for key in sorted(parent)])
    groups.to_csv(OUT/'resource_version_components_v18.csv',index=False)
    summary=dict(relationship_rows=len(table),unique_source_identifiers=int(table.source_identifier.nunique()),
        relation_counts=table.relation.value_counts().to_dict(),
        explicit_version_identity_components=int(groups.resource_version_component.nunique()),
        scientific_data_files_downloaded=0,administrative_endpoints_invoked=0,metadata_requests_sent=0,
        caveat='Resource versions, figure files, inverse-model workflows and software are not additional independent material observations.',
        completeness='Only already cached relationships retained; absent relatedIdentifier metadata is not evidence of independence.')
    (OUT/'reference_relationship_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    verify();print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
