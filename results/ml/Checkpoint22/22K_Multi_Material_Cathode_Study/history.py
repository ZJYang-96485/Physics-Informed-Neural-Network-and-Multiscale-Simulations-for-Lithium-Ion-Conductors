"""Read-only CP15-22J inspection and source-qualified material bookkeeping."""
import re,json
import numpy as np,pandas as pd,nbformat
from pymatgen.core import Composition
from common import *
from candidates import SELECTED,LITERATURE
from inventory import RAW,DEVI_AUDIT,CANDIDATES,same_composition
environment()

def context_paths():
    paths=[R/'Day13_Endpoint_Structure_Descriptor_Engineering.md',R/'Day14_Physics_Informed_XGBoost_Ablation.md',
        R/'Day15_DFT_Aligned_Ionic_Mobility_XGBoost.md',R/'Day16_Pre_XGBoost_Ionic_Mobility_Preparation.md',
        R/'Day17_Physics_Informed_XGBoost_Model_Discovery.md',R/'checkpoint18_litraj_source_integrity_report.md',
        R/'checkpoint18_candidate_mp559240_target_readiness.md',R/'checkpoint18_idpp_input_preparation.py',
        R/'checkpoint19_model_selection_report.md',ROOT/'XGBoost_Migration_Barrier_Analysis.ipynb',
        ROOT/'Ionic_Mobility_XGBoost.ipynb',ROOT/'Checkpoint18_Complete_Network_Preparation.ipynb',
        ROOT/'Checkpoint20A_XGBoost_Investigation.ipynb']
    for folder in [R/'Checkpoint20B',C21]+[p for p in sorted(OUT.parent.iterdir()) if p.name[:3] in [f'22{x}' for x in 'ABCDEFGHIJ']]:
        paths+=sorted(folder.glob('*Executive_Report.md'))+sorted(folder.glob('*Qualification_Report.md'))+sorted(folder.glob('*.ipynb'))
    paths += [C21/'build_data.py',C21/'generate_features.py',C21/'Data/Data_Readiness_Report.md',
        D/'prepare_study.py',D/'feature_rules.py',D/'Checkpoint22D_Generalization_Analysis.md',
        OUT.parent/'22A_Dataset_Audit/build_audit.py',E/'audit_targets.py',F/'qualify_records.py',
        J/'audit_structures.py',J/'audit_symmetry_priorities.py',J/'qualification_decision.json']
    return list(dict.fromkeys(p for p in paths if p.exists()))

def work():
    context=[]
    for p in context_paths():
        text=p.read_text();count=None
        if p.suffix=='.ipynb':
            book=nbformat.reads(text,as_version=4);count=len(book.cells)
            narrative='\n'.join(c.source for c in book.cells if c.cell_type=='markdown')
            kind='notebook narrative and source-cell inventory; no execution'
        else:narrative=text;kind='source inspected, not executed' if p.suffix=='.py' else 'historical report/metadata inspection'
        headings=[line for line in narrative.splitlines() if line.startswith('#')]
        context.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size,kind=kind,cells=count,
            headings=json.dumps(headings,ensure_ascii=False),narrative_excerpt=narrative[:1600],
            historical_main_or_notebook_executed=False))
    pd.DataFrame(context).to_csv(OUT/'historical_checkpoint_inspection.csv',index=False)
    important=[R/'dft_cathode_path_manifest_v1.csv',R/'dft_cathode_modeling_dataset_v1.csv',R/'dft_cathode_group_manifest_v1.csv',
        R/'Checkpoint20A/XGBoost/Checkpoint20A_XGB_Source_Audit_619.csv',R/'Checkpoint20B/Data/02_Curated_Database_v3.csv',
        C21/'Data/LiTraj_Path_Manifest.csv',C21/'Data/LiTraj_Structure_Manifest.csv',C21/'Data/LiTraj_Identifier_Crosswalk.csv',
        C21/'Data/BVSE_Known_Parent_Supercell_Audit_v1.csv',C21/'Data/DFT_Protocol_Registry.csv',
        C21/'Data/Cathode_Physics_Features_radius_v2.csv',E/'pathway_admission_registry.csv',E/'cathode_role_registry.csv',
        F/'verified_cathode_subset.csv',F/'sourcewide_protocol_recovery.csv',
        J/'pathway_identity_geometry.csv',J/'DFT_readiness_matrix.csv']
    registry=[]
    for p in important:
        d=pd.read_csv(p)
        registry.append(dict(path=str(p.relative_to(ROOT)),rows=len(d),columns=len(d.columns),column_names=json.dumps(d.columns.tolist()),
            sha256=sha(p),scientific_role='historical source/qualification context; no new observations created by copied features or predictions'))
    pd.DataFrame(registry).to_csv(OUT/'historical_dataset_schema_audit.csv',index=False)
    old71=pd.read_csv(R/'dft_cathode_path_manifest_v1.csv');current=pd.read_csv(C21/'Data/Cathode_Physics_Features_radius_v2.csv')
    changes=[]
    for sid in sorted(set(old71.source_record_id)-set(current.source_record_id)):
        r=old71[old71.source_record_id==sid].iloc[0]
        changes.append(dict(source_record_id=sid,system_name=r.system_name,
            status='present in original 71; absent from unchanged current 61',
            new_22K_removal=False,source='Preserved CP20A/20B curation; original 71 and current 61 both retained',
            original_target_eV=r.migration_barrier_eV))
    pd.DataFrame(changes).to_csv(OUT/'historical_71_to_61_membership.csv',index=False)
    paths=pd.read_csv(OUT/'DFT_LiNa_path_inventory.csv');source_audit=pd.read_csv(DEVI_AUDIT)
    fp_comparisons=[];fp_candidate_map={}
    for row in paths[paths.source.eq('FPDeErr_quarantined')].itertuples():
        c=Composition(row.actual_endpoint_formula)
        for cid,formula,ion,*_ in CANDIDATES:
            nominal=Composition(formula)
            a=Composition({e.symbol:n for e,n in c.items() if e.symbol!=ion})
            b=Composition({e.symbol:n for e,n in nominal.items() if e.symbol!=ion})
            same_ion=row.mobile_ion==ion
            full=same_ion and same_composition(c.formula,nominal.formula)
            host=same_ion and same_composition(a.formula,b.formula)
            fp_comparisons.append(dict(candidate_id=cid,source_record_id=row.source_record_id,mobile_ion_match=same_ion,
                full_composition_match=full,host_composition_match=host,exact_phase_or_path_match=False,
                quarantine_status_unchanged=True,new_training_admission=False))
            if host:fp_candidate_map.setdefault(row.source_record_id,[]).append(cid)
    fp_check=pd.DataFrame(fp_comparisons);fp_check.to_csv(OUT/'FP_formula_only_comparisons.csv',index=False)
    supplement=pd.read_csv(OUT/'candidate_discovery_12_systems.csv')
    supplement['quarantined_FP_formula_host_lead_paths']=supplement.candidate_id.map(fp_check.groupby('candidate_id').host_composition_match.sum()).fillna(0).astype(int)
    supplement['quarantined_FP_leads_included_as_qualified_DFT_paths']=False
    supplement.to_csv(OUT/'candidate_source_coverage_supplement.csv',index=False)
    populations=[]
    for source,d in paths.groupby('source'):
        populations.append(dict(source=source,DFT_path_records=len(d),unique_reported_compositions=d.normalized_composition.nunique(),
            literal_material_IDs=d.material_id.nunique(),source_coordinate_blocking_groups=d.coordinate_framework_group.nunique(),
            source_publications=d.source_paper_key.nunique(),globally_independent_material_count=None,
            counting_limit='Coordinate blocking, composition, parent ID, nominal material family and independently validated specimen are different units'))
    pd.DataFrame(populations).to_csv(OUT/'composition_framework_publication_counts.csv',index=False)
    # Original publication identity retained per path; unresolved DOIs stay blank.
    refs=pd.read_csv(OUT/'literature_evidence_registry.csv').set_index('reference_id')
    mapping={'devi2022effect':'Devi2022','morgan2003li':'Morgan2004','aksyonov2018understanding':'Aksyonov2018',
        'wang2021experimental':'Wang2021NAMP','zheng2018na2mno3':'Zheng2018','lin2017comparison':'Lin2017',
        'chen2017structural':'Chen2017','zhang2015ion':'Zhang2015','canepa2017odyssey':'Canepa2017Review','LiTraj2025':'LiTraj2025'}
    publications=[]
    for key,d in paths.groupby('source_paper_key'):
        ref=refs.loc[mapping[key]] if key in mapping else None
        publications.append(dict(source_paper_key=key,source_dataset=';'.join(sorted(d.source.unique())),paths=len(d),
            original_source_title=d.source_publication_title.iloc[0],doi=ref.doi if ref is not None else None,
            doi_resolution='verified primary/reference metadata in this checkpoint' if ref is not None else 'not resolved; original key/title preserved',
            secondary_reference=key=='canepa2017odyssey',
            experimental_phase_or_path_identity_inferred_from_DOI=False))
    pd.DataFrame(publications).to_csv(OUT/'source_publication_provenance_registry.csv',index=False)
    # Declared material systems summarize configurations without treating each hop or supercell as a new material.
    nominal=[]
    for r in paths.itertuples():
        if r.source=='Devi2025_literature':
            label=re.sub(r'_\d+$','',r.system_name)
            # Keep all VOPO4 polymorph prefixes but unify host insertion labels within a specified ion.
            if r.candidate_id in ['LVP','NVO']:
                label=r.candidate_id+'::'+('alphaI' if label.startswith('a1-') else 'beta' if label.startswith('b-') else 'epsilon' if label.startswith('e-') else label)
            elif r.candidate_id in ['LFP','LCO','LMO','NFP_O','NFP_M']:label=r.candidate_id
            key=(r.source,r.mobile_ion,label,re.sub('_','',str(r.declared_spacegroup)))
        elif r.source=='LiTraj_DFT':key=(r.source,r.mobile_ion,r.coordinate_framework_group,'coordinate-certified parent blocking group')
        else:key=(r.source,r.mobile_ion,r.material_id,'literal ICSD source identifier; exact phase unresolved')
        nominal.append(dict(source=r.source,mobile_ion=r.mobile_ion,nominal_system_key='|'.join(key),
            source_record_id=r.source_record_id,reported_formula=r.reported_formula,declared_spacegroup=r.declared_spacegroup,
            coordinate_block=r.coordinate_framework_group,candidate_id=r.candidate_id))
    n=pd.DataFrame(nominal);systems=[]
    for key,d in n.groupby(['source','mobile_ion','nominal_system_key']):
        systems.append(dict(source=key[0],mobile_ion=key[1],nominal_system_key=key[2],
            source_paths=len(d),coordinate_configurations=d.coordinate_block.nunique(),
            source_compositions=';'.join(sorted(d.reported_formula.unique())),candidate_ids=';'.join(sorted(d.candidate_id.dropna().unique())),
            source_record_ids=';'.join(d.source_record_id),experimentally_certified_independence=False,
            phase_identity_limit='source labels and verified within-source coordinate groups only; no global formula/space-group merge'))
    pd.DataFrame(systems).to_csv(OUT/'nominal_material_system_inventory.csv',index=False)
    # Master candidate/control index. This is a provenance index, not a combined modeling table.
    units=pd.read_csv(OUT/'LiNa_material_source_inventory.csv');links=pd.read_csv(OUT/'candidate_formula_only_context_links.csv')
    index=[]
    for row in units.itertuples():
        source_ids=set(str(row.source_record_ids).split(';'))
        if row.source=='BVEL_auxiliary_crystal':
            ids=links[(links.source=='BVEL_crystal')&links.source_record_id.isin(source_ids)].candidate_id.unique()
        else:
            ids=set(paths[paths.source_record_id.isin(source_ids)].candidate_id.dropna())
            for sid in source_ids:ids.update(fp_candidate_map.get(sid,[]))
        index.append(dict(source=row.source,source_unit_id=row.source_unit_id,unit_type='source-qualified crystal/coordinate assertion',
            mobile_ion=row.mobile_ion,formulas=row.reported_formulas,source_roles=row.source_roles,
            candidate_ids=';'.join(sorted(ids)),DFT_paths=row.DFT_paths,
            exact_experimental_parent_cathode_evidence=row.exact_phase_cathode_evidence,
            new_literature_family_evidence=bool(len(ids)),family_evidence_is_exact_phase_or_path_match=False,
            inherited_source_flags_preserved=True,new_training_admission=False))
    mp=pd.read_csv(OUT/'MP_electrode_context_inventory.csv')
    for row in mp.itertuples():
        ids=links[(links.source=='MP_electrode_document')&links.source_record_id.eq(row.mp_row)].candidate_id.unique()
        index.append(dict(source='Materials_Project_electrode_context',source_unit_id=row.mp_row,unit_type='computed electrode document; not a transport label',
            mobile_ion=row.mobile_ion,formulas=row.formula_charge+' -> '+row.formula_discharge,
            source_roles='computed electrode candidate; synthesis/phase/path not automatically verified',
            candidate_ids=';'.join(sorted(ids)),DFT_paths=0,exact_experimental_parent_cathode_evidence=False,
            new_literature_family_evidence=bool(len(ids)),family_evidence_is_exact_phase_or_path_match=False,
            inherited_source_flags_preserved=True,new_training_admission=False))
    pd.DataFrame(index).to_csv(OUT/'complete_LiNa_cathode_candidate_inventory.csv',index=False)
    dump('historical_audit_summary.json',dict(inspected_context_files=len(context),actual_source_schema_audits=len(registry),
        source_619_actual_records=len(js(RAW)),source_619_mobile_ion_counts=source_audit.mobile_ion.fillna('not_adjudicated').value_counts().to_dict(),
        original_71_actual_rows=len(old71),current_61_actual_rows=len(current),
        historical_71_groups=old71.connected_group.nunique(),current_61_historical_groups=current.connected_group.nunique(),
        current_61_strict_components=current.conservative_component.nunique(),
        historical_rows_newly_removed=0,frozen_labels_modified=0,
        publication_619_snapshot_discrepancy='publication reports 621 values; local pinned snapshot has 619; version/count difference unresolved',
        publication_867_snapshot_discrepancy='LiTraj paper reports 876 structures; local archive/manifests contain 867 literal IDs; unresolved',
        complete_index_rows=len(index),complete_index_rows_are_independent_training_materials=False,
        nominal_systems_by_source=pd.DataFrame(systems).source.value_counts().to_dict(),
        quantity_separation='DFT reported Em/profile range, BVSE individual paths/BVEL thresholds, experimental conductor controls and MP electrode context retained separately'))

OUTPUTS=['historical_checkpoint_inspection.csv','historical_dataset_schema_audit.csv','historical_71_to_61_membership.csv',
 'composition_framework_publication_counts.csv','source_publication_provenance_registry.csv','nominal_material_system_inventory.csv',
 'complete_LiNa_cathode_candidate_inventory.csv','historical_audit_summary.json','FP_formula_only_comparisons.csv','candidate_source_coverage_supplement.csv']
INPUTS=[OUT/'DFT_LiNa_path_inventory.csv',OUT/'LiNa_material_source_inventory.csv',OUT/'MP_electrode_context_inventory.csv',
 OUT/'candidate_formula_only_context_links.csv',OUT/'candidate_discovery_12_systems.csv',OUT/'literature_evidence_registry.csv',RAW,DEVI_AUDIT,
 R/'dft_cathode_path_manifest_v1.csv',C21/'Data/Cathode_Physics_Features_radius_v2.csv',Path(__file__),OUT/'common.py']+context_paths()
if __name__=='__main__':stage('06_historical_material_source_audit',INPUTS,OUTPUTS,work,force='--force' in sys.argv)
