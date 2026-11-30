"""Precise, dependency-aware DFT/phonon requests, never job execution.

Force-evaluation counts describe unreduced central finite differences. Hardware
hours are deliberately absent: no actual per-SCF timings are available.
"""
import io,json,sys,zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from ase.io import read
from pymatgen.core import Structure
from pymatgen.symmetry.analyzer import SpacegroupAnalyzer

ROOT=Path(__file__).resolve().parents[2];R=ROOT/'results/ml';sys.path.insert(0,str(R))
from checkpoint18_preflight import verify,sha


def main():
    verify();parents={k:Structure.from_dict(s) for k,s in json.loads((R/'checkpoint18_parent_structures.json').read_text()).items()}
    rec=pd.read_csv(R/'checkpoint18_litraj_barrier_reconciliation.csv')
    missing=pd.read_csv(R/'checkpoint18_missing_path_manifest.csv')
    sites=pd.read_csv(R/'checkpoint18_pilot_parent_sites.csv')
    integrity=pd.read_csv(R/'checkpoint18_path_geometry_integrity.csv').set_index('edge_id')
    proposed_paths=pd.read_csv(R/'checkpoint18_missing_path_input_proposal_manifest.csv').set_index('linked_NEB_request')
    proposed_vacancies=pd.read_csv(R/'checkpoint18_proposed_vacancy_structure_manifest.csv')
    proposed_classes=pd.read_csv(R/'checkpoint18_vacancy_class_input_proposal_manifest.csv').set_index('linked_relaxation_request')
    idpp_path=R/'checkpoint18_IDPP_initializer_manifest.csv'
    idpp=pd.read_csv(idpp_path).set_index('linked_NEB_request') if idpp_path.exists() else None
    shape_path=R/'checkpoint18_supercell_shape_input_manifest.csv'
    shape_controls=pd.read_csv(shape_path) if shape_path.exists() else None
    z=zipfile.ZipFile('/tmp/checkpoint17_nebDFT2k.zip');requests=[];identifiability=[]
    selected_ids=['mp-559240','mp-1199122','mp-2878']
    for mid in selected_ids:
        selected=rec[rec.material_id==mid];parent=parents[mid]
        representative=selected.sort_values('edge_id').iloc[0];N=int(representative.atom_count)
        M=int(integrity.loc[representative.edge_id,'supercell_determinant'])
        Li_sites=int(parent.composition['Li'])*M
        short=mid!='mp-2878';cutoff=4.5 if mid=='mp-559240' else 4.
        unique=missing[(missing.material_id==mid)&(missing.cutoff_A==cutoff)]
        prefix='CP18_'+mid.replace('-','')
        def add(suffix,kind,purpose,dependencies='',atoms=N,**extra):
            record=dict(calculation_id=prefix+'_'+suffix,material_id=mid,
                role='preferred cathode preparation' if mid=='mp-559240' else 'NON-CATHODE methodology only',
                calculation_kind=kind,scientific_purpose=purpose,dependencies=dependencies,
                atom_count=atoms,Li_site_count_in_source_cell=Li_sites,source_vacancy_count=1,
                source_vacancy_fraction=1/Li_sites,
                input_provenance=representative.trajectory_member,
                reference_trajectory_member=representative.trajectory_member,
                input_structure_status='source geometry reference only; review calculation-specific input requirements',
                input_archive='/tmp/checkpoint17_nebDFT2k.zip',
                input_archive_sha256='b7a99d89337902e9e1da319f57547170fdb132bf15bf6ffef03a0140e2207d7f',
                independent_parent_structure='results/ml/checkpoint18_parent_structures.json#'+mid,
                DFT_protocol_branch='define and validate ONE cohort before execution; source-compatible diagnostics kept separate from any spin/+U re-computation',
                launch_status='not launched',hardware_hours_estimate=np.nan,
                compute_estimate_basis='only atom/DOF/image counts; no measured SCF timings',
                zero_mode_policy='identify matched free-cell translations from eigenvectors; no numerical deletion of other soft/imaginary modes',
                mass_weighting='Cartesian Hessian H -> M^-1/2 H M^-1/2; SI conversion -> angular squared -> ordinary Hz',
                primary_training_feature=False)
            if mid=='mp-559240':
                record.update(ideal_source_cell_symmetry_audit='results/ml/checkpoint18_source_cell_symmetry_tolerance.csv',
                    symmetry_reuse_caveat='source coordinates give one ideal vacancy class at0.01A tolerance but eight at0.001A; no force, energy or phonon equivalence is inferred from a numerical symmetry tolerance')
            record.update(extra);requests.append(record);return record['calculation_id']
        magnetic_extra=(dict(magnetic_seed_manifest='results/ml/checkpoint18_proposed_magnetic_initializations.csv',
            magnetic_seed_manifest_sha256=sha(R/'checkpoint18_proposed_magnetic_initializations.csv'),
            magnetic_protocol_caveat='high-spin Mn motivates spin-polarized benchmark trials; these initial signs/magnitudes are not experimental ground-state assignments or a300-500K paramagnetic ensemble',
            magnetic_primary_references='10.1021/jp905611s;10.1038/srep03452') if mid=='mp-559240' else {})
        protocol=add('protocol','protocol_and_charge_state_review',
            'Resolve spin, U, pseudopotential release, k mesh, charge/electron count and cell relaxation; changed protocol requires all associated geometries/barriers/phonons on same cohort',
            atoms=len(parent),input_provenance='results/ml/checkpoint18_parent_structures.json#'+mid,
            acceptance='source PBE ISPIN1/Gamma is documented, not assumed experimentally accurate; neutral Li removal, redox/polaron localization, finite-temperature local-moment assumptions and defect compensation must be explicit',**magnetic_extra)
        smearing=add('smearing_mesh','electronic_smearing_and_kpoint_convergence',
            'Resolve force-consistent smearing energy versus sigma-to-zero energy, and converge barrier/force changes with electronic occupations and k mesh before accepting a coherent rate cohort',
            protocol,input_provenance=representative.trajectory_member+'#initial,final,and_discrete_maximum_diagnostic_geometries',
            proposed_Gaussian_sigma_eV='0.10;0.05;0.03 initial convergence ladder; electronic branch/material dependent',
            required_energy_outputs='archived/parser energy; free_energy TOTEN; sigma-to-zero estimate; occupation/entropy metadata; forces and magnetic/electronic state',
            primary_documentation='https://vasp.at/wiki/index.php/Smearing_technique',
            acceptance='source Gaussian0.1eV free_energy is not ionic Gibbs free energy at300K; do not substitute it for physical nodeG or replace source labels; repeat convergence review after substantial geometry/electronic-state changes')
        equilibrium=add('equilibrium','stoichiometric_equilibrium_cell_relaxation',
            'Create independent full-site geometry for leakage-safe geometric graph descriptors; current source cell is MP-derived',';'.join([protocol,smearing]),
            atoms=len(parent),input_provenance='results/ml/checkpoint18_parent_structures.json#'+mid,
            proposed_force_tolerance_eV_A=.005,
            acceptance='converged atomic forces, stress, k mesh and cutoff under selected cohort; establish one declared common target reaction cell; re-enumerate mobile sites/symmetry/candidate orbits after relaxation; do not combine a changed cell with old source barriers',
            re_enumerate_geometric_candidates_after_equilibrium=True,
            source_candidate_graph_is_conditional=True)
        refinements=[]
        for path in selected.itertuples(index=False):
            for endpoint,image in [('IS',0),('FS',path.n_images-1)]:
                suffix=path.edge_id.replace(mid+'_','').replace('-','m')+'_'+endpoint
                refinements.append(add(suffix,'existing_endpoint_refinement',
                    'Establish stable vacancy basin and symmetry-related endpoint energy consistency',';'.join([protocol,smearing,equilibrium]),
                    input_provenance=path.trajectory_member+'#image='+str(image),
                    input_structure_status='archived endpoint initializer; no new relaxation/minimum acceptance',
                    source_edge_id=path.edge_id,proposed_force_tolerance_eV_A=.005,
                    acceptance='no active imaginary phonon modes; consistent vacancy parent-site mapping; residual energies among symmetry-equivalent configurations reviewed'))
            # A completed path contains too few independent displacement vectors
            # to identify a full many-body Hessian or Vineyard determinant.
            images=read(io.StringIO(z.read(path.trajectory_member).decode()),index=':',format='extxyz')
            X=np.array([a.positions.ravel()-images[0].positions.ravel() for a in images[1:]])
            singular=np.linalg.svd(X,compute_uv=False)
            rank=int(sum(singular>max(singular[0],1.)*1e-10))
            identifiability.append(dict(edge_id=path.edge_id,material_id=mid,atom_count=N,total_Cartesian_DOF=3*N,
                archived_image_displacement_rank=rank,unprobed_displacement_dimensions_at_least=3*N-rank,
                full_IS_Hessian_available=False,full_TS_Hessian_available=False,
                conclusion='NEB image forces do not determine the many-body transverse Hessian or Vineyard prefactor; no force-curve prefactor invented'))
        site_rows=sites[(sites.material_id==mid)&(sites.symmetry_tolerance_A==.01)]
        classes=sorted(site_rows.symmetry_orbit_representative.unique())
        state_phonons=[]
        for i,site_class in enumerate(classes):
            proposal=proposed_classes.loc[prefix+'_vacancyclass'+str(i)+'_relax']
            if int(proposal.parent_site_class)!=int(site_class) or int(proposal.atom_count)!=N:
                raise AssertionError('Vacancy-class input and requested source cell disagree')
            relax=add('vacancyclass'+str(i)+'_relax','symmetry_class_vacancy_endpoint',
                'One independently stable vacancy configuration per verified site class; source endpoint equivalence must be rechecked in actual supercell',
                ';'.join([equilibrium]+refinements),parent_site_class=int(site_class),
                input_provenance=proposal.relative_input_path,input_file_sha256=proposal.input_sha256,
                input_structure_status='UNRELAXED exact parent-based vacancy-class proposal; atom ordering must be aligned to all associated saddles',
                proposed_force_tolerance_eV_A=.005,
                acceptance='source parent degeneracy is not proof of defect/configuration degeneracy; refine until basin and energy consistency are established')
            state_phonons.append(add('vacancyclass'+str(i)+'_phonon','initial_state_full_hessian',
                'Obtain state vibrational partition function and stable modes on same atom/mass/constraint basis as all saddles',relax,
                input_provenance='UPSTREAM_OUTPUT_REQUIRED:'+relax+'#accepted_stable_minimum',
                input_structure_status='not yet available; requires accepted upstream relaxation and minimum verification',
                total_Cartesian_DOF=3*N,expected_translation_modes=3,expected_stable_modes=3*N-3,
                parent_symmetry_spectrum_reuse_approved=False,
                conditional_expansion='separate state Hessians for every distinct accepted relaxed electronic/vacancy basin if parent-class reuse fails; count is a provisional lower bound',
                expected_unstable_modes=0,finite_displacement_steps_A='0.01;0.02;0.03 if needed',
                force_evaluations_per_displacement_size_unreduced=6*N,
                initial_two_step_force_evaluations_unreduced=12*N,
                acceptance='explicit eigenvectors/zero modes; stable minimum; compare displacement size and supercell/q convergence; no single-Gamma convergence assumption'))
        neb_ids=[]
        for path in selected.itertuples(index=False):
            neb_ids.append(add('NEB_existing_'+path.edge_id.replace(mid+'_','').replace('-','m'),'existing_CI_NEB_refinement',
                'Refine highest-energy image into a verified first-order saddle; inspect any internal basin before treating path as one event',
                ';'.join(refinements),source_edge_id=path.edge_id,input_provenance=path.trajectory_member,
                input_structure_status='archived pathway is an initializer only; replace endpoints with compatible accepted refinements before NEB',
                n_images=int(path.n_images),force_evaluations_per_NEB_iteration=int(path.n_images)-2,
                proposed_final_CI_force_tolerance_eV_A=.005,barrier_convergence_target_eV=.01,
                acceptance='forward/reverse share same saddle; one imaginary reaction mode; neighboring basin connectivity verified; source index range is not used as a directional rate'))
        for i,path in enumerate(unique.itertuples(index=False)):
            request_id=prefix+'_NEB_missing_'+str(i)
            extra=dict(input_provenance='NOT_CONSTRUCTED: explicit source/target/periodic image below; source archive is reference only',
                input_structure_status='missing endpoint/path initializer; no unrelated archived pathway substituted')
            endpoint_dependencies=[]
            if request_id in proposed_paths.index:
                proposed=proposed_paths.loc[request_id]
                expected=(int(path.source_Li_index),int(path.target_Li_index),int(path.periodic_a),int(path.periodic_b),int(path.periodic_c))
                actual=tuple(int(proposed[k]) for k in ['source_Li_index','target_Li_index','periodic_a','periodic_b','periodic_c'])
                if expected!=actual:raise AssertionError('Proposed input maps to another missing orbit')
                extra=dict(input_provenance=proposed.relative_input_path,input_file_sha256=proposed.input_sha256,
                    input_structure_status='UNRELAXED linear geometric proposal; no energies or forces',
                    moving_atom_index=int(proposed.moving_atom_index),
                    source_full_parent_index=int(proposed.source_full_parent_index),
                    target_full_parent_index=int(proposed.target_full_parent_index),
                    input_supercell_matrix=proposed.supercell_matrix)
                if idpp is not None and request_id in idpp.index:
                    geometric=idpp.loc[request_id]
                    extra.update(optional_IDPP_only_initializer=geometric.IDPP_only_initializer,
                        optional_IDPP_initializer_sha256=geometric.IDPP_initializer_sha256,
                        IDPP_alternative_scope='geometric objective only between UNRELAXED endpoints; no physical energies or saddle; rebuild after accepted endpoint relaxations; not automatically preferred')
                for endpoint,image in [('IS',0),('FS',6)]:
                    endpoint_dependencies.append(add('missing'+str(i)+'_'+endpoint+'_relax','proposed_missing_path_endpoint_relaxation',
                        'Independently relax the explicitly proposed vacancy endpoint before constructing or optimizing any NEB images',
                        ';'.join([protocol,smearing,equilibrium]),input_provenance=proposed.relative_input_path+'#image='+str(image),
                        input_file_sha256=proposed.input_sha256,input_structure_status='UNRELAXED parent-based endpoint proposal',
                        proposed_force_tolerance_eV_A=.005,
                        acceptance='no active imaginary modes; atom ordering and vacancy mapping retained; relaxed geometry, magnetic state and lattice match the chosen cohort'))
            else:
                for endpoint,vacancy_site in [('IS',int(path.target_Li_index)),('FS',int(path.source_Li_index))]:
                    endpoint_dependencies.append(add('missing'+str(i)+'_'+endpoint+'_relax','missing_path_endpoint_without_initializer',
                        'Construct and independently relax the declared missing-hop endpoint; reference trajectory does not supply this geometry',
                        ';'.join([protocol,smearing,equilibrium]),
                        input_provenance='NOT_CONSTRUCTED: parent-based vacancy at the declared site/image; construct and verify explicit supercell mapping first',
                        input_structure_status='initializer absent; no unrelated archived endpoint substituted',
                        vacancy_parent_Li_index=vacancy_site,source_Li_index=int(path.source_Li_index),target_Li_index=int(path.target_Li_index),
                        periodic_a=int(path.periodic_a),periodic_b=int(path.periodic_b),periodic_c=int(path.periodic_c),
                        endpoint_role=endpoint,proposed_force_tolerance_eV_A=.005,
                        acceptance='exact source parent/supercell/atom/vacancy-image correspondence; independently stable electronic and geometric minimum under selected cohort'))
            neb_ids.append(add('NEB_missing_'+str(i),'missing_symmetry_unique_path',
                'Complete the declared candidate-edge set and test omitted connectivity; cutoff closure is not global kinetic completeness',
                ';'.join([equilibrium]+refinements+endpoint_dependencies),
                source_Li_index=int(path.source_Li_index),target_Li_index=int(path.target_Li_index),
                periodic_a=int(path.periodic_a),periodic_b=int(path.periodic_b),periodic_c=int(path.periodic_c),
                candidate_hop_length_A=path.hop_length_A,candidate_cutoff_A=cutoff,
                priority='primary missing short hop' if path.hop_length_A<=4. else 'cross-layer/longer-range truncation test',
                n_images=7,force_evaluations_per_NEB_iteration=5,proposed_final_CI_force_tolerance_eV_A=.005,
                barrier_convergence_target_eV=.01,
                acceptance='proposed endpoints and mechanism reviewed before NEB; 7 images is an initial plan, image-count convergence required',**extra))
        saddle_phonons=[]
        for i,neb in enumerate(neb_ids):
            saddle_phonons.append(add('saddle'+str(i)+'_phonon','transition_state_full_hessian',
                'Vineyard or quantum-harmonic partition ratio; reverse prefactor uses corresponding final-state spectrum without double counting degeneracy',
                ';'.join([neb]+state_phonons),total_Cartesian_DOF=3*N,expected_translation_modes=3,
                input_provenance='UPSTREAM_OUTPUT_REQUIRED:'+neb+'#verified_first_order_saddle',
                input_structure_status='not yet available; discrete source maximum is not an accepted saddle input',
                expected_stable_modes=3*N-4,expected_unstable_modes=1,
                force_evaluations_per_displacement_size_unreduced=6*N,initial_two_step_force_evaluations_unreduced=12*N,
                finite_displacement_steps_A='0.01;0.02;0.03 if needed',
                acceptance='one verified reaction-coordinate imaginary eigenvector; matched translations; same degrees of freedom and masses; prefactor convergence'))
        vacancy_proposals=proposed_vacancies[proposed_vacancies.material_id==mid]
        dilute=vacancy_proposals[vacancy_proposals.vacancy_count==1]
        dilute_extra=dict(input_provenance='NOT_CONSTRUCTED: one vacancy in doubled source cell; source archive is reference only',
            input_structure_status='missing changed-SOC supercell initializer')
        if len(dilute):
            proposal=dilute.iloc[0]
            dilute_extra=dict(input_provenance=proposal.relative_structure_path,input_file_sha256=proposal.sha256,
                input_structure_status='UNRELAXED concentration-control proposal',input_supercell_matrix=proposal.supercell_matrix)
        if shape_controls is not None:
            shape=shape_controls[(shape_controls.material_id==mid)&(shape_controls.vacancy_count==1)]
            if len(shape)==1:
                alternative=shape.iloc[0]
                dilute_extra.update(optional_shape_control_input=alternative.relative_input_path,
                    optional_shape_control_sha256=alternative.input_sha256,
                    optional_shape_scope='alternative among seven commensurate index2 shapes at same atom count; one vacancy CHANGES SOC; no physical convergence or cost accepted')
        dilute_request=add('dilute_cell','dilute_defect_supercell_check',
            'Double source cell with ONE vacancy to test approach to dilute-defect limit; this CHANGES concentration and is a separate SOC observation',
            ';'.join([protocol,smearing,equilibrium]),atoms=2*(N+1)-1,proposed_vacancy_count=1,proposed_Li_site_count=2*Li_sites,
            proposed_vacancy_fraction=1/(2*Li_sites),acceptance='do not label concentration change as pure finite-size convergence at fixed SOC',**dilute_extra)
        fixed_soc=add('fixed_SOC_cell','fixed_concentration_vacancy_configuration_check',
            'Double source cell with TWO vacancies and compare symmetry-distinct separations/orderings to test finite-concentration rate transferability',
            ';'.join([protocol,smearing,equilibrium]),atoms=2*(N+1)-2,proposed_vacancy_count=2,proposed_Li_site_count=2*Li_sites,
            input_provenance='results/ml/checkpoint18_proposed_vacancy_structure_manifest.csv#'+mid if len(vacancy_proposals[vacancy_proposals.vacancy_count==2]) else 'NOT_CONSTRUCTED: two-vacancy doubled-cell configurations required',
            input_structure_status='configuration study plan; explicitly linked child proposals are unrelaxed, not converged states',
            proposed_vacancy_fraction=1/Li_sites,
            acceptance='fixed vacancy fraction but distinct configuration ensemble; one-vacancy barriers cannot be assigned automatically to arbitrary SOC')
        fixed_SOC_variants=[]
        for proposal in vacancy_proposals[vacancy_proposals.vacancy_count==2].itertuples(index=False):
            fixed_SOC_variants.append(add('fixed_SOC_'+proposal.configuration_id.split('__')[1]+'_relax','explicit_two_vacancy_configuration_relaxation',
                'Compare a selected geometric vacancy separation at fixed concentration; not a complete thermodynamic configuration ensemble',
                ';'.join([fixed_soc,smearing]),atoms=int(proposal.atom_count),
                input_provenance=proposal.relative_structure_path,input_file_sha256=proposal.sha256,
                input_supercell_matrix=proposal.supercell_matrix,input_structure_status='UNRELAXED two-vacancy proposal',
                configuration_id=proposal.configuration_id,proposed_vacancy_count=2,proposed_Li_site_count=int(proposal.Li_sites),
                proposed_vacancy_fraction=proposal.vacancy_fraction,
                acceptance='relax each proposed ordering independently; compare energy and local environments before declaring source one-vacancy rates transferable'))
        phonon_convergence=add('phonon_convergence','phonon_supercell_and_sampling_check',
            'Verify log-prefactor convergence under increasing vibrational/environment cell and sampling; full defect-cell Gamma spectrum alone is not a convergence result',
            ';'.join(state_phonons+saddle_phonons),
            input_provenance='UPSTREAM_OUTPUT_REQUIRED: accepted state/saddle structures and reference spectra for explicit cell/constraint comparisons',
            input_structure_status='missing accepted reference Hessians and convergence variants',
            required_force_accuracy_review='repeat representative plus/minus displaced forces under tighter SCF/occupation convergence; endpoint residual fmax and EDIFF alone are not a force-component error bound',
            required_displacement_review='central-force Hessian truncation scales as delta^2 while a conditional per-component force-error bound epsilon_F amplifies as epsilon_F/delta; compare at least two displacement sizes',
            required_electronic_branch_review='all paired force records must remain on the same accepted magnetic/redox/polaron surface; converged SCF on different branches is not one Hessian',
            required_Hessian_review='retain raw Hessian and antisymmetric residual, explicitly justify symmetrization; identify translations from mode-vector subspaces, not a universal absolute frequency cutoff',
            force_component_error_bound_eV_A=np.nan,
            force_error_bound_status='not measured; never inferred from source EDIFF or endpoint relaxation tolerance',
            acceptance='same defect charge/configuration and declared frequency convention; target log-rate error assessed without assuming transferable bulk phonons')
        add('rate_validation','rate_and_state_balance_validation',
            'Build explicit events once, retain reverse edges, check free-energy detailed balance and correct state/path degeneracies',
            ';'.join(state_phonons+saddle_phonons+neb_ids+[phonon_convergence,dilute_request,fixed_soc]+fixed_SOC_variants),
            input_provenance='UPSTREAM_OUTPUT_REQUIRED: accepted common state/saddle spectra, energies and explicit configuration-event graph',
            input_structure_status='missing accepted state/rate graph; no archive trajectory stands in for this object',
            acceptance='configuration energies follow initial/final vacancy states, opposite the moving-ion direction; no orbit multiplicity double counting')
    # These source-cell initializers remain proposals. Finalizing a new lattice
    # requires rebuilding the explicit common reaction cell and preserving its
    # species/atom/site/image map before any downstream physical calculation.
    geometry_kinds={'existing_endpoint_refinement','proposed_missing_path_endpoint_relaxation',
        'missing_path_endpoint_without_initializer','dilute_defect_supercell_check',
        'fixed_concentration_vacancy_configuration_check','explicit_two_vacancy_configuration_relaxation',
        'symmetry_class_vacancy_endpoint'}
    for record in requests:
        record['plan_version']='CP18_cell_cohort_dependencies_v2'
        if record['calculation_kind'] in geometry_kinds:
            record['rebuild_initializer_after_equilibrium_review_required']=True
            record['common_reaction_cell_mapping_acceptance']='rebuild from the accepted equilibrium/cell cohort; verify source atom/species/site/supercell/image maps; source initializers do not authorize old-cell/new-cell mixing'
    manifest=pd.DataFrame(requests)
    if not manifest.calculation_id.is_unique:raise AssertionError('Duplicate calculation request IDs')
    known=set(manifest.calculation_id)
    for r in requests:
        for dependency in r['dependencies'].split(';'):
            if dependency and dependency not in known:raise AssertionError('Unresolved dependency '+dependency)
    deps={r['calculation_id']:set(filter(None,r['dependencies'].split(';'))) for r in requests}
    def ancestors(key):
        found=set();pending=list(deps[key])
        while pending:
            item=pending.pop()
            if item==key:raise AssertionError('Calculation plan contains a dependency cycle')
            if item in found:continue
            found.add(item);pending.extend(deps[item])
        return found
    ancestry=[]
    roots={'protocol_and_charge_state_review','electronic_smearing_and_kpoint_convergence',
           'stoichiometric_equilibrium_cell_relaxation'}
    for r in requests:
        a=ancestors(r['calculation_id']);prefix='CP18_'+r['material_id'].replace('-','')
        required=r['calculation_kind'] not in roots;cell=prefix+'_equilibrium' in a
        if required and not cell:raise AssertionError('Downstream request can bypass the accepted common cell: '+r['calculation_id'])
        ancestry.append(dict(calculation_id=r['calculation_id'],material_id=r['material_id'],
            calculation_kind=r['calculation_kind'],plan_version=r['plan_version'],
            protocol_review_is_ancestor=prefix+'_protocol' in a,
            smearing_mesh_review_is_ancestor=prefix+'_smearing_mesh' in a,
            accepted_equilibrium_is_ancestor=cell,accepted_equilibrium_required=required,
            original_source_initializer_is_execution_ready=False,
            cell_dependency_passed=(not required or cell),ancestor_count=len(a),
            launch_status=r['launch_status']))
    manifest.to_csv(R/'checkpoint18_calculation_manifest.csv',index=False)
    pd.DataFrame(ancestry).to_csv(R/'checkpoint18_calculation_dependency_audit.csv',index=False)
    pd.DataFrame(identifiability).to_csv(R/'checkpoint18_prefactor_identifiability.csv',index=False)
    verify();print('Prepared requests:',len(manifest),'DFT jobs launched: 0')


if __name__=='__main__':main()
