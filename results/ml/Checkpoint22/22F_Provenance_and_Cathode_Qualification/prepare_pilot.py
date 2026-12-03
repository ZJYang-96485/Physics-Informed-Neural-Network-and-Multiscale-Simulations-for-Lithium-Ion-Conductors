"""Read-only scientific preparation of one reference using CP17–18/22E.

This produces specifications, not run-ready VASP inputs, force calculations,
synthetic spectra, rates, or transport labels. No simulation module is executed.
"""
import sys,json,zipfile,io,hashlib
import numpy as np
import pandas as pd
from ase.io import read
from preservation import ROOT,OUT,E,sha,dump
sys.dont_write_bytecode=True
B=OUT.parent/'22B_Physics_Feasibility'

def main():
    source=pd.read_csv(B/'atomic_source_path_audit.csv')
    archive=Path('/tmp/checkpoint17_nebDFT2k.zip')
    expected='b7a99d89337902e9e1da319f57547170fdb132bf15bf6ffef03a0140e2207d7f'
    checks=[]
    if archive.exists():
        assert sha(archive)==expected
        with zipfile.ZipFile(archive) as z:
            for r in source.itertuples():
                payload=z.read(r.source_member);assert hashlib.sha256(payload).hexdigest()==r.source_member_sha256
                images=read(io.StringIO(payload.decode()),index=':',format='extxyz')
                assert len(images)==5 and all(len(x)==127 for x in images)
                assert all(x.get_chemical_symbols()==images[0].get_chemical_symbols() and x.pbc.all() for x in images)
                e=np.array([x.get_potential_energy() for x in images]);assert abs(np.ptp(e)-r.recomputed_profile_range_eV)<1e-10
                checks.append(dict(edge_id=r.edge_id,archive_sha256=expected,member_sha256=r.source_member_sha256,
                   images=len(images),atoms=len(images[0]),Li_count=images[0].get_chemical_symbols().count('Li'),
                   species_order_verified=True,PBC_verified=True,raw_profile_range_eV=float(np.ptp(e)),
                   stable_basin_certified=False,verified_saddle=False))
    else:
        raise FileNotFoundError('Existing cached DFT archive absent;do not download automatically')
    pd.DataFrame(checks).to_csv(OUT/'pilot_existing_reference_verification.csv',index=False)
    queue=pd.read_csv(E/'minimum_mobility_calculation_queue.csv').set_index('calculation_id')
    # Nine stages map onto the existing14-step queue rather than replacing it.
    stages=[
     ('F01','22E_scope','none','Confirm Pmn21 parent and basis','CP18 parent JSON/mp-559240;Sato2012 reconstructed CIF;basis audit;experimental DOI10.1107/S1600536812035040',
      'Pristine32-atom MP basis;experimental16-atom basis;document 2x2x1 of MP, not XRD cell',
      'Full species/permutation and basis reviewed;phase/SOC stability scope declared;scaled prototype match not numerical identity',
      '32-atom electronic/convergence benchmark;no fixed resource time available'),
     ('F02','22E_electronic','F01','Qualify electronic and defect cohort','PAW titles/version/hash;VASP version;XC/U decision;k mesh;cutoff;electron count;four CP18 seed classes;candidate hole-localization seeds',
      'Protocol JSON;INCAR/KPOINTS identities;convergence curves;energies/moments/charges and localization audit',
      'Coherent common protocol;no unexplained state switches;magnetic/occupation variants examined;actual U and k mesh chosen from benchmark, not invented',
      'Four existing32-atom magnetic seed classes are starting trials;SCF timing benchmark required'),
     ('F03','22E_vacancies','F02','Define nominal vacancy and electronic substates','Accepted parent cohort;native vacancy5(IS) and3(FS) for Li3->5;all31Li mappings;neutral-Li-removal electron accounting',
      '127-atom Li31Mn16Si16O64 configuration registry;charge/spin/polaron state IDs',
      '1/32 nominal vacancy explicitly distinct from measured SOC;one formal oxidation hole not assumed to be localized Mn3+;state splitting recorded',
      'At least IS/FS candidates plus alternate electronic minima as discovered;no guessed job count'),
     ('F04','22E_endpoints','F03','Prepare stable initial and final basins independently','Archived3->5 endpoints as diagnostic initializers only;accepted cell and state mapping;source forces retained as diagnostics',
      'Independent CONTCAR/OUTCAR/vasprun;SCF and ionic histories;energies;forces;magnetic and polaron identities',
      'CP18 force target0.005 eV/Angstrom;finite perturbation return and later Hessian stability;identical defect count and coherent electronic branch;no coupled NEB endpoint relaxation used as sole proof',
      'Two independent127-atom relaxations minimum;extra basins may expand'),
     ('F05','22E_edges;22E_neb','F04','One directional migration reference','Rebuilt unwrapped endpoints;explicit native3->5 and image(0,0,0);ordered atoms/common cell;interpolation overlap check;original NEB settings must be specified',
      'Per-image structures/energies/forces;optimizer/tangent/spring/climbing settings;all iterations;converged saddle candidate',
      'Final CI force target0.005 eV/Angstrom;barrier change<=0.01 eV on image/mesh/cutoff sensitivity;validate moving mode and electronic branch;image count chosen by convergence, not copied as proof',
      'Existing reference five sampled images is an initializer;NEB iterations/wall time unknown'),
     ('F06','22E_neb','F05','Verify forward/reverse energetics','Same accepted IS/FS energies and a common saddle;reverse route/relaxation check if distinct pathway arises',
      'Forward/reverse barriers;endpoint energy difference;path identity and uncertainty record',
      'Eforward-Ereverse=EFS-EIS within numerical budget;no independent zeroing or averaged mismatched saddles',
      'Reverse verification may require additional NEB if basin/path/state ambiguity remains'),
     ('F07','22E_modes','F06','Minimum and saddle spectra','IS,FS and first-order saddle of the same127-atom cohort;unreduced full Hessians;mass and translations convention;0.01 and0.02 Angstrom displacements',
      'Displaced input registry;forces/SCF logs;mass-weighted Hessians;frequency/eigenvector/unit records;step-convergence diagnostics',
      'Unconstrained IS/FS:378 stable+3 translations;saddle377 stable+1 reaction-unstable+3 translations;small imaginary modes assessed numerically, not silently discarded;test0.03 Angstrom if needed',
      'IS+TS=3048 two-size force evaluations;IS+FS+TS=4572 unless endpoint spectrum equivalence independently approved'),
     ('F08','22E_prefactor;22E_balance','F07','Physical prefactors and detailed balance','Compatible IS/FS/TS spectra;common energy zero;explicit classical Vineyard OR harmonic free-energy TST convention',
      'Directional prefactors or free energies;T-dependent rate specification;cycle-compatible state definitions;uncertainty budget',
      'No guessed10^13/s;no vibrational double counting;forward/reverse ratio agrees with equilibrium state free energies and degeneracy convention',
      'Only analysis after accepted electronic/force inputs;no physical prefactors calculated in CP22F'),
     ('F09','22E_closure;22E_rates','F08','Assess network suitability before KMC','One qualified edge plus full geometric state graph;four missing4.5-Angstrom orbits;kinetic/state splitting and finite-cell/truncation requirements',
      'Edge admission decision;remaining mechanism queue;future network completeness assessment',
      'One edge is insufficient for bulk conductivity;zero current accepted rates;do not activate queue steps12-14 before closure and transport-quantity checks',
      'Full six-orbit campaign not authorized;geometry alone cannot approve equivalent spectra/rates')]
    rows=[]
    for sid,qids,deps,purpose,inputs,outputs,accept,resource in stages:
        modules=';'.join(queue.loc[q,'reused_module'] for q in qids.split(';'))
        rows.append(dict(stage_id=sid,existing_queue_ids=qids,depends_on=deps,purpose=purpose,
            required_inputs=inputs,expected_outputs=outputs,acceptance_tests=accept,resource_basis=resource,
            reused_modules=modules,proposed_endpoint_force_tolerance_eV_A=.005,
            proposed_final_CI_force_tolerance_eV_A=.005,proposed_barrier_convergence_eV=.01,
            launch_ready=False,calculation_executed=False,hardware_hours=None))
    pd.DataFrame(rows).to_csv(OUT/'Li2MnSiO4_first_pilot_calculation_manifest.csv',index=False)
    allorbits=pd.read_csv(B/'atomic_orbit_requirements.csv')
    selected=allorbits[allorbits.material_id.eq('mp-559240')&allorbits.cutoff_A.eq(4.5)].copy()
    selected['use']='existing geometric candidate only;re-enumerate after accepted relaxation'
    selected.to_csv(OUT/'pilot_six_orbit_evidence_index.csv',index=False)
    # Point to original files instead of duplicating input structures or old manifests.
    files=[
      ('MP_parent','results/ml/checkpoint18_parent_structures.json','/mp-559240','32-atom MP parent;not independently relaxed in the new cohort'),
      ('experimental_CIF','results/ml/checkpoint18_sources/Sato2012_table_reconstruction.cif','all','16-atom expanded experimental coordinates;table reconstruction not original CIF download'),
      ('basis_mapping','results/ml/checkpoint18_pilot_crystallographic_basis_audit.csv','material_id=mp-559240','affine/scaled phase match only;preserve integer basis/permutation'),
      ('magnetic_seeds','results/ml/checkpoint18_proposed_magnetic_initializations.csv','material_id=mp-559240','four starting seed classes;not experimental ground-state certificate'),
      ('old_calculation_manifest','results/ml/checkpoint18_calculation_manifest.csv','material_id=mp-559240','reuse protocol and proposed tighter tolerance;do not overwrite'),
      ('existing14step_queue',str((E/'minimum_mobility_calculation_queue.csv').relative_to(ROOT)),'all','later network stages remain blocked')]
    index=[]
    for kind,path,pointer,note in files:
        p=ROOT/path;assert p.exists()
        index.append(dict(input_kind=kind,path=path,record_pointer=pointer,sha256=sha(p),qualification_limit=note))
    index.append(dict(input_kind='original_DFT_archive',path=str(archive),record_pointer='two listed members only',sha256=expected,
      qualification_limit='temporary cache must be preserved/reacquired by exact original provenance before future reproduction;no new copy created'))
    pd.DataFrame(index).to_csv(OUT/'pilot_input_manifest.csv',index=False)
    missing=[
      ('pilot','F01','Exact defect/SOC phase stability','Parent synthesis does not demonstrate Li1.9375 phase under intended electrochemical conditions','phase/thermodynamic review'),
      ('pilot','F02','Licensed PAW identity/version;VASP release;XC/+U;cutoff;k mesh;SCF accuracy','Unspecified;no run-ready INCAR or inferred numerical U','protocol benchmark'),
      ('pilot','F02','Pmn21 magnetic/occupation/polaron branch','P21/n MAGNDATA1.78 must not be transferred to this polymorph','four existing seeds plus localization/state review'),
      ('pilot','F03','Charge compensation and NELECT','Neutral Li removal gives a formal oxidation hole;PAW valence and actual localization must be established','electron accounting and charge/spin diagnostics'),
      ('pilot','F04','Independent stable endpoint basins','Archived endpoint Cartesian forces0.0756-0.0971 eV/Angstrom exceed proposed0.005','independent relaxations and stable-mode checks'),
      ('pilot','F05','Converged directional saddle and NEB protocol','Sampled maximum not verified TS;optimizer/spring/tangent/climbing history needed','future NEB after endpoint approval'),
      ('pilot','F07','Compatible IS/FS/TS full spectra','No accepted spectra;endpoint-spectrum reuse unapproved','two-size finite differences and numerical mode audit'),
      ('pilot','F09','Missing mechanisms and globally coherent rates','Four geometric orbits missing;exact reference winding rank0;no accepted rates','complete state/path network and finite-cell/truncation checks'),
      ('external','all93','Original record-linked input/edge/convergence bundle','Source-wide metadata recovered;original run files not linked','unsent author-request draft'),
      ('external','all11','Training-parent independence','Approximate relationships10;unresolved1;none cleared','source parent/cell/defect/path evidence'),
      ('cathode','eight leads','Exact experimental CIF,ordered source and role/SOC mapping','No exact source-phase cathode match','targeted accessible CIF/original ICSD citation')]
    micro=pd.read_csv(E/'microstructure_linkage_readiness_registry.csv')
    micro['CP22F_status']='NO-GO;no new exact specimen/atomic correspondence'
    micro['artificial_join_allowed']=False
    micro.to_csv(OUT/'microstructure_linkage_readiness_registry.csv',index=False)
    for req in ['exact phase/composition','specimen-level particle geometry','crystallographic orientation','grain boundary properties','matched SOC and temperature','matched atomic and particle transport quantities']:
        missing.append(('microstructure','linkage',req,'Unmatched FP-DeErr/Li2MnSiO4 versus NLR NMC532 or NMC811;RVE qualification remains separate','matched specimen/phase dataset and accepted atomic transport'))
    pd.DataFrame(missing,columns=['workstream','stage_or_population','missing_input','current_evidence','next_resolution']).to_csv(OUT/'updated_missing_input_registry.csv',index=False)
    dump('pilot_readiness_summary.json',dict(candidate='Pmn21 Li2MnSiO4/mp-559240',phase_parent_atoms=32,
      experimental_basis_atoms=16,reference_atoms=127,formula='Li31Mn16Si16O64',modeled_Li=31,
      nominal_vacancy_fraction=1/32,experimental_SOC=None,NEB_launch_ready=False,accepted_rates=0,
      archived_paths_verified=len(checks),archived_images=10,missing_4p5A_orbits=int(selected.exact_archived_directed_event_references.eq(0).sum()),
      full_Cartesian_DOF=381,force_evaluations_per_Hessian_per_displacement=762,
      force_evaluations_per_Hessian_two_displacements=1524,IS_TS_two_size_evaluations=3048,
      IS_FS_TS_two_size_evaluations=4572,endpoint_spectrum_reuse_approved=False,
      stable_minimum_modes=378,TS_stable_modes=377,translation_modes=3,TS_unstable_modes=1,
      hardware_hours=None,physical_jobs_launched=0,highest_value_next='32-atom coherent electronic/magnetic benchmark, then independent127-atom vacancy IS/FS relaxation;no NEB before those gates'))
    print('Prepared nine-stage reference manifest mapped to existing14-step queue;no jobs launched.')

from pathlib import Path
if __name__=='__main__':main()
