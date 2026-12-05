"""Primary-paper figure analysis, honest access levels and original figure planning."""
import pandas as pd
from common import *
environment()
# Independently paraphrased scientific messages. No published graphic is reused/traced.
PAPERS={
 'LiTraj2025':('publisher-indexed full Results/Methods/captions; direct page intermittently inaccessible','https://www.nature.com/articles/s41524-025-01571-z'),
 'Jia2017':('publisher-indexed full text and figure captions','https://pubs.rsc.org/en/content/articlehtml/2017/ra/c7ra03528d'),
 'Flack2022':('author-manuscript full text/captions through web index; direct PDF GET403','https://orca.cardiff.ac.uk/id/eprint/151729/1/acs.jpcc.2c02013.pdf'),
 'LNMODefects2023':('full 19-page public author copy; Methods and Figures10/11 visually inspected','https://pure-oai.bham.ac.uk/ws/portalfiles/portal/211633684/d3ta00532a.pdf'),
 'Quinzeni2022':('full 12-page public copy; Figures9/10/11 visually inspected','https://pdfs.semanticscholar.org/b3d4/33ab0866bfd51e6801f2811234ffe4d48f91.pdf'),
 'NMCParticle2021':('full 12-page public copy; Figure4 visually inspected','https://d-nb.info/1372186662/34'),
 'NMCCracks2020':('full 13-page author copy; Figure1/Table1 visually inspected','https://discovery.ucl.ac.uk/id/eprint/10114068/1/Heenan_aenm.202002655%28ed%29.pdf')}
FIGURES=[
 ('LiTraj2025','Fig.2 c–i; Table3','Which geometry and fidelity predict an edge property?','edge geometry; profile energy; predicted energy','path/profile/parity/importance','local geometry and lower fidelity','Keep path energy, dataset distributions and held-out parity together.','paired input/energy; descriptors','yes','original paired/parity/SHAP panels'),
 ('LiTraj2025','Fig.3 a','How are bias and protocol dependence visible?','prediction minus reference; TM subset','error distributions','electronic/protocol effects','Show residual direction and relevant subsets, not MAE alone.','OOF errors; source protocol','yes','original residual/generalization plots'),
 ('Jia2017','Figs.4–5;7','How does path direction interact with strain?','direction; strain; profile energy','structure plus path curves','anisotropic local environment','Direction and defect state matter; length alone is insufficient.','four verified LMSO edges; no strain series','partly','geometry/prediction contrast; strain sweep blocked'),
 ('Flack2022','Figs.1–2;6–7','Can one-hop geometry capture many-ion motion?','snapshots; time; directional MSD','trajectory sequences and MSD','Frenkel pairs and channel coupling','Separate static path inference from collective dynamics.','endpoints available; no local MD','partly','multiscale quantities schematic; no synthetic MSD'),
 ('LNMODefects2023','Figs.10–11','How do gate and defect mechanism change migration?','4a/12d gate; reaction coordinate; energy','atomic diagram plus cNEB profiles','vacancy versus interstitialcy','Annotate defect mechanism and energy reference beside paths.','exact LMSO endpoints; no LNMO target images','partly','original LMSO local geometry; no copied LNMO network'),
 ('LNMODefects2023','Figs.7;9','Why does synthesis history affect carriers?','temperature; complex energy/concentration','conditional thermodynamic curves','defect association and trapping','Formation and migration are distinct requirements.','nominal ion density only','no','conceptual missing-input diagram only'),
 ('Quinzeni2022','Figs.9;11–12','How do site occupation and direction change diffusion?','site population; time; temperature; D','trajectory/MSD/Arrhenius panels','occupancy-dependent channel coupling','Preserve temperature, direction and sampling definitions.','typed literature context; no local MD','partly','quantity-compatibility panel; MD curves blocked'),
 ('NMCParticle2021','Figs.1–2;4','Can particle cracking mimic faster intrinsic diffusion?','morphology; exposed area; SOC; apparent D','micrographs plus area/diffusion curves','electrolyte access changes apparent transport','A changing surface area confounds apparent chemical diffusion.','catalogue/morphology context; no matched specimens','partly','multiscale data-gap diagram; no digitized D series'),
 ('NMCCracks2020','Fig.1;Table1;Fig.7','Do defects exist before battery operation?','defect category; depth; reported percent','tomography; distributions','pre-existing particle damage','Quantify morphology before attributing rate differences to lattice transport.','Table1 aggregate percentages; local catalogue only','yes for published aggregates','original reported-percent comparison; no invented tomography')]
PLAN=[
 ('01','01_Dataset_and_Materials','Portfolio and usable evidence','15-system coverage and missing inputs','heatmap','LiTraj2025 Fig.2; CP22L','candidate_model_availability.csv','No formula-only structure identity'),
 ('02','02_Data_Compatibility','Physical targets remain distinct','Admissible uses and qualified population','matrix','LiTraj2025 Fig.2; NMCParticle2021 Fig.4','target_compatibility_matrix.csv','Zero strict directional records'),
 ('03','02_Data_Compatibility','Paired BVSE and DFT ranges','Bias and variation in exact pairs','parity and residual','LiTraj2025 Fig.2 c–d','data/Dataset_C_Exact_Paired_BVSE_DFT_v1.csv','Correlation is not interchangeability'),
 ('04','04_Model_Validation','Nested grouped model comparison','Do models beat the same-population median?','MAE and group bootstrap','Varma2006 Methods; LiTraj2025 Table3','model_metrics.csv','Single-source profile task only'),
 ('05','04_Model_Validation','Held-out prediction parity','Where do errors remain?','six parity panels','LiTraj2025 Fig.2 h','outer_predictions_seed_mean.csv.gz','No external test'),
 ('06','04_Model_Validation','Prediction bias and tails','Do signed errors differ by model/input?','residual distributions','LiTraj2025 Fig.3 a','outer_predictions_seed_mean.csv.gz','No causal interpretation'),
 ('07','04_Model_Validation','Framework versus host chemistry','How hard is unseen-host transfer?','paired generalization bars','Varma2006 Methods; CP22K/L grouping','model_metrics.csv','Host composition is not a complete verified phase'),
 ('08','03_Model_Development','Physical representation ablation','Do local descriptors add useful information?','ablation point chart','LiTraj2025 Fig.2 i','model_metrics.csv','Neural frozen backbone overlap unresolved'),
 ('09','03_Model_Development','Group-wise learning curves','Does more independent training coverage help?','group subsets and MAE','Varma2006 Methods','learning_curves.csv','Fixed three outer splits; not data sufficiency guarantee'),
 ('10','05_Uncertainty_and_Applicability','GP uncertainty and input support','Are nominal intervals informative?','coverage plus error/SD','new persisted GP and held-out errors','GP_nominal_interval_calibration.csv','Conditional Gaussian SD, not externally calibrated'),
 ('11','03_Model_Development','Paired-fidelity strategies','Does auxiliary information beat structure alone?','same-split comparison','LiTraj2025 Table3','model_metrics.csv','Observed BVSE and predicted BVSE have different query costs'),
 ('12','06_Physical_Interpretation','Local descriptors and explanations','Which inputs drive the trained tree?','SHAP importance and interactions','LiTraj2025 Fig.2 i; LNMODefects2023 Fig.10','training_SHAP_by_fold.csv','Association, not physical causation'),
 ('13','06_Physical_Interpretation','LMSO geometry and new predictions','What do the four qualified-limited proposals show?','original atomic projection plus predictions','Jia2017 Figs.4–5; LNMODefects2023 Fig.10','candidate_prediction_summary.csv','Unrelaxed endpoints; no TS/directional label'),
 ('14','07_Microstructure_and_Multiscale','Particle defects before cycling','Why must microstructure enter the design?','published aggregate percentages','NMCCracks2020 Fig.1/Table1','new_literature_microstructure_observations.csv','Two specimens, not universal NMC811 percentages'),
 ('15','07_Microstructure_and_Multiscale','Atomic-to-electrode evidence requirements','Which quantities connect the scales?','original conceptual schematic','Flack2022 Figs.1/7; Quinzeni2022 Fig.11; NMCParticle2021 Fig.4','multiscale_input_contract.csv','Concept only; RVE NO-GO; no new physical simulation')]
def work():
    refs=pd.read_csv(L/'literature_evidence_database.csv');review=[];rows=[]
    access={r['reference_id']:r for r in js(OUT/'reading_copy_access.json')['sources']}
    for r in refs.itertuples():
        level,url=PAPERS.get(r.reference_id,('CP22L metadata, typed evidence and access-limit triage; full paper/figures not independently re-read',r.primary_url))
        review.append(dict(reference_id=r.reference_id,title=r.title,doi=r.doi,new_in_22L=str(r.evidence_origin).startswith('CP22L'),
            review_scope=level,source_URL=url,source_registry_sha256=sha(L/'literature_evidence_database.csv'),
            all_full_text_read=False,full_text_access_not_inferred_from_DOI=True))
    pd.DataFrame(review).to_csv(OUT/'literature_review_66_reference_registry.csv',index=False)
    for ref,fig,question,variables,kind,mechanism,insight,data,exists,original in FIGURES:
        r=refs.set_index('reference_id').loc[ref]
        rows.append(dict(reference_id=ref,paper_title=r.title,doi=r.doi,figure_or_table=fig,scientific_question=question,variables=variables,
            visualization_type=kind,physical_mechanism=mechanism,main_insight=insight,project_analog_data=data,analog_data_available=exists,
            original_figure_plan=original,source_URL=PAPERS[ref][1],access_scope=PAPERS[ref][0],published_graphic_copied=False))
    pd.DataFrame(rows).to_csv(OUT/'literature_figure_inventory.csv',index=False)
    plans=[]
    for number,folder,title,question,kind,basis,source,limit in PLAN:
        plans.append(dict(figure_id=number,folder=folder,title=title,scientific_message=question,literature_basis=basis,data_source=source,
            visualization=kind,audience='senior design presentation and technical report',limitation=limit,status='planned',generation_script='make_figures.py'))
    pd.DataFrame(plans).to_csv(OUT/'figure_planning_matrix_initial.csv',index=False)
    # Reported aggregate percentages are facts, transcribed from the inspected original table.
    categories=['No defect','Internal void','Micro-crack','Bisect','Multi-prong','Prong and shatter','Shatter']
    micro=[]
    for specimen,n,values in [('Material 1',158,[69.8,3.2,7.6,6.3,5.4,3.5,3.2]),('Commercial comparison',401,[65.8,.2,9.2,7.0,8.2,2.5,7.0])]:
        for category,value in zip(categories,values):micro.append(dict(material='NMC811',specimen=specimen,reported_n_particles=n,defect_category=category,reported_percent=value,
            source_DOI='10.1002/aenm.202002655',source_locator='Table1 and Fig1; original PDF page3',condition='pristine printed electrode before operation',
            primary_training_label=False,external_validation_label=False,extraction_after_training_lock=True,
            rounding_or_reporting_sum=sum(values),renormalized=False,source_file_sha256=access['NMCCracks2020']['sha256']))
    pd.DataFrame(micro).to_csv(OUT/'new_literature_microstructure_observations.csv',index=False)
    barriers=[]
    for mechanism,gate,value in [('vacancy','4a',.34),('vacancy','12d',.30),('interstitialcy','4a',.14),('interstitialcy','12d',.12)]:
        barriers.append(dict(material='ordered LiMn1.5Ni0.5O4',mechanism=mechanism,gate=gate,barrier_eV=value,source_DOI='10.1039/d3ta00532a',source_locator='Fig11 and accompanying text; original PDF page13',
            protocol='spin PBEsol+U; Mn3d=3.9eV, Ni3d=6.0eV; 448-atom defect cell; see original Methods for defect charge and settings',
            compatibility='INCOMPATIBLE_TARGET',reason='directional mechanism-specific cNEB versus current nonspin-PBE profile-range task; no exact local structure/path match',
            admitted_to_training=False,external_quantitative_error_permitted=False,discovered_after_training_lock=True))
    pd.DataFrame(barriers).to_csv(OUT/'new_LNMO_directional_barriers_context_only.csv',index=False)
    contract=[('Atomic path','directional free-energy barrier and prefactor; endpoint free energies','k_ij=nu_ij exp(-DeltaG_dagger/kBT)','Profile range alone is insufficient'),
      ('Connected crystal','site populations, reverse rates, correlations and percolation','D tensor from kinetic network / accepted dynamics','No rates, MD or KMC generated here'),
      ('Particle','oriented mobility, phase free energy, elasticity and surface reaction','J=-L grad(mu); D_lab=R D_crystal R^T','No validated tensor or phase-field parameter set'),
      ('Electrode','pore/electronic/CBD phases, interfaces, contact and boundary conditions','charge transport with explicit carrier convention','RVE remains NO-GO; effective coefficients unqualified')]
    pd.DataFrame(contract,columns=['scale','required_inputs','physical_relation','limitation']).to_csv(OUT/'multiscale_input_contract.csv',index=False)
    dump('literature_research_status.json',dict(registry_records_reviewed=66,primary_references_inherited=65,new_22L_references_triaged=32,
        deeper_fulltext_or_indexed_primary_papers=len(PAPERS),new_method_reference=dict(title='Bias in error estimation when using cross-validation for model selection',authors='Sudhir Varma; Richard Simon',year=2006,doi='10.1186/1471-2105-7-91',URL='https://pubmed.ncbi.nlm.nih.gov/16504092/',scope='Methods/conclusion; not a source of battery data'),
        article_graphics_copied=0,full_article_payloads_redistributed=0,new_qualitative_context_after_lock=True,new_exact_external_paths=0,
        SI_status='Published caption/locator references retained; full SI not recovered independently; no guessed supplementary curves',
        all_66_full_papers_read=False,original_figure_plans=len(PLAN),new_reported_microstructure_values=len(micro),new_noncomparable_LNMO_barriers=4))
INPUTS=[L/'literature_evidence_database.csv',OUT/'reading_copy_access.json',Path(__file__),OUT/'common.py']
OUTPUTS=['literature_review_66_reference_registry.csv','literature_figure_inventory.csv','figure_planning_matrix_initial.csv','new_literature_microstructure_observations.csv','new_LNMO_directional_barriers_context_only.csv','multiscale_input_contract.csv','literature_research_status.json']
if __name__=='__main__':stage('07_primary_literature_and_figure_research',INPUTS,OUTPUTS,work)
