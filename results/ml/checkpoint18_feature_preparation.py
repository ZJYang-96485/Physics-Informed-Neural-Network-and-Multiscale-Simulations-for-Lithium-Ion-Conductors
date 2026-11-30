"""DFT-configuration features and a missing-target preparation table, no ML.

All atom-coordinate features use archived LiTraj relaxed vacancy endpoints.
Parent MP/BVSE graph features remain in a separate proposal table and are never
silently inserted into the strict DFT feature matrix. Temperatures below are
planned conditions, not observations or additional independent materials.
"""
import argparse,io,json,sys,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from ase.io import read
from pymatgen.core import Element,Structure
from pymatgen.io.ase import AseAtomsAdaptor
from pymatgen.analysis.structure_matcher import StructureMatcher

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha
from checkpoint18_network_reconstruction import PILOTS
from src.transport.checkpoint18_descriptors_v2 import configuration_descriptors,ANION_PROXY

PROTOCOL='LiTraj_PBE_nonspin_520_Gamma_v1'
TEMPERATURES=[300.,400.,500.]
THERMAL_FEATURES=['f_temperature_K','f_inverse_temperature_Kinv','f_log10_temperature_K']


def condition_features(temperature_K):
    T=float(temperature_K)
    if not np.isfinite(T) or T<=0:raise ValueError('Positive finite absolute temperature required')
    return dict(f_temperature_K=T,f_inverse_temperature_Kinv=1/T,f_log10_temperature_K=float(np.log10(T)))


def candidate_table(parents,rec,network):
    phase=pd.read_csv(R/'checkpoint18_experimental_phase_match.csv')
    backup=pd.read_csv(R/'checkpoint18_backup_phase_match.csv')
    nitride=pd.read_csv(R/'checkpoint18_nitride_phase_match.csv')
    nitride_verified=bool(nitride[nitride.site_tolerance_normalized==.1].species_preserving_structure_match.all())
    local=Structure.from_file(ROOT/'data/raw/obelix_cifs/9lo.cif')
    match=StructureMatcher(ltol=.15,stol=.1,angle_tol=3,primitive_cell=True,attempt_supercell=True,scale=True)
    local_match=match.get_rms_dist(parents['mp-2878'],local)
    rows=[]
    for mid in PILOTS:
        selected=rec[rec.material_id==mid];p=parents[mid]
        sato_match=bool(phase[(phase.material_id==mid)&(phase.site_tolerance_normalized==.1)].species_preserving_structure_match.any())
        stats=network[(network.material_id==mid)&(network.cutoff_A==4.)].iloc[0]
        preferred=mid=='mp-559240';methodology=mid in ['mp-2878','mp-13725','mp-1199122'];nitride_pilot=mid=='mp-1199122'
        rank={'mp-559240':1,'mp-1199122':2,'mp-2878':3,'mp-13725':4,'mp-850798':5,'mp-759726':6,'mp-1176698':7}[mid]
        rows.append(dict(rank=rank,material_id=mid,parent_formula=p.composition.reduced_formula,
            parent_spacegroup_number=int(__import__('pymatgen.symmetry.analyzer',fromlist=['SpacegroupAnalyzer']).SpacegroupAnalyzer(p,symprec=.01).get_space_group_number()),
            cathode_parent_experimental_coordinates_verified=sato_match,
            parent_experimental_coordinates_verified=sato_match or (nitride_pilot and nitride_verified),
            cathode_role_evidence='Sato2012 crystal structure and cathode context; parent phase verified' if preferred else 'non-cathode structural methodology phase; no measured ionic transport established' if nitride_pilot else 'non-cathode electrolyte/methodology phase' if methodology else 'formula/nominal phase lead only; not a verified cathode configuration',
            phase_evidence='10.1107/S1600536812035040; species-preserving full-coordinate match' if preferred else 'Zeuner2009 thesis Tables7-2/7-3; full-coordinate match; synthesis DOI10.1002/ejic.201000671' if nitride_pilot else 'local OBELIX:9lo close-analogue CIF; no specimen/transport-label identity claim' if mid=='mp-2878' else 'no exact experimental coordinate match established',
            methodology_analogue_coordinate_match=(local_match is not None) if mid=='mp-2878' else False,
            methodology_only=methodology,DFT_path_count=len(selected),
            exact_source_hop_mapping_verified=True,DFT_relaxed_vacancy_endpoints_available=True,
            known_one_Li_vacancy_composition=True,candidate_orbits_within_4A=int(stats.symmetry_unique_candidate_orbits),
            covered_orbits_within_4A=int(stats.DFT_covered_orbits),missing_orbits_within_4A=int(stats.missing_orbits),
            parent_graph_dimension_within_4A=int(stats.candidate_max_dimension),covered_graph_dimension=int(stats.covered_max_dimension),
            complete_kinetic_network=False,attempt_frequencies_available=False,
            relevant_transport_literature='Liu2018 EIS apparent diffusion; Dong2019 electronic-dominant LMS conductivity; neither direct matched-SOC charge mobility' if preferred else 'Zeuner thesis p118 argues ionic conduction unlikely; no measured mobility; implementation pilot only' if nitride_pilot else 'existing conductivity leads require primary-source and carrier-basis review' if methodology else 'not verified for exact phase/SOC',
            fully_qualified_material_mobility_pilot=False,
            selection_status='preferred cathode PREPARATION pilot; not a validated mobility result' if preferred else 'backup NON-CATHODE methodology pilot; both short-hop orbits archived' if nitride_pilot else 'secondary NON-CATHODE methodology alternative' if methodology else 'conditional/rejected for immediate exact-phase pilot',
            selection_basis='phase identity, exact path mapping and small missing short-hop set; not barrier magnitude' if preferred else 'methodology feasibility only; explicitly not cathode selection' if methodology else 'phase and/or mechanism evidence insufficient'))
    table=pd.DataFrame(rows).sort_values('rank');table.to_csv(R/'checkpoint18_cathode_pilot_candidates.csv',index=False)
    return table


def feature_block(name):
    if name.startswith('f_host_fraction_') or name in ['f_mobile_is_Na','f_mobile_atom_fraction','f_mobile_count_per_host_atom','f_host_transition_metal_fraction','f_host_anion_proxy_fraction','f_host_polyanion_center_fraction','f_TM_atomic_number_mean']:
        return 'composition'
    if name in THERMAL_FEATURES+['f_parent_Li_removal_fraction']:return 'operating_conditions'
    if 'network' in name or 'bottleneck' in name or 'percolation' in name:return 'network_topology'
    if any(x in name for x in ['density','volume_per_atom','lattice','spacegroup']):return 'global_structure'
    if any(x in name for x in ['vacancy','mobile_site','occupancy']):return 'mobile_sublattice'
    return 'local_geometry'


def registry(table):
    definitions={
        'f_mobile_is_Na':'0 for Li, 1 for Na; LiTraj DFT cohort contains only Li, so currently constant',
        'f_mobile_atom_fraction':'occupied mobile atoms / all atoms in the archived vacancy configuration',
        'f_mobile_count_per_host_atom':'occupied mobile atoms / nonmobile host atoms',
        'f_volume_per_atom_A3':'archived cell volume / atom count; cell is inherited MP input, not newly relaxed here',
        'f_mass_density_g_cm3':'sum of atomic masses / archived periodic cell volume',
        'f_mobile_number_density_cm3':'occupied mobile count / archived volume times 1e24; a declared all-mobile-ion carrier basis, not experimental active-carrier density',
        'f_vacancy_fraction':'exactly one removed Li / Li sites in verified parent supercell',
        'f_mobile_site_count_in_supercell':'parent Li count times verified integer supercell determinant',
        'f_occupancy_fraction':'occupied Li / verified total Li sites',
        'f_nearest_anion_distance_mean_A':'mean over occupied Li of nearest periodic anion-proxy point distance found within 4.5 angstrom; missing if none in search sphere',
        'f_nearest_anion_distance_min_A':'minimum over occupied Li of nearest periodic anion-proxy point distance found within 4.5 angstrom',
        'f_anion_CN_2p5A_mean':'mean count of periodic anion-proxy images within 2.5 angstrom of occupied Li',
        'f_anion_CN_3A_mean':'mean count of periodic anion-proxy images within 3.0 angstrom of occupied Li',
        'f_anion_CN_3p5A_mean':'mean count of periodic anion-proxy images within 3.5 angstrom of occupied Li',
        'f_anion_CN_3A_std':'population standard deviation across occupied-Li 3 angstrom anion-proxy counts',
        'f_four_nearest_anion_radial_CV_mean':'mean radial std/mean of four nearest anion-proxy neighbors within 4.5 angstrom',
        'f_four_nearest_anion_tetra_angle_variance_deg2_mean':'sum of six (angle-109.47122deg)^2 / 5, mean over Li; shape proxy only unless fourfold coordination is verified',
        'f_four_nearest_anion_tie_averaged_angle_variance_deg2_mean':'mean expected sum of six (angle-109.47122deg)^2/5 over all equivalent nearest-four subsets at a fourth-neighbor distance tie; pair-inclusion weighting, tie tolerance1e-7 angstrom; geometric shape proxy, not proof of tetrahedral coordination',
        'f_framework_cation_CN_3A_mean':'mean count of non-Li, non-anion-proxy periodic neighbors within 3 angstrom',
        'f_nearest_occupied_mobile_distance_mean_A':'mean nearest occupied-Li periodic distance within 4.5 angstrom; missing when absent; does not invent empty-site geometry',
        'f_Li_point_Voronoi_volume_mean_A3':'mean certified periodic point-atom Voronoi cell volume at occupied Li; not free volume',
        'f_Li_point_Voronoi_volume_std_A3':'population standard deviation of certified occupied-Li point Voronoi volumes',
        'f_host_transition_metal_fraction':'transition-metal host atom count / all non-Li atoms, pymatgen element definition',
        'f_host_anion_proxy_fraction':'anion-proxy element count / all non-Li atoms; not inferred oxidation states',
        'f_host_polyanion_center_fraction':'B+Si+P host atom count / all non-Li atoms; explicit compositional proxy',
        'f_TM_atomic_number_mean':'atomic-number mean weighted by transition-metal host counts; missing if no transition metal',
        'f_temperature_K':'prespecified future target-generation condition; not a measured label',
        'f_inverse_temperature_Kinv':'1/T from independently prescribed positive absolute temperature; Arrhenius-coordinate representation, not an inferred activation energy',
        'f_log10_temperature_K':'log10(T / 1 kelvin), a dimensionless condition transform motivated by the Einstein mobility 1/T factor; no target values used',
        'f_parent_Li_removal_fraction':'removed Li / stoichiometric parent Li, a formal concentration coordinate, not calibrated experimental SOC',
        'f_network_dimension_DFT_aligned':'planned geometric graph dimension from independently DFT-relaxed complete-site geometry; not rate-weighted KMC topology',
        'f_network_degree_mean_DFT_aligned':'planned periodic proposed-hop degree at prespecified 4 angstrom; complete-site geometry required',
        'f_network_straight_line_clearance_mean_A':'planned straight-segment clearance to host point atoms in DFT-aligned complete-site geometry; not a NEB saddle descriptor'}
    rows=[]
    for name in sorted(c for c in table if c.startswith('f_')):
        special=name.startswith('f_lattice_') or name=='f_DFT_configuration_spacegroup_number'
        network=feature_block(name)=='network_topology'
        thermal=name in THERMAL_FEATURES
        composition=feature_block(name)=='composition' or name in ['f_vacancy_fraction','f_mobile_site_count_in_supercell','f_occupancy_fraction','f_parent_Li_removal_fraction']
        units='K^-1' if name=='f_inverse_temperature_Kinv' else 'dimensionless' if name=='f_log10_temperature_K' else 'angstrom^3' if name.endswith('_A3') else 'angstrom' if name.endswith('_A') else 'g/cm^3' if name.endswith('_g_cm3') else 'cm^-3' if name.endswith('_cm3') else 'K' if name.endswith('_K') else 'degree^2' if 'deg2' in name else 'degree' if name.endswith('_deg') else 'dimensionless'
        definition=definitions.get(name,'host elemental fraction normalized over non-Li host atoms' if name.startswith('f_host_fraction_') else 'archived supercell lattice metric; representation-dependent' if name.startswith('f_lattice_') else 'space-group number of the relaxed vacancy configuration at symprec=0.01 angstrom; not an ordinal physical variable')
        valid=pd.to_numeric(table[name],errors='coerce').replace([np.inf,-np.inf],np.nan).notna()
        rows.append(dict(feature_name=name,block=feature_block(name),units=units,definition=definition,
            structure_input='independently prescribed temperature; no structure calculation' if thermal else 'defined composition and parent-site/vacancy counts; no relaxed atomic coordinates required' if composition else 'independently relaxed full-site structure still missing' if network else 'archived DFT-relaxed vacancy endpoint; MP-derived fixed lattice retained',
            required_endpoints=False,required_DFT_equilibrium_relaxation=not (thermal or composition),required_UMA=False,
            target_NEB_path_or_transition_state_required=False,target_KMC_required=False,
            available_for_unseen_candidate_before_NEB='yes after independent geometry relaxation and explicit vacancy/SOC construction',
            source_fidelity='prescribed external operating condition' if thermal else 'DFT atomic relaxation at fixed MP lattice; source cohort '+PROTOCOL,
            leakage_class='representation_dependent_audit_only' if name=='f_four_nearest_anion_tetra_angle_variance_deg2_mean' else 'pre_target_structural_or_condition',
            valid_candidate_records=int(valid.sum()),candidate_availability_percent=100*valid.mean(),
            availability_population='planned phase/SOC/T rows; repeated temperatures are not independent geometry/material samples',
            availability_population_rows=len(table),unique_materials_with_valid_value=int(table.loc[valid,'material_id'].nunique()),
            numeric_unique_nonmissing=int(pd.to_numeric(table[name],errors='coerce').nunique()),
            primary_proposed=(not special and not network and name not in ['f_mobile_site_count_in_supercell','f_occupancy_fraction','f_parent_Li_removal_fraction','f_four_nearest_anion_tetra_angle_variance_deg2_mean']),
            scientific_caveat='legacy arbitrary nearest-four selection is ordering-dependent at a distance tie; retained for audit only, replaced by versioned tie-averaged shape' if name=='f_four_nearest_anion_tetra_angle_variance_deg2_mean' else 'deterministic representations of the same condition; compare prespecified thermal ablations, not independent observations or enforced Arrhenius behavior' if thermal else 'supercell/cell representation; exclude raw lattice and numeric space group from primary model' if special else 'not yet calculable in strict cohort; prototype MP graph remains separate' if network else 'source endpoint stability/cell-protocol acceptance still required; no target-derived input',
            implementation_version='CP18_descriptor_v2_tie_averaged' if name=='f_four_nearest_anion_tie_averaged_angle_variance_deg2_mean' else 'CP18_legacy_order_dependent_shape_audit_only' if name=='f_four_nearest_anion_tetra_angle_variance_deg2_mean' else 'CP18_primary_descriptor_v1',
            anion_proxy_elements=';'.join(sorted(ANION_PROXY))))
    out=pd.DataFrame(rows);out.to_csv(R/'checkpoint18_mobility_feature_registry.csv',index=False)
    return out


def availability_status(row,name):
    try:value=float(row.get(name,np.nan))
    except (TypeError,ValueError):value=np.nan
    if np.isfinite(value):return True,'finite value available'
    if feature_block(name)=='network_topology':
        return False,'strict DFT-relaxed full-site geometry not available; MP-parent/hybrid graphs not substituted'
    if name=='f_TM_atomic_number_mean' and row.get('f_host_transition_metal_fraction')==0:
        return False,'undefined for a host with no transition-metal elements under the declared pymatgen classification'
    return False,'missing or nonfinite; no unsupported cause inferred'


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--archive',type=Path,default=Path('/tmp/checkpoint17_nebDFT2k.zip'))
    ap.add_argument('--refresh-conditions-only',action='store_true',help='reuse verified CP18 structure features; only regenerate deterministic temperature columns and their registry')
    args=ap.parse_args();verify()
    if args.refresh_conditions_only:
        dataset=pd.read_csv(R/'checkpoint18_dft_mobility_feature_dataset.csv')
        pending={field:['UNSELECTED_REQUIRES_PHYSICAL_PROTOCOL_REVIEW']*len(dataset)
            for field in ['target_physics_model_id','target_harmonic_approximation'] if field not in dataset}
        if pending:dataset=pd.concat([dataset,pd.DataFrame(pending,index=dataset.index)],axis=1)
        if 'configuration_or_ensemble_id' not in dataset:
            identity=['PLANNED_ONE_VACANCY_SOURCE_REFERENCE_'+str(mid)+'_'+str(digest)[:12]
                for mid,digest in zip(dataset.material_id,dataset.source_trajectory_sha256)]
            dataset=pd.concat([dataset,pd.DataFrame({'configuration_or_ensemble_id':identity},index=dataset.index)],axis=1)
        transformed=pd.DataFrame([condition_features(T) for T in dataset.f_temperature_K],index=dataset.index)
        dataset=pd.concat([dataset.drop(columns=[f for f in THERMAL_FEATURES if f in dataset]),transformed],axis=1)
        dataset.to_csv(R/'checkpoint18_dft_mobility_feature_dataset.csv',index=False)
        reg=registry(dataset);available=[]
        for row in dataset.to_dict('records'):
            for f in reg.feature_name:
                valid,reason=availability_status(row,f)
                available.append(dict(observation_id=row['observation_id'],material_id=row['material_id'],structural_family=row['structural_family'],
                    feature_name=f,available=valid,availability_reason=reason,source_fidelity='prescribed condition' if f in THERMAL_FEATURES else row['structure_fidelity'],target_valid=False))
        pd.DataFrame(available).to_csv(R/'checkpoint18_feature_availability.csv',index=False)
        verify();print('Deterministic condition representations refreshed; no structural recalculation or target generation.');return
    rec=pd.read_csv(R/'checkpoint18_litraj_barrier_reconciliation.csv')
    integrity=pd.read_csv(R/'checkpoint18_path_geometry_integrity.csv').set_index('edge_id')
    parents={mid:Structure.from_dict(s) for mid,s in json.loads((R/'checkpoint18_parent_structures.json').read_text()).items()}
    network=pd.read_csv(R/'checkpoint18_network_summary.csv');z=zipfile.ZipFile(args.archive)
    rows=[];voronoi=[]
    # Deterministic representative chosen without inspecting any target energy.
    representatives=rec.sort_values('edge_id').drop_duplicates('material_id')
    all_host_elements=sorted({e.symbol for p in parents.values() for e in p.composition.elements if e.symbol!='Li'})
    for number,row in enumerate(representatives.itertuples(index=False)):
        payload=z.read(row.trajectory_member);atoms=read(io.StringIO(payload.decode()),index=0,format='extxyz')
        structure=AseAtomsAdaptor.get_structure(atoms)
        f,proof=configuration_descriptors(structure,include_voronoi=True)
        parent=parents[row.material_id];M=int(integrity.loc[row.edge_id,'supercell_determinant']);sites=int(parent.composition['Li'])*M
        occupied=int(structure.composition['Li']);host=structure.composition.get_el_amt_dict();host.pop('Li')
        tm={e:v for e,v in host.items() if Element(e).is_transition_metal}
        f.update(f_vacancy_fraction=(sites-occupied)/sites,f_occupancy_fraction=occupied/sites,
            f_mobile_site_count_in_supercell=sites,
            f_host_transition_metal_fraction=sum(tm.values())/sum(host.values()),
            f_host_anion_proxy_fraction=sum(v for e,v in host.items() if e in ANION_PROXY)/sum(host.values()),
            f_host_polyanion_center_fraction=sum(host.get(e,0) for e in ['B','Si','P'])/sum(host.values()),
            f_TM_atomic_number_mean=sum(Element(e).Z*v for e,v in tm.items())/sum(tm.values()) if tm else np.nan)
        for element in all_host_elements:f.setdefault('f_host_fraction_'+element,0.)
        rows.append(dict(material_id=row.material_id,representative_edge_id=row.edge_id,
            representative_rule='lexicographically first edge ID; no target-value selection',
            source_member=row.trajectory_member,source_image_index=0,source_trajectory_sha256=row.trajectory_sha256,
            source_archive_sha256=sha(args.archive) if number==0 else '',
            protocol_id=PROTOCOL,structure_fidelity='DFT-relaxed atomic coordinates; fixed MP input lattice',
            formula=structure.composition.formula,parent_formula=parent.composition.reduced_formula,
            mobile_ion='Li',atom_count=len(structure),one_vacancy_verified=bool(integrity.loc[row.edge_id,'exactly_one_Li_removed']),
            source_hop_ID_geometry_verified=bool(integrity.loc[row.edge_id,'exact_source_hop_verified']),
            archived_endpoint_force_eV_A=row.raw_endpoint_fmax_initial_eV_A,
            stable_minimum_phonons_verified=False,cell_relaxation_protocol_alignment_verified=False,
            cathode_phase_verified=(row.material_id=='mp-559240'),
            candidate_only_not_training_row=True,**f))
        voronoi.append(dict(material_id=row.material_id,representative_edge_id=row.edge_id,**proof))
        if number%50==0:print('DFT structure features',number+1,'/',len(representatives),flush=True)
    candidates=pd.DataFrame(rows);candidates['source_archive_sha256']=candidates.source_archive_sha256.replace('',sha(args.archive))
    candidates.to_csv(R/'checkpoint18_dft_structure_candidate_features.csv',index=False)
    pd.DataFrame(voronoi).to_csv(R/'checkpoint18_voronoi_integrity.csv',index=False)
    selected=candidate_table(parents,rec,network)
    mobility=[]
    for mid in PILOTS:
        base=candidates[candidates.material_id==mid].iloc[0].to_dict();preferred=mid=='mp-559240'
        parent=parents[mid]
        formula_units=parent.composition.get_reduced_composition_and_factor()[1]*int(integrity.loc[base['representative_edge_id'],'supercell_determinant'])
        phase_names={'mp-559240':'Pmn21 Li2MnSiO4 parent verified by Sato2012 coordinates',
            'mp-1199122':'Pa-3 Li2CaSi2N4 parent verified by Zeuner2009 coordinates; NON-CATHODE',
            'mp-2878':'Pnma gamma-Li3PO4 source parent; local close-analogue CIF match; NON-CATHODE',
            'mp-13725':'Pmn21 beta-Li3PO4 source parent; NON-CATHODE',
            'mp-850798':'P21/c Li2MnSiO4 source parent; no match to checked monoclinic experimental coordinates',
            'mp-759726':'P-1 Li2MnSiO4 source parent; no checked experimental coordinate match',
            'mp-1176698':'P1 LiFeF3 source parent; cathode phase not verified'}
        family='orthosilicate_Li2MnSiO4_all_polymorphs' if mid in ['mp-559240','mp-759726','mp-850798'] else 'orthophosphate_Li3PO4_all_polymorphs' if mid in ['mp-2878','mp-13725'] else 'nitridosilicate_Li2CaSi2N4_methodology_only' if mid=='mp-1199122' else 'unverified_family_do_not_count'
        for temperature in TEMPERATURES:
            item=dict(base,observation_id=f'{mid}__one_vacancy__{temperature:g}K',phase_identity=phase_names[mid],
                parent_reduced_formula_units_in_DFT_cell=formula_units,
                Li_per_parent_reduced_formula=base['f_mobile_site_count_in_supercell']*base['f_occupancy_fraction']/formula_units,
                structural_family=family,structural_family_status='conservative grouping; polymorphs of same chemistry kept together',
                SOC_definition='one Li removed from fully occupied source parent; formal parent-relative removal fraction',
                SOC_calibrated_to_experimental_capacity=False,temperature_status='planned target-generation condition; no real KMC run',
                **condition_features(temperature),f_parent_Li_removal_fraction=base['f_vacancy_fraction'],
                f_network_dimension_DFT_aligned=np.nan,f_network_degree_mean_DFT_aligned=np.nan,
                f_network_straight_line_clearance_mean_A=np.nan,
                target_log10_mobility_cm2_Vs=np.nan,target_mobility_cm2_Vs=np.nan,
                target_D_charge_tensor_provenance='',target_uncertainty=np.nan,
                target_status='missing_complete_network_and_verified_IS_TS_phonon_rates',target_valid=False,
                target_physics_model_id='UNSELECTED_REQUIRES_PHYSICAL_PROTOCOL_REVIEW',
                target_harmonic_approximation='UNSELECTED_REQUIRES_PHYSICAL_PROTOCOL_REVIEW',
                configuration_or_ensemble_id='PLANNED_ONE_VACANCY_SOURCE_REFERENCE_'+mid+'_'+base['source_trajectory_sha256'][:12],
                target_carrier_basis='all explicitly modeled Li+ ions; N_Li in collective Einstein normalization',
                rate_configuration_model='one vacancy in archived supercell; no arbitrary-SOC extrapolation',
                primary_cathode_population_eligible=preferred,
                methodology_only=mid in ['mp-13725','mp-2878','mp-1199122'],
                quality_flags='no accepted collective target; fixed MP lattice; endpoint minima and spin/protocol acceptance pending; strict complete-site graph missing')
            mobility.append(item)
    dataset=pd.DataFrame(mobility);dataset.to_csv(R/'checkpoint18_dft_mobility_feature_dataset.csv',index=False)
    feature_registry=registry(dataset)
    available=[]
    for row in dataset.to_dict('records'):
        for f in feature_registry.feature_name:
            valid,reason=availability_status(row,f)
            available.append(dict(observation_id=row['observation_id'],material_id=row['material_id'],structural_family=row['structural_family'],
                feature_name=f,available=valid,availability_reason=reason,source_fidelity=row['structure_fidelity'],target_valid=False))
    pd.DataFrame(available).to_csv(R/'checkpoint18_feature_availability.csv',index=False)
    # Lightweight redundancy audit on the candidate pool, not target selection.
    numeric=candidates[[c for c in candidates if c.startswith('f_')]].select_dtypes(include='number')
    correlations=numeric.corr(min_periods=10);pairs=[]
    for i,a in enumerate(correlations):
        for b in correlations.columns[i+1:]:
            value=correlations.loc[a,b]
            if pd.notna(value) and abs(value)>=.95:pairs.append(dict(feature_a=a,feature_b=b,Pearson_r=value,
                interpretation='candidate structural redundancy only; no target relation or causal claim'))
    pd.DataFrame(pairs,columns=['feature_a','feature_b','Pearson_r','interpretation']).to_csv(R/'checkpoint18_feature_redundancy.csv',index=False)
    verify();print('Candidate structures',len(candidates),'planned pilot observations',len(dataset),'valid mobility labels',int(dataset.target_valid.sum()))


if __name__=='__main__':main()
