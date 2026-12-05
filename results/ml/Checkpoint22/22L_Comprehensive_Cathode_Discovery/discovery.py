"""Discover source-qualified cathode leads before shortlist selection."""
import re
from fractions import Fraction
from collections import Counter
import numpy as np,pandas as pd
from pymatgen.core import Composition
from common import *
environment()
# Formula comparisons discover composition leads; they do not certify a phase/path.
# The original literature system names supply additional, separately retained phase clues.
DEFINITIONS=[
 ('LMSO','Li2MnSiO4','Li','orthosilicate',r'^Li2MnSiO4','Pmn21 pilot and other source polymorphs'),
 ('LFP','LiFePO4','Li','olivine phosphate',r'^O-(LiFePO4|FePO4_Li)$','olivine'),
 ('LCO','LiCoO2','Li','layered oxide',r'^LiCoO2_','O3 layered'),
 ('NFP_O','NaFePO4','Na','olivine phosphate',r'^O-NaFePO4$','olivine; maricite kept separate'),
 ('NVP','Na3V2(PO4)3','Na','NASICON phosphate',r'(?!)','NASICON; charge ordering must be qualified'),
 ('LMO','LiMn2O4','Li','spinel oxide',r'^(LiMn2O4|Mn2O4_Li)$','spinel'),
 ('NAMP','Na4MnAl(PO4)3','Na','NASICON phosphate',r'^Na4MnAlP3O12_','quarantined structural anomaly'),
 ('NMO','Na2MnO3','Na','sodium-rich oxide',r'^Na2MnO3_','source polymorphs; computational candidate'),
 ('LVP','LiVOPO4','Li','vanadyl phosphate',r'VOPO4','alphaI/beta/epsilon kept separate'),
 ('NVO','NaVOPO4','Na','vanadyl phosphate',r'VOPO4','alphaI/beta/epsilon kept separate'),
 ('NCO','NaCoO2','Na','layered oxide',r'^O3-NaCoO2$','O3; not P2'),
 ('NFP_M','NaFePO4','Na','maricite phosphate',r'^M-NaFePO4_','maricite phase control'),
 ('LMP','LiMnPO4','Li','olivine phosphate',r'^O-(LiMnPO4|MnPO4_Li)$','olivine'),
 ('LCP','LiCoPO4','Li','olivine phosphate',r'^O-(LiCoPO4|CoPO4_Li)$','olivine; high-voltage interface risk'),
 ('LNP','LiNiPO4','Li','olivine phosphate',r'^O-(LiNiPO4|NiPO4_Li)$','olivine; practical voltage limitation'),
 ('LFSO','Li2FeSiO4','Li','orthosilicate',r'^Li2FeSiO4','source polymorphs; cycling rearrangement'),
 ('LFSF','LiFeSO4F','Li','fluorosulfate',r'^FeSO4F_Li_','tavorite/triplite must be identified'),
 ('LFPP','Li2FeP2O7','Li','pyrophosphate',r'(?!)','pyrophosphate'),
 ('L3VP','Li3V2(PO4)3','Li','NASICON-related phosphate',r'(?!)','monoclinic versus rhombohedral separate'),
 ('LFPOF','Li2FePO4F','Li','fluorophosphate',r'(?!)','polymorph/charge state requires verification'),
 ('LNMO','LiNi0.5Mn1.5O4','Li','spinel oxide',r'(?!)','ordered P4332 versus disordered Fd-3m'),
 ('NMC811','LiNi0.8Mn0.1Co0.1O2','Li','layered oxide',r'(?!)','Ni-rich layered; local exact structure not assumed'),
 ('LNO','LiNiO2','Li','layered oxide',r'^(LiNiO2_|NiO2_Li)','layered; cation mixing'),
 ('NTMO','Na0.44MnO2','Na','tunnel oxide',r'(?!)','tunnel Na0.44MnO2; not generic NaMn2O4'),
 ('NFPP','Na2FeP2O7','Na','pyrophosphate',r'(?!)','pyrophosphate'),
 ('NVPF','Na3V2(PO4)2F3','Na','fluorophosphate',r'(?!)','tetragonal framework; not NVP'),
 ('P2_NNM','Na0.6666666667Ni0.3333333333Mn0.6666666667O2','Na','layered oxide',r'(?!)','specific P2 composition; not all NaxMO2'),
 ('LFBO','LiFeBO3','Li','borate',r'^(LiFeBO3|FeBO3_Li)','monoclinic and hexagonal source settings separate'),
 ('LMBO','LiMnBO3','Li','borate',r'^(LiMnBO3|MnBO3_Li)','source polymorphs'),
 ('LVPF','LiVPO4F','Li','fluorophosphate',r'^LiVPO4F','tavorite-like; source phase retained'),
 ('NFPC','Na3FePO4CO3','Na','carbonophosphate',r'^Na3FePO4CO3','source carbonate phosphate'),
 ('L2MO','Li2MnO3','Li','lithium-rich oxide',r'^Li2MnO3_','activation/oxygen-redox risk'),
 ('LTS','LiTiS2','Li','layered sulfide',r'^LiTiS2$','historical intercalation comparator'),
 ('LFS2','LiFeS2','Li','sulfide',r'^LiFeS2$','conversion/intercalation distinction unresolved'),
 ('NFSO','Na2FeSiO4','Na','orthosilicate',r'^Na2FeSiO4_','computational silicate lead'),
 ('NMSO','Na2MnSiO4','Na','orthosilicate',r'^Na2MnSiO4_','computational silicate lead')]
def key(formula,host_ion=None):
    try:
        c=Composition(str(formula));v={e.symbol:n for e,n in c.items() if e.symbol!=host_ion};total=sum(v.values())
        return '|'.join(f'{e}:{Fraction(float(n/total)).limit_denominator(1000000)}' for e,n in sorted(v.items())) if total else None
    except (ValueError,TypeError,ZeroDivisionError):return None
def redox_lead(formula,ion):
    try:
        c=Composition(str(formula));s={e.symbol for e in c.elements}
        return ion in s and bool(s & {'V','Cr','Mn','Fe','Co','Ni','Mo','Ru'})
    except (ValueError,TypeError):return False
def work():
    paths=pd.read_csv(OUT/'DFT_LiNa_path_inventory.csv');b=pd.read_csv(OUT/'BVEL_parent_crystal_inventory.csv')
    lower=pd.read_csv(OUT/'BVSE_path_inventory.csv.gz');mp=pd.read_csv(OUT/'MP_electrode_context_inventory.csv')
    units=pd.read_csv(OUT/'LiNa_material_source_inventory.csv');source=paths.groupby(['source','coordinate_framework_group'],dropna=False)
    # Preserve phase/occupancy source distinctions rather than merge the same formula globally.
    details={}
    for (src,g),d in source:
        details[(src,str(g))]=dict(paths=len(d),source_record_ids=';'.join(d.source_record_id),endpoint_pairs=int((d.initial_structure_available&d.final_structure_available).sum()),
            peak_images=int(d.stored_peak_image_available.sum()),original_labels=';'.join(sorted(set(d.target_definition))),
            declared_families=';'.join(sorted(d.declared_crystal_family.dropna().astype(str).unique())),source_papers=';'.join(sorted(d.source_paper_key.dropna().astype(str).unique())),
            strict_groups=';'.join(sorted(d.validation_group.dropna().unique())),phase_certificate=False)
    enriched=[]
    counts=lower[lower.source=='LiTraj_optimized_BVSE122k'].groupby('material_id').size()
    for r in units.itertuples():
        ids=str(r.material_ids).split(';') if pd.notna(r.material_ids) else []
        item=dict(material_unit_id=r.source+'::'+str(r.source_unit_id),source=r.source,source_unit_id=r.source_unit_id,
            mobile_ion=r.mobile_ion,reported_formulas=r.reported_formulas,material_ids=r.material_ids,declared_spacegroups=r.declared_spacegroups,
            DFT_paths=r.DFT_paths,optimized_BVSE_formula_parent_paths=int(sum(counts.get(x,0) for x in ids)),
            source_roles=r.source_roles,exact_experimental_parent_evidence=r.exact_phase_cathode_evidence,
            globally_independent_phase_verified=False,unit_definition=r.unit_definition,
            composition_redox_lead=any(redox_lead(f,str(r.mobile_ion)) for f in str(r.reported_formulas).split(';')),
            descriptor_status='source/path-specific; see candidate feature coverage',rigorously_converged_TS_verified=False)
        item.update(details.get((r.source,str(r.source_unit_id)),dict(endpoint_pairs=0,peak_images=0,original_labels='crystal thresholds / lower-fidelity paths only',declared_families='',source_papers='LiTraj2025',strict_groups='',phase_certificate=False)))
        enriched.append(item)
    material=pd.DataFrame(enriched);material.to_csv(OUT/'complete_computational_material_inventory.csv',index=False)
    material[material.composition_redox_lead].to_csv(OUT/'composition_redox_discovery_leads.csv',index=False)
    bkeys=b.formula.map(key)
    mp_formula_columns=[c for c in ['formula','formula_pretty','formula_charge','formula_discharge'] if c in mp]
    assert mp_formula_columns,'Electrode formula contract missing'
    pkeys=paths.reported_formula.map(key)
    membership=[];context=[];discovery=[]
    old=pd.read_csv(K/'candidate_discovery_12_systems.csv').set_index('candidate_id')
    frozen_features=pd.read_csv(C21/'Data/Cathode_Physics_Features_v1.csv');frozen_B=pd.read_csv(C21/'Data/LiTraj_Physics_Features_v1.csv')
    for cid,formula,ion,family,pattern,phase in DEFINITIONS:
        compiled=re.compile(pattern)
        lit=paths[(paths.source=='Devi2025_literature') & paths.mobile_ion.eq(ion) & paths.system_name.map(lambda s:bool(compiled.search(str(s))))]
        # Exact stoichiometry is only a composition lead for the other sources.
        other=paths[(paths.source!='Devi2025_literature') & paths.mobile_ion.eq(ion) & pkeys.eq(key(formula))]
        found=pd.concat([lit,other]);bb=b[bkeys.eq(key(formula))] if ion=='Li' else b.iloc[:0]
        mm=mp[mp.mobile_ion.eq(ion)&np.logical_or.reduce([mp[c].map(key).eq(key(formula)).to_numpy() for c in mp_formula_columns])]
        if cid in ['NFP_O','NFP_M']:bb=bb.iloc[:0] # BVEL is Li-only; MP remains phase-ambiguous.
        for r in found.itertuples():membership.append(dict(candidate_id=cid,source_record_id=r.source_record_id,source=r.source,mobile_ion=ion,
            coordinate_framework_group=r.coordinate_framework_group,declared_spacegroup=r.declared_spacegroup,source_paper_key=r.source_paper_key,
            match_level='source nominal phase name' if r.source=='Devi2025_literature' else 'composition-only parent lead',
            exact_candidate_phase_path_identity_verified=False,original_role=r.source_role,quarantined=r.source=='FPDeErr_quarantined' or cid=='NAMP'))
        for r in bb.itertuples():context.append(dict(candidate_id=cid,source='BVEL',source_record_id=r.material_id,relation='composition-only crystal lead',same_phase_or_path_verified=False))
        for n,r in mm.iterrows():context.append(dict(candidate_id=cid,source='MP_electrode',source_record_id=str(r.get('mp_row',n)),relation='formula-level electrochemical context',same_phase_or_path_verified=False))
        ld=found[found.source=='Devi2025_literature'];df=found[found.source=='LiTraj_DFT'];fp=found[found.source=='FPDeErr_quarantined']
        discovery.append(dict(candidate_id=cid,formula=formula,mobile_ion=ion,family=family,phase_scope=phase,
            source_name_DFT_paths=len(ld),LiTraj_DFT_paths=len(df),quarantined_FP_formula_lead_paths=len(fp),
            source_qualified_framework_blocks=ld.coordinate_framework_group.nunique(),LiTraj_coordinate_blocks=df.coordinate_framework_group.nunique(),
            original_source_papers=found.source_paper_key.nunique(),source_initial_final_pairs=int((found.initial_structure_available&found.final_structure_available).sum()),
            stored_peak_images=int(found.stored_peak_image_available.sum()),rigorously_converged_transition_states=0,
            BVEL_formula_lead_crystals=len(bb),optimized_BVSE_formula_lead_paths=int(sum(counts.get(x,0) for x in bb.material_id)),
            exact_original_DFT_BVSE_pairs=int(df.BVSE_exact_pair_available.sum()),MP_formula_context_documents=len(mm),
            frozen_A_rows=int(frozen_features.source_record_id.isin(found.source_record_id).sum()),frozen_B_rows=int(frozen_B.source_record_id.isin(found.source_record_id).sum()),
            selected_22K=bool(old.loc[cid,'selected']) if cid in old.index else False,
            computational_lead=bool(len(found) or len(bb)),literature_extension_only=not bool(len(found) or len(bb)),
            phase_formula_match_is_identity=False,independent_global_framework_count=None))
    pd.DataFrame(discovery).to_csv(OUT/'expanded_candidate_discovery.csv',index=False)
    pd.DataFrame(membership).to_csv(OUT/'candidate_path_membership.csv',index=False)
    pd.DataFrame(context).to_csv(OUT/'candidate_formula_context.csv',index=False)
    # Preserve all source records; a composition filter is neither qualification nor exclusion.
    rows=[]
    for src,d in paths.groupby('source'):
        rows.append(dict(source=src,path_records=len(d),reported_compositions=d.reported_formula.nunique(),literal_material_IDs=d.material_id.nunique(),
            coordinate_blocking_units=d.coordinate_framework_group.nunique(),source_publications=d.source_paper_key.nunique(),
            experimentally_independent_framework_total=None,definition='source-qualified coordinate blocks; no global phase merge'))
    pd.DataFrame(rows).to_csv(OUT/'independent_framework_statistics.csv',index=False)
    dump('discovery_summary.json',dict(computational_material_source_units=len(material),redox_composition_leads=int(material.composition_redox_lead.sum()),
        canonical_candidates=len(DEFINITIONS),source_backed_candidate_systems=int(pd.DataFrame(discovery).computational_lead.sum()),
        all_labels_preserved=True,formula_only_matches_admitted_as_training=False,selection_uses_barrier_magnitude=False))
INPUTS=[OUT/n for n in ['DFT_LiNa_path_inventory.csv','BVEL_parent_crystal_inventory.csv','BVSE_path_inventory.csv.gz','MP_electrode_context_inventory.csv','LiNa_material_source_inventory.csv']]
INPUTS += [K/'candidate_discovery_12_systems.csv',C21/'Data/Cathode_Physics_Features_v1.csv',C21/'Data/LiTraj_Physics_Features_v1.csv',Path(__file__),OUT/'common.py']
OUTPUTS=['complete_computational_material_inventory.csv','composition_redox_discovery_leads.csv','expanded_candidate_discovery.csv','candidate_path_membership.csv','candidate_formula_context.csv','independent_framework_statistics.csv','discovery_summary.json']
if __name__=='__main__':stage('02_broad_candidate_discovery',INPUTS,OUTPUTS,work)
