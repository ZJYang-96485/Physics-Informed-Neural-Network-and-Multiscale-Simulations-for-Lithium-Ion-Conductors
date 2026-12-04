"""Recount local Li/Na sources; retain source-qualified units and uncertainty."""
import re,io,zipfile,json,itertools
from collections import Counter
import numpy as np,pandas as pd
from pymatgen.core import Structure,Composition
from pymatgen.analysis.structure_matcher import StructureMatcher
from common import *
environment()
RAW=R/'Checkpoint20A/XGBoost/sources/devi2025_original_619.json'
DEVI_AUDIT=R/'Checkpoint20A/XGBoost/Checkpoint20A_XGB_Source_Audit_619.csv'
DEVI_GEOM=R/'Checkpoint20B/Data/02_Original619_Record_Audit.csv'
PATHS=C21/'Data/LiTraj_Path_Manifest.csv';PARENTS=C21/'Data/LiTraj_Structure_Manifest.csv'
BVEL=ROOT/'data/raw/litraj_BVEL13k.zip'
DFTZ=C21/'Data/sources/nebDFT2k.zip'
BVSE=C21/'Data/LiTraj_BVSE122k_Index_v1.csv'
A=C21/'Data/Cathode_Physics_Features_radius_v2.csv'
LEADS=ROOT/'data/processed/cathode_migration_barrier_leads.csv'
MP=ROOT/'data/processed/mp_li_na_insertion_electrode_summary.csv'
FP=E/'pathway_admission_registry.csv';FP_ROLES=E/'cathode_role_registry.csv'
FP_GEOM=E/'material_phase_diagnostics.csv';FP_TARGET=E/'DFT_target_reconstruction.csv'
EXP=ROOT/'data/processed/experimental_conductivity_quality_audit.csv'

CANDIDATES=[
 ('LMSO','Li2MnSiO4','Li','orthosilicate','Pmn21 pilot; other polymorphs retained separately',r'^Li2MnSiO4'),
 ('LFP','LiFePO4','Li','olivine phosphate','olivine; source Pnma',r'^O-(LiFePO4|FePO4_Li)$'),
 ('LCO','LiCoO2','Li','layered oxide','O3 layered; source R-3m',r'^LiCoO2_'),
 ('NFP_O','NaFePO4','Na','olivine phosphate','olivine/triphylite; source Pnma',r'^O-NaFePO4$'),
 ('NVP','Na3V2(PO4)3','Na','NASICON phosphate','literature NASICON; local MP phase link unverified',r'(?!)'),
 ('LMO','LiMn2O4','Li','spinel oxide','spinel; source Fd-3m',r'^(LiMn2O4|Mn2O4_Li)$'),
 ('NAMP','Na4MnAl(PO4)3','Na','NASICON phosphate','source R32; published R-3 2; source stoichiometry requires review',r'^Na4MnAlP3O12_'),
 ('NMO','Na2MnO3','Na','sodium-rich oxide','source polymorph retained; theoretical cathode candidate',r'^Na2MnO3_'),
 ('LVP','LiVOPO4','Li','vanadyl phosphate','alphaI/beta/epsilon source polymorphs',r'VOPO4'),
 ('NVO','NaVOPO4','Na','vanadyl phosphate','alphaI/beta/epsilon source polymorphs',r'VOPO4'),
 ('NCO','NaCoO2','Na','layered oxide','O3 source; not generalized to P2 phases',r'^O3-NaCoO2$'),
 ('NFP_M','NaFePO4','Na','maricite phosphate','maricite phase control; distinct cation ordering',r'^M-NaFePO4_')]

def norm_formula(formula):
    try:return Composition(str(formula)).fractional_composition.to_pretty_string()
    except (ValueError,TypeError):return None
def same_composition(a,b):
    try:return Composition(a).fractional_composition.almost_equals(Composition(b).fractional_composition,rtol=1e-7,atol=1e-7)
    except (ValueError,TypeError):return False
def candidate_for(name,ion):
    return next((cid for cid,_,q,_,_,pattern in CANDIDATES if q==ion and re.search(pattern,str(name))),None)
def structure(d):
    return Structure(d['lattice_mat'],d['elements'],d['coords'],coords_are_cartesian=d.get('cartesian',False),to_unit_cell=False)
def frames(data):
    """Parse stored XYZ text only; never call an energy/force calculator."""
    stream=io.StringIO(data.decode());result=[]
    while True:
        line=stream.readline()
        if not line:break
        if not line.strip():continue
        count=int(line);header=stream.readline().strip();atoms=[stream.readline().split() for _ in range(count)]
        assert all(len(row)>=4 for row in atoms)
        energy=re.search(r'(?:^|\s)energy=([^\s]+)',header)
        material=re.search(r'(?:^|\s)material_id=([^\s]+)',header)
        result.append(dict(count=count,header=header,species=[row[0] for row in atoms],
            coords=np.array([[float(v) for v in row[1:4]] for row in atoms]),
            energy=float(energy.group(1)) if energy else None,material_id=material.group(1) if material else None))
    return result

def bvel_inventory():
    known=pd.read_csv(PARENTS).set_index('material_id');rows=[];archive_hash=sha(BVEL)
    with zipfile.ZipFile(BVEL) as archive:
        for member in sorted(archive.namelist()):
            if not member.endswith('.xyz'):continue
            raw=archive.read(member)
            for f in frames(raw):
                mid=f['material_id'];assert mid is not None
                composition=Composition(Counter(f['species']))
                row=dict(material_id=mid,formula=composition.reduced_formula,normalized_composition=norm_formula(composition.formula),
                    atom_count=f['count'],source_member=member,archive_sha256=archive_hash,
                    source_scope='Li-containing BVEL crystal; cathode role unresolved',mobile_ion='Li',
                    parent_coordinates_locally_available=True,verified_DFT_parent=mid in known.index,
                    source_role='unresolved',spacegroup_symbol=None,coordinate_blocking_group=None,
                    group_is_phase_certificate=False)
                if mid in known.index:
                    k=known.loc[mid];assert same_composition(k.formula,composition.formula)
                    row.update(spacegroup_symbol=k.spacegroup_symbol,coordinate_blocking_group=k.structure_equivalence_group)
                for key in ['E_1D','E_2D','E_3D']:
                    match=re.search(r'(?:^|\s)'+key+r'=([^\s]+)',f['header']);row[key+'_eV']=float(match.group(1)) if match else None
                rows.append(row)
    data=pd.DataFrame(rows);assert data.material_id.is_unique
    index=pd.read_csv(ROOT/'data/processed/litraj_bvel13k_index.csv')
    assert set(data.material_id)==set(index.material_id)
    data.to_csv(OUT/'BVEL_parent_crystal_inventory.csv',index=False)
    return data

def devi_paths():
    raw=js(RAW);audit=pd.read_csv(DEVI_AUDIT).set_index('source_record_id')
    geom=pd.read_csv(DEVI_GEOM).set_index('source_record_id')
    leads=pd.read_csv(LEADS).set_index('source_record_id');frozen=pd.read_csv(A).set_index('source_record_id')
    matcher=StructureMatcher(ltol=.05,stol=.05,angle_tol=2,primitive_cell=True,scale=False,attempt_supercell=True)
    representatives={};rows=[];hosts={};group_sequence=0
    for entry in raw:
        sid='Devi2025:'+str(entry['jid']);old=audit.loc[sid];ion=old.mobile_ion
        if ion not in ['Li','Na']:continue
        a,b=structure(entry['structure_ini']),structure(entry['structure_fin']);host=a.copy()
        host.remove_species([ion]);key=(ion,host.composition.reduced_formula)
        group=None
        for group_name,reference in representatives.get(key,[]):
            if matcher.fit(reference,host):group=group_name;break
        if group is None:
            group_sequence+=1;group=f'Devi_host_coordinate_{group_sequence:03d}'
            representatives.setdefault(key,[]).append((group,host));hosts[group]=host
        lead=leads.loc[sid];g=geom.loc[sid]
        is_frozen=sid in frozen.index
        row=dict(source='Devi2025_literature',source_record_id=sid,mobile_ion=ion,material_id=None,
            candidate_id=candidate_for(entry['sys_name'],ion),system_name=entry['sys_name'],
            reported_formula=entry['formula'],actual_endpoint_formula=a.composition.formula,
            normalized_composition=norm_formula(a.composition.formula),host_formula=host.composition.reduced_formula,
            reported_formula_matches_atomic_counts=same_composition(entry['formula'],a.composition.formula),
            declared_crystal_family=entry['crystal_class'],declared_spacegroup=entry['space_group'],
            coordinate_framework_group=group,coordinate_framework_definition='same-ion mobile-stripped host StructureMatcher ltol=.05/stol=.05/angle2deg/scale=False/attempt_supercell=True; blocking relation, not phase certificate',
            source_role=lead.cathode_role_evidence,frozen_provisional_cathode=is_frozen,
            exact_experimental_phase_cathode_verified=False,source_paper_key=old.source_paper_key,
            source_publication_title=lead.source_title,source_dataset_doi=lead.source_dataset_doi,
            original_XC=entry['XC'],target_eV=entry['target'],target_definition='reported migration Em; directional/KRA convention not encoded',
            initial_structure_available=True,final_structure_available=True,stored_intermediate_images=0,
            stored_peak_image_available=False,rigorously_converged_transition_state_verified=False,
            common_cell=bool(g.cell_matrices_equal),strict_single_mover_gate=bool(g.strict_gate_pass),
            original_endpoint_order_retained=bool(g.atom_order_match),BVSE_exact_pair_available=False,
            validation_group=frozen.loc[sid,'conservative_component'] if is_frozen else old.global_connected_group,
            historical_connected_group=frozen.loc[sid,'connected_group'] if is_frozen else None,
            source_initial_sha256=old.exact_initial_sha256,source_final_sha256=old.exact_final_sha256,
            source_file=str(RAW.relative_to(ROOT)),cross_source_phase_or_path_match_verified=False,
            scientific_training_admission='frozen Task A cohort only' if is_frozen else 'unresolved; not newly admitted',
            original_target_unchanged=True)
        rows.append(row)
    data=pd.DataFrame(rows);assert set(data.source_record_id)==set(leads.index)
    data.to_csv(OUT/'literature_LiNa_path_inventory.csv',index=False)
    dump('framework_group_method.json',dict(method='Coordinate-host equivalence within the original literature source only',
        parameters=dict(ltol=.05,stol=.05,angle_tol=2,primitive_cell=True,scale=False,attempt_supercell=True),
        mobile_species_removed=True,Li_Na_never_merged=True,source_paths=len(data),diagnostic_groups=data.coordinate_framework_group.nunique(),
        caveat='Groups can combine mobile occupancy states sharing a host. They are neither experimentally certified polymorph counts nor new validation assignments. Cross-source equivalence is not inferred.'))
    return data

def litraj_paths():
    paths=pd.read_csv(PATHS);parents=pd.read_csv(PARENTS).set_index('material_id');rows=[];checks=[]
    with zipfile.ZipFile(DFTZ) as z:
        for r in paths.itertuples():
            initial=z.read(r.initial_member);target=z.read(r.DFT_member)
            assert sha_bytes(initial)==r.initial_member_sha256 and sha_bytes(target)==r.DFT_member_sha256
            ini_frames=frames(initial);dft_frames=frames(target)
            energies=np.array([f['energy'] for f in dft_frames],float)
            assert np.isfinite(energies).all()
            maximum=int(np.argmax(energies));minimum=int(np.argmin(energies));difference=float(np.ptp(energies)-r.em_dft)
            assert abs(difference)<1e-9
            p=parents.loc[r.material_id]
            checks.append(dict(source_record_id=r.source_record_id,initial_images=len(ini_frames),DFT_images=len(dft_frames),
                serialized_energy_count=len(energies),source_range_minus_unchanged_label_eV=difference,
                archived_maximum_image=maximum,archived_minimum_image=minimum,
                internal_maximum=maximum not in [0,len(energies)-1],internal_minimum=minimum not in [0,len(energies)-1],
                initial_member_sha256=r.initial_member_sha256,DFT_member_sha256=r.DFT_member_sha256,
                serialized_forces_present=all('forces:R:3' in f['header'] for f in dft_frames),
                rigorous_saddle_convergence_verified=False))
            rows.append(dict(source='LiTraj_DFT',source_record_id=r.source_record_id,mobile_ion='Li',material_id=r.material_id,
                candidate_id='LMSO' if same_composition(p.formula,'Li2MnSiO4') else None,system_name=p.formula,
                reported_formula=p.formula,actual_endpoint_formula=Composition(Counter(ini_frames[0]['species'])).formula,
                normalized_composition=norm_formula(p.formula),host_formula=None,
                declared_crystal_family=None,declared_spacegroup=p.spacegroup_symbol,
                coordinate_framework_group=p.structure_equivalence_group,
                coordinate_framework_definition=p.group_definition,
                source_role='unresolved ionic-material role; not automatically a cathode',
                frozen_provisional_cathode=False,exact_experimental_phase_cathode_verified=r.material_id=='mp-559240',
                source_paper_key='LiTraj2025',source_publication_title='LiTraj source study',source_dataset_doi='10.1038/s41524-025-01571-z',
                original_XC=r.XC,target_eV=r.em_dft,target_definition='original max(all stored DFT images)-min(all stored DFT images)',
                initial_structure_available=True,final_structure_available=True,stored_intermediate_images=max(0,len(dft_frames)-2),
                stored_peak_image_available=True,rigorously_converged_transition_state_verified=False,
                common_cell=True,strict_single_mover_gate=bool(r.geometry_verified),original_endpoint_order_retained=True,
                BVSE_exact_pair_available=bool(r.paired_training_eligible),validation_group=p.structure_equivalence_group,
                historical_connected_group=None,source_file=str(DFTZ.relative_to(ROOT)),
                cross_source_phase_or_path_match_verified=False,scientific_training_admission='frozen general-ionic-material Tasks B/C; not cathode-only',
                original_target_unchanged=True))
    pd.DataFrame(checks).to_csv(OUT/'DFT_archive_recount.csv',index=False)
    return pd.DataFrame(rows)

def sha_bytes(data):return hashlib.sha256(data).hexdigest()

def fp_paths():
    paths=pd.read_csv(FP);roles=pd.read_csv(FP_ROLES).set_index('icsd_id');phase=pd.read_csv(FP_GEOM).set_index('icsd_id')
    targets=pd.read_csv(FP_TARGET).set_index('source_record_id');rows=[]
    for r in paths.itertuples():
        role=roles.loc[r.icsd_id];p=phase.loc[r.icsd_id];t=targets.loc[r.source_record_id]
        rows.append(dict(source='FPDeErr_quarantined',source_record_id=r.source_record_id,mobile_ion=r.mobile_ion,
            material_id='ICSD:'+str(r.icsd_id),candidate_id=None,system_name=role.source_formula,
            reported_formula=role.source_formula,actual_endpoint_formula=p.actual_endpoint_union_formula,
            normalized_composition=norm_formula(p.actual_endpoint_union_formula),host_formula=None,
            declared_crystal_family=role.family_context,declared_spacegroup=p.diagnostic_spacegroup_symbol,
            coordinate_framework_group=r.conservative_parent_blocking_group,
            coordinate_framework_definition='CP22E endpoint-union/overlap conservative blocking group; not phase certificate',
            source_role=role.role_classification,frozen_provisional_cathode=False,exact_experimental_phase_cathode_verified=False,
            source_paper_key='FPDeErr2026',source_publication_title='FP-DeErr migration dataset; source-wide protocol',
            source_dataset_doi=r.source_reference,original_XC='source-wide protocol only; no per-run qualification',
            target_eV=t.profile_range_eV,target_definition='retrospective archived DFT profile range; not admitted physical barrier',
            initial_structure_available=True,final_structure_available=True,stored_intermediate_images=5,
            stored_peak_image_available=True,rigorously_converged_transition_state_verified=False,
            common_cell=True,strict_single_mover_gate=r.source_single_mover_verified,original_endpoint_order_retained=True,
            BVSE_exact_pair_available=False,validation_group=r.conservative_parent_blocking_group,
            historical_connected_group=None,source_file=str(FP.relative_to(ROOT)),cross_source_phase_or_path_match_verified=False,
            scientific_training_admission='quarantined; no new external evaluation or training',original_target_unchanged=True))
    return pd.DataFrame(rows)

def work():
    bvel=bvel_inventory();devi=devi_paths();litraj=litraj_paths();fp=fp_paths()
    all_paths=pd.concat([devi,litraj,fp],ignore_index=True)
    assert all_paths.source_record_id.is_unique
    all_paths.to_csv(OUT/'DFT_LiNa_path_inventory.csv',index=False)
    bvse=pd.read_csv(BVSE);paired=pd.read_csv(PATHS)
    lower=pd.concat([pd.DataFrame(dict(source='LiTraj_optimized_BVSE122k',source_record_id='BVSE122k:'+bvse.edge_id,
        material_id=bvse.material_id,edge_id=bvse.edge_id,mobile_ion='Li',target_eV=bvse.em,
        label_definition='optimized individual BVSE path range; not original paired preconditioner',
        source_file=str(BVSE.relative_to(ROOT)))),pd.DataFrame(dict(source='LiTraj_original_paired_BVSE',
        source_record_id='PairedBVSE:'+paired.edge_id,material_id=paired.material_id,edge_id=paired.edge_id,mobile_ion='Li',
        target_eV=paired.em_bvse,label_definition='original preconditioner profile range; paired to DFT; not extra DFT data',source_file=str(PATHS.relative_to(ROOT))))],ignore_index=True)
    lower.to_csv(OUT/'BVSE_path_inventory.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    # Material assertions stay source-qualified. No cross-source formula joins certify phase identity.
    units=[]
    for (source,group),d in all_paths.groupby(['source','coordinate_framework_group'],dropna=False):
        units.append(dict(source=source,source_unit_id=group,mobile_ion=';'.join(sorted(d.mobile_ion.unique())),
            reported_formulas=';'.join(sorted(d.reported_formula.dropna().unique())),material_ids=';'.join(sorted(d.material_id.dropna().unique())),
            declared_spacegroups=';'.join(sorted(d.declared_spacegroup.dropna().unique())),DFT_paths=len(d),
            frozen_provisional_cathode_paths=int(d.frozen_provisional_cathode.sum()),
            exact_phase_cathode_evidence=bool(d.exact_experimental_phase_cathode_verified.any()),
            source_roles=';'.join(sorted(d.source_role.unique())),phase_certificate=False,
            source_record_ids=';'.join(d.source_record_id),unit_definition=d.coordinate_framework_definition.iloc[0]))
    for d in bvel[~bvel.verified_DFT_parent].itertuples():
        units.append(dict(source='BVEL_auxiliary_crystal',source_unit_id=d.material_id,mobile_ion='Li',
            reported_formulas=d.formula,material_ids=d.material_id,declared_spacegroups=None,DFT_paths=0,
            frozen_provisional_cathode_paths=0,exact_phase_cathode_evidence=False,source_roles='unresolved; no automatic cathode assignment',
            phase_certificate=False,source_record_ids=d.material_id,
            unit_definition='literal local crystal ID; independence/polymorph equivalence not evaluated outside the verified DFT parent set'))
    material=pd.DataFrame(units);material.to_csv(OUT/'LiNa_material_source_inventory.csv',index=False)
    mp=pd.read_csv(MP);mp.to_csv(OUT/'MP_electrode_context_inventory.csv',index=False)
    # Experimental conductor inventories remain separate from cathode diffusion evidence.
    experimental=pd.read_csv(EXP)
    experimental.to_csv(OUT/'experimental_control_inventory.csv',index=False)
    counts=[]
    for source,d in all_paths.groupby('source'):
        counts.append(dict(population=source,observation_unit='source-qualified DFT path record',rows=len(d),
            Li=int(d.mobile_ion.eq('Li').sum()),Na=int(d.mobile_ion.eq('Na').sum()),
            coordinate_blocking_groups=d.coordinate_framework_group.nunique(),unique_source_material_ids=d.material_id.nunique(),
            frozen_cathode_paths=int(d.frozen_provisional_cathode.sum()),stored_peak_images=int(d.stored_peak_image_available.sum()),
            verified_saddles=int(d.rigorously_converged_transition_state_verified.sum()),sum_across_populations_valid=False))
    for population,d,unit in [('BVSE optimized paths',bvse,'low-fidelity individual path range'),
        ('BVSE original paired preconditioners',paired,'low-fidelity original path input paired to DFT'),
        ('BVEL crystals',bvel,'crystal-level network thresholds, not hop barriers'),
        ('MP insertion electrode documents',mp,'computed electrochemical document, not transport label'),
        ('Experimental conductivity controls',experimental,'published conductor record; no verified cathode transport linkage')]:
        counts.append(dict(population=population,observation_unit=unit,rows=len(d),
            Li=int(d.mobile_ion.eq('Li').sum()) if 'mobile_ion' in d else None,
            Na=int(d.mobile_ion.eq('Na').sum()) if 'mobile_ion' in d else None,
            coordinate_blocking_groups=None,unique_source_material_ids=d.material_id.nunique() if 'material_id' in d else None,
            frozen_cathode_paths=None,stored_peak_images=None,verified_saddles=0,sum_across_populations_valid=False))
    pd.DataFrame(counts).to_csv(OUT/'authoritative_population_counts.csv',index=False)
    classifications=all_paths.groupby(['source','mobile_ion','source_role'],dropna=False).size().rename('paths').reset_index()
    classifications.to_csv(OUT/'source_role_classification_counts.csv',index=False)
    dump('inventory_recount_summary.json',dict(DFT_LiNa_records=len(all_paths),source_counts=all_paths.source.value_counts().to_dict(),
        current_frozen_cathode_paths=int(all_paths.frozen_provisional_cathode.sum()),
        current_cathode_coordinate_frameworks=pd.read_csv(A).verified_framework_group.nunique(),
        current_cathode_papers=pd.read_csv(A).source_bibtex_key.nunique(),
        current_strict_framework_paper_components=pd.read_csv(A).conservative_component.nunique(),
        BVEL_crystals=len(bvel),BVSE_optimized_records=len(bvse),original_paired_BVSE_records=len(paired),
        unique_literal_BVSE_parent_ids=bvse.material_id.nunique(),
        BVSE_parent_ids_missing_local_BVEL_structure=sorted(set(bvse.material_id)-set(bvel.material_id)),
        source_qualified_material_assertions=len(material),MP_context_documents=len(mp),
        external_exact_verified_cathode_subset_rows=len(pd.read_csv(F/'verified_cathode_subset.csv')),
        cross_source_system_count='not asserted; unknown exact phase equivalences prevent a global independent-material total',
        trained_models=0,physical_calculations=0))

OUTPUTS=['BVEL_parent_crystal_inventory.csv','literature_LiNa_path_inventory.csv','framework_group_method.json',
    'DFT_archive_recount.csv','DFT_LiNa_path_inventory.csv','BVSE_path_inventory.csv.gz','LiNa_material_source_inventory.csv',
    'MP_electrode_context_inventory.csv','experimental_control_inventory.csv','authoritative_population_counts.csv',
    'source_role_classification_counts.csv','inventory_recount_summary.json']
INPUTS=[RAW,DEVI_AUDIT,DEVI_GEOM,PATHS,PARENTS,BVEL,DFTZ,BVSE,A,LEADS,MP,FP,FP_ROLES,FP_GEOM,FP_TARGET,EXP,
    F/'verified_cathode_subset.csv',Path(__file__),OUT/'common.py']
if __name__=='__main__':
    baseline();stage('01_local_inventory',INPUTS,OUTPUTS,work,force='--force' in sys.argv)
