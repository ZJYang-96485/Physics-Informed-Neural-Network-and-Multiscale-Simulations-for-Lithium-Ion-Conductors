"""Prepare typed broad-transfer purges and descriptive feature diagnostics."""
from pathlib import Path
import json,sys
import numpy as np
import pandas as pd
OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT))
from preflight import initialize,verify,log,A

def purge(pool,test,protocol,composition_sensitivity=False,conservative=False):
    remaining=pool.copy();reasons={}
    keys=['source_record_id','path_identity_group','endpoint_structure_group','verified_structure_group']
    if protocol=='B_source_paper':keys+=['source_paper_group']
    if protocol=='C_framework':keys+=['verified_framework_group']
    if composition_sensitivity:keys+=['composition_family_group']
    if conservative:keys+=['conservative_component']
    for key in keys:
        valid=test[key].dropna();valid=valid[valid.astype(str).ne('')]
        mask=remaining[key].isin(valid)
        for sid in remaining.loc[mask,'source_record_id']:reasons[sid]=key
        remaining=remaining[~mask]
    return remaining,reasons

def main():
    initialize();folder=OUT/'Data';b=pd.read_csv(OUT/'Validation/cathode_modeling_table.csv');assign=pd.read_csv(OUT/'Validation/group_assignments.csv');broad=pd.read_csv(folder/'02_Broad_Endpoint_Features.csv')
    if (folder/'02_B61_Group_Feature_Distributions.csv').exists():raise FileExistsError('Preserve completed feature/transfer audit; create a new version')
    pool=broad[broad.feature_row_eligible & broad.mobile_ion.isin(['Li','Na'])].copy()
    pool=pool.drop(columns=[k for k in assign if k in pool and k!='source_record_id']).merge(assign,on='source_record_id',validate='one_to_one')
    inventory=[];details=[]
    for split in pd.read_csv(OUT/'Validation/split_manifest.csv').itertuples():
        test=b[b.source_record_id.isin(split.test_ids.split(';'))]
        for sensitivity in ['typed_primary','composition_only_sensitivity','old_conservative_sensitivity']:
            remain,why=purge(pool,test,split.protocol,sensitivity=='composition_only_sensitivity',sensitivity=='old_conservative_sensitivity')
            inventory.append(dict(protocol=split.protocol,validation=split.validation,split_id=split.split_id,sensitivity=sensitivity,
              initial_pool=len(pool),remaining_paths=len(remain),remaining_source_papers=remain.source_paper_group.nunique(),remaining_coordinate_framework_groups=remain.verified_framework_group.nunique(),
              removed_count=len(why),remaining_ids=';'.join(remain.source_record_id),training_executed=False))
            details.extend(dict(protocol=split.protocol,validation=split.validation,split_id=split.split_id,sensitivity=sensitivity,source_record_id=sid,first_exclusion_reason=reason) for sid,reason in why.items())
    pd.DataFrame(inventory).to_csv(OUT/'Validation/broad_transfer_purge_audit.csv',index=False);pd.DataFrame(details).to_csv(OUT/'Validation/broad_transfer_exclusions.csv',index=False)
    registry=pd.read_csv(A/'Checkpoint20A_XGB_Feature_Registry.csv');names=registry.feature_name.tolist();stats=[];pairs=[]
    for group,part in [('all_B61',b)]+[(g,p) for g,p in b.groupby('connected_group')]:
        for name in names:
            x=part[name].dropna();stats.append(dict(group=group,feature_name=name,n_paths=len(part),available=len(x),coverage_pct=100*len(x)/len(part),n_unique=x.nunique(),minimum=x.min(),median=x.median(),maximum=x.max(),std=x.std(ddof=1)))
    corr=b[names].corr(method='spearman')
    for i,a in enumerate(names):
        for c in names[i+1:]:
            value=corr.loc[a,c]
            if np.isfinite(value) and abs(value)>=.95:pairs.append(dict(feature_A=a,feature_B=c,spearman_rho=value,interpretation='descriptive overlap; not causal and not used to select outer models'))
    pd.DataFrame(stats).to_csv(folder/'02_B61_Group_Feature_Distributions.csv',index=False);pd.DataFrame(pairs).to_csv(folder/'02_B61_Feature_Redundancy.csv',index=False)
    registry=registry.copy();registry['CP20B_input_provenance']='record-linked independently reconstructed endpoints per source workflow; original target-NEB endpoint equivalence unverified'
    registry['CP20B_feature_status']='physically motivated descriptor, not an exact constraint on learned barrier'
    registry.to_csv(folder/'02_Feature_Registry_v3.csv',index=False)
    note='''# Source geometry interpretation addendum

The 151 rows failing the strict one-periodic-position gate all have different endpoint cell matrices. Their audit displacement magnitudes interpret fractional differences in the initial cell; they do **not** uniquely separate physical host relaxation, strain, collective motion, or atom-mapping ambiguity. The 62 dominant-hop candidates are review candidates only. No automatic exclusion as bad labels or admission as verified pathways follows from that classification.

The established cathode B population includes eight cross-cell records whose mover indices were recovered in the earlier path-specific structure audit; those verified indices, rather than the generic strict-gate null indices, are used for local endpoint embeddings. They receive independent endpoint embeddings but no common-cell interpolation. Broad feature generation retains its narrower strict gate and does not silently promote these eight or any other unresolved record.

467/468 strict records have a complete core descriptor row. Devi2025:514 (Mg15P32Ru32) lacks any element in the project's host-anion proxy list; its geometry is not declared invalid, but the current anion-based descriptor contract does not apply. It is retained with a documented missing-feature reason. 247 Li/Na strict-core records can enter a future auxiliary-pool audit; all non-Li/Na records require a redesigned ion encoding, rather than silently treating them as Li=0.

No broad-transfer model was trained here. Target/protocol harmonization, original-source role review and a separate immutable experiment protocol remain required. Typed primary and composition/global sensitivity purge counts are provided for every cathode outer split. New154 remain quarantined in every case.
'''
    (folder/'02_Geometry_Interpretation_Addendum.md').write_text(note)
    log('broad_transfer_and_feature_audit_complete',command=' '.join(sys.argv),LiNa_auxiliary_pool=len(pool),transfer_experiments_executed=False,feature_registry=len(names));verify();print('LiNa pool',len(pool),'feature registry',len(names),'purge scenarios',len(inventory))

if __name__=='__main__':main()
