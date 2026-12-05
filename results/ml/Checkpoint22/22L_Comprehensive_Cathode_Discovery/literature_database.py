"""Verified DOI evidence and explicitly typed published observations."""
import html,re
import pandas as pd
from common import *
from literature_curations import NEW
from discovery import DEFINITIONS
from portfolio import BASE
environment()
def plain(s):return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',str(s)))).strip()
def work():
    old=pd.read_csv(K/'literature_evidence_registry.csv');records=[]
    for r in old.to_dict('records'):
        records.append(dict(reference_id=r['reference_id'],candidate_ids=r['candidate_ids'],doi=r['doi'],original_research=bool(r['original_research']),
            investigation_categories='inherited CP22K material/data evidence',evidence_access=r['evidence_access'],evidence_note=r['evidence_note'],source_limit=r['source_limit'],
            primary_url=r['primary_url'],evidence_origin='preserved CP22K primary-source investigation; metadata independently rechecked'))
    for rid,cids,doi,category,access,note,limit in NEW:
        records.append(dict(reference_id=rid,candidate_ids=cids,doi=doi,original_research=True,investigation_categories=category,
            evidence_access=access,evidence_note=note,source_limit=limit,primary_url='https://doi.org/'+doi,
            evidence_origin='CP22L primary-source investigation'))
    bibliography=[]
    for r in records:
        doi=r['doi'].lower();m=js(OUT/'literature/metadata'/(doi.replace('/','__')+'.json'))
        assert m['status']=='verified' and m['doi_registered'].lower()==doi
        authors='; '.join((a.get('given','')+' '+a.get('family','')).strip() for a in m.get('authors',[]))
        dates=m.get('published_print') or m.get('issued') or m.get('published_online')
        year=dates['date-parts'][0][0]
        r.update(doi=doi,title=plain(m['title'][0]),authors=authors,journal=plain(m['journal'][0]),publication_year=year,
            DOI_metadata_verified=True,metadata_source_url=m['metadata_source_url'],metadata_retrieved_UTC=m['retrieved_UTC'],
            metadata_verification_does_not_mean_fulltext_access=True,fulltext_copied=False,new_training_label=False)
        bibliography.append(r)
    refs=pd.DataFrame(bibliography);assert refs.doi.is_unique
    refs.to_csv(OUT/'literature_evidence_database.csv',index=False)
    bib=[]
    for r in bibliography:
        bib.append('@article{'+r['reference_id']+',\n  title={'+r['title']+'},\n  author={'+r['authors'].replace('; ',' and ')+'},\n  journal={'+r['journal']+'},\n  year={'+str(r['publication_year'])+'},\n  doi={'+r['doi']+'}\n}')
    (OUT/'literature_references.bib').write_text('\n\n'.join(bib)+'\n')
    lookup=refs.set_index('reference_id');definitions={cid:(formula,phase) for cid,formula,_,_,_,phase in DEFINITIONS}
    extracted=[]
    def add(cid,rid,category,quantity,low,high,units,method,conditions,locator,temp=None,unc=None,interpretation='',relation='reported value/range'):
        ref=lookup.loc[rid];formula,phase=definitions[cid]
        extracted.append(dict(evidence_id=f'LIT{len(extracted)+1:03d}',candidate_id=cid,formula=formula,polymorph_or_phase=phase,
            reference_id=rid,paper_title=ref.title,authors=ref.authors,journal=ref.journal,publication_year=int(ref.publication_year),doi=ref.doi,
            source_url=ref.primary_url,category=category,quantity=quantity,value_low=low,value_high=high,original_units=units,
            temperature_K=temp,reported_uncertainty=unc,relation=relation,method=method,conditions=conditions,source_locator=locator,
            interpretation=interpretation,exact_local_structure_and_path_match=False,independent_validation_ready=False,new_training_eligible=False))
    # Preserve all eight earlier numeric observations with their original conditions.
    inherited=pd.read_csv(K/'experimental_transport_evidence.csv')
    for r in inherited.itertuples():
        add(r.candidate_id,r.reference_id,'experimental_diffusion' if r.units=='cm2/s' else 'experimental_activation_energy',r.quantity,
            r.value_low,r.value_high,r.units,r.quantity,str(r.conditions)+'; '+str(r.temperature_evidence),r.source_locator,
            temp=float(r.temperature_K) if pd.notna(r.temperature_K) else None,
            interpretation='Inherited typed CP22K observation; never a cathode conductivity or new ML target.')
    add('LMP','Sugiyama2020LMP','experimental_diffusion','local muon jump-model self-diffusion',1.4e-10,1.4e-10,'cm2/s','mu+/-SR',
        'LiMnPO4; local jump-model assumption; composition/specimen not matched to source endpoints','abstract',300,3e-11)
    add('LMP','Sugiyama2020LMP','experimental_activation_energy','thermal activation energy of jump-model diffusion',.19,.19,'eV','mu+/-SR temperature analysis',
        'Fitted thermal transport activation; not an elementary zero-K barrier','abstract',None,.03)
    add('LNMO','Amin2017LNMO','experimental_ionic_conductivity','approximate ionic conductivity',1e-9,1e-9,'S/cm','ion/electron blocking cells',
        'additive-free sintered ordered/disordered pellets; varied SOC and temperature; exact point temperature unresolved in abstract','abstract',
        interpretation='Approximate abstract value; no full composition/temperature-resolved series extracted.',relation='approximately')
    add('LNMO','Amin2017LNMO','experimental_diffusion','reported ionic diffusivity',5e-9,5e-9,'cm2/s','blocking-cell transport analysis',
        'ordered/disordered pellets; thermodynamic-factor and point conditions require full text','abstract',
        interpretation='Do not relabel as tracer or GITT diffusivity.',relation='approximately')
    add('LNMO','Amin2017LNMO','experimental_activation_energy','ionic conductivity activation energy',.70,.70,'eV','temperature-dependent blocking-cell analysis',
        'ordered/disordered sintered pellets; full temperature window not extracted','abstract',unc=.2)
    add('LNMO','Amin2017LNMO','experimental_activation_energy','ionic diffusivity activation energy',.74,.74,'eV','temperature-dependent blocking-cell analysis',
        'ordered/disordered sintered pellets; full temperature window not extracted','abstract',unc=.2)
    for cid,kind,value,error in [('LMP','pristine',1.19e-8,.05e-8),('LMP','antisite',8.76e-8,.16e-8),('LFP','pristine',3.87e-8,.19e-8),('LFP','antisite',2.01e-7,.08e-7)]:
        add(cid,'Flack2022','MD_enhanced_sampling_diagnostic','shooter-assisted self-diffusion estimate',value,value,'cm2/s','classical MD with momentum redistribution',
            f'{kind}; NPT host thermostat 700 K; mobile-ion shooting perturbs dynamics; 1120 atoms, at least 0.8 ns, 0.2 fs step','section 3.2 and Figure 6/7; methods section 2',700,error,
            'Enhanced-sampling result; not unbiased equilibrium MD or a room-temperature transport target.')
    add('NTMO','Quinzeni2022','MD_extrapolated_diffusion','published room-temperature extrapolated Na diffusivity',1e-12,1e-9,'cm2/s','rigid-ion DL_POLY MD and published Arrhenius extrapolation',
        'range over undoped/Cu substituted compositions and Na1 occupations; simulations 300-1000 K; exact room-temperature K unspecified','MD results around Figure 12',
        interpretation='The interval pools distinct models; not one specimen or an uncertainty interval.')
    add('NTMO','Quinzeni2022','MD_activation_energy','approximate pure-model Arrhenius activation',.3,.3,'eV','published MD Arrhenius analysis',
        'undoped tunnel structure with differing Na-site occupation; simulation range 300-1000 K','discussion of Figure 12',
        interpretation='Transport activation from finite-T model; not an elementary DFT hop.',relation='approximately')
    add('NTMO','Quinzeni2022','microstructure','NMO coherent crystallite size',115,115,'nm','Rietveld refinement',
        'as-prepared undoped sample; coherent crystallite size differs from particle size','Table 2',unc=1)
    add('NTMO','Quinzeni2022','microstructure','Cu-substituted coherent crystallite size',99,99,'nm','Rietveld refinement',
        'Na0.44Mn0.9Cu0.1O2; as-prepared sample','Table 2',unc=1)
    add('NTMO','Quinzeni2022','microstructure','cycled Cu-substituted coherent crystallite size',67,67,'nm','Rietveld refinement',
        'NMCO-post; phase fractions also change, not a simple isolated size intervention','Table 2',unc=2)
    add('NTMO','Chakrabarty2024','electrochemical_performance','capacity retention lower bound',75,None,'%','galvanostatic cycling',
        'over 400 cycles at 0.5C and 1C; source defines 1C=120 mA h g-1; specimen not matched to local atomistic data','abstract',relation='greater than')
    add('LMP','LMPMorphology2016','microstructure','lateral nanocrystal size reduction',5,10,'%','LiPF6 etching and morphology analysis',
        'relative reduction after treatment; surface chemistry also changes','abstract/results',interpretation='Range is not measurement uncertainty.')
    for temp,phase in [(400,'Pmn21'),(700,'P21/n'),(900,'Pmnb')]:
        add('LFSO','Hanzel2011','processing','quench preparation temperature',temp,temp,'degree C','hydrothermal preparation/thermal quench; NMR/Mossbauer',
            f'phase assigned as {phase}; preparation temperature is not transport measurement temperature','abstract')
    obs=pd.DataFrame(extracted);obs.to_csv(OUT/'literature_extracted_observations.csv',index=False)
    context=pd.read_csv(K/'published_computational_transport_context.csv')
    context=context.merge(refs[['reference_id','title','authors','journal','publication_year','primary_url']],on='reference_id',validate='many_to_one')
    context.to_csv(OUT/'literature_published_computational_context.csv',index=False)
    # Per-publication methods expose unavailable fields instead of inferred defaults.
    methods=[]
    def method(cid,rid,kind,**kwargs):
        methods.append(dict(candidate_ids=cid,reference_id=rid,doi=lookup.loc[rid,'doi'],method_class=kind,
            XC=None,Hubbard_U_eV=None,pseudopotentials=None,cutoff_eV=None,kpoints=None,electronic_convergence_eV=None,force_convergence_eV_A=None,
            atom_count=None,supercell=None,potential=None,timestep_fs=None,production_ps=None,temperature_range_K=None,
            initial_final_coordinates_recovered=False,actual_saddle_coordinates_recovered=False,local_path_match_verified=False,
            **kwargs))
    # Dictionaries are updated explicitly so unspecified fields stay genuinely missing.
    base=dict(candidate_ids='LNMO',reference_id='LNMODefects2023',doi=lookup.loc['LNMODefects2023','doi'],method_class='spin-polarized DFT/cNEB',
        XC='PBEsol+U; HSE06 electronic comparison',Hubbard_U_eV='Mn3d=3.9; Ni3d=6.0',pseudopotentials='VASP PBE_5.4 Li_sv/Mn_pv/Ni_pv/O',
        cutoff_eV=550,kpoints='bulk3x3x3; defect448-atom Gamma-only',electronic_convergence_eV=1e-5,force_convergence_eV_A=.01,
        atom_count=448,supercell='2x2x2 from56-atom ordered primitive cell',potential=None,timestep_fs=None,production_ps=None,temperature_range_K=None,
        initial_final_coordinates_recovered=False,actual_saddle_coordinates_recovered=False,local_path_match_verified=False,
        source_locator='Computational details; defect methods',limitation='Phase/electronic treatment and charge branches differ from nonspin PBE LiTraj ranges; no local path correspondence.')
    methods.append(base)
    methods.append(dict(candidate_ids='NTMO',reference_id='Quinzeni2022',doi=lookup.loc['Quinzeni2022','doi'],method_class='classical rigid-ion MD',
        atom_count=6200,supercell='5x2x10',potential='published rigid-ion parameters Table S1; GULP preparation; DL_POLY Classic',
        timestep_fs=.5,production_ps=500,temperature_range_K='300-1000',equilibration='NPT>=400ps then NVT250ps',
        source_locator='Computational methods',initial_final_coordinates_recovered=False,actual_saddle_coordinates_recovered=False,local_path_match_verified=False,
        limitation='Na1 occupancies60/71/90%; Cu ionic/electronic compensation distinct; not a single-NEB-path protocol.'))
    methods.append(dict(candidate_ids='LFP;LMP',reference_id='Flack2022',doi=lookup.loc['Flack2022','doi'],method_class='enhanced-sampling classical MD',
        atom_count=1120,supercell='2x4x5',potential='Buckingham shell model from Fisher et al.; CP2K',timestep_fs=.2,production_ps=800,
        temperature_range_K='host thermostat700; modified mobile-ion momenta',source_locator='Methods section2 and Results3',
        initial_final_coordinates_recovered=False,actual_saddle_coordinates_recovered=False,local_path_match_verified=False,
        limitation='At least0.8ns reported; shooting changes dynamical sampling. Exact defect fraction and supplementary run details not uniformly recovered.'))
    for cid,rid,kind in [('LFSF','Chung2012','DFT thermodynamics'),('LFPOF','Song2025LFPOF','DFT plus MD'),('NTMO','Chakrabarty2024','DFT plus electrochemistry'),('LFP','Yang2011AIMD','spin-polarized GGA+U AIMD')]:
        method(cid,rid,kind,source_locator='accessible abstract/indexed methods',limitation='Unrecovered computational fields left missing; no assumed VASP defaults or invented structures.')
    pd.DataFrame(methods).to_csv(OUT/'literature_computational_protocols.csv',index=False)
    coverage=[]
    for cid,formula,*_ in DEFINITIONS:
        matched=refs[refs.candidate_ids.fillna('').str.split(';').map(lambda ids:cid in ids)]
        for cat in ['DFT/NEB','MD','experiment','microstructure']:
            explicit=matched[matched.investigation_categories.str.contains(cat,regex=False)]
            coverage.append(dict(candidate_id=cid,category=cat,explicit_new_primary_papers=len(explicit),
                inherited_22K_primary_papers=int((matched.evidence_origin.str.startswith('preserved')&matched.original_research).sum()),
                reference_ids=';'.join(explicit.reference_id),status='primary evidence identified' if len(explicit) else 'inherited evidence or unresolved new search; no claim of complete category coverage',
                original_atomic_files_recovered=0))
    pd.DataFrame(coverage).to_csv(OUT/'literature_coverage_by_material.csv',index=False)
    missing=[]
    for cid in BASE:
        for kind,fields in [('DFT/NEB','exact parent/defect, endpoints, image offsets, charge/magnetism, XC/U, PP, cutoff/kpoints, convergence and barrier convention'),
                            ('MD','potential, temperature-dependent ensemble, system size, trajectory duration, defect population and sampling bias'),
                            ('experiment','quantity definition, temperature/SOC, uncertainty, specimen geometry, contacts, rate/cycle protocol'),
                            ('microstructure','specimen-matched 3D phases, grain orientation/boundaries, porosity/CBD/cracking and RVE')]:
            missing.append(dict(candidate_id=cid,category=kind,required_evidence=fields,
                complete_local_multiscale_tuple=False,action='retain missing fields; recover original files/conditions before qualification',
                accessible_fulltext_or_SI='Per-paper evidence_access/source_limit; indexed extracts do not establish a downloaded SI.'))
    pd.DataFrame(missing).to_csv(OUT/'literature_extraction_gaps.csv',index=False)
    dump('literature_research_summary.json',dict(total_references=len(refs),primary_references=int(refs.original_research.sum()),
        new_primary_references=len(NEW),verified_DOI_metadata=int(refs.DOI_metadata_verified.sum()),typed_numeric_observations=len(obs),
        extracted_observations_added_to_training=0,full_articles_copied=0,original_new_atomic_path_files_admitted=0,
        access_limits='Some publisher opens/SI inaccessible or old author links redirect; primary indexed text and available author manuscripts used with per-paper scope. Crossref verifies metadata, not scientific claims.',
        meaningful_new_physical_insight='Separate local/collective transport, carrier/defect thermodynamics, correlated pathways, polymorph evolution, and surface/particle effects.',
        no_new_DFT_MD_NEb_calculations=True))
INPUTS=[K/'literature_evidence_registry.csv',K/'experimental_transport_evidence.csv',K/'published_computational_transport_context.csv',OUT/'literature_curations.py',OUT/'portfolio.py',Path(__file__),OUT/'common.py']
INPUTS += sorted((OUT/'literature/metadata').glob('*.json'))
OUTPUTS=['literature_evidence_database.csv','literature_references.bib','literature_extracted_observations.csv','literature_published_computational_context.csv','literature_computational_protocols.csv','literature_coverage_by_material.csv','literature_extraction_gaps.csv','literature_research_summary.json']
if __name__=='__main__':stage('03_primary_literature_enrichment',INPUTS,OUTPUTS,work)
