"""Twelve candidates and static, source-resolved geometry; no physical solver."""
import importlib.util,re,zipfile,json
import numpy as np,pandas as pd
from pymatgen.core import Structure,Composition
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer
from pymatgen.analysis.structure_matcher import StructureMatcher
from common import *
from inventory import CANDIDATES,RAW,DEVI_AUDIT,structure,frames,same_composition
environment()
spec=importlib.util.spec_from_file_location('cp22j_geometry_readonly',J/'geometry.py')
geo=importlib.util.module_from_spec(spec);spec.loader.exec_module(geo)
SELECTED=['LMSO','LFP','LCO','NFP_O','NVP']
REASONS={
 'LMSO':'Retain the experimentally linked Pmn21 pilot and its two archived paths; other LMSO polymorphs remain distinct.',
 'LFP':'Established olivine benchmark; distinguishes channel blocking, state of charge and particle-scale transport; supplies the Li counterpart to NaFePO4.',
 'LCO':'Layered-oxide contrast with vacancy-concentration dependence and strong orientation effects; existing source structures and experimental tracer evidence.',
 'NFP_O':'Na olivine counterpart enables a controlled cross-ion question; ion-exchange synthesis and maricite competition make phase identity essential.',
 'NVP':'NASICON/3D-network contrast with strong experimental and hybrid-DFT literature; a data-acquisition member, not a local DFT validation set.',
 'LMO':'Useful spinel reserve; two source records cite a review and span dilute/near-full occupancy; recover primary path provenance before admission.',
 'NAMP':'Hold from predictive use: stored source host stoichiometry conflicts with the named NASICON compound; preserve all three labels and flags.',
 'NMO':'Reserve theoretical sodium-rich oxide; title-level cathode evidence does not establish an experimentally stable active phase.',
 'LVP':'Useful polymorph reserve, but most paths share a paper/component with NaVOPO4; extra rows do not provide independent validation.',
 'NVO':'Useful cross-ion/polymorph reserve linked to LiVOPO4 by the same publication; do not select by its larger row count.',
 'NCO':'Layered Na comparison reserve; one O3 source record, no locally paired Na BVSE or microstructure identity.',
 'NFP_M':'Phase/processing control for NaFePO4; same formula and space-group number do not establish olivine site ordering.'}
LITERATURE={
 'LMSO':['10.1107/S1600536812035040','10.1039/C7RA03528D','10.1039/C8RA00624E'],
 'LFP':['10.1149/1.1633511','10.1038/nmat2251','10.1103/PhysRevB.84.054430','10.1021/nl1023595'],
 'LCO':['10.1038/s41524-022-00837-0','10.1016/S0378-7753(01)00638-3','10.1021/acsaem.2c02175','10.1021/acs.chemmater.3c00359'],
 'NFP_O':['10.1016/j.commatsci.2018.07.057','10.1039/C2NR32758A','10.1039/C1EE01782A'],
 'NVP':['10.1039/C4TA00230J','10.1039/C5CP05323D','10.3390/polym14010149','10.1039/D1TA09249A'],
 'LMO':['10.1039/C4TA04116J','10.1038/s41524-022-00837-0'],
 'NAMP':['10.1016/j.cej.2021.130680'], 'NMO':['10.1016/j.ssi.2018.02.039'],
 'LVP':['10.1039/C7TA04558A'],'NVO':['10.1039/C7TA04558A'],
 'NCO':['10.1039/C1EE01782A'], 'NFP_M':['10.1039/C1EE01782A','10.1039/D5TA02295A']}

def static_geometry(s,mover):
    v,_,proof=geo.minimum_images(s.lattice.matrix,s.frac_coords[None,:,:]-s.frac_coords[:,None,:])
    distance=np.linalg.norm(v,axis=-1)
    reference=s.lattice.get_all_distances(s.frac_coords,s.frac_coords)
    assert np.max(abs(distance-reference))<5e-10
    np.fill_diagonal(distance,np.inf);i,j=np.unravel_index(distance.argmin(),distance.shape)
    result=dict(atoms=len(s),formula=s.composition.formula,volume_A3=s.volume,min_interatomic_distance_A=distance[i,j],
        shortest_pair=f'{i}:{s[i].specie.symbol}--{j}:{s[j].specie.symbol}',
        maximum_PBC_comparison_error_A=float(np.max(abs(np.linalg.norm(v,axis=-1)-reference))),
        PBC_search_complete=proof['certified_complete'],nearest_mover_O_A=None,O_CN_2p5A=None,O_CN_3p0A=None,O_CN_3p5A=None)
    if mover is not None:
        oxygen=[k for k,site in enumerate(s) if site.specie.symbol=='O']
        if oxygen:result['nearest_mover_O_A']=float(distance[mover,oxygen].min())
        for cutoff,name in [(2.5,'O_CN_2p5A'),(3.,'O_CN_3p0A'),(3.5,'O_CN_3p5A')]:
            result[name]=sum(n.specie.symbol=='O' for n in s.get_neighbors(s[mover],cutoff+1e-10))
    return result

def work():
    paths=pd.read_csv(OUT/'DFT_LiNa_path_inventory.csv');bvel=pd.read_csv(OUT/'BVEL_parent_crystal_inventory.csv')
    lower=pd.read_csv(OUT/'BVSE_path_inventory.csv.gz');mp=pd.read_csv(OUT/'MP_electrode_context_inventory.csv')
    membership=[];discovery=[];links=[]
    for cid,formula,ion,family,phase,_ in CANDIDATES:
        data=paths[paths.candidate_id.eq(cid)]
        b=bvel[bvel.mobile_ion.eq(ion)&bvel.formula.map(lambda f:same_composition(f,formula))]
        m=mp[mp.mobile_ion.eq(ion)&(mp.formula_charge.map(lambda f:same_composition(f,formula))|mp.formula_discharge.map(lambda f:same_composition(f,formula)))]
        for row in data.itertuples():membership.append(dict(candidate_id=cid,source=row.source,source_record_id=row.source_record_id,
            matching_basis='explicit source system name and mobile ion; assigned family does not validate atomic host stoichiometry' if row.source.startswith('Devi') else 'exact nominal composition lead; polymorphs separately retained',
            exact_cross_source_phase_identity=False,role_flags_unchanged=True))
        for kind,table,key in [('BVEL_crystal',b,'material_id'),('MP_electrode_document',m,'mp_row')]:
            for row in table.to_dict('records'):
                links.append(dict(candidate_id=cid,source=kind,source_record_id=row[key],formula_match_only=True,
                    exact_phase_match_verified=False,exact_migration_path_match=False,
                    spacegroup_or_phase='not assigned from formula',source_file='BVEL_parent_crystal_inventory.csv' if kind=='BVEL_crystal' else 'MP_electrode_context_inventory.csv'))
        groups=data.groupby('source').coordinate_framework_group.nunique().to_dict()
        discovery.append(dict(candidate_id=cid,formula=formula,mobile_ion=ion,family=family,phase_scope=phase,
            selected=cid in SELECTED,portfolio_role='existing pilot' if cid=='LMSO' else 'literature/MP acquisition member' if cid=='NVP' else 'comparative member' if cid in SELECTED else 'reserve or phase control',
            local_DFT_paths=len(data),literature_DFT_paths=int(data.source.eq('Devi2025_literature').sum()),
            LiTraj_DFT_paths=int(data.source.eq('LiTraj_DFT').sum()),current_frozen_TaskA_paths=int(data.frozen_provisional_cathode.sum()),
            coordinate_blocks_by_source=json.dumps(groups),coordinate_blocks_are_independent_material_count=False,
            source_paper_keys=';'.join(sorted(data.source_paper_key.unique())),source_paper_count=data.source_paper_key.nunique(),
            BVEL_formula_lead_crystal_IDs=len(b),optimized_BVSE_formula_lead_paths=int(lower[(lower.source=='LiTraj_optimized_BVSE122k')&lower.material_id.isin(b.material_id)].shape[0]),
            exact_DFT_paired_BVSE_paths=int(data.BVSE_exact_pair_available.sum()),
            BVEL_formula_match_is_phase_certificate=False,MP_formula_context_documents=len(m),
            locally_available_endpoint_pairs=int((data.initial_structure_available&data.final_structure_available).sum()),
            stored_DFT_peak_images=int(data.stored_peak_image_available.sum()),verified_transition_states=0,
            literature_DOIs=';'.join(LITERATURE[cid]),rationale=REASONS[cid]))
    pd.DataFrame(discovery).to_csv(OUT/'candidate_discovery_12_systems.csv',index=False)
    pd.DataFrame(membership).to_csv(OUT/'candidate_DFT_membership.csv',index=False)
    pd.DataFrame(links).to_csv(OUT/'candidate_formula_only_context_links.csv',index=False)
    source_records={f'Devi2025:{r["jid"]}':r for r in js(RAW)}
    audit=pd.read_csv(DEVI_AUDIT).set_index('source_record_id')
    pre={r['source_record_id']:r for r in js(C21/'Data/independent_endpoint_inputs_v1.json')['records']}
    structural=[];provenance=[];quality=[];host_inputs=[]
    for r in paths[paths.candidate_id.notna()].itertuples():
        if r.source.startswith('Devi'):
            entry=source_records[r.source_record_id];a,b=structure(entry['structure_ini']),structure(entry['structure_fin'])
            idx=audit.loc[r.source_record_id,'mover_index'];mover=int(idx) if pd.notna(idx) else None
            exact_source='source-dataset reconstructed independent endpoints; original target path not supplied'
        else:
            entry=pre[r.source_record_id]
            a,b=[Structure.from_dict(entry[k]) if 'lattice' in entry[k] else structure(entry[k]) for k in ['initial','final']]
            mover=entry['mover_index'];exact_source=entry['endpoint_provenance']
        formula=next(f for cid,f,*_ in CANDIDATES if cid==r.candidate_id)
        expected=Composition({e.symbol:n for e,n in Composition(formula).items() if e.symbol!=r.mobile_ion})
        actual=Composition({e.symbol:n for e,n in a.composition.items() if e.symbol!=r.mobile_ion})
        host_ok=same_composition(expected.formula,actual.formula)
        for endpoint,s in [('initial',a),('final',b)]:
            metrics=static_geometry(s,mover)
            structural.append(dict(candidate_id=r.candidate_id,source_record_id=r.source_record_id,endpoint=endpoint,
                source=r.source,declared_parent_spacegroup=r.declared_spacegroup,mover_index=mover,
                mover_identity_gate_passed=r.strict_single_mover_gate,host_stoichiometry_matches_named_family=host_ok,
                source_only_unrelaxed_or_independently_prepared=True,physical_equilibrium_or_stability_claim=False,**metrics))
            if r.candidate_id in SELECTED:
                name=r.source_record_id.replace(':','_').replace('|','_')+'_'+endpoint+'.json'
                destination=OUT/'structures'/name;destination.parent.mkdir(exist_ok=True)
                destination.write_text(json.dumps(s.as_dict(),indent=2)+'\n')
                provenance.append(dict(candidate_id=r.candidate_id,source_record_id=r.source_record_id,endpoint=endpoint,
                    new_structure_file=str(destination.relative_to(OUT)),sha256=sha(destination),source_file=r.source_file,
                    source_context=exact_source,copy_is_new_relaxation=False,target_peak_used_as_input=False))
        host_inputs.append((r.candidate_id,r.source_record_id,r.mobile_ion,a))
        quality.append(dict(candidate_id=r.candidate_id,source_record_id=r.source_record_id,named_formula=formula,
            actual_source_formula=a.composition.formula,expected_host_formula=expected.formula,actual_host_formula=actual.formula,
            host_stoichiometry_consistent=host_ok,
            source_formula_matches_source_atoms=same_composition(r.reported_formula,a.composition.formula) if r.source.startswith('Devi') else None,
            finding='Named family host stoichiometry disagrees with stored source atoms' if not host_ok else 'Host stoichiometry compatible; phase/path identity still requires independent evidence',
            action='hold from new admission; verify original paper and source reconstruction' if not host_ok else 'preserve current scientific status',
            original_label_modified=False,previous_training_population_modified=False))
    pd.DataFrame(structural).to_csv(OUT/'candidate_endpoint_geometry.csv',index=False)
    pd.DataFrame(provenance).to_csv(OUT/'structural_provenance_registry.csv',index=False)
    pd.DataFrame(quality).to_csv(OUT/'source_integrity_findings.csv',index=False)
    # Compare same-ion host coordinates; formula only prefilters these comparisons.
    wanted=set(row['source_record_id'] for row in links if row['source']=='BVEL_crystal')
    matcher=StructureMatcher(ltol=.05,stol=.05,angle_tol=2,primitive_cell=True,scale=False,attempt_supercell=True)
    context_rows=[];parent_geometry=[]
    with zipfile.ZipFile(ROOT/'data/raw/litraj_BVEL13k.zip') as z:
        for name in sorted(z.namelist()):
            if not name.endswith('.xyz'):continue
            for frame in frames(z.read(name)):
                mid=frame['material_id']
                if mid not in wanted:continue
                lattice=np.array([float(x) for x in re.search(r'Lattice="([^"]+)"',frame['header']).group(1).split()]).reshape(3,3)
                s=Structure(lattice,frame['species'],frame['coords'],coords_are_cartesian=True,to_unit_cell=False)
                sg=SpacegroupAnalyzer(s,symprec=.01)
                parent_geometry.append(dict(material_id=mid,formula=s.composition.reduced_formula,
                    atom_count=len(s),spacegroup_symbol_diagnostic=sg.get_space_group_symbol(),
                    spacegroup_number_diagnostic=sg.get_space_group_number(),symmetry_tolerance_A=.01,
                    source_member=name,source_is_experimental_phase_certificate=False))
                for cid,sid,ion,a in host_inputs:
                    if ion!='Li' or not same_composition(s.composition.formula,next(f for c,f,*_ in CANDIDATES if c==cid)):continue
                    x=a.copy();x.remove_species([ion]);y=s.copy();y.remove_species([ion])
                    # StructureMatcher.fit is a geometry predicate, not model fitting.
                    match=matcher.fit(x,y)
                    context_rows.append(dict(candidate_id=cid,literature_or_DFT_record=sid,BVEL_material_id=mid,
                        host_coordinate_match=match,exact_full_defect_structure_match_verified=False,
                        exact_migration_endpoints_and_image_match=False,
                        admissible_paired_DFT_BVSE_label=False,
                        interpretation='host-coordinate lead only; defect, mobile occupancy and edge must still be matched' if match else 'formula lead fails the stated host-coordinate test',
                        method='mobile-stripped host; ltol=.05/stol=.05/angle2deg/scale=False; supercells allowed'))
    pd.DataFrame(parent_geometry).to_csv(OUT/'BVEL_candidate_parent_symmetry.csv',index=False)
    pd.DataFrame(context_rows).to_csv(OUT/'BVEL_literature_host_crosswalk.csv',index=False)
    # Phase-resolved source tables do not count supercells, occupancy states or source overlaps as new materials.
    grouping=paths[paths.candidate_id.notna()].groupby(['candidate_id','source','declared_crystal_family','declared_spacegroup','coordinate_framework_group'],dropna=False)
    phase_rows=[]
    for key,d in grouping:
        phase_rows.append(dict(zip(['candidate_id','source','declared_crystal_family','declared_spacegroup','coordinate_blocking_group'],key),
            source_paths=len(d),reported_compositions=';'.join(sorted(d.reported_formula.unique())),
            source_papers=';'.join(sorted(d.source_paper_key.unique())),
            source_record_ids=';'.join(d.source_record_id),
            new_independent_material_claim=False,reason='Source-qualified coordinate block; occupancy, metric and polymorph distinctions retained; cross-source phase equivalence not asserted'))
    pd.DataFrame(phase_rows).to_csv(OUT/'material_family_phase_table.csv',index=False)
    status=[]
    for cid in SELECTED:
        d=pd.DataFrame(structural);d=d[d.candidate_id.eq(cid)]
        status.append(dict(candidate_id=cid,local_endpoint_images=len(d),
            host_stoichiometry_compatible_images=int(d.host_stoichiometry_matches_named_family.sum()) if len(d) else 0,
            min_interatomic_distance_A=float(d.min_interatomic_distance_A.min()) if len(d) else None,
            structural_status='source geometry available with limitations; no new basin qualification' if len(d) else 'insufficient local phase-resolved atomic/path information',
            exact_phase_link='CP18 experimentally matched Pmn21 mp-559240 only; other records distinct' if cid=='LMSO' else 'published family identity; local path-to-experiment coordinate match unverified',
            future_directional_NEB_ready=False,physical_calculations_authorized=False))
    pd.DataFrame(status).to_csv(OUT/'selected_material_structure_status.csv',index=False)
    dump('selection_policy.json',dict(selected=SELECTED,discovered=len(CANDIDATES),opaque_weighted_score=False,
        rationale='Retain LMSO; add a reference olivine Li/Na pair, layered oxide and NASICON contrast. NVP is explicitly an acquisition member, not a fabricated local training population.',
        target_five_member_portfolio=True,prediction_quality_or_barrier_magnitude_used_for_selection=False,
        high_count_VOPO4_not_selected_automatically=True,NAMP_source_stoichiometry_flag_preserved=True,
        scope_change_or_physical_execution_authorized=False))

OUTPUTS=['candidate_discovery_12_systems.csv','candidate_DFT_membership.csv','candidate_formula_only_context_links.csv',
 'candidate_endpoint_geometry.csv','structural_provenance_registry.csv','source_integrity_findings.csv',
 'BVEL_candidate_parent_symmetry.csv','BVEL_literature_host_crosswalk.csv','material_family_phase_table.csv',
 'selected_material_structure_status.csv','selection_policy.json']
# Endpoint copies are also checked before resuming, not just their registry.
if (OUT/'DFT_LiNa_path_inventory.csv').exists():
    _selected=pd.read_csv(OUT/'DFT_LiNa_path_inventory.csv')
    OUTPUTS += ['structures/'+sid.replace(':','_').replace('|','_')+'_'+endpoint+'.json'
        for sid in _selected[_selected.candidate_id.isin(SELECTED)].source_record_id for endpoint in ['initial','final']]
INPUTS=[OUT/'DFT_LiNa_path_inventory.csv',OUT/'BVEL_parent_crystal_inventory.csv',OUT/'BVSE_path_inventory.csv.gz',
 OUT/'MP_electrode_context_inventory.csv',RAW,DEVI_AUDIT,C21/'Data/independent_endpoint_inputs_v1.json',
 ROOT/'data/raw/litraj_BVEL13k.zip',J/'geometry.py',Path(__file__),OUT/'inventory.py',OUT/'common.py']
if __name__=='__main__':stage('02_candidate_geometry',INPUTS,OUTPUTS,work,force='--force' in sys.argv)
