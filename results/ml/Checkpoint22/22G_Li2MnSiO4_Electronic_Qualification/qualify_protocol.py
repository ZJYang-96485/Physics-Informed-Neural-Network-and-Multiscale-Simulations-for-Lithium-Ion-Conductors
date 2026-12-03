"""Freeze preparation/acceptance policy,not a selected or executed DFT protocol.

QE is a separately proposed cohort per explicit user steering. It is not a
replacement for existing VASP labels. No DFT input decks,PP payloads or jobs.
"""
import json,re,sys
import numpy as np
import pandas as pd
from scipy.constants import physical_constants
from pymatgen.core import Structure
from common import ROOT,OUT,now,dump,sha
sys.dont_write_bytecode=True

def main():
    constraints=dict(recorded_UTC=now(),source='explicit user reply during CP22G',
      VASP_installation_authorized=False,licensed_POTCAR_directory_available=False,UIUC_HPC_profile_available=False,
      scheduler_configuration_available=False,approved_VASP_allocation_available=False,
      user_reported_environment=dict(OS='WSL2 Ubuntu',engine='Quantum ESPRESSO7.6',
        executable='~/q-e/bin/pw.x',GPU='NVIDIA RTX5080',GPU_toolchain='NVIDIA HPC SDK and CUDA previously verified by user',
        existing_approved_PP='pseudopotentials/C.pbe-n-kjpaw_psl.1.0.0.UPF',approved_PP_elements=['C']),
      local_session_verification=dict(OS='macOS/Darwin arm64',WSL_access=False,WSL_executable_verified_here=False,
        RTX5080_verified_here=False,reported_home_path_expanded_on_macOS=False),
      authorized_now=['structural/crystallographic preparation','primary literature review','magnetic-state preparation','QE feasibility audit'],
      explicit_future_approval_required=True,physical_calculations_authorized_now=False,
      no_silent_engine_substitution=True)
    dump('user_execution_constraints.json',constraints)
    # Catalog-verified candidates. Source release differences are retained,
    # not hidden behind a claim of a uniform1.0.0 library.
    candidates=[('Li','Li.pbe-s-kjpaw_psl.1.0.0.UPF','1.0.0'),
      ('Mn','Mn.pbe-spn-kjpaw_psl.0.3.1.UPF','0.3.1'),
      ('Si','Si.pbe-n-kjpaw_psl.1.0.0.UPF','1.0.0'),
      ('O','O.pbe-n-kjpaw_psl.1.0.0.UPF','1.0.0')]
    pp=[]
    headerfile=OUT/'sources/QE_candidate_UPF_header_metadata.json'
    recovered={r['element']:r for r in json.loads(headerfile.read_text()) if r.get('status')=='header recovered'} if headerfile.exists() else {}
    for element,name,version in candidates:
        source=OUT/'sources'/f'PSlibrary_{element.lower()}.html';assert source.exists()
        text=source.read_text();assert name in text,name
        # Capture the exact linked filename;do not fabricate an archive URL.
        links=re.findall(r'<a\s[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>',text,re.S|re.I)
        matching=[href for href,label in links if name in re.sub('<[^>]+>','',label) or name in href]
        link=matching[0] if matching else None
        if link:
            from urllib.parse import urljoin
            link=urljoin('https://pseudopotentials.quantum-espresso.org/legacy_tables/ps-library/'+element.lower(),link)
        pp.append(dict(element=element,candidate_filename=name,source_family='PSlibrary',release=version,
           functional='PBE',type='PAW',relativity='scalar relativistic',
           official_catalog_URL='https://pseudopotentials.quantum-espresso.org/legacy_tables/ps-library/'+element.lower(),
           linked_public_file_URL=link,catalog_source_path=str(source.relative_to(OUT)),catalog_sha256=sha(source),
           metadata_verified=True,payload_downloaded=False,payload_sha256=None,ZVAL=None,
           recommended_ecutwfc_Ry=None,recommended_ecutrho_Ry=None,atomic_projectors_verified=False,
           ghost_state_tests_reviewed=False,material_convergence_verified=False,approved_for_execution=False,
           qualification_status='candidate only;full header/hash/generation/test review and explicit approval required'))
        if element in recovered:
            rec=recovered[element];h=rec['header']
            assert h['element'].strip()==element and h['pseudo_type']=='PAW' and h['functional'].split()==['SLA','PW','PBX','PBC']
            pp[-1].update(ZVAL=float(h['z_valence']),recommended_ecutwfc_Ry=float(h['wfc_cutoff']),
              recommended_ecutrho_Ry=float(h['rho_cutoff']),header_metadata_verified=True,
              header_prefix_sha256=rec['compressed_or_raw_prefix_sha256'],header_has_wfc=h['has_wfc']=='true')
    pd.DataFrame(pp).to_csv(OUT/'QE_pseudopotential_candidate_registry.csv',index=False)
    literature=[
      ('Sato2012','10.1107/S1600536812035040','Pmn21 experimental parent','experimental','none',None,None,
       'experimental phase/structure','CP18 experimental reconstruction and basis audit reused;no source vacancy SOC established',
       'results/ml/checkpoint18_sources/Sato2012_crystallographic_evidence.json'),
      ('Bini2013','10.1038/srep03452','Pmn21/Pmnb mixtures and other polymorphs','experiment','none',None,None,
       'magnetism and phase identification','AFM transition near12K in studied samples;mixtures/impurities matter;does not specify a unique Pmn21 spin pattern',
       'sources/Bini2013_magnetism.html'),
      ('Kalantarian2013','10.1039/C2TA01363K','Pmn21,Pmnb,P21/n','DFT study','not verified from accessible abstract',None,None,
       'state switching and delithiation','Primary abstract reports magnetic-state switching and polymorph-change risk;no U inferred from abstract',None),
      ('Saracibar2015','10.1039/C4TA03367A','Pmn21-host vacancy configurations','VASP GGA+U','reported effective U4eV with J1eV;implementation not unambiguously specified',4.,1.,
       'delithiation/coordination instability','Report literal U/J separately;do not assume VASP/QE projectors or convert this ambiguous wording to a chosen Ueff;high-extraction results are not dilute-vacancy measurements',
       'sources/Saracibar2015.pdf'),
      ('Strain2017','10.1039/C7RA03528D','Pmn21 bulk strain/migration','VASP PBE+U','explicit Ueff=(U-J)=5eV',5.,None,
       'bulk vacancy and U sensitivity','Primary indexed methods specify500eV,2x2x2 mesh for2x2x2 of their16-atom basis,0.02eV/A force;do not copy that basis/mesh or accept its tolerance as ours',None),
      ('Surface2021','10.1039/D1RA00642H','Pmn21 bulk and surfaces','PBE+U','reported U3eV selected through band-gap sensitivity',3.,None,
       'lower-U sensitivity comparator','Band-gap-selected U is not a validated polaron or transport parameter;numeric U is projector/pseudopotential dependent',None),
      ('Fisher2013','10.1039/C3TA00111C','Pmn21,Pmnb,P21/n,Pn','classical atomistic potentials','not a DFT+U source',None,None,
       'defect chemistry context','Potential-model discussion of Mn/O holes is not DFT localization evidence for this127-atom cell;no classical barrier is relabeled as a DFT result',None)]
    refs=[]
    for key,doi,phase,method,uword,u,j,topic,limit,file in literature:
        p=(ROOT/file if file and file.startswith('results/') else OUT/file) if file else None
        refs.append(dict(reference_id=key,DOI=doi,URL='https://doi.org/'+doi,phase_scope=phase,method=method,
          published_U_wording=uword,published_numeric_U_eV=u,published_numeric_J_eV=j,topic=topic,
          interpretation_limit=limit,local_source_path=str(p.relative_to(ROOT)) if p and p.exists() else None,
          local_sha256=sha(p) if p and p.exists() else None,reviewed_UTC=now(),
          source_access='downloaded primary/inherited phase evidence' if p and p.exists() else 'primary indexed methods/abstract;access limitation recorded',
          transfers_P21n_order_to_Pmn21=False))
    pd.DataFrame(refs).to_csv(OUT/'literature_phase_protocol_registry.csv',index=False)
    sensitivity=[dict(branch_id='PBE_control',XC='PBE',Ueff_eV=0.,role='spin-polarized diagnostic control;not an accepted final protocol',evidence='unmodified PBE control requested by CP22G'),
      dict(branch_id='PBEU3_candidate',XC='PBE+U',Ueff_eV=3.,role='lower literature-supported sensitivity point',evidence='10.1039/D1RA00642H;requalification needed for QE projector/PAW'),
      dict(branch_id='PBEU5_candidate',XC='PBE+U',Ueff_eV=5.,role='bulk-migration literature-supported sensitivity point',evidence='10.1039/C7RA03528D;requalification needed for QE projector/PAW')]
    for r in sensitivity:r.update(executed=False,selected=False,relative_energy_across_U_allowed=False,projector='not selected;ortho-atomic proposed for review',energy_eV=None)
    pd.DataFrame(sensitivity).to_csv(OUT/'U_sensitivity_registry.csv',index=False)
    Ry=physical_constants['Rydberg constant times hc in eV'][0]
    bohr=physical_constants['Bohr radius'][0]*1e10
    force_target=.005;component=force_target/np.sqrt(3)
    thresholds=dict(policy_id='CP22G_preexecution_acceptance_v1',status='frozen review specification;not a converged electronic protocol',
      proposed_max_atomic_force_norm_eV_A=force_target,proposed_QE_force_component_target_eV_A=component,
      proposed_QE_forc_conv_thr_Ry_bohr=component*bohr/Ry,
      direct_norm_target_conversion_Ry_bohr=force_target*bohr/Ry,
      force_warning='QE7.6 checks each Cartesian component;using the direct norm conversion alone can permit norm up to sqrt(3)*target. Always parse maximum3-vector norm separately.',
      physical_constants=dict(Ry_eV=Ry,bohr_A=bohr),
      numerical_energy_change_target_meV_atom=1.,numerical_force_change_target_eV_A=.001,
      magnetic_relative_energy_change_target_meV_formula_unit=2.,
      competitive_seed_policy='Within2meV/FU or the larger observed numerical uncertainty;retain all compatible low states. Four seeds do not establish exhaustive ground state.',
      proposed_parent_residual_stress_kbar=1.,
      SCF_energy_accuracy_probe_eV_per_cell=[1e-6,1e-7,1e-8],
      QE_conv_thr_sensitivity_Ry=[1e-8,1e-9,1e-10],
      SCF_stopping_note='QE conv_thr is an extensive estimated SCF error,not VASP EDIFF;both require observed energy/force/occupation stability',
      ionic_energy_change_proposal_eV_per_cell=1e-5,
      smearing_sensitivity_proposal_eV=[.10,.05,.03],
      smearing_policy='Gaussian only if needed to establish convergence;test insulating fixed occupations after electron count/branch verified;identical convention for compared endpoints',
      empty_band_policy='determine from actual PAW valences and occupations;do not guess nbnd',
      job_iteration_caps_proposed=dict(SCF=200,parent_ionic=150,endpoint_ionic=250),
      force_or_state_fail_action='stop and preserve failed branch;no automatic advance on normal termination',
      window=dict(enabled=False,target_active_hours=[8,10],hard_limit_hours=12,physical_jobs_authorized=False,
        cap_note='No clock or GPU budget started;after future approval obey actual allocation and timed feasibility of each next job'))
    f=OUT/'frozen_DFT_protocol.json'
    protocol=dict(protocol_id='CP22G_review_specification_v1',frozen_UTC=now(),
      selected_engine=None,selected_executable=None,VASP_version=None,QE_version='7.6 user-reported;official tag documentation inspected',
      VASP_PAW_identities_verified=False,QE_PAW_payloads_verified=False,
      XC_proposed='spin-polarized PBE control and separately qualified PBE+U',selected_Ueff_eV=None,
      proposed_Hubbard_projectors='QE ortho-atomic,subject to PAW orbital/force/stress and occupation qualification',
      selected_ENCUT_eV=None,selected_ecutwfc_Ry=None,selected_ecutrho_Ry=None,selected_kmesh=None,
      selected_smearing=None,NELECT_parent32=None,NELECT_supercell128=None,NELECT_defect127=None,
      electron_count_expressions=dict(parent32='8*Z_Li+4*Z_Mn+4*Z_Si+16*Z_O',
        pristine128='32*Z_Li+16*Z_Mn+16*Z_Si+64*Z_O',defect127='31*Z_Li+16*Z_Mn+16*Z_Si+64*Z_O'),
      charge_convention='remove one neutral Li;net cell charge0;derive electrons from actual approved valences;no arbitrary charged correction',
      parent_cell_proposal='full parent relaxation after cutoff/mesh/state benchmark;preserve structural identities/rebuild mappings',
      defect_cell_proposal='same accepted parent supercell for IS and FS;fixed common cell and identical electronic branch policy',
      accepted_electronic_protocol=False,explicit_approval_for_physical_execution=False,
      PAW_filename_or_code_name_does_not_imply_approval=True)
    if f.exists():
        prev=json.loads(f.read_text());protocol['frozen_UTC']=prev['frozen_UTC'];assert protocol==prev,'Version review specification if changed'
    dump(f.name,protocol);dump('convergence_acceptance_specification.json',thresholds)
    # Numeric candidate accounting is conditional on these exact public header
    # identities. It does not fill the selected/approved protocol's NELECT.
    counts={'parent32':{'Li':8,'Mn':4,'Si':4,'O':16},'pristine128':{'Li':32,'Mn':16,'Si':16,'O':64},'defect127':{'Li':31,'Mn':16,'Si':16,'O':64}}
    complete=len(recovered)==4
    electrons={name:sum(n*float(recovered[e]['header']['z_valence']) for e,n in composition.items()) for name,composition in counts.items()} if complete else None
    dump('QE_candidate_technical_feasibility.json',dict(status='feasible in principle;unapproved and unbenchmarked',
      candidate_header_count=len(recovered),candidate_ZVALs={e:float(v['header']['z_valence']) for e,v in recovered.items()},
      conditional_candidate_electron_counts=electrons,electron_counts_are_approved=False,
      maximum_header_recommended_ecutwfc_Ry=max(r['recommended_ecutwfc_Ry'] for r in pp) if complete else None,
      maximum_header_recommended_ecutrho_Ry=max(r['recommended_ecutrho_Ry'] for r in pp) if complete else None,
      cutoff_note='Header minima are not solid-state material convergence. The Li semicore candidate is hard;review softer catalog alternatives/published tests before an approved timing benchmark. Do not promise127-atom GPU fit or runtime.',
      full_UPF_payloads_stored=0,full_UPF_hashes_verified=0,PP_approval=False,engine_protocol_approval=False,
      numerical_U_transfer_from_VASP_validated=False,physical_jobs_authorized=False,
      next_requirements=['fullUPF integrity/header/orbital checks and published generation/ghost-state/test provenance',
        'WSL2 actual binary/hash/build/MPI/CUDA/GPU/memory and disk audit',
        'explicit approval of this separateQE cohort and qualified pseudopotentials',
        'after approval:short32-atom timing+cutoff/SCF/mesh/magnetic/U benchmarks before any127-atom job']))
    parent=Structure.from_dict(json.loads((OUT/'structures/mp559240_parent32_unrelaxed.json').read_text()))
    meshes=[]
    for spacing in [.4,.3,.25]:
        # Explicit convention2pi/L;even replicated axes give exact folding.
        n=np.ceil(2*np.pi/np.array(parent.lattice.abc)/spacing).astype(int)
        n[:2]=2*np.ceil(n[:2]/2).astype(int);fold=n//np.array([2,2,1])
        meshes.append(dict(target_reciprocal_spacing_Ainv=spacing,parent_mesh_json=json.dumps(n.tolist()),
            supercell_mesh_json=json.dumps(fold.tolist()),convention='Gamma-centered;zero offset;2pi/L spacing;evena,b parent mesh before2x2x1 folding',
            proposal_only=True,selected=False,executed=False))
    pd.DataFrame(meshes).to_csv(OUT/'kpoint_convergence_candidates.csv',index=False)
    stages=[
      ('G00','none','User approval and independently verified alternative protocol/PPs','Exact QE7.6 binary/build/hash;WSL/GPU/memory;four UPF hashes/headers,ZVAL,projectors,generation/test provenance;explicit approval','No physical job while any gate unresolved'),
      ('G01','G00','32-atom short timing and SCF probe','Single parent seed/one reviewed candidate U,conservative PP-based cutoffs;GPU activity/SCF histories','Stop on SCF failure,memory pressure,invalid forces or unqualified GPU branch;estimate next job only from measurements'),
      ('G02','G01','Cutoff and SCF accuracy','ecutwfc and ecutrho varied sequentially with fixed structure/state/mesh;SCF thresholds tested separately','<=1meV/atom energy and0.001eV/A force changes;record relative magnetic energy precision;no conversion of VASP520eV into a validated QE cutoff'),
      ('G03','G02','Reciprocal mesh sensitivity','Even parent mesh dimensions along replicateda,b;fold exactly by2 for defect cell;no silent Gamma-only downgrade','Energy/force/relative-state thresholds;check same physical reciprocal sampling'),
      ('G04','G03','Four existing parent magnetic seeds','Same U/cell/PP/cutoffs,kmesh,smearing for four collinear seeds;no fixed net magnetization','Retain state/moment/occupation identity and competitive branches;do not prove ground state from four trials'),
      ('G05','G04','Bounded U sensitivity','PBE control plus Ueff3 and5eV proposals;full spin rescreen only if a state crossing is observed','Compare trends and within-U seed rankings;never rank absolute totals across U or differentPPs;projector dependence explicit'),
      ('G06','G05','Accepted parent relaxation','Selected coherent protocol;phase/basis/permutation and residual-stress tests','Max vector force<=0.005eV/A;stress proposal<=1kbar;stable electronic branch;rebuild defect mappings after cell change'),
      ('G07','G06','Independent IS vacancy5 relaxation','127-atom,31Li,neutral charge;best compatible parent seed and one unlocalized-hole starting state','SCF+ionic history,moments,occupation,Li occupancy and distortions;max vector force<=0.005eV/A'),
      ('G08','G07','Independent FS vacancy3 relaxation','Same accepted cell,PPs,U/cutoffs/kmesh/occupations;common atom identities;independent start','Same criteria;do not claim a path if only one endpoint is accepted or both collapse into one basin'),
      ('G09','G08','Bounded Mn-localization alternatives and basin return','At most two geometry-ranked Mn seeds per endpoint for the best parent seed;release initialization constraints;small perturbations if budget permits','Multiple indicators for any Mn/O hole assignment;no O-centered initialization without electronic evidence;no averaging across split states'),
      ('G10','G09','Electronic coherence and separate NEB review','Two stable compatible minima;common reference/protocol;periodicedge0;magnetic/polaron continuity','STOP before NEB,phonons,KMC,mobility or conductivity;separate review required')]
    pd.DataFrame([dict(stage_id=a,depends_on=b,purpose=c,required_inputs=d,acceptance_or_stop=e,
       status='not executed;future approval and upstream gates required',physical_job_started=False) for a,b,c,d,e in stages]).to_csv(OUT/'sequential_benchmark_plan.csv',index=False)
    # Same-element spin aliases let QE assign different starting polarizations
    # without changing chemistry or PP identities. All aliases need the sameU.
    seeds=pd.read_csv(OUT/'magnetic_seed_registry.csv');aliases=[]
    for r in seeds.itertuples():
        mag=json.loads(r.initial_moments_muB_json);struct={'parent32':'mp559240_parent32_unrelaxed','IS127':'vacancy5_IS127_unrelaxed','FS127':'vacancy3_FS127_unrelaxed'}[r.configuration]
        s=Structure.from_dict(json.loads((OUT/'structures'/f'{struct}.json').read_text()))
        for k,x in enumerate(s):
            label=x.specie.symbol
            if label=='Mn':label='Mn1' if mag[k]>0 else 'Mn2'
            aliases.append(dict(seed_id=r.seed_id,configuration=r.configuration,atom_index=k,element=x.specie.symbol,
               proposed_QE_type_label=label,starting_magnetization_absolute_muB=mag[k],
               starting_moment_scope='QE7.6 absolute moment convention for |value|>=1;initialization only',
               same_element_PP_hash_required=True,Hubbard_Mn3d_required=x.specie.symbol=='Mn',executed=False))
    pd.DataFrame(aliases).to_csv(OUT/'QE_magnetic_type_mapping.csv',index=False)
    # Required actual result tables are empty,not padded with synthetic runs.
    schemas={
      'per_run_convergence_manifest.csv':['run_id','protocol_id','configuration','status','SCF_converged','ionic_converged','SCF_iterations','ionic_steps','output_sha256'],
      'energy_force_summary.csv':['run_id','configuration','total_energy_eV','max_atomic_force_norm_eV_A','final_moments_muB_json','cell_verified','accepted'],
      'magnetic_polaron_state_comparison.csv':['run_id','seed_id','Ueff_eV','within_protocol_relative_energy_eV','final_Mn_moments_muB','occupation_evidence','charge_spin_density_evidence','hole_assignment','competitive','accepted'],
      'resource_usage.csv':['run_id','wall_seconds','CPU_core_hours','GPU_hours','peak_memory_bytes','SCF_iterations','ionic_steps','queue_wait_seconds','status']}
    for name,columns in schemas.items():pd.DataFrame(columns=columns).to_csv(OUT/name,index=False)
    print('Frozen preparation policy;QE candidates and spin aliases registered;no selected/approved physical protocol or synthetic results.')
if __name__=='__main__':main()
