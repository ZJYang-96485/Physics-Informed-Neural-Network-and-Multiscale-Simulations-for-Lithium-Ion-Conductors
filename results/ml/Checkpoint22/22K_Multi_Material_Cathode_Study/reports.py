"""Comparative reports, transparent scorecard and static scientific figures."""
import json,textwrap
import numpy as np,pandas as pd
from pymatgen.core import Composition
from common import *
from candidates import SELECTED,REASONS
environment()
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,LogNorm
N='#13294B';O='#E84A27';GREY='#707372'
LABEL={'LMSO':'Li₂MnSiO₄','LFP':'LiFePO₄','LCO':'LiCoO₂','NFP_O':'NaFePO₄ (olivine)','NVP':'Na₃V₂(PO₄)₃',
 'LMO':'LiMn₂O₄','NAMP':'Na₄MnAl(PO₄)₃','NMO':'Na₂MnO₃','LVP':'LiVOPO₄','NVO':'NaVOPO₄','NCO':'NaCoO₂','NFP_M':'NaFePO₄ (maricite)'}
def csv(name):return pd.read_csv(OUT/name)
def table(frame):return frame.astype(object).where(pd.notna(frame),'—').to_markdown(index=False,floatfmt='.4g')
def write(name,text):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text.strip()+'\n')
def cite(doi,label):return f'[{label}](https://doi.org/{doi})'

PROFILES={
 'LMSO':{
 'structure':'Keep the experimentally linked Pmn2₁ mp-559240 parent as the pilot. The other two LiTraj parents are P-1 and P2₁/c. The literature collection declares Pmn21 or Pc; a Pn title may reflect another setting and must be reconciled by coordinates, not relabeled from its title.',
 'mechanism':'The Pmn2₁ literature describes vacancy-mediated curved paths with direction-dependent barriers. Low-energy transport dimensionality requires rates: CP22J’s ideal unweighted graph can wind in three directions without proving fast 3D diffusion.',
 'DFT':'The ten rows span two literature papers and the LiTraj source, with different structures and target definitions. Only two of the four LiTraj paths belong to the current Pmn2₁ pilot. The four CP22J proposed paths are geometric inputs and add zero DFT labels.',
 'BVSE':'Four original DFT/preconditioner pairs exist across three LiTraj parents. Additional formula leads and host-coordinate comparisons do not certify additional paired DFT paths.',
 'experiment':'Use the EIS study as composite/phase evidence with a method-dependent apparent diffusivity. Its two stated temperatures differ; no intrinsic ionic-conductivity or same-SOC mobility label follows.',
 'stability':'Separate reversible disorder from oxygen-loss degradation at high delithiation. Parent synthesis and crystallographic matching do not qualify cycled vacancy basins or a stable operating window.',
 'protocol':'LiTraj uses nonspin PBE and an original profile range. The literature records preserve GGA metadata; complete per-run U, magnetic, charge and NEB convergence correspondence is unavailable.',
 'microstructure':'Retain coating, particle size, phase fraction, antisites and orientation as separate future variables. No local electrode image or experimental transport specimen is linked to mp-559240.',
 'next':'Preserve both CP22J priority assumptions. Qualify the parent/electronic protocol and defect basins under separate authorization before new barrier or mobility calculations.',
 'references':['Sato2012','Chen2017','Zhang2015','Jia2017','Liu2018']},
 'LFP':{
 'structure':'The two source paths are labeled olivine/Pnma but occupy different Li-filling and host-metric configurations. Their two coordinate blocks must not be counted as two independently synthesized olivine materials.',
 'mechanism':'Curved [010] channels have direct neutron-density support. Antisite blocking, finite channel length, possible bypass paths and electronic limitation explain why a local hop and macroscopic chemical diffusion need different descriptions.',
 'DFT':'Two literature-reported scalar paths exist, but neither is in the frozen 61-path cohort and no exact-composition LFP parent occurs in the current LiTraj DFT subset. Source endpoints are available; original target image sequences are not.',
 'BVSE':'There are many same-formula BVEL crystals. The coordinate test finds a specific host lead for Devi2025:275 at mp-19017; it does not verify the missing-Li configuration or the original periodic hop.',
 'experiment':'The local-jump muSR estimate, single-crystal separate-carrier transport study and neutron geometry probe address different observables. Keep conductivity and chemical/tracer/jump-model diffusivities separately typed.',
 'stability':'Control Li filling, Fe-on-Li blocking defects and Li-rich/Li-poor phase coexistence. A phase-field model needs free energy, interface energy, elastic data and surface reactions; a barrier regressor cannot supply them.',
 'protocol':'The dataset retains GGA and reported Em. Morgan’s manuscript was available in 2003, but the DOI resolves to the 2004 issue. Original electronic treatment, endpoint provenance and directional convention still need record-level verification.',
 'microstructure':'LFP is the strongest particle-scale phase-separation/anisotropy reference. The local catalogue contains TEM and cell-scale CT leads; these do not supply a registered 3D pore/CBD or orientation volume.',
 'next':'Verify the original two configurations and their concentrations, then resolve mobile-site and edge correspondence to the specific BVEL lead. Acquire phase/SOC-resolved independent examples before proposing external validation.',
 'references':['Morgan2004','Nishimura2008','Sugiyama2011','Amin2008','Malik2010','Cogswell2012']},
 'LCO':{
 'structure':'Both source paths are declared layered R-3m and share one host-coordinate group. They contain Li16Co18O36 or Li17Co18O36: different Li populations in the same structural family.',
 'mechanism':'Vacancy/divacancy arrangements and layer spacing affect in-plane migration. Orientation is essential; an average local coordination scalar does not represent a crystallographic diffusion tensor.',
 'DFT':'Two GGA-tagged literature scalar records and independent endpoint reconstructions are local. They are absent from the frozen cathode cohort and the current LiTraj DFT subset; no original target intermediates are present. The existing strict audit finds 70/71 changed positions and no unique migrating atom. Endpoint alignment/site correspondence must be resolved before mover-specific coordination or path admission; no collective mechanism is inferred from this representation.',
 'BVSE':'Host-coordinate comparisons point to mp-22526. The original vacancy populations, endpoint ordering and periodic edge are still unmatched, so no paired low-fidelity feature is admitted.',
 'experiment':'Operando jump-model and high-temperature isotope-tracer studies provide complementary evidence. Their SOC, specimen and temperature differences prevent a single pooled diffusion label.',
 'stability':'Track Li concentration, phase/stacking changes, oxygen/electronic state and interfaces at elevated charge. The current dataset does not establish a safe high-voltage or thermal operating window.',
 'protocol':'The cited XC benchmark deliberately compares several functionals. Retain each scalar’s original GGA metadata and require original run/SI mapping; do not replace it with an HSE or Hubbard-corrected value.',
 'microstructure':'Use the direct ab/c tracer contrast and LCO imaging leads to design an orientation-sensitive comparison. One catalogue electrode is an LCO/LCBO solid-state composite and is not the liquid-composite NLR geometry.',
 'next':'Qualify the two source configurations and prospective endpoint inputs, then identify a common temperature/SOC range and a resolved microstructure specimen for separate testing.',
 'references':['VanDerVen2001','Devi2022','Ohishi2022','Uxa2023']},
 'NFP_O':{
 'structure':'The olivine/triphylite source must be distinguished from maricite NaFePO4. Matching formula and space-group number does not distinguish reversed cation ordering.',
 'mechanism':'One-dimensional olivine channels make Na-site occupancy, antisites and channel length relevant. The Li-to-Na change is a family-controlled question, not a universal atomic-radius rule.',
 'DFT':'One source path, Devi2025:218, is in the unchanged Task A cohort. It supplies one observation and one material configuration; three hypothetical held-out folds cannot create extra independent Na olivine evidence.',
 'BVSE':'There is no Na path in the current LiTraj paired or optimized BVSE source. A lithium olivine BVEL value is not a Na feature and is not substituted.',
 'experiment':'A common-precursor carbon-coated Li/Na olivine study identifies GITT/EIS/CV diffusion and contact effects. Absolute SOC-resolved curves were not digitized; experimental evidence remains separate from the local DFT label.',
 'stability':'Olivine NaFePO4 is an ion-exchange/metastable-phase case. Conventional stability and processing differ from maricite; amorphous activation is a distinct state, not evidence for rapid pristine-maricite transport.',
 'protocol':'The source tag is GGA, while the cited comparative study includes DFT+U and other methods. The exact original run, filling and target convention need reconciliation before a common-protocol Li/Na evaluation.',
 'microstructure':'The common-precursor experiment offers a stronger controlled chemical comparison than unrelated Li/Na electrodes. No local 3D particle, porosity, boundary or coating map is matched to the source path.',
 'next':'Recover more independent olivine Na structures and paths with verified occupations and processing. Preserve maricite as a separate phase control rather than augmenting the olivine label set with it.',
 'references':['Aksyonov2018','Zhu2013','Ong2011','Tealdi2016']},
 'NVP':{
 'structure':'NASICON is a three-dimensional framework contrast. Average R-3c descriptions and composition/charge-ordered lower-symmetry states must be distinguished. The two local MP electrode documents are formula-level context, not a matched crystal certificate.',
 'mechanism':'Na sites, connected intra/interlayer routes and polaron-vacancy coupling matter. HSE06 literature shows that the electronic branch can move with the vacancy; a geometry-only scalar omits that degree of freedom.',
 'DFT':'No NVP DFT path or independent migration-endpoint pair exists in the audited local Li/Na sources. Published DFT barriers are explicitly literature context, not added training or validation records.',
 'BVSE':'No local Na exact pair or BVEL parent is available in the Li-only LiTraj collection. Larger lithium auxiliary counts cannot fill this Na-specific gap.',
 'experiment':'The porous-carbon comparison supplies method- and SOC-dependent GITT evidence. It is useful for processing hypotheses, but its apparent diffusion values are not intrinsic conductivity or a matched atomistic specimen.',
 'stability':'Na/vacancy and V-charge ordering vary with composition; free-energy/phase evidence is distinct from a kinetic barrier. Thermodynamic and kinetic branches must be defined at the same SOC and temperature.',
 'protocol':'The published HSE06 polaron model, other first-principles path explorations and MP electrochemical calculations are separate protocols. Their barriers are not pooled or used as replacements for absent local DFT paths.',
 'microstructure':'NVP is the strongest Na porous-carbon/process comparison in this portfolio. Published microscopy/BET does not provide a local segmented 3D electrode, orientation field or qualified RVE.',
 'next':'Treat NVP as a concrete data-acquisition member. Recover original phase/SOC-resolved structures, path/polaron definitions and convergence evidence before model input construction or external validation.',
 'references':['Song2014','Bui2015','Wang2022','Yang2022','Jian2013']}}

def scorecard():
    discover=csv('candidate_discovery_12_systems.csv').set_index('candidate_id');refs=csv('literature_evidence_registry.csv')
    geometry=csv('selected_material_structure_status.csv').set_index('candidate_id');rows=[]
    for cid in SELECTED:
        d=discover.loc[cid]
        evidence=refs[refs.candidate_ids.str.split(';').map(lambda x:cid in x)&refs.original_research]
        criteria={
         'cathode qualification':'primary experimental family evidence; exact local parent matched only for the LMSO pilot' if cid=='LMSO' else 'primary experimental family evidence; exact local phase/SOC/path match pending',
         'structural diversity':d.family+'; '+str(d.phase_scope),
         'computational data coverage':f'{int(d.literature_DFT_paths)} literature scalar paths; {int(d.LiTraj_DFT_paths)} LiTraj profile paths; {int(d.MP_formula_context_documents)} MP context documents',
         'independent framework coverage':d.coordinate_blocks_by_source+'; source coordinate blocks are not a certified independent-material total',
         'DFT pathway completeness':'two archived pilot paths; four unrelaxed geometric proposals; no accepted complete rate network' if cid=='LMSO' else 'no local DFT path/endpoints' if cid=='NVP' else 'source endpoints/scalars only; original converged paths unavailable',
         'BVSE coverage':f'{int(d.exact_DFT_paired_BVSE_paths)} exact original pairs; {int(d.BVEL_formula_lead_crystal_IDs)} formula-only BVEL crystal leads; no automatic edge linkage',
         'literature evidence':f'{len(evidence)} primary references investigated; evidence access and limits explicitly registered',
         'experimental transport evidence':'local-jump/chemical/ionic-conductivity studies identified; observables remain separate' if cid=='LFP' else 'method/SOC-dependent diffusion evidence; not a verified intrinsic ionic-conductivity label',
         'computational reproducibility':geometry.loc[cid,'structural_status']+'; source/run and electronic-state limitations retained',
         'microstructure integration potential':csv('microstructure_integration_by_material.csv').set_index('candidate_id').loc[cid,'opportunity']}
        for criterion,value in criteria.items():rows.append(dict(candidate_id=cid,criterion=criterion,evidence=value,
            portfolio_role=d.portfolio_role,numeric_weight=None,composite_score=None,research_rationale=REASONS[cid]))
    pd.DataFrame(rows).to_csv(OUT/'material_selection_scorecard.csv',index=False)

def figures():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':N,'axes.titlecolor':N,
        'axes.labelcolor':N,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
    (OUT/'figures').mkdir(exist_ok=True)
    def save(fig,name,caption):
        for suffix in ['png','svg']:fig.savefig(OUT/'figures'/f'{name}.{suffix}',dpi=250,facecolor='white')
        plt.close(fig);write('figures/'+name+'_caption.md',caption)
    d=csv('candidate_source_coverage_supplement.csv').set_index('candidate_id')
    order=SELECTED+[c for c in d.index if c not in SELECTED]
    keys=['literature_DFT_paths','LiTraj_DFT_paths','exact_DFT_paired_BVSE_paths','BVEL_formula_lead_crystal_IDs','MP_formula_context_documents','quarantined_FP_formula_host_lead_paths']
    values=d.loc[order,keys].to_numpy(float);fig,ax=plt.subplots(figsize=(11.8,6.4),layout='constrained')
    cmap=LinearSegmentedColormap.from_list('uiuc_count',['#f4f5f7',N]);cmap.set_bad('white')
    ax.imshow(np.ma.masked_equal(values,0),cmap=cmap,norm=LogNorm(vmin=1,vmax=max(2,values.max())),aspect='auto')
    ax.set_xticks(range(6),['Literature DFT\nscalar paths','LiTraj DFT\nprofile paths','Exact original\nDFT–BVSE pairs','BVEL crystal IDs\nformula leads','MP electrode\nformula context','Quarantined FP\nformula/host leads'])
    ax.xaxis.tick_top();ax.tick_params(axis='both',length=0,pad=9)
    ax.set_yticks(range(len(order)),[LABEL[c]+('  *' if c in SELECTED else '') for c in order])
    for i in range(len(order)):
        for j in range(6):ax.text(j,i,str(int(values[i,j])),ha='center',va='center',color='white' if values[i,j]>=12 else N,fontsize=11)
    ax.axhline(4.5,color=O,lw=2);ax.set_title('Existing evidence for twelve Li/Na cathode systems',pad=58,loc='left',fontweight='bold')
    ax.set_xlabel('* Selected portfolio. Counts have different units; columns are not additive.',labelpad=14)
    save(fig,'CP22K_01_material_data_coverage','Counts reconstructed from local source rows and raw archives. The first five rows form the selected portfolio. Literature scalar paths include unresolved records and are not newly admitted training examples. LiTraj profile targets are not universally directional barriers. Formula-only BVEL/MP/FP leads do not prove the same phase, defect state or migration path; exact original pairs are a separate source product. FP remains quarantined, including the LiVOPO4 composition lead. NFP olivine/maricite can point to the same MP formula leads without being the same phase. Source: candidate_source_coverage_supplement.csv.')
    g=csv('candidate_endpoint_geometry.csv');g=g[g.candidate_id.isin(SELECTED)&g.endpoint.eq('initial')]
    fig,axes=plt.subplots(1,3,figsize=(12.3,4.7),layout='constrained',gridspec_kw={'width_ratios':[1.05,1.05,1]})
    for ax,col,title,xlabel in [(axes[0],'O_CN_3p0A','A   Initial-site O coordination','O neighbors within 3.0 Å'),
                               (axes[1],'nearest_mover_O_A','B   Initial-site nearest oxygen','Nearest moving-ion–O distance (Å)')]:
        for i,cid in enumerate(SELECTED):
            q=g[g.candidate_id.eq(cid)];color=O if cid in ['NFP_O','NVP'] else N
            if len(q) and q[col].notna().any():
                y=np.linspace(i-.12,i+.12,len(q)) if len(q)>1 else np.array([i])
                ax.scatter(q[col],y,c=color,s=30,alpha=.8,edgecolors='white',linewidths=.4)
            else:
                note='Unique mover unresolved' if len(q) else 'No local path structure'
                ax.text(.5,i,note,ha='center',va='center',transform=ax.get_yaxis_transform(),fontsize=8,color=GREY)
        ax.set_yticks(range(5),[LABEL[c] for c in SELECTED] if ax is axes[0] else [])
        ax.set(xlabel=xlabel,title=title,ylim=(4.45,-.45));ax.grid(axis='x',alpha=.15)
    quality=csv('source_integrity_findings.csv');q=quality[quality.candidate_id.eq('NAMP')]
    ratio=[Composition(f)['P']/Composition(f)['O'] for f in q.actual_source_formula]
    x=np.arange(len(q));axes[2].bar(x-.16,[.25]*len(q),.3,color=N,label='Named compound P:O')
    axes[2].bar(x+.16,ratio,.3,color=O,label='Stored atoms P:O')
    axes[2].set(xticks=x,xticklabels=[s.split(':')[-1] for s in q.source_record_id],xlabel='Original source record ID',ylabel='P/O atomic count ratio',
        title='C   Na₄MnAl(PO₄)₃ source check',ylim=(0,.60))
    axes[2].legend(frameon=False,fontsize=8,loc='upper left');axes[2].text(.5,.70,'Stored P–P separation ≈ 0.014 Å\nSource reconstruction requires review',
        ha='center',va='bottom',transform=axes[2].transAxes,fontsize=8,color=O)
    save(fig,'CP22K_02_geometry_and_source_integrity','Panels A/B show existing independently supplied initial endpoint geometry, one mark per source path; marks are not independent synthesized materials, and mixed polymorphs/SOCs remain source-labeled in the CSV. A fixed 3.0 Å coordination cutoff is a geometric definition, not an assigned bond or comparable energetic constraint. LCO endpoints exist but their unique mover is unresolved, so mover-specific distances/coordination are missing. NVP has no local migration structures. Panel C independently checks all three Na4MnAl(PO4)3 leads: P:O is 0.375 rather than nominal 0.25, and nearly coincident P sites occur in all six endpoints. This flags the stored representation, not the published material or the correctness of the original barrier calculation. All historical data and labels remain unchanged. Sources: candidate_endpoint_geometry.csv and source_integrity_findings.csv.')
    splits=csv('generalization_partition_feasibility.csv');q=splits[(splits.population=='A')&splits.validation_question.eq('cross_ion')].set_index('heldout_unit').loc[['Na','Li']]
    fig,axes=plt.subplots(1,2,figsize=(11.0,4.6),layout='constrained')
    x=np.arange(2)
    for offset,key,color,label in [(-.24,'train_paths',N,'Retained training paths'),(0,'test_paths',O,'Held-out ion paths'),(.24,'purged_related_paths','#a4a7aa','Related paths purged')]:
        bars=axes[0].bar(x+offset,q[key],.22,color=color,label=label);axes[0].bar_label(bars,padding=3,fontsize=9)
    axes[0].set(xticks=x,xticklabels=['Train Li → test Na','Train Na → test Li'],ylabel='Paths in the unchanged 61-path cohort',ylim=(0,44),title='A   Cross-ion partition sizes after group purging')
    axes[0].legend(frameon=False,fontsize=8,loc='upper left');axes[0].grid(axis='y',alpha=.1)
    features=csv('cross_material_representation_readiness.csv')
    counts=features.pivot(index='candidate_id',columns='population',values='complete_27_scalar_rows').loc[SELECTED]
    x=np.arange(5)
    for offset,key,color,label in [(-.18,'A_frozen_provisional_cathodes',O,'Current A scalar rows'),(.18,'B_general_Li_DFT',N,'Current B scalar rows')]:
        bars=axes[1].bar(x+offset,counts[key],.34,color=color,label=label);axes[1].bar_label(bars,padding=3,fontsize=9)
    axes[1].set(xticks=x,xticklabels=['LMSO','LFP','LCO','Na-olivine','NVP'],ylabel='Saved rows with 27 finite scalar inputs',ylim=(0,6),title='B   Existing model-input support for the portfolio')
    axes[1].legend(frameon=False,fontsize=8,loc='upper left');axes[1].grid(axis='y',alpha=.1)
    save(fig,'CP22K_03_generalization_support','Size-only hypothetical cross-ion partitions use the existing four strict framework/paper components; no model is trained or evaluated. Testing Na leaves six Li training paths in one component; testing Li leaves eight Na training paths in two components. Source/family confounding remains. The right panel audits saved data against the current 27-scalar CP22D interface; zero means no existing rows, not zero-valued descriptors or an incapable material. B contains Li only. Existing finite inputs and frozen encodings do not establish prediction accuracy, scientific admission or transport-label availability. Sources: generalization_partition_feasibility.csv and cross_material_representation_readiness.csv.')

def profiles():
    discover=csv('candidate_discovery_12_systems.csv').set_index('candidate_id');refs=csv('literature_evidence_registry.csv').set_index('reference_id')
    exp=csv('experimental_transport_evidence.csv');protocol=csv('selected_path_protocol_context.csv')
    published=csv('published_computational_transport_context.csv')
    for cid in SELECTED:
        d=discover.loc[cid];p=PROFILES[cid]
        rows=[('Crystal structure and phase identity',p['structure']),('Mechanism and dimensionality',p['mechanism']),
            ('Available DFT pathways',p['DFT']),('BVSE coverage and linkage',p['BVSE']),('Experimental diffusion/conductivity',p['experiment']),
            ('Stability, synthesis and defects',p['stability']),('Computational protocol consistency',p['protocol']),
            ('Particle/electrode integration',p['microstructure']),('Next evidence and reproducibility',p['next'])]
        reference_text='\n'.join(f'- {cite(refs.loc[k,"doi"],k)} — {refs.loc[k,"evidence_access"]}.' for k in p['references'])
        measurements=exp[exp.candidate_id.eq(cid)][['reference_id','quantity','value_low','value_high','units','temperature_evidence']]
        local=protocol[protocol.candidate_id.eq(cid)][['source_record_id','actual_source_formula','original_XC','target_eV_unchanged','target_definition','nominal_mobile_occupancy_ratio']]
        context=published[published.candidate_id.eq(cid)][['reference_id','method','quantity','values_eV','conditions']]
        occupancy_note='The nominal occupancy ratio is a **conditional atom-count normalization** against the named reference compound. It is not measured SOC, charge state or equilibrium vacancy concentration.' if len(local) else 'No local occupancy or charge-state descriptor is invented for the missing configurations.'
        text=f'''# {LABEL[cid]} — comparative material investigation

**Role:** {d.portfolio_role}. {REASONS[cid]}

Local source coverage: {int(d.literature_DFT_paths)} literature scalar paths; {int(d.LiTraj_DFT_paths)} LiTraj DFT profile paths; {int(d.exact_DFT_paired_BVSE_paths)} exact original paired BVSE inputs. Coordinate blocks by source: `{d.coordinate_blocks_by_source}`. These are configuration/parent blocks, not an independently certified material count. Formula-only MP/BVEL context remains separate.

{table(pd.DataFrame(rows,columns=['Investigation','Finding and qualification']))}

## Experimental quantities

{table(measurements) if len(measurements) else 'Primary experimental transport studies are identified, but no absolute SOC-resolved curve was digitized. See experimental_evidence_gaps.csv.'}

Reported ranges are not confidence intervals. Local-jump, tracer and chemical diffusion, ionic conductivity, and activation enthalpy are different quantities. No row is admitted as a new ML target or tied to a local atomic specimen.

## Local path/protocol context

{table(local) if len(local) else 'No local DFT path or independent migration endpoints. The two MP documents are electrochemical formula context only.'}

{occupancy_note} Per-record source energies/forces, Hubbard/spin choices and convergence evidence are not reconstructed from a title or scalar tag.

## Published computational context

{table(context) if len(context) else 'The source-linked scalar paths above retain their original reported values. Original per-run conditions and directional conventions remain unverified; no additional numerical barrier is inferred from literature metadata.'}

Published context is not a path match or an added training label. Compare phase, defect concentration, charge/electronic branch and computational treatment before comparing numbers. See [the computational evidence registry](../published_computational_transport_context.csv).

## Primary evidence and remaining source limits

{reference_text}

Full notes and conditions are in [the literature registry](../literature_evidence_registry.csv). [Structural hashes](../structural_provenance_registry.csv), [path inventory](../DFT_LiNa_path_inventory.csv), [host-coordinate crosswalk](../BVEL_literature_host_crosswalk.csv), [feature coverage](../cross_material_representation_readiness.csv) and [microstructure evidence](../microstructure_integration_by_material.csv) provide the reproducible local analysis. No new relaxation, NEB, MD/KMC or model calculation is performed.
'''
        write('materials/'+cid+'_Investigation.md',text)

def protocol_context():
    paths=csv('DFT_LiNa_path_inventory.csv');geo=csv('candidate_endpoint_geometry.csv');source=csv('source_publication_provenance_registry.csv').set_index('source_paper_key')
    rows=[]
    expected={'LMSO':('Mn',2.),'LFP':('Fe',1.),'LCO':('Co',1.),'NFP_O':('Fe',1.)}
    for r in paths[paths.candidate_id.isin(SELECTED)].itertuples():
        g=geo[(geo.source_record_id==r.source_record_id)&geo.endpoint.eq('initial')].iloc[0]
        c=Composition(g.formula);metal,nominal=expected[r.candidate_id]
        rows.append(dict(candidate_id=r.candidate_id,source_record_id=r.source_record_id,source=r.source,
            actual_source_formula=g.formula,atoms=g.atoms,volume_A3=g.volume_A3,original_XC=r.original_XC,
            target_eV_unchanged=r.target_eV,target_definition=r.target_definition,
            nominal_mobile_occupancy_ratio=float(c[r.mobile_ion]/(nominal*c[metal])),
            occupancy_is_measured_SOC_or_carrier_fraction=False,source_DOI=source.loc[r.source_paper_key,'doi'],
            common_source_cell=r.common_cell,exact_target_transition_state_available=False,
            original_endpoint_structure_available=r.initial_structure_available,
            sourcewide_method_is_per_record_convergence_proof=False,
            source_electronic_state_and_charge_fully_qualified=False,new_DFT_training_admission=False))
    pd.DataFrame(rows).to_csv(OUT/'selected_path_protocol_context.csv',index=False)

def reports():
    counts=csv('authoritative_population_counts.csv');summary=js(OUT/'inventory_recount_summary.json');history=js(OUT/'historical_audit_summary.json')
    selected=csv('candidate_discovery_12_systems.csv');selected=selected[selected.selected]
    cross=csv('BVEL_literature_host_crosswalk.csv');matches=cross[cross.host_coordinate_match]
    current=csv('current_cathode_validation_units.csv');primary=int(csv('literature_evidence_registry.csv').original_research.sum())
    geometry=csv('candidate_endpoint_geometry.csv');selected_geo=geometry[geometry.candidate_id.isin(SELECTED)]
    executive=f'''# Checkpoint 22K — Multi-material cathode study

**Recommendation: retain a five-system comparative portfolio, while withholding claims of a validated cross-chemistry transport predictor.** Keep LMSO as the structural pilot; add LiFePO₄, LiCoO₂, olivine NaFePO₄ and Na₃V₂(PO₄)₃. The portfolio provides silicate, olivine, layered-oxide and NASICON contrasts, including a controlled Li/Na olivine question. NVP is explicitly a literature/MP data-acquisition member.

{table(selected[['formula','mobile_ion','literature_DFT_paths','LiTraj_DFT_paths','current_frozen_TaskA_paths','portfolio_role']])}

The counts above describe separate source products, not comparable activation-barrier distributions or a pooled training dataset. LMSO’s four LiTraj paths span three polymorphs; only two belong to the Pmn2₁ pilot.

The raw archive recount verifies 1,681 LiTraj DFT profiles and their unchanged energy-range labels, 12,807 BVEL parent frames, 122,421 optimized BVSE path values, and 1,681 separate original paired preconditioners. The literature source contains 284 Li/Na rows; the additional external source has 154 quarantined Li/Na rows. Their combined provenance inventory has 2,119 DFT records, with different target/protocol/evidence contracts. They are not 2,119 independent qualified cathode examples.

**Material data issue:** all three Na₄MnAl(PO₄)₃ leads have P:O = 0.375 rather than nominal 0.25, with periodic P–P separations near 0.014 Å. This demonstrates a problem in the stored structural representation; it does not invalidate the published compound or prove its original barrier wrong. All three rows remain in the frozen 61-path cohort, so source adjudication must precede a stronger interpretation of its benchmark. No historical row, label or result is changed.

**Validation support remains limited.** The current 61-path cohort has 23 coordinate framework blocks and 12 papers but only four strict framework/paper components; the largest contains 47 paths. Purged Li→Na testing would retain six Li training paths in one component. The 1,681-row B corpus is Li-only and cannot validate Na transfer. LFP/LCO raw endpoints and scalar labels require admission/protocol checks; finite descriptors are not validation.

The investigation adds {primary} primary literature references plus one clearly labeled secondary provenance reference, phase-resolved material investigations, a transparent ten-criterion scorecard and cross-material input audits. Published transport observations remain typed evidence, not new training labels. No exact atomic–particle–electrode transport tuple is established. The previous NMC532 RVE **NO-GO** remains unchanged.

Read the [executed review notebook](Checkpoint22K_Review.ipynb), [dataset audit](Dataset_and_Provenance_Audit.md), [model readiness](Model_Generalization_Readiness.md), [microstructure assessment](Microstructure_Integration_Assessment.md) and [roadmap](Future_Research_Roadmap.md). Each selected material has a report in [materials/](materials/). All scripts, tables, captions, hashes and test results are reviewable.

**Scientific answer:** a common computational description can organize structures, elementary paths, carrier/electronic states and oriented particle transport. The present data do not yet demonstrate accurate prediction of effective cathode transport across these chemistries. Stop for review; no fitting, physical calculations, new dataset downloads, installation, commit or push occurred.
'''
    write('Checkpoint22K_Executive_Report.md',executive)
    audit=f'''# Dataset and provenance audit

This audit recomputes populations from existing rows, raw atomic frames, archive members and stored energy headers. It does not use old headline counts as measurements. Source files remain read-only.

{table(counts[['population','rows','Li','Na','coordinate_blocking_groups','observation_unit']])}

## Counting units and material identity

The original multi-ion JSON contains {history['source_619_actual_records']} records; its Li/Na subset has 284. The paper describes 621 values, so the pinned snapshot/publication count difference remains unresolved. LiTraj’s local 867 literal parent IDs form 826 existing species-aware coordinate blocking groups; the published 876 structure count is not silently substituted. Neither discrepancy is filled with invented records.

The 12,807 existing BVEL frames were parsed to recover elemental counts, cell-level threshold metadata and source IDs. All 11,290 optimized-BVSE parent IDs occur in this local crystal archive. Most outside the verified 867-parent DFT subset still lack equivalence and role qualification. A larger available crystal pool does not mean a larger cathode DFT label set.

For every LiTraj DFT path, initial/target members are checked against stored hashes and all serialized energies are read. The original profile range is independently recomputed without invoking a calculator. The archive contains {int(csv('DFT_archive_recount.csv').DFT_images.eq(5).sum())} five-image and {int(csv('DFT_archive_recount.csv').DFT_images.eq(7).sum())} seven-image profiles; the corresponding initial-image counts agree. No uniform seven-image assumption is used. The {int(csv('DFT_archive_recount.csv').internal_minimum.sum())} internally minimal profiles make range-versus-directional distinctions consequential. Stored highest-energy images and forces do not establish rigorously converged transition states. Literature records contain independent endpoint reconstructions without original NEB image sequences. External FP-DeErr has retrospective images, but its admission and convergence limitations remain unchanged.

`complete_LiNa_cathode_candidate_inventory.csv` is a **source-qualified candidate/control index**, not a training population or a global independent-material total. It includes unresolved crystal assertions and MP electrode contexts, with source roles and inference limits. `nominal_material_system_inventory.csv` groups declared phase/system identities or existing coordinate equivalences; repeated hops/supercells/configurations are not claimed as new independent materials. Raw compositions, source IDs, space-group labels and configuration blocks remain visible. Distinct SOC metrics can split host-coordinate blocks within one named phase.

Within the literature collection, a new same-ion, mobile-stripped host StructureMatcher check uses ltol/stol = 0.05, angle tolerance 2°, primitive cells, scale=False and supercell matching. It yields 161 diagnostic host-coordinate blocks. These are not 161 experimentally certified phases. No global source merge is established by formula, space group or host matching. `material_family_phase_table.csv` preserves polymorph and setting uncertainty, including Pn/Pc notation.

## Cathode and electrolyte classifications

The original 284 labels retain 71 title-cathode, 54 electrolyte-evidence and 159 unresolved rows. The unchanged current cohort is 61 provisionally accepted cathode paths (28 Li, 33 Na), with 10 historical and four strict components. Its 23 coordinate framework blocks and 12 papers are not 23 independent material families. The ten historical 71→61 changes are listed without adding a new removal. LiTraj’s general ionic materials remain role-unresolved except the separately documented LMSO parent evidence. FP-DeErr’s verified exact-phase cathode subset remains empty. The 906 experimental conductor controls and 3,190 computed MP electrode documents are separate source products.

Family-level literature confirms that the selected chemistries have cathode relevance. That does not retrospectively certify the SOC, defect, magnetic state or exact coordinates of each stored migration record. The inventory keeps both statements instead of replacing one with the other.

## New structural findings and potential connections

Na₄MnAl(PO₄)₃ has three incompatible source representations. Each has P/O = 3/8 instead of 1/4 and a nearest P–P separation around 0.014 Å in both endpoints. Independent complete periodic-image and pymatgen distances agree. Occupancy, duplicate-site or conversion handling are possible source-review questions; no cause or correction is assumed. Keep the published barriers as original reported values while holding these geometries from new predictive use.

{len(matches)} of {len(cross)} candidate-to-BVEL host-coordinate comparisons pass the declared tolerance. Selected leads include LFP/mp-19017 and LCO/mp-22526; LMSO has source-resolved leads to several parents. These are host-coordinate results only. Mobile occupancy, exact defect configurations, endpoint mapping, periodic edge and fidelity must be verified before any paired feature/label admission. There are **zero newly admitted matched DFT–BVSE path pairs**.

All 154 quarantined FP paths were also checked against all 12 candidate compositions and ion-specific hosts. One LiVOPO4 composition/host lead is retained separately; none matches the selected five even at this preliminary composition level. The FP lead is not a verified phase/path or a new qualified DFT member. This check prevents the absence of a prior cathode classification from hiding a potential composition lead.

Historical inspection spans CP15–22J reports, notebook narratives, source scripts and current datasets; no prior main or notebook was executed. See `historical_checkpoint_inspection.csv`, `historical_dataset_schema_audit.csv`, source/artifact manifests and preservation verification. Existing datasets and all saved models/splits remain unchanged.
'''
    write('Dataset_and_Provenance_Audit.md',audit)
    features=csv('cross_material_representation_readiness.csv');splits=csv('generalization_partition_feasibility.csv')
    write('Cross_Material_Feature_Coverage.md',f'''# Cross-material feature coverage

{table(features[['candidate_id','population','records','coordinate_or_conservative_groups','complete_27_scalar_rows','saved_finite_endpoint_encoding_rows','exact_paired_BVSE_rows']])}

The audit uses the existing CP22D 27-scalar interface for XGBoost/GP comparison. It is not a reproduction of every historical Task A recipe. AIGINN here refers to the project’s readouts built on a frozen published bulk ALIGNN encoder; no encoder, PCA, head or uncertainty model is fitted or queried. Saved endpoint encodings are checked only for availability/finiteness. Learned readout/PCA support remains training-partition-specific.

Six simple chemistry/ion inputs can be computed from a known composition/structure and specified mobile species. Density and volume-per-atom must use the intended defect configuration; substituting a pristine crystal changes their meaning. Endpoint/site/midpoint/segment descriptors require identified sites and a proposed periodic edge. A geometric midpoint is pre-target input, not a physical transition state. BVSE_input_eV requires the independently calculated **original exact paired** preconditioner and remains a separate low-fidelity feature class.

Zero saved rows means absent material coverage; its availability percentage is left missing. It never means a zero-valued physical descriptor. LMSO’s four archived rows are distinct from CP22I’s four unrelaxed prospective inputs; neither set proves new independent mobility labels.

The missing-input registry prioritizes carrier/defect populations and arrangements, local electronic/polaron state, independently relaxed basins, direction relative to validated axes, connected path networks and correlation, Na-specific paired low-fidelity paths, and specimen-linked microstructure. Elemental host Z, nominal ion density, Voronoi/free-space and coordination are useful geometric proxies, not substitutes for those quantities. Many share underlying geometry and can be redundant; this checkpoint performs no new feature selection or model tuning.

The NAMP issue also shows why numerical completeness does not imply scientific feature quality. Existing values and validation results remain frozen; new source adjudication must be documented before using them in a revised population. Detailed field definitions, units, stage requirements and leakage classes are in [the feature registry](feature_availability_and_leakage_registry.csv).
''')
    cross_ion=splits[splits.validation_question.eq('cross_ion')]
    write('Model_Generalization_Readiness.md',f'''# Model generalization readiness

**A shared path-input representation is feasible; cross-material effective transport prediction has not been demonstrated.** Preserve the current models and splits. The five-system portfolio is a research comparison, not five newly qualified external tests.

## Independent units and validation questions

{table(current)}

The largest strict source/framework component contains 47/61 paths (77.0%) and nine papers. Ten historical groups, 23 coordinate blocks and 12 papers collapse to only four stricter connected components. The three NAMP records occupy one entire component and require structural-source adjudication. No row is removed here.

- **Leave one framework out:** feasible as a size-only exploratory partition; source/paper dependence must also be purged. Holding a small framework can remove its much larger connected component. In B, 826 coordinate groups support grouped path testing within one Li-only source domain; this is not five-cathode or experimental validation.
- **Leave one material out:** withhold all touching configurations, parent aliases, periodic/reverse paths, SOC states and polymorphs appropriate to the stated scientific question. The proposed LMSO material holdout removes all four B rows across three parent groups. LFP/LCO/NVP have no B rows, so their existing-model performance cannot be inferred from within-B splits.
- **Leave one family out:** Task A can be stratified by declared families but contains very few independent strict units. B’s existing host-element-set stress is a chemical stratum, not a proven topology-family test. Composition, coordination or space group alone cannot label a verified olivine/layered/NASICON family.
- **Cross-ion transfer:** B has no Na target. In A, chemistry, source, protocol and ion are confounded. Purging shared components leaves the small training populations below; an executable split is not a statistically persuasive transfer benchmark.

{table(cross_ion[['population','heldout_unit','train_paths','test_paths','purged_related_paths','train_blocking_groups','test_blocking_groups']])}

All partition tables contain sizes and membership only. No fit, score, model comparison, resampling-based performance claim or replacement of frozen assignments occurs. Populated B train/test partitions share the LiTraj source paper and source-wide protocol. A source-paper holdout within B is impossible; framework separation within B is not independent publication-domain validation.

## Existing representation limits

XGBoost and GP share the current scalar interface; GP covariance is not calibrated experimental uncertainty for unseen chemistry. AIGINN’s frozen bulk representation can encode supplied elements, but a Li-only migration readout is not validated for Na, correlated multi-ion hops, polarons or particle transport. Pretraining structure overlap remains a documented issue. Physics-informed inputs do not prove that any learned output satisfies detailed balance, thermodynamic stability or a transport PDE.

Raw literature Em, LiTraj profile range, optimized BVSE range, original BVSE preconditioner, BVEL percolation threshold and experimental diffusion/conductivity remain separate targets. No conversion supplies the missing supervision. Source-derived peak geometry, energies, relaxed target paths or post-target network information cannot become prospective inputs. Future residual/BVSE transfer must use exact parent/defect/edge correspondence and purge all equivalent parents in both fidelities.

Leakage risks include repeated paths/images, forward/reverse aliases, supercell/setting duplicates, source-paper dependencies, Li/Na or SOC sharing a parent family, target-dependent descriptor construction, global preprocessing/PCA, and source-overlap in pretraining or validation. Formula-only matching is a discovery filter, not a safe join.

## Decision

Prioritize source integrity and phase/SOC-resolved data acquisition over model complexity. Reconcile NAMP geometry and selected LFP/LCO/NFP original methods; establish one explicit target convention before a new separately approved comparison. Collect independent Na frameworks and matched paths rather than adding many hops in one family. Use LFP and LCO as future structurally diverse external checks after admission, NFP as a sparse Na control requiring expansion, LMSO as a limited pilot, and NVP as acquisition-only until actual path inputs exist. No model is promoted by this checkpoint.
''')
    micro=csv('microstructure_integration_by_material.csv');rv=js(OUT/'microstructure_readiness_decision.json')
    write('Microstructure_Integration_Assessment.md',fr'''# Microstructure integration assessment

**No new verified atomic–particle–electrode transport tuple is available.** The existing RVE conclusion remains **{rv['inherited_RVE_decision']}**. All prior solver and qualification artifacts are preserved; no geometry solver, physical simulator or image indexing is run.

{table(micro[['candidate_id','local_catalogue_scans','distinct_catalogue_sample_IDs','electrode_scale_catalogue_scans','opportunity']])}

The LFP/LCO rows are local catalogue metadata, not newly acquired image volumes. LFP cell CT and TEM do not automatically resolve a representative 3D pore/CBD or grain-orientation field. LCO’s XANES-CT electrode lead includes LCBO solid electrolyte; its conductive phases and interfaces differ from an electrolyte-filled NMC composite. Generic Na-ion cell scans do not identify either NFP or NVP chemistry. No formula-to-specimen join is accepted.

## Scale-specific evidence

LFP offers a strong anisotropy/channel-blocking and phase-separation foundation; LCO offers a direct orientation/tracer comparison and more specific imaging leads. These are the strongest near-term particle-model references. NVP is the strongest Na process/morphology comparison, but local atomic paths and a resolved electrode volume are both missing. LMSO remains the parent/path pilot, with coating/particle literature but no matched transport specimen. NFP provides the controlled Li/Na precursor comparison with substantial phase/processing constraints.

For each material, the registry separately records morphology, orientation, grain boundaries, porosity, tortuosity, CBD and interface evidence. Published 2D microscopy, BET pore information or electrode recipe fractions are not substituted for 3D phase masks or volumetric porosity. Grain boundaries are not assumed to be universally fast; conductivity improvements from carbon may concern electrons and contacts as well as ions.

## Preserve the existing NO-GO result

The previous finite-volume work describes normalized electrolyte-pore transport in one NMC532 condition. Its largest uniform blocks are 126³ native voxels, with 0.398 µm voxels. The approximately 100.296 µm source extent is smaller than the nominal 160 µm coating. Size, spatial and CBD-reconstruction gates and whole-coating coverage fail; numerical acceptance alone does not establish representativeness. Eight spatial octants are not independent specimens. No factor is transferred to LFP, LCO, NFP, NVP or LMSO.

## A consistent future coupling

For an accepted atomic kinetic network, directional rates require an accepted common saddle and endpoint energies:

\[k_{{i\to j}}=\nu_{{ij}}\exp[-(G^\ddagger_{{ij}}-G_i)/(k_BT)].\]

Reverse rates must be consistent with equilibrium occupancies/detailed balance. A stored max-minus-min profile cannot automatically supply them. Occupancy, disorder, correlation and network completeness determine long-time tracer and collective transport. Under a specified carrier convention, collective charge diffusion relates to conductivity through \(\boldsymbol\sigma=nq^2\mathbf D_\sigma/(k_BT)\); replacing \(\mathbf D_\sigma\) with tracer or chemical diffusivity requires additional assumptions and evidence.

An oriented solid grain requires \(\mathbf D_{{lab}}=\mathbf R\mathbf D_{{crystal}}\mathbf R^T\), plus verified boundary/interface laws. Particle chemical transport also requires thermodynamic and electron/ion-coupling information. A possible future phase-field description uses a free-energy functional \(F[\theta]\), \(\mu=(1/\rho_s)\delta F/\delta\theta\), and \(\rho_s\partial_t\theta=-\nabla\cdot\mathbf j\), with \(\mathbf j=-\mathbf L\nabla\mu\). Here \(\theta\) is site occupancy, \(\rho_s\) site density and \(\mathbf L\) an independently qualified mobility tensor. Free energy, gradient/interface energy, elasticity, reactions and boundary conditions are additional inputs. These are definitions for a future model, not fitted parameters or simulated results.

Pore-phase geometric transport and solid-lattice transport remain different fields. An NMC pore factor cannot be multiplied by an unrelated cathode’s hop barrier to produce effective electrode conductivity. Preserve solid, pore/electrolyte, electron/CBD and interfacial constitutive laws until a specimen-consistent model and RVE are qualified. The [quantity/input contract](multiscale_quantity_and_input_contract.csv) lists the missing inputs.
''')
    write('Material_Selection_Rationale.md',f'''# Comparative material selection

The selected portfolio is **LMSO, LFP, LCO, olivine NFP and NVP**. It spans four structural families and two mobile ions; a deliberate Li/Na olivine pair adds a controlled chemistry question. The aim is complementary mechanisms and reproducible evidence rather than the largest row count or the smallest reported barrier.

{table(selected[['formula','family','portfolio_role','rationale']])}

The [scorecard](material_selection_scorecard.csv) records ten criteria separately: cathode qualification, structural diversity, computational coverage, framework independence, path completeness, BVSE, literature, experiment, reproducibility and microstructure opportunity. No opaque weights or composite score are used. NVP’s literature-only path support is visible rather than treated as numerical readiness.

LMO remains a useful spinel reserve pending original primary-path provenance. Li/Na VOPO4 polymorphs are strong within-paper reserves; their larger shared-paper cohort does not create independent generalization tests. NAMP remains a published cathode family with structurally problematic local inputs, requiring source recovery. Na2MnO3 remains a computational oxide lead. O3-NaCoO2 and maricite NaFePO4 provide separate layered/phase controls; generic formula matches do not merge their phases.

The selection is a review recommendation within the requested study. It authorizes no new data collection campaign, model fitting, physical calculation or change to frozen populations.
''')
    write('Future_Research_Roadmap.md','''# Future research roadmap

The following work is proposed for review; it is not executed or newly authorized here. Sequence scientific gates rather than promise runtimes for unqualified calculations.

1. **Resolve source integrity before extending the benchmark.** Recover the original NAMP structures/occupancies and determine why the stored P sites and host counts disagree. Do not delete duplicates or change barriers by guesswork. Reconcile the local 619/publication 621 and LiTraj 867/876 counts as version/provenance questions. Publish any future corrections as a separately versioned population with an explicit record-by-record change log and impact assessment; preserve all historical results.
2. **Prepare two mature comparative references.** Trace LFP/Morgan and LCO/Devi source configurations, Li filling, magnetic/U/charge choices, cell conventions, endpoints, original path images and barrier definitions. The existing host-coordinate leads are mp-19017 and mp-22526. Verify full defect configurations, mobile-site mapping and periodic edges before matching BVSE labels. Record whether each input is available before the target calculation.
3. **Strengthen the Na side with actual independent evidence.** For olivine NFP, obtain phase/occupation-verified independent source structures and paths, keeping maricite and amorphous material separate. For NVP, recover original NASICON structures, Na/charge ordering, polaron/vacancy configuration and primary path/convergence evidence. Do not fill these gaps with lithium data or transcribed scalar barriers alone. Retain LFP/NFP as a controlled cross-ion comparison while accounting for processing and thermodynamics.
4. **Retain LMSO as a bounded structural pilot.** Preserve CP22J’s paired 0→16/0→18 exact-reference priority and the conditional 0→25 geometric link. Protocol/environment/electronic and endpoint-minimum qualification still precede future physical jobs. Recheck image/symmetry maps after accepted relaxation; a third unweighted graph direction is not a third fast transport direction.
5. **Freeze an explicit future modeling question.** Start with a source-consistent specified-path target and admission registry. Distinguish reported Em from profile range and forward/reverse activation energies. Withhold complete material/framework/paper components; hold all relevant SOC/polymorph aliases for a true material-transfer question. Keep preprocessing, feature selection, uncertainty calibration and any low-fidelity pretraining inside training partitions. Do not reuse outer results as a tuning loop. Compare existing XGBoost/GP/AIGINN only after approval of the cleaned population and validation plan; no new architecture is currently justified by these five systems alone.
6. **Design a specimen-linked particle comparison.** Prefer LFP for channel/antisite and phase-separation behavior, and LCO for orientation/tracer contrast. NVP is the leading Na porous-carbon/process opportunity after atomic data recovery. Choose a specimen with phase/SOC/temperature, particle shape, numerical orientation, interfaces and measured transport. A 2D image, BET pore metric or chemistry label is not enough to establish a 3D atomistic-to-electrode tuple.
7. **Qualify transport quantities and microstructure separately.** An accepted rate network needs endpoint thermodynamics, prefactors, occupancies and correlation treatment. Particle/PFM inputs additionally need chemical free energy, mobility, interfaces, elasticity and reactions. Electrode pore/electronic/solid phases need segmentation, appropriate boundary conditions and RVE evidence. Preserve the existing NMC532 RVE NO-GO until genuinely new evidence satisfies its gates.

Practical design variables to investigate are channel-direction particle thickness, site-blocking disorder, Li/Na filling and vacancy arrangement, strain within a verified phase, carbon-layer thickness/connectivity, grain orientation, pore access and interface resistance. These are hypotheses grounded in the material-specific evidence, not optimized synthesis settings. Trade-offs include surface reactivity versus shorter paths, electronic contact versus ion access, and phase stability versus transport. The project should claim an optimized material only after independent phase/synthesis/stability and transport validation.

The next review decision should prioritize the source-correction and phase/SOC/path acquisition plan. Nothing in this roadmap authorizes a physical calculation, package installation, remote/WSL action, new fit, commit or push.
''')
    write('README.md','''# Checkpoint 22K — multi-material cathode study

Start with [the executed review notebook](Checkpoint22K_Review.ipynb) and [executive report](Checkpoint22K_Executive_Report.md). The selected five are LMSO, LFP, LCO, olivine NaFePO4 and NVP. NVP has no local DFT path and remains an acquisition member. All earlier checkpoints remain frozen.

Key deliverables include the complete source-qualified candidate index, raw-archive recount, twelve-system discovery table, phase/framework tables, source-integrity findings, DOI bibliography and typed experimental evidence, five material reports, feature/validation audit, microstructure assessment, unweighted scorecard and roadmap. CSV/GZIP files retain source IDs and explicit evidence limits. Figures are supplied as PNG/SVG with captions; no payload archives, model copies or PP files are added.

From the repository root, use the existing environment:

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
.venv/bin/python results/ml/Checkpoint22/22K_Multi_Material_Cathode_Study/run_study.py
.venv/bin/python results/ml/Checkpoint22/22K_Multi_Material_Cathode_Study/build_review.py --execute
.venv/bin/python results/ml/Checkpoint22/22K_Multi_Material_Cathode_Study/finalize.py
.venv/bin/python results/ml/Checkpoint22/22K_Multi_Material_Cathode_Study/verify_study.py
.venv/bin/python results/ml/Checkpoint22/22K_Multi_Material_Cathode_Study/finalize.py
```

Stages verify their input/output hashes and resume completed work. Missing or changed prerequisites remain visible; no previous checkpoint main is executed. Literature curation is offline/reproducible and does not claim a refreshed search on rerun. Notebook execution needs local Jupyter IPC permission in restricted environments. Runtime caches are ignored; supplemental tables, source registries, copied endpoint structures and figure vectors remain reviewable.

This checkpoint computes static geometry and inventories only. StructureMatcher.fit is a crystallographic correspondence predicate, not statistical/model fitting. No model/encoder inference, DFT/NEB, phonon, MD/KMC, PDE/PFM solve, new dataset download, software installation, WSL configuration, commit or push occurs. Actual elapsed time, static-stage times, source limits, tests and byte-preservation checks are included. Stop for review.
''')

def work():protocol_context();scorecard();figures();profiles();reports()
FIGS=['CP22K_01_material_data_coverage','CP22K_02_geometry_and_source_integrity','CP22K_03_generalization_support']
OUTPUTS=['selected_path_protocol_context.csv','material_selection_scorecard.csv','Checkpoint22K_Executive_Report.md',
 'Dataset_and_Provenance_Audit.md','Cross_Material_Feature_Coverage.md','Model_Generalization_Readiness.md',
 'Microstructure_Integration_Assessment.md','Material_Selection_Rationale.md','Future_Research_Roadmap.md','README.md']
OUTPUTS += [f'materials/{c}_Investigation.md' for c in SELECTED]
OUTPUTS += [f'figures/{f}.{s}' for f in FIGS for s in ['png','svg']]+[f'figures/{f}_caption.md' for f in FIGS]
INPUTS=[OUT/n for n in ['candidate_discovery_12_systems.csv','DFT_LiNa_path_inventory.csv','candidate_endpoint_geometry.csv',
 'source_integrity_findings.csv','BVEL_literature_host_crosswalk.csv','selected_material_structure_status.csv',
 'literature_evidence_registry.csv','experimental_transport_evidence.csv','published_computational_transport_context.csv','source_publication_provenance_registry.csv',
 'authoritative_population_counts.csv','inventory_recount_summary.json','historical_audit_summary.json',
 'DFT_archive_recount.csv','current_cathode_validation_units.csv','generalization_partition_feasibility.csv',
 'cross_material_representation_readiness.csv','microstructure_integration_by_material.csv','microstructure_readiness_decision.json','candidate_source_coverage_supplement.csv','FP_formula_only_comparisons.csv']]
INPUTS += [Path(__file__),OUT/'common.py',OUT/'candidates.py']
if __name__=='__main__':stage('07_comparative_reports_figures',INPUTS,OUTPUTS,work,force='--force' in sys.argv)
