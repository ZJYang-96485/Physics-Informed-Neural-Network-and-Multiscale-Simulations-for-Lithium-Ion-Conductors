"""Versioned source-separated ledger. No overwritten labels or model fitting."""
from pathlib import Path
from collections import Counter
import gzip,json,sys
import numpy as np
import pandas as pd
from pymatgen.core import Structure,Composition
from pymatgen.analysis.structure_matcher import StructureMatcher,SpeciesComparator
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3];sys.path[:0]=[str(ROOT),str(HERE)]
from checkpoint20a_preflight import verify,sha,SOURCE

def main():
    verify();raw=json.loads(SOURCE.read_text());roster=pd.read_csv(HERE/'Checkpoint20A_XGB_Source_Audit_619.csv').fillna('')
    gz=HERE/'sources/fpdeerr_ion_migration_neb_reference.json.gz'
    source=json.loads(gzip.decompress(gz.read_bytes()))
    assert source['units']['energy']=='eV' and len(source['common_pathway_keys'])==154
    dft=[];structures={};corrections=[]
    for key in source['common_pathway_keys']:
        row=source['pathways'][key];images=sorted(row['dft_neb_reference']['images'],key=lambda x:x['image_index'])
        assert len(images)==7 and [x['image_index'] for x in images]==list(range(7))
        energies=np.array([x['energy_total_eV'] for x in images],float);assert np.isfinite(energies).all()
        parsed=[Structure.from_dict(x['structure']) for x in images]
        identity=all(x.species==parsed[0].species for x in parsed)
        for s,image in zip(parsed,images):
            f=np.asarray(image['forces_eV_per_angstrom'],float)
            assert f.shape==(len(s),3) and np.isfinite(f).all()
        first=Structure.from_dict(row['full_fp_neb_input']['source_start_endpoint_structure'])
        last=Structure.from_dict(row['full_fp_neb_input']['source_end_endpoint_structure'])
        same_order=first.species==last.species
        delta=last.frac_coords-first.frac_coords if same_order else None
        moved=np.where(np.max(abs(delta-np.rint(delta)),axis=1)>1e-8)[0] if same_order else []
        mover=int(moved[0]) if len(moved)==1 else None
        mobile=first[mover].specie.symbol if mover is not None else ''
        relation=row['endpoint_correspondence']['orientation_relation']
        structures[key]=(first,last,parsed[0],parsed[-1])
        dft.append(dict(source_record_id='FPDeErr2026:'+key,pathway_key=key,icsd_id=row['identifiers']['icsd_id'],
          source_path_id=row['identifiers']['source_path_id'],material_formula=row['identifiers']['sum_formula'],
          normalized_composition=parsed[0].composition.fractional_composition.alphabetical_formula,
          mobile_ion=mobile,input_mover_index=mover,input_changed_sites=len(moved),input_atom_order_matches=same_order,
          image_atom_order_matches=identity,DFT_images=7,finite_energy_force_records=True,
          forward_barrier_eV=float(energies.max()-energies[0]),reverse_barrier_eV=float(energies.max()-energies[-1]),
          endpoint_energy_difference_eV=float(energies[-1]-energies[0]),highest_energy_image_index=int(energies.argmax()),
          source_to_DFT_orientation=relation,DFT_reference_complete=True,DFT_protocol_metadata_complete=False,
          cathode_role='unreviewed',feature_eligibility='pending endpoint relaxation/protocol and mover verification',
          pooled_training_eligible=False,source_DOI='10.6084/m9.figshare.33332610',paper_DOI='10.48550/arXiv.2609.05714',
          label_definition='forward=max E(image)−E(image0); reverse=max E(image)−E(image6)',
          predictive_input_warning='DFT image energies, highest image index and intermediate-image geometry are label/explanation fields only; never predictors.'))
    dft=pd.DataFrame(dft);dft.to_csv(HERE/'Checkpoint20A_XGB_FPDeErr_DFT154.csv',index=False)
    # Formula overlap is only a screening step, followed by paired structure tests.
    matcher=StructureMatcher(ltol=.2,stol=.3,angle_tol=5,primitive_cell=True,scale=False,attempt_supercell=False,comparator=SpeciesComparator())
    candidates={};parsed_old={}
    for item in raw:
        from src.models.checkpoint19_geometry import as_structure
        a=as_structure(item['structure_ini']);b=as_structure(item['structure_fin'])
        parsed_old[item['jid']]=(a,b)
        key=a.composition.fractional_composition.alphabetical_formula;candidates.setdefault(key,[]).append(item['jid'])
        declared=Composition(item['formula'])
        if declared.get_el_amt_dict()!=dict(Counter(item['structure_ini']['elements'])):
            corrections.append(dict(source_record_id=f"Devi2025:{item['jid']}",field='derived_structure_formula',original_value=item['formula'],derived_value=a.composition.alphabetical_formula,action='Metadata discrepancy flagged; source metadata and target retained. No label correction inferred.'))
    crosswalk=[]
    for row in dft.itertuples():
        matches=candidates.get(row.normalized_composition,[])
        if not matches:
            crosswalk.append(dict(FPDeErr_path_id=row.source_record_id,Devi_source_record_id='',classification='no exact composition match',endpoint_structure_fit=False,path_identity_verified=False))
        for jid in matches:
            a,b=parsed_old[jid];s,t,da,db=structures[row.pathway_key]
            fit=bool((matcher.fit(da,a) and matcher.fit(db,b)) or (matcher.fit(da,b) and matcher.fit(db,a)))
            crosswalk.append(dict(FPDeErr_path_id=row.source_record_id,Devi_source_record_id=f'Devi2025:{jid}',classification='potential endpoint structure correspondence; path verification required' if fit else 'composition only',endpoint_structure_fit=fit,path_identity_verified=False))
    crosswalk=pd.DataFrame(crosswalk);crosswalk.to_csv(HERE/'Checkpoint20A_XGB_New_Source_Crosswalk.csv',index=False)
    columns=['source_record_id','field','original_value','derived_value','action']
    pd.DataFrame(corrections,columns=columns).to_csv(HERE/'Checkpoint20A_XGB_Curation_Changes.csv',index=False)
    ledger=[]
    for row in roster.itertuples():
        ledger.append(dict(database_version='DFT_path_registry_v2_staging',source_record_id=row.source_record_id,source='Devi2025_literature',mobile_ion=row.mobile_ion,
          formula=row.material_formula,target_eV=row.migration_barrier_eV,reverse_target_eV=np.nan,label_definition='reported Em; direction/KRA convention not encoded in local source',
          fidelity='DFT literature-reported',role=row.role,geometry_status=row.mover_status,
          existing_source_geometry_eligible=bool(row.transfer_eligible),cross_source_pooled_training_eligible=False,
          review_flags='protocol details missing; original source conventions require review'+('; beta pair attribution unresolved' if row.upstream_jid in [110,488] else ''),
          source_DOI='10.1038/s41597-025-06196-x',raw_sha256=sha(SOURCE)))
    for row in dft.itertuples():
        ledger.append(dict(database_version='DFT_path_registry_v2_staging',source_record_id=row.source_record_id,source='FPDeErr2026_DFT_reference',mobile_ion=row.mobile_ion,
          formula=row.material_formula,target_eV=row.forward_barrier_eV,reverse_target_eV=row.reverse_barrier_eV,label_definition=row.label_definition,
          fidelity='DFT reference image energies',role='unreviewed',geometry_status=row.feature_eligibility,
          existing_source_geometry_eligible=False,cross_source_pooled_training_eligible=False,
          review_flags='cathode role; protocol alignment; cross-source duplicate/path verification; source endpoint relaxation and orientation',
          source_DOI=row.source_DOI,raw_sha256=sha(gz)))
    pd.DataFrame(ledger).to_csv(HERE/'Checkpoint20A_XGB_Curated_Database_v2.csv',index=False)
    summary=dict(version='DFT_path_registry_v2_staging',source_path_records=len(ledger),old_source=619,new_DFT_reference_paths=154,
      new_training_records_claimed=0,independent_new_frameworks_claimed=0,
      new_images_verified=154*7,new_source_ions=dft.mobile_ion.value_counts(dropna=False).to_dict(),
      unresolved_source_orientation=int(sum(dft.source_to_DFT_orientation!='direct')),
      composition_overlap_paths=crosswalk[crosswalk.Devi_source_record_id.ne('')].FPDeErr_path_id.nunique(),
      potential_structure_overlap_paths=crosswalk[crosswalk.endpoint_structure_fit].FPDeErr_path_id.nunique(),
      source_formula_discrepancies=len(corrections),barrier_labels_modified=0,
      no_fidelity_merge=True,new_estimator_fits=0,
      interpretation='773 provenance-separated source records before cross-source de-duplication, role review and target harmonization; not 773 independent training samples.',
      intermediate_image_use='Only label/integrity extraction. New-source predictive endpoint descriptors are deliberately not produced from finalized target-path images.')
    (HERE/'Checkpoint20A_XGB_Database_Expansion.json').write_text(json.dumps(summary,indent=2)+'\n');verify();print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
