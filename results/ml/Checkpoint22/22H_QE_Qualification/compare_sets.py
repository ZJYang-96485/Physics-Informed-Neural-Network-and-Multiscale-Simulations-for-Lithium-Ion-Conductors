"""Coherent complete-set comparison,source-scoped evidence and resource algebra.
No electronic or atomic calculations. Published cutoffs remain starting points.
"""
import json,math
import numpy as np
import pandas as pd
from scipy.constants import physical_constants
from pymatgen.core import Structure
from common import OUT,G,ROOT,now,dump,sha

def main():
    ids=pd.read_csv(OUT/'full_PP_identity_registry.csv');detail=json.loads((OUT/'complete_UPF_static_audit.json').read_text())
    sssp_files=set()
    for kind in ['efficiency','precision']:
        metadata=json.loads((OUT/'sources'/f'SSSP_1.3.0_PBE_{kind}.json').read_text())
        sssp_files.update((metadata[e]['filename'],metadata[e]['md5']) for e in ['Li','Mn','Si','O'])
    original={r.element:r.candidate_filename for r in pd.read_csv(G/'QE_pseudopotential_candidate_registry.csv').itertuples()}
    author=original|{'Li':'Li.pbe-sl-kjpaw_psl.1.0.0.UPF','Si':'Si.pbe-nl-kjpaw_psl.1.0.0.UPF'}
    gbrv={'Li':'li_pbe_v1.4.uspp.F.UPF','Mn':'mn_pbe_v1.5.uspp.F.UPF','Si':'si_pbe_v1.uspp.F.UPF','O':'o_pbe_v1.2.uspp.F.UPF'}
    definitions=[('PSL_original',original,'header recommendations','CP22G exact names;retain as high-cutoff source baseline'),
      ('PSL_author_suggested',author,'header recommendations','Author suggestedLi-sl/Si-nl andMn0.3.1;not arbitrary mixing for cutoff'),
      ('SSSP130_efficiency',None,'published exact-file SSSP recommendations','Curated mixedPSlibrary/GBRV set;best-supported primary benchmark candidate,not approved'),
      ('SSSP130_precision',None,'published exact-file SSSP recommendations','Same four exactUPFs as efficiency;stricter published cutoff policy,not extra independent PP evidence'),
      ('GBRV_PBE',gbrv,'library nominal40/200;conservative review floor65/780','Monofamily alternative;nominal author targets not oxide convergence;SSSP exactMn demands stricter cutoffs')]
    members=[];sets=[];validation=[]
    for sid,names,basis,why in definitions:
        selected=[]
        if sid.startswith('SSSP'):
            kind=sid.split('_')[-1];meta=json.loads((OUT/'sources'/f'SSSP_1.3.0_PBE_{kind}.json').read_text())
            names={e:meta[e]['filename'] for e in ['Li','Mn','Si','O']}
        for e,name in names.items():
            matches=ids[ids.filename.eq(name)]
            if sid.startswith('SSSP'):
                matches=matches[matches.full_MD5.eq(meta[e]['md5'])]
            else:matches=matches[matches.source_instance.eq('current official individual file')]
            assert len(matches)==1,(sid,e,name)
            row=matches.iloc[0];selected.append(row)
            exact_sssp=(name,row.full_MD5) in sssp_files
            if sid.startswith('SSSP'):cw,cr=meta[e]['cutoff_wfc'],meta[e]['cutoff_rho']
            elif sid=='GBRV_PBE':
                # Explicitly proposed conservative starting floor;not a fictitious
                # nonzero value from the legacy zero-cutoff header.
                cw,cr=(65.,780.) if e=='Mn' else ((40.,320.) if e=='Li' else (40.,200.))
            else:cw,cr=row.header_recommended_ecutwfc_Ry,row.header_recommended_ecutrho_Ry
            members.append(dict(set_id=sid,element=e,PP_id=row.PP_id,filename=name,full_sha256=row.full_sha256,
              full_MD5=row.full_MD5,ZVAL=row.ZVAL,pseudo_type=row.pseudo_type,relativity=row.relativity,
              recommended_or_proposed_wfc_Ry=float(cw),recommended_or_proposed_rho_Ry=float(cr),cutoff_evidence=basis,
              exact_SSSP_identity=exact_sssp,approved_for_execution=False))
            sourceURL='https://archive.materialscloud.org/records/rcyfm-68h65' if sid.startswith('SSSP') else ('https://dalcorso.github.io/pslibrary/PP_list.html' if row.family=='PSlibrary' else 'https://www.physics.rutgers.edu/gbrv/')
            validation.append(dict(set_id=sid,PP_id=row.PP_id,element=e,evidence_URL=sourceURL,
              evidence_scope=('exact-file checksum plus published curated-set cutoff recommendation' if sid.startswith('SSSP') else
                'author-family evidence plus exact SSSP file identity; cohort cutoffs remain separately proposed' if exact_sssp else
                'author family/generation recommendation; this exact file is not in the pinned SSSP quartet'),
              static_array_integrity=True,Mn3d_orbital_available=bool(detail[row.PP_id]['Mn3d_atomic_wavefunction_present']) if e=='Mn' else None,
              exact_SSSP_file_identity=exact_sssp,
              library_publication_DOI='10.1016/j.commatsci.2014.07.043' if row.family=='PSlibrary' else '10.1016/j.commatsci.2013.08.053',
              SSSP_method_publication_DOI='10.1038/s41524-018-0127-2' if exact_sssp else None,
              published_validation='SSSP elemental EOS, phonon, cohesive-energy, band-structure and pressure protocol; method publication plus pinned 1.3.0 identity' if exact_sssp else 'Author-library publication and broad solid-state tests; not an exact-file oxide certificate',
              exact_file_ghost_free_certificate=False,Li2MnSiO4_transferability_verified=False,
              no_new_atomic_test=True,remaining='Source tests do not certify oxidepolaron,+U or GPU-force behavior. Explicit energywindow ghost evidence not recovered for each exactfile.'))
        frame=pd.DataFrame([x for x in members if x['set_id']==sid]);val=dict(zip(frame.element,frame.ZVAL))
        n=lambda li,mn,si,o:li*val['Li']+mn*val['Mn']+si*val['Si']+o*val['O']
        sets.append(dict(set_id=sid,complete_four_elements=True,all_PBE=all(r.functional_PBE for r in selected),
          PP_types=';'.join(sorted(set(frame.pseudo_type))),relativity=';'.join(sorted(set(frame.relativity))),
          parent32_electrons=n(8,4,4,16),pristine128_electrons=n(32,16,16,64),defect127_electrons=n(31,16,16,64),
          maximum_wfc_Ry=float(frame.recommended_or_proposed_wfc_Ry.max()),maximum_rho_Ry=float(frame.recommended_or_proposed_rho_Ry.max()),
          cutoff_scope=basis,nominal_library_wfc_Ry=40. if sid=='GBRV_PBE' else None,
          nominal_library_rho_Ry=200. if sid=='GBRV_PBE' else None,material_converged=False,ghost_free_proved=False,
          primary_review_candidate=sid=='SSSP130_efficiency',physically_approved=False,rationale=why))
    pd.DataFrame(members).to_csv(OUT/'coherent_PP_set_members.csv',index=False)
    comparison=pd.DataFrame(sets);comparison.to_csv(OUT/'coherent_PP_set_comparison.csv',index=False)
    pd.DataFrame(validation).to_csv(OUT/'PP_validation_evidence_registry.csv',index=False)
    compatibility=[]
    for row in ids[ids.element.eq('Mn')].itertuples():
        d=detail[row.PP_id];beta2=any(x['l']==2 for x in d['beta_metadata']);orb=next(s for s in d['atomic_reference_states'] if s['label'].upper()=='3D')
        compatibility.append(dict(PP_id=row.PP_id,filename=row.filename,pseudo_type=row.pseudo_type,
          Mn3s_reference_present=any(s['label'].upper()=='3S' for s in d['atomic_reference_states']),
          Mn3p_reference_present=any(s['label'].upper()=='3P' for s in d['atomic_reference_states']),
          Mn3d_atomic_wfc_present=True,Mn3d_occupation_in_generation=orb['occupation'],l2_beta_present=beta2,
          ortho_atomic_static_requirements_met=bool(beta2 and orb['nonzero']),
          QE76_documented_support='collinearDudarev;explicitatomic/ortho-atomic projectors;forces/stress documented;actualbinary unverified',
          actual_QE_parse_or_SCF_executed=False,actual_GPU_Hubbard_force_verified=False,
          aliases_policy='Mn1/Mn2 and optionalMnH use identical underlyingPP hash,Ueff and projector;correction on everyalias',
          occupation_initialization='starting_ns_eigenvalue on individualtype;not fixed finalcharge;Hubbard_occ is initialmanifold occupancy,notNELECT',
          convention='DudarevUeff=U-J;do not addJ orJ0 again',
          alternative_projectors='atomic available as separate sensitivity;norm-atomic/wf/pseudo have different definitions and support;no silentchange',
          U_cases_eV='PBEcontrol;3;5 proposed,not calibrated or approved',VASP_QE_U_equivalence_proved=False))
    pd.DataFrame(compatibility).to_csv(OUT/'Mn_Hubbard_projector_compatibility.csv',index=False)
    # Explicit resource algebra,not hardware-fit or timing predictions.
    parent=Structure.from_dict(json.loads((G/'structures/mp559240_parent32_unrelaxed.json').read_text()))
    bohr=physical_constants['Bohr radius'][0]*1e10
    resources=[];reference=comparison[comparison.set_id.eq('PSL_original')].iloc[0]
    for r in comparison.itertuples():
        for name,natoms,scale,ne in [('parent32',32,1,r.parent32_electrons),('pristine128',128,4,r.pristine128_electrons),('defect127',127,4,r.defect127_electrons)]:
            volume_bohr=parent.volume*scale/bohr**3
            npw=volume_bohr/(6*np.pi**2)*r.maximum_wfc_Ry**1.5
            bands=math.ceil(ne/2)
            resources.append(dict(set_id=r.set_id,structure=name,atoms=natoms,volume_A3=parent.volume*scale,
              conditional_electrons=ne,minimum_band_count_under_balanced_spin_assumption=bands,
              asymptotic_plane_wave_count_scale=npw,
              one_k_one_spin_complex128_coefficients_GiB=16*npw*bands/2**30,
              wfc_basis_scale_vs_original_same_cell=(r.maximum_wfc_Ry/reference.maximum_wfc_Ry)**1.5,
              density_grid_scale_vs_original_same_cell=(r.maximum_rho_Ry/reference.maximum_rho_Ry)**1.5,
              estimate_type='theoretical basis/coefficient scaling only;not totalGPU memory or runtime',
              exclusions='FFTdimension rounding;dense/smoothcharge grids;PAW/USPP augmentation;extra bands;spinimbalance;diagonalization/workspace;MPI/GPUpool duplication;history/restarts',
              actual_GPU_memory_known=False,actual_32atom_timing_known=False,fit_on_RTX5080=None,overnight_completion_estimate=None))
    pd.DataFrame(resources).to_csv(OUT/'resource_estimation_framework.csv',index=False)
    acceptance=json.loads((G/'convergence_acceptance_specification.json').read_text())
    chosen=[r for r in members if r['set_id']=='SSSP130_efficiency']
    proposal=dict(protocol_id='CP22H_QE_benchmark_proposal_v1',frozen_UTC=now(),status='CONDITIONAL;proposal only',
      actual_QE_version=None,actual_binary_path=None,actual_binary_sha256=None,actual_build=None,
      required_version='QE7.6 subject to returned diagnostic;officialqe-7.6 docs reused',
      recommended_review_set='SSSP130_efficiency',recommendation_reason='exactpublishedfile identities and curateduniform validation;not lowestwavecutoff;densitycost remains material',
      proposed_PP_set=[{k:r[k] for k in ['element','filename','full_sha256','full_MD5','ZVAL','pseudo_type','relativity']} for r in chosen],
      independent_source_identity_complete=True,full_material_qualification=False,
      XC='PBE',spin_proposal='collinear nspin2;four CP18 seeds;no fixed netmagnetization or SOC;rebuild everyMn alias with samePP/U',
      Ueff_eV_sensitivity=[0,3,5],selected_Ueff_eV=None,Hubbard_projector_proposal='ortho-atomic',
      Hubbard_manifold='Mn3d for every Mn alias',add_J_or_J0=False,
      conditional_electron_counts={'parent32':196,'pristine128':784,'defect127':781},cell_charge_e=0,
      starting_cutoff_proposal_Ry={'ecutwfc':65,'ecutrho':780},
      starting_cutoffs_are_converged=False,cutoff_sequence='65/780 publishedSSSPeff start;raise wfc andrho separately after an approvedtimingcase;90/1080 precision samefiles sensitivity if budgetpermits',
      kmesh_candidates=pd.read_csv(G/'kpoint_convergence_candidates.csv')[['parent_mesh_json','supercell_mesh_json']].to_dict('records'),
      smearing_proposals_eV=acceptance['smearing_sensitivity_proposal_eV'],selected_smearing=None,
      SCF_threshold_sensitivity_Ry=acceptance['QE_conv_thr_sensitivity_Ry'],selected_SCF_threshold=None,
      numerical_acceptance={k:acceptance[k] for k in ['proposed_max_atomic_force_norm_eV_A','proposed_QE_force_component_target_eV_A','proposed_QE_forc_conv_thr_Ry_bohr','numerical_energy_change_target_meV_atom','numerical_force_change_target_eV_A','magnetic_relative_energy_change_target_meV_formula_unit']},
      cells='acceptedparent may relax;IS/FS must share commonacceptedfixedsupercell;rebuild site/periodicmaps after parentrelaxation',
      sequence='environmentqualification->explicitapproval->short32atomtiming->sequentialcutoff/SCF/mesh->4seeds->boundedU->parentrelaxation->independentendpoints->separateNEBreview',
      alternative_review_set='PSL_author_suggested',alternative_is_different_protocol_cohort=True,
      actual_energy_force_or_convergence_results=[],physical_execution_authorized=False,
      benchmark_ready_for_approval=False,pending_gates=['actualWSLbinary/version/build/GPU/MPI/memory/storage','exactfile-specific ghost/transferability limits acknowledged','explicitreview/approval of proposed32atom benchmark'],
      no_physical_execution_in22H=True)
    p=OUT/'frozen_protocol_proposal.json'
    if p.exists():
        prior=json.loads(p.read_text());proposal['frozen_UTC']=prior['frozen_UTC'];assert proposal==prior,'Version a changed proposal explicitly'
    dump(p.name,proposal)
    dump('qualification_summary.json',dict(status='CONDITIONAL',full_UPF_files=len(ids),complete_PP_sets=len(sets),
      original_four_full_identities_verified=True,canonical_SSSP_checksums_verified=True,
      Mn_variants_with_static3d_support=len(compatibility),static_support_is_runtime_proof=False,
      QE76_actual_verified=False,GPU_actual_verified=False,WSL_diagnostic_status='postponed by user;pending returnedJSON',
      recommended_candidate='SSSP130_efficiency',benchmark_ready_for_approval=False,physical_calculations=0,
      full_PP_payloads_in_git=0,selected_or_approved_U=None))
    print('Five completecohort comparisons;exactSSSPfiles;conditionalprotocol and resourcealgebra;no executionapproval.')
if __name__=='__main__':main()
