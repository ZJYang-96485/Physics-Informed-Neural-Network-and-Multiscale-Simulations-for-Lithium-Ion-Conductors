"""Fresh authoritative source counts and exact label checks, without calculations."""
import zipfile
import numpy as np,pandas as pd
from common import *
environment()
def work():
    original=js(R/'Checkpoint20A/XGBoost/sources/devi2025_original_619.json');raw={f'Devi2025:{r["jid"]}':r for r in original}
    audit=pd.read_csv(R/'Checkpoint20B/Data/02_Original619_Record_Audit.csv');LiNa=audit[audit.mobile_ion_existing.isin(['Li','Na'])]
    assert len(original)==619 and set(audit.source_record_id)==set(raw)
    inventory=pd.read_csv(L/'DFT_LiNa_path_inventory.csv').set_index('source_record_id')
    for r in LiNa.itertuples():assert abs(float(raw[r.source_record_id]['target'])-float(inventory.loc[r.source_record_id,'target_eV']))<1e-12
    with zipfile.ZipFile(ROOT/'data/raw/litraj_BVEL13k.zip') as z:
        bvel=pd.read_csv(z.open('BVEL13k/BVEL13k_index.csv'))
    with zipfile.ZipFile(C21/'Data/sources/nebDFT2k.zip') as z:
        names=z.namelist();initial=[n for n in names if n.endswith('_init.xyz')];final=[n for n in names if n.endswith('_relaxed.xyz')]
        index_names=[n for n in names if n.endswith('_index.csv')];assert len(index_names)==1
        dft=pd.read_csv(z.open(index_names[0]))
    assert len(initial)==len(final)==len(dft)==1681 and len(bvel)==12807
    bvse=pd.read_csv(C21/'Data/LiTraj_BVSE122k_Index_v1.csv')
    inputs=pd.read_csv(C21/'Data/BVSE_Known_Parent_Supercell_Audit_v1.csv')
    external=pd.read_csv(OUT.parent/'22E_External_DFT_Validation/pathway_admission_registry.csv')
    mp=pd.read_csv(ROOT/'data/processed/mp_li_na_insertion_electrode_summary.csv')
    experiment=pd.read_csv(ROOT/'data/processed/experimental_conductivity_quality_audit.csv')
    rows=[('Original multi-ion source',len(original),'source records, including non-Li/Na controls'),('Source Li',int(LiNa.mobile_ion_existing.eq('Li').sum()),'Li Em source records'),('Source Na',int(LiNa.mobile_ion_existing.eq('Na').sum()),'Na Em source records'),
        ('DFT archive index',len(dft),'original PBE profile paths'),('DFT initial members',len(initial),'original preconditioner trajectories'),('DFT final members',len(final),'stored DFT image sequences'),
        ('BVEL index',len(bvel),'crystal threshold records'),('Optimized BVSE index',len(bvse),'optimized low-fidelity path records'),('Known-parent BVSE audit',len(inputs),'verified source-input frames, not complete optimized paths'),
        ('Quarantined external registry',len(external),'external unresolved DFT path assertions'),('MP electrochemical context',len(mp),'insertion electrode documents, not ionic transport labels'),('Experimental audit',len(experiment),'mixed conductor controls, not cathode-specific labels')]
    pd.DataFrame(rows,columns=['population','records','counting_unit']).to_csv(OUT/'authoritative_source_counts.csv',index=False)
    source_digests={str(p.relative_to(ROOT)):sha(p) for p in INPUTS if p.is_relative_to(ROOT) and not p.is_relative_to(OUT)}
    old=js(L/'stage_state.json')['01_raw_dataset_reconstruction']['input_hashes']
    for p in [ROOT/'data/raw/litraj_BVEL13k.zip',C21/'Data/sources/nebDFT2k.zip']:assert sha(p)==old[str(p)]
    dump('authoritative_recount.json',dict(checked_UTC=now(),all_284_reported_labels_equal_raw_source=True,DFT_archive_index_and_member_counts_agree=True,
        original_archives_identical_to_22L_raw_image_audit=True,full_image_energy_reparse_in_this_checkpoint=False,
        verification_scope='Fresh source JSON, source audit, original ZIP indexes/member counts and authoritative registries; unchanged ZIP hashes link to the complete independent CP22L image/energy audit.',
        source_sha256=source_digests,labels_invented_or_changed=0))
INPUTS=[R/'Checkpoint20A/XGBoost/sources/devi2025_original_619.json',R/'Checkpoint20B/Data/02_Original619_Record_Audit.csv',L/'DFT_LiNa_path_inventory.csv',L/'stage_state.json',
 ROOT/'data/raw/litraj_BVEL13k.zip',C21/'Data/sources/nebDFT2k.zip',C21/'Data/LiTraj_BVSE122k_Index_v1.csv',C21/'Data/BVSE_Known_Parent_Supercell_Audit_v1.csv',
 OUT.parent/'22E_External_DFT_Validation/pathway_admission_registry.csv',ROOT/'data/processed/mp_li_na_insertion_electrode_summary.csv',ROOT/'data/processed/experimental_conductivity_quality_audit.csv',Path(__file__),OUT/'common.py']
OUTPUTS=['authoritative_source_counts.csv','authoritative_recount.json']
if __name__=='__main__':stage('00_authoritative_source_recount',INPUTS,OUTPUTS,work)
