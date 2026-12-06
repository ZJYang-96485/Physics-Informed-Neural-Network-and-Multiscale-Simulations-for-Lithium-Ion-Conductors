"""Source-aware, content-based overlap; IDs alone are explicitly insufficient."""
import re
from collections import defaultdict
import numpy as np,pandas as pd
from pymatgen.core import Composition
from common import *
def canonical(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def content(r):return {k:v for k,v in r.items() if k not in ['jid','calc_metadata']}
def formula(r):
    try:return Composition(r['formula']).fractional_composition.alphabetical_formula
    except Exception:return None
def sf(s):
    return canonical(dict(lattice=np.round(s['lattice_mat'],8).tolist(),coords=np.round(s['coords'],8).tolist(),elements=s['elements'],cartesian=s.get('cartesian',False)))
def run():
    local=js(ROOT/'results/ml/Checkpoint20A/XGBoost/sources/devi2025_original_619.json');git=js(OUT/'data/external/literature_dataset.json');zen=js(OUT/'data/external/zenodo_with_metadata.json');bycontent={canonical(content(v)):v for v in local};byid={str(v['jid']):v for v in local};byformula=defaultdict(list);bystruct=defaultdict(list)
    for v in local:byformula[formula(v)].append(v);bystruct[(sf(v['structure_ini']),sf(v['structure_fin']))].append(v)
    rows=[]
    for source,values in [('GitHub',git),('Zenodo',zen)]:
        for r in values:
            h=canonical(content(r));exact=bycontent.get(h);struct=bystruct.get((sf(r['structure_ini']),sf(r['structure_fin'])),[]);comp=byformula[formula(r)];pub=[v for v in local if v['bibtex'].strip()==r['bibtex'].strip() and v['bibtex'].strip()!='SELF'];status='EXACT_OVERLAP' if exact else 'NEAR_DUPLICATE' if struct else 'RELATED_STRUCTURE' if comp else 'SHARED_PUBLICATION' if pub else 'UNRESOLVED'
            # A new ID/source is not proof of independent physics or direction-qualified labels.
            mid=r.get('calc_metadata');detail=mid if isinstance(mid,dict) else {};newid=byid.get(str(r['jid']));idcollision=newid is not None and canonical(content(newid))!=h
            rows.append(dict(source=source,source_jid=r['jid'],matched_local_jid=exact['jid'] if exact else None,classification=status,content_sha256=h,initial_structure_sha256=sf(r['structure_ini']),final_structure_sha256=sf(r['structure_fin']),formula=r['formula'],system=r['sys_name'],space_group=r['space_group'],target_eV=r['target'],target_definition='literature reported DFT-NEB migration barrier; record-specific forward/reverse convention unresolved',publication=r['bibtex'],XC=r['XC'],metadata_present=isinstance(mid,dict),NEB_convergence_text=detail.get('NEB_CONVERGENCE'),same_numeric_id_different_content=idcollision,strict_directional_eligible=False,profile_range_eligible=False,reason='Existing local record' if exact else 'Requires original-paper direction, path and protocol verification; not admitted'))
    q=pd.DataFrame(rows);q.to_csv(OUT/'external_overlap_audit.csv',index=False)
    # Metadata is evidence about the compiler's record, not independent verification of the cited paper.
    enriched=[]
    for r in zen:
        detail=r.get('calc_metadata');detail=detail if isinstance(detail,dict) else {};enriched.append(dict(source_jid=r['jid'],system=r['sys_name'],**detail))
    pd.DataFrame(enriched).to_csv(OUT/'external_calculation_metadata_registry.csv',index=False)
    notexact=q[(q.source=='Zenodo')&(q.classification!='EXACT_OVERLAP')];notexact.to_csv(OUT/'external_nonexact_records.csv',index=False)
    previous=OUT.parent/'22E_External_DFT_Validation';old=pd.read_csv(previous/'pathway_admission_registry.csv');old.to_csv(OUT/'earlier_external154_admission_snapshot.csv',index=False)
    result=dict(GitHub_records=len(git),Zenodo_records=len(zen),overlap_counts=q.groupby(['source','classification']).size().astype(int).to_dict(),Zenodo_numeric_ID_collisions=int(q.query("source=='Zenodo'").same_numeric_id_different_content.sum()),independent_profile_range_records=0,strict_directional_records_admitted=0,old154_records=len(old),profile_track='NO_GO_INDEPENDENT_PROFILE_RANGE_VALIDATION',NEB_track='NO_GO_RECORD_LEVEL_DIRECTION_AND_CONVERGENCE_UNVERIFIED',no_NAMP_repair=True)
    result['overlap_counts']={str(k):v for k,v in result['overlap_counts'].items()};dump('external_feasibility.json',result)
    text='# External validation and source overlap\n\n'+json.dumps(result,indent=2)+'\n\n'+notexact[['source_jid','system','classification','target_eV']].to_markdown(index=False)+'\n\nGitHub and Zenodo are different snapshots. Numeric IDs are version-local; content hashes exclude IDs and compiler metadata but include both exact endpoint structures, target, formula, XC and reference. Approximate labels do not establish path identity. NEAR_DUPLICATE requires identical rounded endpoint fingerprints, RELATED_STRUCTURE here means composition-related only and does not certify a polymorph. No INDEPENDENT_RECORD is asserted without original-source checks. The record hash and inclusion decision were locked before any external evaluation; zero external labels entered model selection.\n\nZenodo CC BY 4.0 metadata enriches source context but does not generally supply image energies, reference direction, force-converged path or exact cross-source correspondence. Thus neither external track is executed. The earlier 154-record registry remains quarantined; this release does not establish its atom-by-atom path correspondence. Previously identified anomalous NAMP structures are unchanged and excluded from new training. All 1,681 training records remain LiTraj-only. No external prediction-versus-NEB parity plot is scientifically supported.\n'
    (OUT/'External_Validation_Feasibility.md').write_text(text)
    inv=js(OUT/'external_source_inventory.json');p=OUT/'data/external/zenodo_with_metadata.json';inv.append(dict(name=p.name,url='https://zenodo.org/records/17240095',sha256=sha(p),bytes=p.stat().st_size,license='CC BY 4.0',verified_MD5='878646be7126dd30175576a494b726b4'));dump('external_source_inventory.json',inv)
    (OUT/'Transfer_Learning_Investigation.md').write_text('''# Transfer-learning evidence and adaptation

Primary references: [Devi et al. 2026](https://doi.org/10.1038/s41524-026-01972-8), [2024 bulk pretraining](https://doi.org/10.1038/s41524-024-01486-1), [2025 dataset](https://doi.org/10.1038/s41597-025-06196-x). Author-hosted article and SI, repository README, MODEL-3 source, training source, MIT license and public test records are archived with checksums. Data license is CC BY 4.0. The tree lists trained MODEL-3 weights and graphs; barrier-supervised weights are intentionally not imported into the profile task.

The 2026 model uses seven-property bulk MPT pretraining, followed by barrier fine-tuning. Its MODEL-3 includes three linearly interpolated mobile-ion sites between endpoints, not a measured saddle. The reported 559/60 split retains prevalent structural groups in both sets; its record-bootstrap MAE is not comparable to our host-held-out profile-range score. Fig. 3b motivates our group-budget curves, Fig. 3c motivates novelty-resolved errors, and SI Table S5 motivates scratch/frozen controls. These figures and captions were visually inspected locally; none was reused in our outputs.

Our existing 4.37-million-parameter bulk MPT encoder is from the same 2024 model family, strictly loaded with tensor SHA 9b9649407df3d11f8a671946fd63da8231c494814516576b2823b985190048a9. Bulk-property dataset exposure may overlap Materials Project structures; this is representation exposure, not demonstrated barrier-label leakage. Property-label scaling and complete pretraining-ID overlap remain unresolved. Published barrier checkpoints have extensive overlap with the existing 619-record archive and an incompatible target. They cannot provide independent validation or a directly transferable profile-range output.

New controlled readout comparisons use the same endpoint-combination architecture, train-only PCA, host groups, tuning candidates and seeds with real frozen random-encoder versus real frozen bulk-encoder caches. The physical-only MLP is trained from scratch but has different inputs; it is not a scratch GNN. A separate deliberately small fixed-step endpoint pilot compares scratch graph training, frozen bulk, last-layer fine-tuning and full-backbone fine-tuning on identical groups. Its budget is a feasibility test, not a convergence-qualified comparison or evidence of broad data-efficiency gains. Main learning curves assess the frozen bulk readout; no matched full-backbone learning curve is claimed.
''')
if __name__=='__main__':stage('external_audit',[Path(__file__),OUT/'data/external/literature_dataset.json',OUT/'data/external/zenodo_with_metadata.json'],['external_overlap_audit.csv','external_calculation_metadata_registry.csv','external_nonexact_records.csv','earlier_external154_admission_snapshot.csv','external_feasibility.json','External_Validation_Feasibility.md','Transfer_Learning_Investigation.md'],run)
