"""Independent reuse audit of Li2MnSiO4 geometry/kinetic gates and scale specs."""
from pathlib import Path
import sys,json,io,zipfile,importlib.util
sys.dont_write_bytecode=True
import pandas as pd,numpy as np
from preflight import OUT,ROOT,A,verify,log,sha
sys.path.insert(0,str(ROOT))
from src.transport.checkpoint18_geometry import PeriodicEdge,graph_topology
from pymatgen.core import Structure
from ase.io import read as ase_read
R=ROOT/'results/ml';MID='mp-559240'

def candidate(name):
    d=pd.read_csv(R/name);return d[d.material_id==MID].copy()

def main():
    verify();events=candidate('checkpoint18_source_cell_vacancy_events.csv');states=candidate('checkpoint18_source_cell_vacancy_states.csv');orbits=candidate('checkpoint18_source_cell_ideal_event_orbits.csv');stored=candidate('checkpoint18_source_cell_network_summary.csv').set_index('cutoff_A');rows=[]
    assert len(states)==32 and states.vacancy_count.eq(1).all() and states.modeled_Li_ions.eq(31).all()
    parent=Structure.from_dict(json.loads((R/'checkpoint18_parent_structures.json').read_text())[MID]);full=parent.copy();matrix=np.array(json.loads(states.iloc[0].source_cell_matrix),int);full.make_supercell(matrix);assert len(full)==128
    for cutoff,d in events.groupby('cutoff_A'):
        edges=[PeriodicEdge(int(v.vacancy_source_state),int(v.vacancy_target_state),(int(v.vacancy_periodic_a),int(v.vacancy_periodic_b),int(v.vacancy_periodic_c))) for v in d.itertuples()];top=graph_topology(len(states),edges)
        exact=[e for e,flag in zip(edges,d.exact_archived_endpoint_event_reference) if flag];exact_top=graph_topology(len(states),exact);o=orbits[orbits.cutoff_A==cutoff];covered=int((o.exact_archived_directed_event_references>0).sum())
        row=dict(material_id=MID,cutoff_A=cutoff,ideal_vacancy_states=len(states),modeled_Li_ions=31,source_atom_count=127,nominal_vacancy_fraction=1/32,nominal_formula='Li31Mn16Si16O64',experimental_SOC_verified=False,candidate_directed_events=len(edges),candidate_components=top['quotient_component_count'],candidate_winding_dimension=top['max_component_dimension'],exact_archived_directed_references=len(exact),exact_reference_fraction=len(exact)/len(edges),exact_reference_winding_dimension=exact_top['max_component_dimension'],geometric_undirected_orbits=len(o),orbits_with_archived_reference=covered,missing_geometric_orbits=len(o)-covered,accepted_rates=int(d.accepted_rate_s.notna().sum()),accepted_node_G=int(states.state_G_eV.notna().sum()),stable_relaxed_basin_states=int(states.relaxed_basin_verified.sum()),source='results/ml/checkpoint18_source_cell_vacancy_events.csv;geometry routine reused')
        assert row['candidate_directed_events']==int(stored.loc[cutoff,'candidate_directed_vacancy_events']);assert row['candidate_winding_dimension']==int(stored.loc[cutoff,'candidate_dimension']);assert row['accepted_rates']==0;rows.append(row)
    pd.DataFrame(rows).to_csv(OUT/'atomic_network_completeness.csv',index=False)
    orbits['required_action']=np.where(orbits.exact_archived_directed_event_references>0,'refine archived mechanism and verify independent minima/saddle/phonons','identify and converge missing mechanism;no barrier/rate assigned');orbits.to_csv(OUT/'atomic_orbit_requirements.csv',index=False)
    # Re-read original structures/energies for the two source paths;do not alter
    # range labels or treat a highest-energy image as a converged physical saddle.
    manifest=pd.read_csv(R/'Checkpoint21/Data/LiTraj_Path_Manifest.csv');manifest=manifest[manifest.material_id==MID];path_rows=[]
    archive=R/'Checkpoint21/Data/sources/nebDFT2k.zip'
    with zipfile.ZipFile(archive) as z:
        for v in manifest.itertuples():
            data=z.read(v.DFT_member);assert __import__('hashlib').sha256(data).hexdigest()==v.DFT_member_sha256
            images=ase_read(io.StringIO(data.decode()),format='extxyz',index=':');symbols=images[0].get_chemical_symbols();energies=np.array([x.get_potential_energy() for x in images]);force_max=[float(np.linalg.norm(x.get_forces(),axis=1).max()) for x in [images[0],images[-1]]]
            assert all(x.get_chemical_symbols()==symbols and np.all(x.pbc) for x in images);assert len(symbols)==127 and symbols.count('Li')==31
            assert np.isclose(np.ptp(energies),v.DFT_original_profile_range_eV,rtol=0,atol=1e-8)
            path_rows.append(dict(edge_id=v.edge_id,source_member=v.DFT_member,source_member_sha256=v.DFT_member_sha256,atom_count=len(symbols),Li_count=31,images=len(images),atomic_identities_order_and_PBC_consistent=True,original_DFT_range_eV=v.DFT_original_profile_range_eV,recomputed_profile_range_eV=float(np.ptp(energies)),profile_forward_eV=float(energies.max()-energies[0]),profile_reverse_eV=float(energies.max()-energies[-1]),endpoint_final_minus_initial_eV=float(energies[-1]-energies[0]),initial_fmax_eV_A=force_max[0],final_fmax_eV_A=force_max[1],accepted_minimum_or_saddle_spectrum=False,highest_energy_image_is_verified_saddle=False))
    pd.DataFrame(path_rows).to_csv(OUT/'atomic_source_path_audit.csv',index=False)
    gates=[
      ('parent_phase_identity',True,'Sato2012 Pmn21 parent coordinate match retained;not a vacancy phase-stability certificate','10.1107/S1600536812035040;CP18 parent-phase audit'),
      ('exact_archived_path_geometry',True,'two source paths have verified mover/order/periodic mapping','CP18 path integrity;independent source re-read in this checkpoint'),
      ('vacancy_count_and_carrier_basis',True,'one vacancy,32 source Li sites,31 modeled Li;not an experimental SOC calibration','source-cell states and original source structures'),
      ('experimentally_relevant_SOC_and_phase_stability',False,'nominal Li31Mn16Si16O64 does not establish equilibrium defect population or stable SOC phase','no matched finite-SOC phase/thermodynamic evidence'),
      ('common_DFT_magnetic_polaron_protocol',False,'nonspin source reference cannot establish a unique Mn magnetic/electronic ground-state network','existing CP18 protocol and charge-state review'),
      ('independent_relaxed_endpoint_basins',False,'archived endpoints have nonzero residual forces and no verified stable-mode spectra','CP18 endpoint ledger and current source re-read'),
      ('network_kinetic_closure',False,'128/320 geometric directed events at4/4.5A;accepted rates0;distance cutoff not a rate bound','current atomic_network_completeness.csv'),
      ('compatible_endpoint_free_energies',False,'accepted state G absent for all32 ideal configurations','CP18 source-cell states'),
      ('converged_saddles_and_mode_signs',False,'sampled profile maxima lack accepted one-imaginary-mode verification','no accepted saddle spectrum'),
      ('attempt_frequencies_and_phonon_convergence',False,'no accepted material Vineyard/free-energy rate inputs','CP18 phonon error/readiness'),
      ('physical_detailed_balance',False,'no accepted forward/reverse rates or common-state free energies','synthetic identity tests validate code only'),
      ('real_material_KMC_or_corrector',False,'all preceding physical gates must pass before a material target','CP18 target contract retained unchanged'),
    ]
    pd.DataFrame(gates,columns=['gate','passed','evidence_or_missing_input','source']).to_csv(OUT/'atomic_input_gates.csv',index=False)
    calc=candidate('checkpoint18_calculation_manifest.csv');req=[]
    for kind,d in calc.groupby('calculation_kind'):req.append(dict(calculation_kind=kind,existing_conditional_requests=len(d),calculation_ids=';'.join(d.calculation_id),source='results/ml/checkpoint18_calculation_manifest.csv',executed_in_CP22B=False,interpretation='reuse prepared dependency/protocol plan;not approved numerical equivalence or a job launch'))
    pd.DataFrame(req).to_csv(OUT/'atomic_calculation_requirements.csv',index=False)
    resource=candidate('checkpoint18_calculation_resource_accounting.csv').iloc[0].to_dict();ledger=candidate('checkpoint18_pilot_endpoint_state_ledger.csv');tol=candidate('checkpoint18_source_cell_symmetry_tolerance.csv');tol.to_csv(OUT/'atomic_symmetry_tolerance_audit.csv',index=False)
    summary=dict(candidate=MID,parent_formula='Li2MnSiO4',parent_phase='Pmn21',source_formula='Li31Mn16Si16O64',source_atoms=127,source_Li_sites=32,modeled_Li_ions=31,nominal_vacancy_fraction=1/32,experimental_SOC=None,physical_kinetic_gates_pass=False,accepted_rates=0,real_material_KMC_executed=False,material_mobility_target=None,network_rows=rows,endpoint_fmax_min_eV_A=float(min(ledger.raw_endpoint_fmax_eV_A)),endpoint_fmax_max_eV_A=float(max(ledger.raw_endpoint_fmax_eV_A)),conditional_Hessian_plan=resource,ideal_symmetry_is_not_kinetic_equivalence=True,no_DFT_NEB_or_phonon_jobs_launched=True)
    (OUT/'atomic_feasibility_summary.json').write_text(json.dumps(summary,indent=2,default=lambda x:x.item() if isinstance(x,np.generic) else x)+'\n')
    # Actual numeric orientations have not been supplied;list precise indexing gates.
    probe=json.loads((OUT/'bounded_source_probe_manifest.json').read_text());orientation=[
      ('raw_patterns','public raw slice listed;full archive not acquired','Zenodo17944360;bounded probe records actual server outcome'),
      ('numeric_orientations','not present in verified processed area2 archive','six rendered IPF/FSD/band-contrast images only;area1 uninspected'),
      ('pattern_center_detector_sample_calibration','not verified in acquired files','need PC convention,tilts,pattern dimensions and any spatial PC dependence'),
      ('crystal_phase_symmetry_lattice','chemistry known,NMC811;indexing phase model not verified','need phase/lattice/point-group definition and candidate phases'),
      ('orientation_reference_frame','not verified numerically','need crystal-to-sample direction,Bunge/other Euler convention,units,handedness'),
      ('index_confidence_and_masks','not acquired','need confidence/reliability maps and nonindexed phase masks'),
      ('slice_registration','not verified','need slice order,coordinates,FIB corrections and registered fiducials'),
      ('grain_reconstruction_misorientation','not computed','needs numeric orientation plus symmetry-aware grouping,thresholds and3D registration'),
    ]
    pd.DataFrame(orientation,columns=['requirement','status','exact_missing_input']).to_csv(OUT/'orientation_feasibility_gates.csv',index=False)
    (OUT/'orientation_feasibility.json').write_text(json.dumps(dict(status='quantitative_indexing_blocked_on_current_verified_inputs',raw_archive_probe=probe['EBSD_probe'],installed_optional_packages={k:bool(importlib.util.find_spec(k)) for k in ['kikuchipy','pyebsdindex','h5py']},indexing_attempted=False,reason='No verified calibrated pattern subset or numeric orientation map in local evidence;no guessed PC/tilts/lattice imposed',rendered_IPF_inversion_performed=False,full_EBSD_archive_downloaded=False,new_indexing_dependencies_installed=False),indent=2)+'\n')
    particle=dict(version='22B-v1',material_tensor=None,grain_orientation_field=None,grain_boundary_parameters=None,status='material_particle_calculation_blocked;mathematical_rotation_verified_synthetically',input_quantity_must_be_explicit=['tracer D','collective charge D','chemical D'],rotation='D_particle=R_crystal_to_particle*D_crystal*R.T',grain_interface='normal flux conserved;chemical potential/partition conditions and interface transfer law explicitly supplied',boundary_resistance_example='for partition-free concentration law,j=P_c*(c1-c2),P_c[m/s],R_c=1/P_c[s/m]',layered_analytic_limits='perfect interfaces:D_normal=1/<1/D>;D_parallel=<D>;finite R_c:D_normal=L/(sum(Lg/Dg)+sum(R_c))',effective_tensor_rule='solve boundary-value/cell problems;orientation average alone is not generally effective transport',cracks='must specify dry/blocked,electrolyte-wetted or electronically disconnected;do not always increase ionic transport',phase_boundaries='chemical-potential continuity/partition plus kinetic interface law;SOC dependent',required_validation=['tensor rotation/symmetry/PSD','layered series/parallel limits','mass conservation','proper tensor/interface flux discretization','mesh and BC convergence','independent particle experiment'],source_compatibility='no DFT/img specimen match exists;only conditional scenarios until verified')
    (OUT/'particle_transport_spec_v1.json').write_text(json.dumps(particle,indent=2)+'\n')
    parameters=[
      ('concentration_c','mol/m3','conserved molar concentration,not dimensionless SOC','experiment/DFT stoichiometry and molar volume','definition required'),
      ('chemical_potential_mu','J/mol','deltaF/deltac','DFT/experiment thermodynamics with stable phase/domain','missing validated material function'),
      ('chemical_free_energy_density_f','J/m3','chemical/SOC/T dependent local free-energy density','DFT/configurational thermodynamics and experiments','missing'),
      ('concentration_gradient_coefficient_kappa_c','J*m5/mol2','gradient energy0.5*kappa_c*|grad(c)|^2','DFT/interface energetics and width calibration','missing'),
      ('phase_order_eta','1','phase order parameter with declared meaning and constraints','phase-resolved imaging/thermodynamic model','not selected'),
      ('phase_gradient_coefficient_kappa_eta','J/m','gradient energy0.5*kappa_eta*|grad(eta)|^2','phase interface energy/width evidence','missing'),
      ('chemical_mobility_tensor_M','mol2/(J*m*s)','j=-M grad(mu);in matching scalar charge convention M=c*D_sigma/(R*T)','validated KMC/MD/experiment plus thermodynamic/carrier mapping','missing material tensor;not electrical mobility'),
      ('phase_kinetic_coefficient_L_eta','m3/(J*s)','deta/dt=-L_eta*deltaF/deltaeta','interface kinetics experiment/MD','missing'),
      ('elastic_stiffness_C','Pa','positive elastic stiffness and symmetry','DFT/experiment','missing for matched state'),
      ('chemical_eigenstrain_epsilon0','1','strain versus c,eta,T','DFT/lattice measurements at matched SOC','missing'),
      ('GB_transfer_and_segregation','explicit law dependent','partition/chemical-potential transfer and boundary diffusion','GB-specific DFT/MD/experiment','missing'),
      ('surface_reaction_exchange_current','A/m2','intercalation reaction law,activity and charge balance','matched electrochemical experiment or validated kinetic model','missing'),
      ('surface_wetting_and_natural_BC','J/m2 or stated BC','surface-energy derivative/no-flux/reaction flux','DFT/experiment/imaging','missing'),
      ('crack_damage_or_geometry','1;m','separate damage variable or measured evolving geometry','registered imaging/mechanical characterization','not acquired/parameterized'),
      ('temperature_T','K','physical ionic/thermodynamic temperature','matched experiment or controlled simulation','not supplied for material scenarios'),
    ]
    pd.DataFrame(parameters,columns=['parameter','units','definition','possible_parameter_source','current_availability']).to_csv(OUT/'PFM_parameter_registry_v1.csv',index=False)
    pfm=dict(version='22B-v1',solver_built=False,c_units='mol/m3',F_units='J',mu_units='J/mol',functional='F=int[f(c,eta,T)+0.5*kappa_c|grad c|^2+0.5*kappa_eta|grad eta|^2+0.5(eps-eps0):C:(eps-eps0)]dV+surface_terms',concentration_equation='dc/dt=div(M(c,eta,T) grad(deltaF/deltac))',phase_equation='deta/dt=-L_eta deltaF/deltaeta',elastic_equation='div(stress)=0 with specified mechanical boundary conditions',flux='j=-M grad(mu_chem),in mol/(m2*s)',mobility_units='mol2/(J*m*s)',phase_coefficient_units='m3/(J*s)',closed_system_dissipation='dF/dt=-int[(grad mu).M.(grad mu)+L_eta*(deltaF/deltaeta)^2]dV<=0 for positive M,L and consistent no-work/no-flux boundaries',open_system='include surface reaction flux,chemical/electrical work and current constraints;closed-system energy decay need not hold under driving',required_output=['c(x,t)','eta(x,t)','stress/strain','phase/crack geometry under separately defined model','typed transport inputs to electrochemical model'],missing_material_parameters='see PFM_parameter_registry_v1.csv',forbidden_shortcuts=['electrical mobility substituted for M','profile energy range substituted for D','geometric pore factor substituted for solid particle D','one constant D used for arbitrary SOC without evidence'])
    (OUT/'PFM_interface_v1.json').write_text(json.dumps(pfm,indent=2)+'\n')
    tools=[('src/transport/checkpoint18_tst.py','signed-mode harmonic TST,frequency conventions,detailed balance','tests/transport/test_checkpoint18_tst_kmc.py'),('src/transport/checkpoint18_transport_ontology.py','carrier/quantity/unit transformations with evidence gates','tests/transport/test_checkpoint18_transport_ontology.py'),('src/transport/checkpoint18_periodic_corrector.py','reversible additive-process diffusion,not missing-rate inference','tests/transport/test_checkpoint18_periodic_corrector.py'),('src/transport/checkpoint18_kmc.py','guarded explicit configuration stochastic dynamics','tests/transport/test_checkpoint18_tst_kmc.py'),('src/transport/checkpoint18_target_contract.py','material target acceptance and physical provenance','tests/transport/test_checkpoint18_conversion_contract.py'),('src/transport/checkpoint18_geometry.py','periodic vector topology and geometry;not rates','tests/transport/test_checkpoint18_geometry.py')]
    pd.DataFrame([dict(path=p,purpose=purpose,existing_tests=t,source_sha256=sha(ROOT/p),reuse_status='reused unchanged;test execution recorded separately') for p,purpose,t in tools]).to_csv(OUT/'reused_tools_registry.csv',index=False)
    log('atomic_and_interface_audit_complete',candidate=MID,accepted_rates=0,material_KMC=False,source_paths_rechecked=len(path_rows),orientation_indexing=False);verify();print('Audited two source paths,32 ideal vacancy states;real-material mobility remains blocked')
if __name__=='__main__':main()
