"""Typed relationships and four separate validation contracts; no model fitting."""
from pathlib import Path
from collections import defaultdict
from itertools import combinations
import json,gzip,sys,time,hashlib
import numpy as np
import pandas as pd
from pymatgen.core import Structure
from pymatgen.analysis.structure_matcher import StructureMatcher,SpeciesComparator
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2];sys.path[:0]=[str(ROOT),str(OUT)]
from preflight import initialize,verify,log,A,SOURCE,sha
from src.models.checkpoint19_geometry import as_structure

def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def geometry_signature(s):
    f=np.mod(s.frac_coords,1.);f=np.round(f,8);f[f==1.]=0.
    sites=sorted((x.specie.symbol,*map(float,xyz)) for x,xyz in zip(s,f))
    return digest(dict(lattice=np.round(s.lattice.matrix,8).tolist(),sites=sites))
class Union:
    def __init__(self,nodes):self.p={x:x for x in nodes}
    def find(self,x):
        while self.p[x]!=x:self.p[x]=self.p[self.p[x]];x=self.p[x]
        return x
    def join(self,a,b):
        a,b=self.find(a),self.find(b)
        if a!=b:self.p[max(a,b)]=min(a,b)
    def labels(self,prefix):
        keys=sorted({self.find(x) for x in self.p});names={x:f'{prefix}{i+1:04d}' for i,x in enumerate(keys)}
        return {x:names[self.find(x)] for x in self.p}

def main():
    initialize();began=time.monotonic();folder=OUT/'Validation';folder.mkdir(exist_ok=True)
    if (folder/'leakage_tests.json').exists():raise FileExistsError('Preserve completed typed validation; create a new version')
    raw=json.loads(SOURCE.read_text());roster=pd.read_csv(A/'Checkpoint20A_XGB_Source_Audit_619.csv').fillna('')
    old=roster.set_index('source_record_id');entries={};records=[]
    for item in raw:
        sid=f"Devi2025:{item['jid']}";meta=old.loc[sid]
        a,b=as_structure(item['structure_ini']),as_structure(item['structure_fin'])
        entries[sid]=(a,b)
        records.append(dict(source_record_id=sid,source='original619',mobile_ion=meta.mobile_ion,
          source_paper=meta.normalized_source_paper,CP19_connected_group=meta.CP19_connected_group,
          composition_key=meta.host_composition_key or meta.full_composition_key,
          full_composition_key=meta.full_composition_key,host_composition_key=meta.host_composition_key,
          conservative_component=meta.global_connected_group,initial_signature=geometry_signature(a),final_signature=geometry_signature(b)))
    new=json.loads(gzip.decompress((A/'sources/fpdeerr_ion_migration_neb_reference.json.gz').read_bytes()))
    newmeta=pd.read_csv(A/'Checkpoint20A_XGB_FPDeErr_DFT154.csv').set_index('pathway_key')
    for key in new['common_pathway_keys']:
        item=new['pathways'][key];sid='FPDeErr2026:'+key
        a=Structure.from_dict(item['full_fp_neb_input']['source_start_endpoint_structure']);b=Structure.from_dict(item['full_fp_neb_input']['source_end_endpoint_structure']);entries[sid]=(a,b)
        ion=newmeta.loc[key,'mobile_ion'];host=a.copy();host.remove_species([ion])
        records.append(dict(source_record_id=sid,source='new154_quarantined',mobile_ion=ion,source_paper='FPDeErr2026',CP19_connected_group='',
          composition_key=host.composition.fractional_composition.alphabetical_formula,
          full_composition_key=a.composition.fractional_composition.alphabetical_formula,
          host_composition_key=host.composition.fractional_composition.alphabetical_formula,
          conservative_component='quarantined_not_in_CP20A_graph',initial_signature=geometry_signature(a),final_signature=geometry_signature(b)))
    frame=pd.DataFrame(records);nodes=list(frame.source_record_id)
    endpoint=Union(nodes);correspondence=Union(nodes);framework=Union(nodes);edges=[]
    def edge(a,b,kind,evidence,confidence='verified',hard=False,chemical=False,group=False):
        edges.append(dict(source_record_A=a,source_record_B=b,relationship_type=kind,evidence=evidence,
          confidence=confidence,potential_leakage=hard,chemical_similarity_only=chemical,
          hard_exclusion=hard,validation_grouping=group))
    for sid in nodes:
        edge(sid,sid,'exact_source_record_identity','Stable source namespace and source-specific record ID',hard=True)
        edge(sid,sid,'exact_migration_path_identity','Source-record path identifier only; cross-record path correspondence unverified',hard=True)
    for column,kind in [('initial_signature','exact_initial_endpoint_structure'),('final_signature','exact_final_endpoint_structure'),('source_paper','same_source_paper'),('host_composition_key','same_normalized_host_composition'),('full_composition_key','same_full_composition'),('CP19_connected_group','existing_CP19_connected_group')]:
        for value,part in frame.groupby(column):
            if not value:continue
            ids=list(part.source_record_id)
            for sid in ids[1:]:
                hard='endpoint_structure' in kind
                edge(ids[0],sid,kind,f'{column}={value}',hard=hard,chemical='composition' in kind,group=True,
                  confidence='chemical similarity only' if 'composition' in kind else 'historical grouping, not identity' if column=='CP19_connected_group' else 'verified')
                if hard:endpoint.join(ids[0],sid)
    signatures=defaultdict(list)
    for row in frame.itertuples():
        signatures[row.initial_signature].append(row.source_record_id);signatures[row.final_signature].append(row.source_record_id)
    for signature,ids in signatures.items():
        ids=sorted(set(ids))
        for sid in ids[1:]:
            endpoint.join(ids[0],sid)
            edge(ids[0],sid,'exact_cross_endpoint_structure',f'Canonical numerical geometry fingerprint {signature}; 8 decimals',hard=True,group=True)
    # Geometric correspondence is separate from exact fingerprints and composition.
    matcher=StructureMatcher(ltol=.05,stol=.10,angle_tol=3,primitive_cell=True,scale=False,attempt_supercell=False,comparator=SpeciesComparator())
    unique_endpoints={};endpoint_owners=defaultdict(set)
    for sid,(a,b) in entries.items():
        for s in [a,b]:
            signature=geometry_signature(s);unique_endpoints.setdefault(signature,s);endpoint_owners[signature].add(sid)
    buckets=defaultdict(list)
    for signature,s in unique_endpoints.items():buckets[s.composition.fractional_composition.alphabetical_formula].append(signature)
    structure_checks=0;structure_matches=0
    for bucket in buckets.values():
        for sa,sb in combinations(bucket,2):
            a,b=unique_endpoints[sa],unique_endpoints[sb]
            if not .90<(a.volume/len(a))/(b.volume/len(b))<1.10:continue
            structure_checks+=1
            if matcher.fit(a,b):
                structure_matches+=1
                for ia in endpoint_owners[sa]:
                    for ib in endpoint_owners[sb]:
                        if ia==ib:continue
                        correspondence.join(ia,ib)
                        edge(ia,ib,'verified_structural_correspondence','Full endpoint StructureMatcher ltol=.05,stol=.10,angle_tol=3deg,primitive=True,scale=False; correspondence under tolerances, not path identity',hard=True,group=True)
    for ids in signatures.values():
        for sid in ids[1:]:correspondence.join(ids[0],sid)
    print('Verified full-endpoint correspondence checks:',structure_checks,'matches:',structure_matches,flush=True)
    # Host-framework evidence is based on actual atomic coordinates, not formulas.
    hosts={};host_owners=defaultdict(list);host_by_comp=defaultdict(list)
    for row in frame.itertuples():
        if not row.mobile_ion:continue
        host=entries[row.source_record_id][0].copy();host.remove_species([row.mobile_ion])
        if not len(host):continue
        signature=geometry_signature(host)
        if signature not in hosts:
            hosts[signature]=host;host_by_comp[host.composition.fractional_composition.alphabetical_formula].append(signature)
        host_owners[signature].append(row.source_record_id)
    for signature,ids in host_owners.items():
        for sid in ids[1:]:framework.join(ids[0],sid);edge(ids[0],sid,'verified_material_framework_identity','Identical canonical host atomic geometry after removal of explicit mobile species',hard=False,group=True)
    host_checks=0;host_matches=0
    for bucket in host_by_comp.values():
        for sa,sb in combinations(bucket,2):
            a,b=hosts[sa],hosts[sb]
            if not .90<(a.volume/len(a))/(b.volume/len(b))<1.10:continue
            host_checks+=1
            if matcher.fit(a,b):
                host_matches+=1;ia,ib=host_owners[sa][0],host_owners[sb][0]
                framework.join(ia,ib)
                edge(ia,ib,'verified_material_framework_identity','Host-coordinate StructureMatcher under declared tight tolerances; group means closure of evidenced correspondences, not an ICSD phase claim',group=True)
    ep=endpoint.labels('EP');sc=correspondence.labels('SC');fw=framework.labels('FW')
    eligible_framework=set(sid for ids in host_owners.values() for sid in ids)
    frame['path_identity_group']=['PATH:'+x for x in nodes]
    frame['endpoint_structure_group']=frame.source_record_id.map(ep)
    frame['verified_structure_group']=frame.source_record_id.map(sc)
    frame['verified_framework_group']=[fw[x] if x in eligible_framework else '' for x in nodes]
    frame['source_paper_group']=frame.source_paper.map(lambda x:'PAPER:'+digest(x)[:16] if x else '')
    frame['source_paper_evidence_status']=frame.source_paper.map(lambda x:'source metadata available' if x else 'unresolved source marker; no paper group inferred')
    frame['composition_family_group']=frame.composition_key.map(lambda x:'COMP:'+digest(x)[:16])
    frame['framework_evidence_status']=['coordinate correspondence at declared tolerance' if x in eligible_framework else 'unavailable: mobile species not independently established' for x in nodes]
    audit=frame[['source_record_id','mobile_ion','verified_framework_group','framework_evidence_status','host_composition_key']].copy()
    audit['interpretation']='No formula-only framework identity; no migration-path identity inferred. Coordinate correspondence groups are validation blocks, not counted crystal phases.'
    pd.DataFrame(edges).drop_duplicates().to_csv(folder/'relationship_edges.csv',index=False)
    frame.to_csv(folder/'group_assignments.csv',index=False);audit.to_csv(folder/'01_Framework_Identity_Audit.csv',index=False)
    # Exact category aliases requested in Part1 point to the same generated bytes.
    import shutil
    shutil.copyfile(folder/'relationship_edges.csv',folder/'01_Relationship_Edge_Registry.csv')
    cathode=pd.read_csv(A/'Checkpoint20A_XGB_Endpoint_Features_71.csv');cathode=cathode[cathode.population_B_confirmed_cathode].copy()
    cathode=cathode.merge(frame.drop(columns=['mobile_ion','source']),on='source_record_id',validate='one_to_one',suffixes=('','_relationship'))
    cathode.to_csv(folder/'cathode_modeling_table.csv',index=False)
    from sklearn.model_selection import GroupKFold
    splits=[];tests=[]
    fields={'A_historical':'connected_group','B_source_paper':'source_paper_group','C_framework':'verified_framework_group','D_conservative':'conservative_component'}
    def make(protocol,validation,split,train,test,field):
        # All protocols protect exact input and verified whole-structure overlap.
        original=len(train)
        for key in ['path_identity_group','endpoint_structure_group','verified_structure_group']:
            train=train[~train[key].isin(test[key])]
        if protocol=='B_source_paper':train=train[~train.source_paper_group.isin(test.source_paper_group)]
        if protocol=='C_framework':train=train[~train.verified_framework_group.isin(test.verified_framework_group)]
        ok=not any(set(train[k])&set(test[k]) for k in ['path_identity_group','endpoint_structure_group','verified_structure_group',field])
        tests.append(dict(protocol=protocol,validation=validation,split_id=split,no_prohibited_overlap=ok,source_paper_protected=protocol=='B_source_paper',framework_protected=protocol=='C_framework'))
        splits.append(dict(protocol=protocol,validation=validation,split_id=split,grouping_field=field,
          train_ids=';'.join(train.source_record_id),test_ids=';'.join(test.source_record_id),
          train_groups=';'.join(sorted(train[field].unique())),test_groups=';'.join(sorted(test[field].unique())),
          n_train=len(train),n_test=len(test),n_train_groups=train[field].nunique(),n_test_groups=test[field].nunique(),
          original_training_count=original,identity_purge_count=original-len(train),inner_folds=3,
          nested_selection_eligible=bool(train[field].nunique()>=3),historical_training_unchanged=original==len(train)))
    for protocol,field in fields.items():
        if cathode[field].eq('').any():continue
        groups=cathode[field];n=groups.nunique()
        if protocol=='A_historical':
            for fold in [1,2,3]:make(protocol,'threefold','fold_'+str(fold),cathode[cathode.cp4_threefold_fold!=fold],cathode[cathode.cp4_threefold_fold==fold],field)
        elif protocol!='D_conservative' and n>=3:
            for i,(a,b) in enumerate(GroupKFold(3).split(cathode,groups=groups),1):make(protocol,'threefold','fold_'+str(i),cathode.iloc[a],cathode.iloc[b],field)
        for group in sorted(groups.unique()):make(protocol,'LOGO','leave_'+group,cathode[groups!=group],cathode[groups==group],field)
    split_frame=pd.DataFrame(splits);split_frame.to_csv(folder/'split_manifest.csv',index=False);shutil.copyfile(folder/'split_manifest.csv',folder/'01_Validation_Split_Manifest.csv')
    if not all(t['no_prohibited_overlap'] for t in tests):raise RuntimeError('Validation leakage detected')
    result=dict(status='passed',splits=len(splits),protected_split_checks=tests,
      protocols=split_frame.groupby('protocol').agg(splits=('split_id','size'),minimum_training_groups=('n_train_groups','min')).reset_index().to_dict('records'),
      exact_path_overlap=0,prohibited_endpoint_overlap=0,framework_claim='Host-coordinate correspondence under fixed tolerances, not composition-derived phase identity.',
      verified_cross_record_path_identity='none established; source record identities protected',
      composition_edges_trigger_hard_purge=False,broad_transfer_gate='typed hard exclusions available; new154 still quarantined')
    (folder/'leakage_tests.json').write_text(json.dumps(result,indent=2)+'\n');shutil.copyfile(folder/'leakage_tests.json',folder/'01_Validation_Leakage_Tests.json')
    methodology=f'''# Typed grouping and validation\n\nEach relationship type is recorded independently. Identity/structure correspondence, source paper, host/full composition and historical CP19 membership are distinct concepts. Sparse spanning edges represent equivalence classes; all class members are protected even when not listed pairwise.\n\nExact numerical geometry uses an 8-decimal lattice/fractional coordinate fingerprint, sorted species/sites and modulo-one images. Full-structure and host-structure correspondence uses StructureMatcher ltol0.05, stol0.10, angle3°, primitive normalization, no volume scaling. Matched-host components are closures of coordinate evidence, not lists of verified crystallographic phases; pairwise tolerance relations need not be transitive identities. Unknown mobile species remain framework-unavailable. No endpoint pair alone establishes an actual NEB path duplicate.\n\nOriginal619 and quarantined154 are audited; only the61 confirmed cathode records enter these split manifests. A preserves CP19 test splits; its identity purge count is explicit, and any changed training pool prevents a claim of exact historical reproduction. B protects whole papers. C protects host-coordinate framework correspondence. D retains the old composition/paper-transitive components only as conservative sensitivity and uses LOGO so at least three training blocks remain. Four cathode-containing conservative components are not four verified frameworks.\n\nComposition-only edges never trigger primary hard exclusions and never establish structure/path identity. Broad transfer must protect held-out record/path identities, exact/verified endpoint matches and paper matches for source-held-out evaluation. Whole composition/global purges are separate sensitivities. All inner preprocessing/weighting/selection will use only each permitted training partition.\n\nFull endpoint comparisons: {structure_checks}; matches: {structure_matches}. Host comparisons: {host_checks}; matches: {host_matches}. Elapsed: {time.monotonic()-began:.1f}s.\n'''
    (folder/'01_Grouping_Methodology.md').write_text(methodology)
    log('typed_validation_complete',command=' '.join(sys.argv),elapsed_seconds=time.monotonic()-began,
      edges=len(edges),groups={field:int(cathode[field].nunique()) for field in fields.values()},splits=len(splits));verify();print(json.dumps({k:v for k,v in result.items() if k!='protected_split_checks'},indent=2))

if __name__=='__main__':main()
