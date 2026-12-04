"""Reconcile existing imaging metadata and cross-scale evidence; no PDE solve."""
import pandas as pd
from common import *
from candidates import SELECTED
environment()
A=OUT.parent/'22A_Dataset_Audit';B=OUT.parent/'22B_Physics_Feasibility';C=OUT.parent/'22C_RVE_Qualification'

def work():
    scans=pd.read_csv(A/'BIL_scan_inventory.csv');rows=[];registry=[]
    literature={
      'LMSO':dict(morphology='Liu2018 reports modified particles 20-50 nm; pristine/composite phase and coating differ',
          orientation='single-crystal parent known; no matched particle orientation map',grain_boundaries='no phase/SOC-matched boundary network or resistance',
          porosity='no local specimen-matched 3D porosity',tortuosity='not measured for selected LMSO specimen',
          CBD='experimental carbon/binder ratio reported; no spatial map',opportunity='phase/defect pilot; particle-size and coating context; weak current electrode-image linkage',
          references='10.1039/C8RA00624E;10.1107/S1600536812035040'),
      'LFP':dict(morphology='published finite-particle/channel-blocking evidence; local BIL LFP TEM/cell-CT catalogue leads',
          orientation='[010] channels supported by neutron density; no local phase-linked numerical orientation field',
          grain_boundaries='antisite blocking and finite channels matter; boundary transport not determined by grain labels',
          porosity='no acquired phase-resolved 3D LFP pore/CBD volume for this atomic cohort',tortuosity='unavailable; NLR NMC532 factor not transferred',
          CBD='carbon and binder affect contacts; coating topology unmeasured locally',
          opportunity='strongest literature foundation for an anisotropic/phase-separating particle study after separate parameter qualification',
          references='10.1038/nmat2251;10.1021/nl1023595;10.1021/nn204177u;10.1039/D6DD00321D'),
      'LCO':dict(morphology='BIL cell CT/XRD-CT and one LCO electrode XANES-CT lead; Uxa2023 compares single crystals with about 70 nm grains',
          orientation='independent ab/c tracer evidence; no registered local orientation/phase mask',
          grain_boundaries='Uxa2023 finds no dominant grain-boundary enhancement in its tested polycrystal; not a universal boundary law',
          porosity='LCO/LCBO all-solid-state catalogue specimen differs from the liquid-composite NLR geometry',
          tortuosity='phase-specific conductive geometry not yet quantified or representative',
          CBD='solid-electrolyte contact and electronic network require separate segmentation',
          opportunity='strongest direct orientation/tracer contrast; useful tomography leads after specimen and transport-phase verification',
          references='10.1021/acs.chemmater.3c00359;10.1021/acsaem.2c02175;10.1039/D6DD00321D'),
      'NFP_O':dict(morphology='Zhu2013 carbon-coated roughly 80 nm particles from an LFP-derived FePO4 precursor',
          orientation='one-dimensional olivine channels; no local orientation map',
          grain_boundaries='no matched boundary diffusivity; antisites and olivine/maricite ordering must be tracked',
          porosity='no local specimen-matched 3D pore network',tortuosity='not established for the studied sample',
          CBD='published coated-particle/electrode comparison; no 3D coating/contact map',
          opportunity='controlled Li/Na comparison from a common precursor, with phase and contact resistance kept explicit',
          references='10.1039/C2NR32758A;10.1039/C1EE01782A;10.1039/C5TA09418F'),
      'NVP':dict(morphology='Yang2022 porous composite particles 30-100 nm; microscopy and pore/carbon characterization published',
          orientation='3D NASICON network; average R-3c not a complete Na-ordering state; no local orientation field',
          grain_boundaries='no directly matched boundary structure/resistance or rate network',
          porosity='BET/pore information in paper is not an electrode 3D pore-volume mask',
          tortuosity='not measured/registered locally for NVP',CBD='published porous carbon-network comparison; no local 3D CBD/AM/pore segmentation',
          opportunity='strongest Na process/morphology/GITT comparison; acquire matched structures and images before quantitative coupling',
          references='10.3390/polym14010149;10.1039/D1TA09249A;10.1039/C5CP05323D')}
    for cid in SELECTED:
        q=scans[scans.chemistry.eq('LFP' if cid=='LFP' else 'LCO' if cid=='LCO' else '__none__')]
        for r in q.itertuples():
            registry.append(dict(candidate_id=cid,scanID=r.scanID,sampleID=r.sampleID,chemistry=r.chemistry,
                scanType=r.scanType,scanModality=r.scanModality,description=r.sampleDescription,
                metadata_source=str((A/'BIL_scan_inventory.csv').relative_to(ROOT)),
                source_citations=r.citations,source_DOI_links=r.zenodoLinks,
                local_volume_acquired_for_CP22K=False,exact_atomistic_sample_link=False,
                pore_or_orientation_resolution_verified=False,new_transport_label=False))
        notes=literature[cid]
        rows.append(dict(candidate_id=cid,local_catalogue_scans=len(q),distinct_catalogue_sample_IDs=q.sampleID.nunique(),
            electrode_scale_catalogue_scans=int(q.scanType.eq('ELECTRODE').sum()),
            local_catalogue_modalities=';'.join(sorted(q.scanModality.unique())),
            source_is_catalogue_not_acquired_volume=True,**notes,
            exact_atomic_particle_electrode_transport_tuple=False,representative_effective_cathode_transport_qualified=False))
    pd.DataFrame(rows).to_csv(OUT/'microstructure_integration_by_material.csv',index=False)
    pd.DataFrame(registry).to_csv(OUT/'selected_material_imaging_catalogue_leads.csv',index=False)
    generic=scans[scans.chemistry.eq('Na-ion')]
    generic[['scanID','sampleID','sampleName','scanModality','sampleDescription']].assign(
        cathode_chemistry_identified=False,assigned_to_NFP_or_NVP=False).to_csv(OUT/'unassigned_Na_cell_imaging_leads.csv',index=False)
    gates=pd.read_csv(C/'RVE_acceptance_gates.csv');gates.to_csv(OUT/'preserved_RVE_gate_context.csv',index=False)
    summary=js(C/'scientific_summary.json');orientation=js(B/'orientation_feasibility.json')
    dump('microstructure_readiness_decision.json',dict(
        inherited_RVE_decision=summary['decision'],representative_whole_electrode_coefficient=False,
        new_RVE_solvers_executed=0,new_FVM_or_PFM_jobs=0,new_image_volume_downloads=0,
        current_NLR_chemistry='NMC532; method analogue only, outside the selected five',
        exact_new_atomic_particle_electrode_tuples=0,source_native_voxel_um=.398,
        historical_source_extent_um=summary['source_extent_um'],nominal_coating_um=summary['nominal_coating_thickness_um'],
        historical_gate_failures=[r['gate'] for r in summary['gate_results'] if not r['passed']],
        numerical_orientation_indexing_status=orientation['status'],
        selected_material_literature_opportunities=['LFP anisotropy/phase separation','LCO tracer orientation plus imaging leads','NVP porous carbon/GITT pairing'],
        salt_pore_and_solid_lattice_diffusivities_interchangeable=False,
        multiplying_NLR_pore_factor_by_unrelated_cathode_hop_barrier_allowed=False,
        collection_required='specimen identity, phase/SOC/temperature, oriented solid microstructure, segmented pore/electrolyte/CBD phases, interface/contact evidence and RVE qualification'))
    quantities=[
      ('individual_DFT_path','eV per event','independent endpoints, defined charge/defect/magnetic branch and converged common saddle','reported Em or profile range cannot automatically become forward/reverse rates'),
      ('elementary_rate','1/s','directional free-energy barrier and prefactor at stated temperature','must satisfy detailed balance with endpoint thermodynamics'),
      ('tracer_diffusion_tensor','m2/s','connected kinetic network, occupancies, correlations and time-scale limit','not a single hop divided by an arbitrary time'),
      ('collective_charge_diffusion_and_conductivity','m2/s and S/m','collective correlations, mobile-carrier convention, number density and charge','tracer/chemical/collective diffusion are distinct'),
      ('chemical_particle_transport','m2/s or mobility tensor','phase free energy, electron/ion coupling, defects and oriented geometry','GITT/EIS apparent D is method and SOC dependent'),
      ('pore_phase_transport_factor','dimensionless','segmented pore/electrolyte volume, physical boundary conditions and RVE checks','CP22C remains NO-GO for representative whole-coating use'),
      ('phase_field_particle_model','explicit model units','free-energy landscape, gradient/elastic coefficients, kinetic mobility and surface reactions','future formulation only; no fitted parameters or PFM simulation here')]
    pd.DataFrame([dict(quantity=x,units=y,required_inputs=z,transfer_limit=w) for x,y,z,w in quantities]).to_csv(OUT/'multiscale_quantity_and_input_contract.csv',index=False)

OUTPUTS=['microstructure_integration_by_material.csv','selected_material_imaging_catalogue_leads.csv',
 'unassigned_Na_cell_imaging_leads.csv','preserved_RVE_gate_context.csv','microstructure_readiness_decision.json',
 'multiscale_quantity_and_input_contract.csv']
INPUTS=[A/'BIL_scan_inventory.csv',C/'RVE_acceptance_gates.csv',C/'scientific_summary.json',B/'orientation_feasibility.json',
 OUT/'literature_evidence_registry.csv',Path(__file__),OUT/'common.py']
if __name__=='__main__':stage('05_microstructure_linkage_audit',INPUTS,OUTPUTS,work,force='--force' in sys.argv)
