"""CP22F evidence qualification. Read preserved inputs; write only this folder.

No estimators, inference, simulations, or network calls. Public source retrieval
is separate and opt-in. A missing archived input never becomes an inferred fact.
"""
import sys,json,gzip,hashlib
from datetime import datetime,timezone
import numpy as np
import pandas as pd
from pymatgen.core import Structure
from preservation import ROOT,OUT,E,sha,dump
sys.dont_write_bytecode=True
ARCHIVE=ROOT/'results/ml/Checkpoint20A/XGBoost/sources/fpdeerr_ion_migration_neb_reference.json.gz'
COMMIT='727fcac9ab621e475f9da7b23738608b12770447'
ARCHIVE_URL=f'https://github.com/mogroupumd/FP-DeErr/blob/{COMMIT}/Ion_migration_NEB/data/ion_migration_neb_reference.json.gz'

def csv(name):return pd.read_csv(E/name)
def write(name,rows,columns=None):
    d=rows if isinstance(rows,pd.DataFrame) else pd.DataFrame(rows,columns=columns)
    d.to_csv(OUT/name,index=False);return d
def hjson(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def provenance():
    raw=json.load(gzip.open(ARCHIVE,'rt'));candidates=csv('conditional_Li_metadata_recovery_population.csv')
    a=csv('path_integrity_audit.csv').set_index('source_record_id')
    wind=csv('post_target_winding_diagnostics.csv').set_index('source_record_id')
    header=json.loads((OUT/'sources/Figshare_v2_recovered_root_metadata.json').read_text())
    assert set(header['common_pathway_keys'])==set(raw['pathways'])
    http=json.loads((OUT/'http_retrieval_receipts.json').read_text())
    retrieved={x['local_path']:x for x in http if x['status'] in ['retrieved','cached']}
    records=[];evidence=[]
    # Scope/status values are explicit; no single Boolean conflates these levels.
    fields=[
      ('original_parent_structure','not recovered','author clarification','No pristine original-parent export or complete source citation.'),
      ('unrelaxed_source_endpoints','record specific','pre-target','Two independently supplied endpoint structures; retained without target relaxation.'),
      ('DFT_initial_endpoint','record specific','post-target','Final exported DFT image 0 structure, energy and Cartesian forces.'),
      ('DFT_final_endpoint','record specific','post-target','Final exported DFT image 6 structure, energy and Cartesian forces.'),
      ('atom_order','numerically verified','input integrity','Ordered species and common cell preserved; individual original VASP atom maps absent.'),
      ('endpoint_relaxation_inputs_outputs','partially available','post-target','Final endpoints only; endpoint INCAR, KPOINTS and iterative relaxation outputs absent.'),
      ('periodic_edge_vector','source-derived only','pre-target','Unique certified MIC from source endpoints is reproducible, but no archived original DFT edge-choice input.'),
      ('periodic_winding','post-target compatibility','post-target diagnostic','Source MIC winding agrees after endpoint-relaxation correction; not independent original path provenance.'),
      ('source_to_DFT_orientation','record specific','target linkage','Archive endpoint_correspondence explicitly gives direct orientation.'),
      ('INCAR','not recovered','author clarification','Public static-on-FP generator is a different calculation branch; its defaults cannot fill this field.'),
      ('KPOINTS','not recovered','author clarification','No record-linked original mesh or integration history found in inspected sources.'),
      ('POTCAR_identity_version_hash','not recovered','author clarification','PAW method documented globally; individual dataset identity/version/hash absent. Do not request licensed payload.'),
      ('XC','source-wide only','published methods','PBE, from manuscript-derived deposit metadata; not inspected per-run INCAR.'),
      ('Hubbard_U','source-wide only','published methods','Dudarev/MP-style U where applicable; per-species per-run numerical assignments absent.'),
      ('magnetic_initialization','not recovered','author clarification','Source-wide spin polarization does not specify MAGMOM or magnetic ground state.'),
      ('spin_state','source-wide only','published methods','Spin-polarized method reported; per-image moments and electronic-state continuity absent.'),
      ('electronic_convergence','source-wide only','published methods','Endpoint electronic threshold 1e-6 eV; no per-step SCF convergence histories.'),
      ('ionic_convergence','source-wide only','published methods','Endpoint ionic energy threshold 1e-4 eV; this is not a force tolerance.'),
      ('maximum_ionic_steps','source-wide only','published methods','Endpoint and NEB step limits 1000, not evidence that a given run converged.'),
      ('per_run_convergence_status','not recovered','author clarification','Existence of seven exported images is not an optimizer or electronic convergence certificate.'),
      ('NEB_image_structures','record specific','post-target','All seven ordered structures retained in the preserved archive.'),
      ('NEB_image_energies','record specific','post-target','Seven total energies in eV; scalar targets are derived, not stored source labels.'),
      ('NEB_image_forces','record specific','post-target','Seven Cartesian force arrays; NEB-projected forces cannot be inferred without algorithm details.'),
      ('NEB_optimizer','not recovered','author clarification','Original reference optimizer not established by FP-path generator code.'),
      ('NEB_spring_constant','not recovered','author clarification','No record-linked original spring parameter recovered.'),
      ('NEB_tangent_method','not recovered','author clarification','No record-linked original tangent prescription recovered.'),
      ('NEB_climbing_image','not recovered','author clarification','Cannot infer climbing-image use from sampled highest-energy image.'),
      ('NEB_iteration_history','not recovered','author clarification','No original iterative image-energy/force logs or termination records recovered.'),
      ('NEB_maximum_force_residual','Cartesian diagnostic only','post-target diagnostic','Maximum Cartesian atomic force is calculable; it is not a verified NEB perpendicular/CI residual.'),
      ('NEB_final_convergence','source-wide only','published methods','Published 0.05 eV/Angstrom stopping threshold, not per-run attainment.')]
    archive_hash=sha(ARCHIVE);now=datetime.now(timezone.utc).isoformat()
    for c in candidates.itertuples():
        x=raw['pathways'][c.pathway_key];q=a.loc[c.source_record_id];w=wind.loc[c.source_record_id]
        images=x['dft_neb_reference']['images'];inputs=x['full_fp_neb_input'];v=inputs['source_provenance']
        fingerprints=[hjson(inputs[k]) for k in ['source_start_endpoint_structure','source_end_endpoint_structure']]
        fmax=[float(np.linalg.norm(np.array(im['forces_eV_per_angstrom']),axis=1).max()) for im in images]
        row=dict(source_record_id=c.source_record_id,pathway_key=c.pathway_key,icsd_id=c.icsd_id,mobile_ion=c.mobile_ion,
          recovery_class='Partially recovered',author_clarification_required=True,fully_recovered=False,
          original_parent_recovered=False,source_endpoints_present=True,DFT_endpoints_present=True,
          ordered_species_verified=bool(q.ordered_species_verified),mover_index=int(q.mover_index),
          source_unique_MIC=bool(q.source_unique_MIC),source_MIC_vector_A=q.source_MIC_vector_A,
          source_MIC_integer_offset=q.source_MIC_integer_offset,original_DFT_edge_input_recovered=False,
          source_to_DFT_orientation=q.source_to_DFT_orientation_metadata,
          post_target_winding_compatible=bool(w.same_winding_as_chosen_source_MIC),
          post_target_winding_integer_error=w.integer_closure_error,
          DFT_images=len(images),DFT_energies_available=True,DFT_Cartesian_forces_available=True,
          initial_Cartesian_fmax_eV_A=fmax[0],final_Cartesian_fmax_eV_A=fmax[-1],
          maximum_exported_Cartesian_fmax_eV_A=max(fmax),NEB_projected_residual_verified=False,
          endpoint_relaxation_logs_recovered=False,original_INCAR_recovered=False,original_KPOINTS_recovered=False,
          original_POTCAR_identity_recovered=False,per_run_U_values_recovered=False,magnetic_initialization_recovered=False,
          per_run_SCF_and_NEB_convergence_verified=False,sourcewide_metadata_recovered=True,
          sourcewide_metadata_scope='compiled from published manuscript Methods; not embedded original run metadata',
          strict_external_admitted=False,conditional_external_admitted=False,
          source_start_structure_canonical_json_sha256=fingerprints[0],source_end_structure_canonical_json_sha256=fingerprints[1],
          archive_URL=ARCHIVE_URL,archive_sha256=archive_hash,upstream_current_Git_blob_verified=True,
          original_endpoint_file=v.get('endpoint_structures_file'),original_endpoint_file_sha256=v.get('endpoint_structures_file_sha256'),
          original_row_file=v.get('source_file'),original_row_file_sha256=v.get('source_file_sha256'),original_row_index=v.get('source_row_index'),
          local_verified_UTC=now,request_bundle='FP93_original_reference_inputs_and_logs',
          unresolved_requirements='original parent/explicit edge;per-run input sets/magnetism;endpoint/SCF/NEB histories;independence adjudication')
        records.append(row)
        for field,scope,role,excerpt in fields:
            if scope=='source-wide only':
                p=OUT/'sources/Figshare_v2_recovered_root_metadata.json';rec=json.loads((OUT/'deposit_header_retrieval.json').read_text())
                url=rec['URL'] if 'URL' in rec else rec.get('requested_URL','https://ndownloader.figshare.com/files/68156152')
                when=rec.get('retrieved_UTC',rec.get('attempted_UTC',now))
                pointer='/dft_calculation_metadata'
            else:p=ARCHIVE;url=ARCHIVE_URL;when=now;pointer='/pathways/'+c.pathway_key
            evidence.append(dict(source_record_id=c.source_record_id,field=field,evidence_scope=scope,use_class=role,
              evidence_excerpt=excerpt,excerpt_kind='audit paraphrase; not a quotation',source_URL=url,
              source_path=str(p.relative_to(ROOT)),sha256=sha(p) if p!=ARCHIVE else archive_hash,
              retrieved_or_local_verified_UTC=when,JSON_pointer=pointer,
              search_scope='pinned official Git tree;current Figshare metadata/README/header;one arXiv source request;no linked original run repository located',
              author_request_needed=scope in ['not recovered','partially available']))
    matrix=write('metadata_recovery_matrix_93.csv',records)
    write('record_provenance_evidence_registry.csv',evidence)
    # Global claims get their own registry, never copied into per-run settings.
    global_rows=[]
    meta=header['dft_calculation_metadata']
    for key,value in meta.items():
        global_rows.append(dict(setting=key,published_value=json.dumps(value),scope='source-wide published Methods',
           per_run_verified=False,source_URL='https://ndownloader.figshare.com/files/68156152',
           local_path='sources/Figshare_v2_recovered_root_metadata.json',sha256=sha(OUT/'sources/Figshare_v2_recovered_root_metadata.json')))
    write('sourcewide_protocol_recovery.csv',global_rows)
    blob=hashlib.sha1(b'blob '+str(ARCHIVE.stat().st_size).encode()+b'\0'+ARCHIVE.read_bytes()).hexdigest()
    assert blob=='4fe83620d429c91011162172dfb53842c6e54cb5'
    dump('provenance_recovery_summary.json',dict(candidates=len(matrix),fully_recovered=0,partially_recovered=len(matrix),
       publicly_unavailable=0,conflicting_evidence=0,requires_author_clarification_primary_class=0,
       author_clarification_flagged=len(matrix),strict_admitted=0,conditional_admitted=0,
       current_repository_blob=blob,current_repository_archive_verified=True,
       current_deposit_full_payload_verified=False,current_deposit_only_metadata_prefix_read=True,
       copied_reference_archives=0,per_record_evidence_fields=len(fields),
       note='One primary mutually exclusive recovery class plus an orthogonal author-request flag. Failed HTTP access does not prove public unavailability.'))
    return matrix

def phases():
    # Evidence is curated at family/publication level. No CIF is guessed or synthesized.
    leads=[
      (100834,'Li6VCl8','Other electrochemical material','10.1149/2.1231814jes','sources/Giagloglou2018_thermal_battery.pdf',
       'Fm-3m; cubic a=10.294 Angstrom; primary thermal conversion cathode',
       'LiCl/VCl2 sealed quartz; 800 degC for one week','Primary thermal discharge at 500 degC versus Li13Si4; no rechargeable intercalation demonstrated',
       '500 degC discharge; source defect/SOC not matched','Shared nominal formula, symmetry and metric are a useful lead; full coordinate/occupancy and ICSD citation match not recovered',False),
      (19991,'Li7La3Zr2O12','Solid electrolyte','10.1002/anie.200701144',None,
       'Cubic garnet in reviewed primary publication; source endpoint-union diagnostic is tetragonal I41/acd',
       'Primary paper reports prepared solid electrolyte; source-specific recipe not linked','No cathode cycling evidence in this lead',
       'No source-matched defect population or experimental temperature mapping','Garnet family evidence only; different symmetry lead cannot certify exact ordered source phase',False),
      (4819,'Li6CuB4O10','Cathode family, exact polymorph unresolved','10.1039/C6CP01581F','sources/Strauss2016_HAL_metadata.json',
       'Lithium copper pyroborate; exact source polymorph/order unresolved',
       'Electrode study identified; linked original crystallography 10.1021/ic4015724 and 10.1021/ja0633114 need accessible CIF',
       'Family-level limited reversible copper redox; high-temperature ionic transport is a distinct observable',
       'Source vacancy/SOC not tied to cycled specimen; high-temperature transport must not become ambient cathode label',
       'HAL confirms title/DOI but exposes no fileMain; original primary/SI requests blocked or not found',True),
      (247216,'Li6CuB4O10','Cathode family, exact polymorph unresolved','10.1039/C6CP01581F','sources/Strauss2016_HAL_metadata.json',
       'Lithium copper pyroborate; separate ICSD and path from 4819',
       'Same family bibliography; individual structure/polymorph source citation remains missing',
       'Same family-level reversible-electrode lead; not a second independent experimental dataset',
       'Source vacancy/SOC unresolved','Formula similarity cannot choose between two source ICSD structures or identify their paths',True),
      (99619,'LiVOPO4','Cathode family, exact polymorph unresolved','10.1021/acs.chemmater.5b02609','sources/He2015_LiVOPO4_manuscript.pdf',
       'alpha-I LiVOPO4 P4/nmm; a=b=6.3070(1),c=4.4372(2) Angstrom; lithiated Li2 phase has different occupancy/coordinates',
       'Microwave-assisted solvothermal synthesis at 220 degC; parent and rGO composite characterized',
       'Room-temperature Li-metal half-cell charge/discharge explicitly reported; pure/composite electrodes must stay separate',
       'LiVOPO4 to lithiated states measured; FP vacancy/order not certified as those states',
       'Table 1 gives parent metric, not full parent positions; Table 2 is chemically lithiated Li2 compound, not a replacement for source parent; source union Aem2 alone does not prove or disprove correspondence',True),
      (39761,'LiTiPO5','General ionic conductor','10.1038/s41563-022-01222-4','sources/He2022_frameworks.pdf',
       'Corner-sharing framework; ICSD39761 appears in computational framework screening',
       'Computationally modified/doped conductor scenario; source pristine chemistry is different',
       'No cathode cycling evidence for exact source phase established in this paper',
       'Doped simulation composition and temperature cannot be assigned to undoped FP path',
       'Specific ICSD framework lead is stronger than formula-only but does not establish rechargeable cathode role or exact defect-path match',False),
      (417280,'Li2VSiO5','Anode','10.1021/acs.chemmater.3c00395',None,
       'Microporous vanadium silicate; exact source polymorph/order unresolved',
       'Published anode material; source-specific CIF/recipe not recovered',
       '2023 anode lead; 2025 independent primary abstract also identifies low-potential intercalation/conversion anode',
       'Electrode lithiation state not matched to source vacancy model',
       '2025 symmetric-cell positive-electrode use remains a separate reported lead, not verified source-phase cathode evidence; no family-role promotion from electrode naming',False),
      (49564,'Li3.3Mo6S8','Other electrochemical material','10.1016/0022-4596(84)90146-4',None,
       'Neutron-refined Chevrel phase; Li disordered over inner/outer rings',
       'Lithium inserted into Mo6S8; exact ordered source realization not established',
       'Intercalation structure paper; linked 10.1103/PhysRevB.31.3084 electrochemistry covers a different Li-content range',
       'Experimental fractional occupancies and x=3.3 not an exact ordered source vacancy/SOC certificate',
       'Credible structural family follow-up; no complete ordered-coordinate or exact ICSD/path correspondence',False)]
    old=csv('cathode_role_registry.csv').set_index('icsd_id');diag=csv('material_phase_diagnostics.csv').set_index('icsd_id')
    rows=[];cross=[];http=json.loads((OUT/'http_retrieval_receipts.json').read_text());byfile={r['local_path']:r for r in http if r['status'] in ['retrieved','cached']}
    for icsd,formula,role,doi,file,phase,synthesis,cycling,state,limit,recharge in leads:
        p=ROOT/str(OUT.relative_to(ROOT))/file if file else None
        r=dict(icsd_id=icsd,formula_lead=formula,family_role_classification=role,classification_scope='literature family; exact source phase unresolved',
         original_CP22E_role=old.loc[icsd,'role_classification'],new_evidence_or_limit=limit,primary_DOI=doi,
         primary_URL='https://doi.org/'+doi,local_evidence_path=file or '',local_evidence_sha256=sha(p) if p and p.exists() else '',
         retrieved_UTC=byfile.get(file,{}).get('attempted_UTC',''),
         local_review_UTC=datetime.now(timezone.utc).isoformat(),
         experimental_phase_evidence=phase,synthesis_evidence=synthesis,electrochemical_evidence=cycling,
         SOC_vacancy_temperature_evidence=state,rechargeable_cathode_family_followup=recharge,
         original_ICSD_publication_link_verified=False,full_experimental_coordinates_matched=False,
         exact_source_defect_and_SOC_verified=False,verified_cathode_subset_eligible=False,
         evidence_text_kind='audit paraphrase',original_CP22E_unchanged=True)
        rows.append(r)
        for key in str(old.loc[icsd,'pathway_keys']).split(';'):
            cross.append(dict(source_record_id='FPDeErr2026:'+key,pathway_key=key,icsd_id=icsd,
              source_formula=old.loc[icsd,'source_formula'],endpoint_union_formula=diag.loc[icsd,'actual_endpoint_union_formula'],
              endpoint_union_diagnostic_spacegroup=diag.loc[icsd,'diagnostic_spacegroup_symbol'],
              diagnostic_is_original_phase_certificate=False,experimental_phase_lead=phase,primary_DOI=doi,
              family_role_classification=role,exact_source_phase_match=False,
              source_SOC_and_defect_match=False,verified_cathode_subset_eligible=False,
              next_required_evidence=limit,rechargeable_cathode_family_followup=recharge))
    write('family_literature_registry.csv',rows);d=write('exact_crystallographic_phase_crosswalk.csv',cross)
    write('verified_cathode_subset.csv',d[d.verified_cathode_subset_eligible])
    dump('cathode_qualification_summary.json',dict(prioritized_ICSD_leads=len(rows),primary_family_papers=7,
       source_paths_in_leads=len(d),exact_source_phases_verified=0,verified_cathode_paths=0,
       rechargeable_family_followup_records=d.loc[d.rechargeable_cathode_family_followup,'source_record_id'].tolist(),
       not_promoted='Li2VSiO5 anode/symmetric-cell lead;Chevrel different-SOC electrochemistry;thermal primary cathode;LLZO electrolyte;LiTiPO5 doped conductor'))

def policy():
    frozen=datetime.now(timezone.utc).isoformat()
    d=dict(policy_id='CP22F_conditional_v1',frozen_UTC=frozen,execution_authorized=False,predictions_executed=0,
      population='93 recovery candidates, not an admitted population; full154 retained',
      target='sampled DFT profile range max(E)-min(E), eV; endpoint-referenced barriers reported separately',
      mandatory_gates=[
       'Immutable source hashes, record IDs, ordered species, lattice, source endpoint pair and mobile-ion identity',
       'Exact endpoint/path correspondence to the published DFT reference, including explicit periodic edge and atom mapping; archive or independently certified pre-target edge plus separately documented orientation/target compatibility',
       'Pretarget features only from supplied unrelaxed inputs, with full feature-generation provenance; no relaxed target/TS/forces/energies in predictors',
       'Independent parent/path overlap adjudication, conservative exclusion of all11 unresolved flagged FP paths, and whole LiTraj structure-group blocking for any eventual overlap-removal protocol',
       'No unreviewed inference of original pristine parent, site occupancy, alternate route or winding from target trajectory',
       'Frozen model states; GP/RF only if pre-existing saved states exist (currently absent); no refit exception authorized here',
       'Before execution: reviewer-approved candidate-level gate registry with reasons; no selective removal based on model error or source barrier',
       'Retain internal-minimum profiles and report target semantics; report group-balanced metrics, domain coverage and all exclusions without tuning on external labels'],
      tolerable_only_if_mandatory_gates_pass=['Missing original INCAR/KPOINTS/POTCAR identifiers','Missing run-specific U/MAGMOM or convergence histories, with published methodology and uncertainty disclosed'],
      unacceptable=['Ambiguous periodic edge or source-target path','Unresolved training-parent overlap','Post-target predictive features','Merged UMA and DFT labels','Invented protocol metadata'],
      label='Published-source, cross-protocol DFT stress test',
      prohibited_claims=['strict external validation','experimental validation','same-protocol model accuracy','cathode-design qualification'],
      current_admitted_records=0,current_unresolved_gates='Original parent/edge/path-choice provenance and cross-population independence not fully certified. MIC consistency alone does not close these gates.',
      future_route_defensible_in_principle=True,current_execution_GO=False,strict_external_admitted=0,exact_BVSE_pairs=0)
    # Re-running analysis cannot silently re-freeze a policy after predictions.
    f=OUT/'conditional_external_test_admission_specification.json'
    if f.exists():
        previous=json.loads(f.read_text());d['frozen_UTC']=previous['frozen_UTC'];assert d==previous,'Policy changed; version/review required'
    dump(f.name,d)

def author_draft(matrix):
    text='''# Unsent author-request draft — FP-DeErr original DFT references

Status: draft only; no message sent and no contact made.

Thank you for releasing FP-DeErr. We verified the repository reference checksum
and reproduced the README's 106-material count and nine nominal-species cases.
For the 93 Li paths listed in `metadata_recovery_matrix_93.csv`, could you share
or point us to record-linked original reference files and their calculation IDs?

1. Pristine parent/CIF and original crystallographic citation; ordered source
   endpoint POSCARs, atom mapping, mobile-ion index, explicit periodic image
   vector, defect count, and source-to-reference path orientation.
2. Endpoint and original DFT-NEB INCAR/KPOINTS; POTCAR dataset names, versions,
   and hashes only (no licensed POTCAR payload), numerical U values, MAGMOM,
   charge/NELECT convention, and final moments.
3. Endpoint relaxation and electronic convergence logs; original NEB optimizer,
   spring/tangent/climbing settings, iteration history, projected force residual,
   and termination/convergence status. Final exported seven-image arrays are
   already available, so there is no need to resend those.
4. A parent/path correspondence clarification for the eleven IDs in
   `parent_overlap_adjudication.csv`, including their pristine parent and vacancy
   configuration. Approximate host matches will stay excluded meanwhile.

We distinguish the manuscript-derived global metadata from verified run-specific
inputs, and do not assume that the public static-on-FP generator reproduces the
original DFT-NEB reference protocol. A small mapping CSV plus original run logs
for an initial subset would be useful if the full archive cannot be released.
'''
    (OUT/'Author_Request_Draft.md').write_text(text)
    write('author_request_record_index.csv',matrix[['source_record_id','pathway_key','icsd_id','original_row_index','request_bundle']])

def main():
    matrix=provenance();phases();policy();author_draft(matrix)
    print('Qualified93 recovery records; no admissions; eight literature leads preserved separately.')
if __name__=='__main__':main()
