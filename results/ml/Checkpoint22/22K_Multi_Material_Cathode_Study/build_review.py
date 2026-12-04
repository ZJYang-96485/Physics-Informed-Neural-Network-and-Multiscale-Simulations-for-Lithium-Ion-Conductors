"""Execute only review tables/figures through local Jupyter IPC."""
import argparse
import nbformat as nbf
from common import *
environment()

def book():
    md=nbf.v4.new_markdown_cell;code=nbf.v4.new_code_cell
    cells=[md('''# Checkpoint 22K — Multi-material Li/Na cathode comparison
<span style="color:#13294B">**UIUC senior design · December 4, 2026**</span>

**Decision:** retain LMSO, LFP, LCO, olivine NFP and NVP as a comparative portfolio. A common path/particle description is feasible; accurate cross-chemistry effective-transport prediction remains unvalidated. NVP is a literature/MP acquisition member with no local DFT migration path.

This executed notebook documents all CP22K changes: source/hash preservation; CP15–22J inspection; raw BVEL/DFT recount; phase/configuration inventory; twelve-system discovery; static endpoint geometry; source stoichiometry/near-coincidence findings; host-coordinate leads; primary literature and typed experimental evidence; five material studies; XGBoost/GP/AIGINN input and grouped-validation readiness; microstructure/RVE assessment; unweighted selection scorecard and roadmap. Earlier notebooks/results stay unchanged.'''),
      code('''from pathlib import Path
import json
import pandas as pd
from IPython.display import display, Image, Markdown
P=Path.cwd()
def csv(name): return pd.read_csv(P/name)
def js(name): return json.loads((P/name).read_text())
def figure(name):
    display(Image(filename=str(P/'figures'/(name+'.png'))))
    display(Markdown((P/'figures'/(name+'_caption.md')).read_text()))
display(js('selection_policy.json'))
assert not js('selection_policy.json')['scope_change_or_physical_execution_authorized']'''),
      md('''## 1. Source populations and counting units
The complete index is a source-qualified candidate/control inventory. It is not a pooled training set or a count of independent cathodes. Raw archive frame counts and energy ranges were verified without invoking an energy calculator. Repeated configurations, SOC states, supercells and formula aliases remain distinguishable.

The local literature snapshot has 619 multi-ion records (284 Li/Na); its paper reports 621. LiTraj has 867 literal parent IDs/826 coordinate blocks while its paper reports 876 structures. These discrepancies remain unresolved. No missing examples are invented.'''),
      code('''display(csv('authoritative_population_counts.csv')[['population','rows','Li','Na','coordinate_blocking_groups','observation_unit']])
display(csv('composition_framework_publication_counts.csv'))
raw=csv('DFT_archive_recount.csv')
display(raw.groupby(['initial_images','DFT_images','serialized_energy_count']).size().rename('profiles').reset_index())
display(pd.DataFrame({'independently_checked_profiles':[len(raw)],
                      'internally_minimal_profiles':[int(raw.internal_minimum.sum())],
                      'max_range_difference_eV':[raw.source_range_minus_unchanged_label_eV.abs().max()]}))
assert raw.source_range_minus_unchanged_label_eV.abs().max()<1e-9'''),
      md('''## 2. Twelve discovered systems and five selected members
Discovery covers silicates, olivine/maricite phosphates, layered and sodium-rich oxides, spinel, NASICON and other polyanion frameworks, with both Li and Na. Formula-only BVEL/MP/FP leads are not structural/path certificates. The selected Li/Na olivine pair supports a controlled chemistry question; the other selected families supply distinct mechanisms. Larger VOPO4 row counts alone do not establish independence.'''),
      code('''display(csv('candidate_source_coverage_supplement.csv')[['candidate_id','formula','selected','literature_DFT_paths','LiTraj_DFT_paths','exact_DFT_paired_BVSE_paths','quarantined_FP_formula_host_lead_paths','rationale']])
figure('CP22K_01_material_data_coverage')'''),
      md('''## 3. Structural integrity and source correspondence
The static geometry audit uses a complete periodic-image search cross-checked against pymatgen; coordination is explicitly cutoff-dependent. All three NAMP leads have P:O = 0.375 rather than the named compound's 0.25 and nearly coincident periodic P sites near 0.014 Å. This flags the stored representation; it does not prove the original published barriers wrong. Occupancy/conversion/duplicate-site handling requires source review. All historical rows and labels are preserved.

Host-coordinate matching identifies concrete LFP/mp-19017 and LCO/mp-22526 leads. Full mobile occupancy, defect, endpoint and edge matching is still missing, so no new exact DFT–BVSE pair is admitted. All 154 quarantined FP paths were also checked: one LiVOPO4 formula/host lead remains quarantined; none matches the selected five.'''),
      code('''g=csv('candidate_endpoint_geometry.csv')
display(g[g.candidate_id.eq('NAMP')][['source_record_id','endpoint','formula','min_interatomic_distance_A','shortest_pair']])
display(csv('source_integrity_findings.csv').query("candidate_id == 'NAMP'"))
h=csv('BVEL_literature_host_crosswalk.csv')
display(h[h.host_coordinate_match & h.candidate_id.isin(['LMSO','LFP','LCO'])][['candidate_id','literature_or_DFT_record','BVEL_material_id','exact_migration_endpoints_and_image_match']])
figure('CP22K_02_geometry_and_source_integrity')'''),
      md('''## 4. Comparable material investigations and literature evidence
The five reports examine structure, mechanism/dimensionality, DFT/BVSE support, experimental diffusion or conductivity, stability/defects, computational consistency, provenance and particle integration. Numeric experimental evidence remains separate by quantity, specimen and conditions. No apparent diffusivity is renamed ionic conductivity.

- [LMSO investigation](materials/LMSO_Investigation.md)
- [LFP investigation](materials/LFP_Investigation.md)
- [LCO investigation](materials/LCO_Investigation.md)
- [Olivine NFP investigation](materials/NFP_O_Investigation.md)
- [NVP investigation](materials/NVP_Investigation.md)

Primary abstracts/author manuscripts are used where publisher full text is inaccessible. The DOI registry exposes those limits; no inaccessible tables or figures are filled by guesswork.'''),
      code('''refs=csv('literature_evidence_registry.csv')
display(pd.DataFrame({'total_references':[len(refs)],'primary_references':[int(refs.original_research.sum())],
                      'secondary_provenance_references':[int((~refs.original_research).sum())]}))
display(csv('experimental_transport_evidence.csv')[['candidate_id','reference_id','quantity','value_low','value_high','units','temperature_evidence']])
display(csv('experimental_evidence_gaps.csv'))
display(csv('published_computational_transport_context.csv'))
display(csv('selected_material_structure_status.csv'))
assert not csv('experimental_transport_evidence.csv').new_training_eligible.any()'''),
      md('''## 5. Existing XGBoost, GP and AIGINN input readiness
The current 27-scalar interface uses chemistry plus specified-path/endpoints and geometric environment proxies. GP uses the same scalar representation in CP22D. AIGINN denotes project readouts on a frozen published bulk ALIGNN encoder. Saved finite encodings are not proof of cross-material prediction. Zero rows mean absent data, not zero-valued physical features.

The compact inputs omit important carrier/defect populations, electronic/polaron state, accepted defect minima, direction relative to crystal axes, connected kinetic networks and specimen-linked microstructure. Physics-informed features are not proof that a learned output enforces detailed balance or a transport equation. The independent original BVSE preconditioner is separate from optimized BVSE and crystal-level BVEL thresholds.'''),
      code('''display(csv('cross_material_representation_readiness.csv')[['candidate_id','population','records','coordinate_or_conservative_groups','complete_27_scalar_rows','saved_finite_endpoint_encoding_rows','exact_paired_BVSE_rows']])
display(csv('missing_physical_inputs.csv'))
display(js('generalization_readiness_decision.json'))'''),
      md('''## 6. Generalization audit without fitting
The 61-path cohort has 23 coordinate blocks and 12 papers but only four strict connected units; its largest strict unit contains 47 paths. NAMP's three problematic source representations occupy one entire unit. Existing results are not recalculated or rewritten. Populated B partitions share one source paper/protocol; its framework splits are not independent publication-domain validation.

Framework/material/family splits must purge all related configurations and source dependencies. All LMSO B polymorphs are removed for a nominal-material holdout. B has no Na target. In A, testing Na leaves only six Li training paths in one strict unit; testing Li leaves eight Na paths in two units. These are partition sizes, not executed predictive performance or valid transfer demonstrations.'''),
      code('''display(csv('current_cathode_validation_units.csv'))
s=csv('generalization_partition_feasibility.csv')
display(s[s.validation_question.eq('cross_ion')][['population','heldout_unit','train_paths','test_paths','purged_related_paths','train_blocking_groups','test_blocking_groups']])
display(s[(s.validation_question=='leave_one_nominal_material_out') & (s.heldout_unit=='LMSO')])
figure('CP22K_03_generalization_support')
assert not s.model_trained.any() and not s.predictive_performance_reported.any()'''),
      md('''## 7. Microstructure and scale coupling
No selected material has a newly verified atomic–particle–electrode transport tuple. LFP is the strongest phase-separation/channel reference; LCO offers orientation/tracer evidence and specific image leads; NVP offers a Na porous-carbon/GITT comparison. Catalogue rows and 2D microscopy are not acquired representative 3D volumes. Generic Na-cell imaging does not identify NFP or NVP.

The existing NMC532 RVE remains **NO-GO**. Its normalized pore transport cannot be transferred to another cathode's solid-lattice barrier. A consistent future model needs directional rates with endpoint thermodynamics, carrier/correlation conventions, oriented solid tensors, interface laws, separate pore/electronic phases and specimen-consistent boundary conditions. Particle/PFM modeling also requires free energy, interface/elastic parameters and reactions; no such model is fitted or solved here.'''),
      code('''display(csv('microstructure_integration_by_material.csv')[['candidate_id','local_catalogue_scans','distinct_catalogue_sample_IDs','opportunity','exact_atomic_particle_electrode_transport_tuple']])
display(js('microstructure_readiness_decision.json'))
display(csv('multiscale_quantity_and_input_contract.csv'))
assert not js('microstructure_readiness_decision.json')['representative_whole_electrode_coefficient']'''),
      md('''## 8. Selection, roadmap and review decision
The [ten-criterion scorecard](material_selection_scorecard.csv) reports evidence separately with no weighted score. The [roadmap](Future_Research_Roadmap.md) starts with structural-source adjudication, phase/SOC/path recovery for mature comparators, actual Na data acquisition and a later approved validation plan. It preserves LMSO's two CP22J priority assumptions.

**Answer:** a consistent computational framework can express the shared quantities and mechanisms, while material-specific defects, electronic states, networks and microstructure remain explicit. The current evidence does not establish a validated predictor of effective transport across the portfolio. Preserve the frozen models/results and the RVE NO-GO; do not claim optimized synthesis-ready materials from these barriers.

[Source hashes](source_provenance_manifest.csv), [artifact hashes](artifact_provenance_manifest.csv), [actual elapsed time](execution_summary.json), [verification results](verification_tests.json) and [test details](verification_test_log.txt) accompany this notebook. Stage hashes and source-access limitations remain reviewable. No model fit/inference, DFT/NEB/phonon/MD/KMC/PFM job, install, WSL/remote action, new dataset download, commit or push occurs. **Stop for review.**'''),
      code('''display(csv('candidate_discovery_12_systems.csv').query('selected')[['formula','family','portfolio_role','rationale']])
score=csv('material_selection_scorecard.csv')
assert score.composite_score.isna().all() and score.numeric_weight.isna().all()
assert not csv('complete_LiNa_cathode_candidate_inventory.csv').new_training_admission.any()
print('Comparative audit complete. No training or physical calculations; review required before subsequent work.')''')]
    return nbf.v4.new_notebook(cells=cells,metadata={'kernelspec':{'name':'python3','display_name':'Python 3 (CP22K review)','language':'python'},
        'language_info':{'name':'python','version':sys.version.split()[0]},'checkpoint':'22K','model_fits':0,'physical_calculations':0})

def work():
    from jupyter_client import KernelManager
    from nbclient import NotebookClient
    (OUT/'runtime').mkdir(exist_ok=True);os.chdir(OUT)
    km=KernelManager(kernel_name='python3',transport='ipc',cache_ports=False,ip='runtime/k',connection_file=str(OUT/'runtime/kernel.json'))
    km.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}']
    notebook=book();started=now()
    try:
        NotebookClient(notebook,timeout=120,resources={'metadata':{'path':str(OUT)}},km=km).execute(
            env=dict(os.environ,OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1'))
        nbf.write(notebook,OUT/'Checkpoint22K_Review.ipynb')
        dump('notebook_execution.json',dict(started_UTC=started,finished_UTC=now(),executed=True,
            code_cells=sum(c.cell_type=='code' for c in notebook.cells),errors=0,transport='IPC',
            model_fits=0,model_inference=0,physical_calculations=0,new_training_labels=0))
    finally:
        if km.has_kernel:km.shutdown_kernel(now=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--execute',action='store_true');args=parser.parse_args()
    if not args.execute:raise SystemExit('Use --execute; the delivered notebook is an executed review.')
    inputs=[OUT/n for n in ['selection_policy.json','authoritative_population_counts.csv','composition_framework_publication_counts.csv',
      'DFT_archive_recount.csv','candidate_source_coverage_supplement.csv','candidate_endpoint_geometry.csv','source_integrity_findings.csv',
      'BVEL_literature_host_crosswalk.csv','literature_evidence_registry.csv','experimental_transport_evidence.csv','experimental_evidence_gaps.csv','published_computational_transport_context.csv',
      'selected_material_structure_status.csv','cross_material_representation_readiness.csv','missing_physical_inputs.csv',
      'generalization_readiness_decision.json','current_cathode_validation_units.csv','generalization_partition_feasibility.csv',
      'microstructure_integration_by_material.csv','microstructure_readiness_decision.json','multiscale_quantity_and_input_contract.csv',
      'candidate_discovery_12_systems.csv','material_selection_scorecard.csv','complete_LiNa_cathode_candidate_inventory.csv']]
    inputs += list((OUT/'figures').glob('*'))+[Path(__file__),OUT/'common.py']
    stage('08_executed_review',inputs,['Checkpoint22K_Review.ipynb','notebook_execution.json'],work)
