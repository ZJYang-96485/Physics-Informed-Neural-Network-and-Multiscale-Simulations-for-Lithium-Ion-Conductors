"""Build and execute a review of CP22L data and already-executed frozen inference."""
import argparse
import nbformat as nbf
from common import *
environment()

def book():
    md=nbf.v4.new_markdown_cell;code=nbf.v4.new_code_cell
    cells=[md(r'''# Checkpoint 22L — cathode discovery and frozen ML screening
<span style="color:#13294B">**UIUC senior design · December 4, 2026**</span>

**Decision:** retain a fifteen-system research portfolio, with seven systems supporting actual frozen-model queries. No material is yet a validated optimum for synthesis or fast charging.

This notebook documents every CP22L workstream: raw source reconstruction; 36-system discovery and selection; 32 new primary-literature investigations; verified DOI/typed evidence; frozen-model/artifact audit; deterministic endpoint encoding and actual inference; uncertainty/domain/overlap checks; quantity-safe literature comparisons; harmonization; validation feasibility; NAMP quarantine/NVP recovery; and microstructure/RVE preservation. Earlier datasets, notebooks, weights and validation protocols remain unchanged.

Only frozen inference and deterministic geometry were executed. No model/preprocessing fitting, tuning, physical simulations, installation, Git commit or push. Tables link to reproducible scripts and source hashes.'''),
      code('''from pathlib import Path
import json
import pandas as pd
from IPython.display import display, Image, Markdown
P=Path.cwd()
def csv(name): return pd.read_csv(P/name)
def js(name): return json.loads((P/name).read_text())
def figure(stem):
    display(Image(filename=str(P/'figures'/(stem+'.png')),width=1100))
    display(Markdown((P/'figures'/(stem+'_caption.md')).read_text()))
display(js('selection_decision.json'))
assert js('inference_execution.json')['model_fits']==0'''),
      md(r'''## 1. Reconstruct the computational universe
Source-qualified units are not globally independent experimental materials. Raw BVEL crystals and all 1,681 initial/DFT profiles were parsed again. The 14,525 count denotes checked known-parent **source-input frames**, not complete optimized BVSE paths or DFT labels. The optimized-path index and original exact paired preconditioners remain separate.

There are 1,253 five-image and 428 seven-image DFT profiles; 262 have internal minima. The sampled max–min range therefore cannot automatically become a directional activation barrier. Local 619/published 621 and local 867/published 876 discrepancies remain unresolved.'''),
      code('''display(csv('authoritative_population_counts.csv')[['population','rows','Li','Na','coordinate_blocking_groups','observation_unit']])
display(js('counting_contract.json'))
raw=csv('DFT_archive_recount.csv')
display(raw.groupby(['initial_images','DFT_images','serialized_energy_count']).size().rename('profiles').reset_index())
assert len(raw)==1681 and raw.source_range_minus_unchanged_label_eV.abs().max()<1e-9
display(csv('independent_framework_statistics.csv'))'''),
      md(r'''## 2. Broad discovery and a controlled fifteen-system portfolio
The computational inventory has 13,033 source-qualified units. A broad composition filter flags 10,147 redox-element-containing leads, **not confirmed cathodes**. Thirty of the 36 annotated systems have local computational representation and six extend the investigation through literature. The final portfolio has 11 Li and four Na systems across nine nominal families. All five CP22K systems are reassessed and retained with explicit limitations.

Selection spans chemistry, topology, defects, source coverage and engineering roles; no prediction magnitude enters the ranking.'''),
      code('''display(csv('fifteen_material_shortlist.csv')[['candidate_id','formula','family','role','rationale']])
figure('CP22L_01_material_universe')
figure('CP22L_02_computational_coverage')'''),
      md(r'''## 3. Literature enrichment and conditions
The 66 metadata-verified references include 65 primary papers and 32 new primary investigations. Bibliographic verification does not imply full-text/SI access. Twenty-eight typed observations preserve original units, method, phase, temperature/conditions, uncertainty and source locator; all remain outside training.

Examples include local muon-derived LiMnPO4 diffusion, separate-carrier LNMO conductivity/diffusion, enhanced-sampling olivine MD, tunnel-oxide occupancy/MD/morphology, and silicate phase preparation. Enhanced-sampling diffusion is not unbiased room-temperature diffusion; crystallite size is not particle size. Detailed protocols expose differences from nonspin-PBE LiTraj. Failed publisher/SI access is retained, with no guessed run settings or atomic files.'''),
      code('''display(js('literature_research_summary.json'))
display(csv('literature_extracted_observations.csv')[['candidate_id','reference_id','quantity','value_low','value_high','original_units','temperature_K','conditions','source_locator']])
display(csv('literature_computational_protocols.csv'))
display(csv('primary_fulltext_access_audit.csv'))
assert not csv('literature_extracted_observations.csv').new_training_eligible.any()
figure('CP22L_09_framework_and_literature_coverage')'''),
      md(r'''## 4. Frozen model audit and input contracts
Sixty-seven existing XGBoost/neural bundles are verified. Task A predicts heterogeneous source-reported Em. Tasks B/C predict sampled-profile max–min energy from one Li-only nonspin-PBE source; C additionally requires the exact original independent BVSE preconditioner. Targets are never averaged together.

AIGINN here means project readouts over a frozen published ALIGNN representation. Saved neural parameters, scaler/PCA and heads remain fixed: $h=f_{\theta_0}(\mathcal S)$, $z=P_{saved}S_{saved}h$, $\hat E=g_{\phi_0}(z,x)$. These predictions do not enforce a transport PDE or establish a new PINN. Task A retains signed endpoint differences; B/C retain symmetric differences.

No GP posterior was retained in the audited artifacts, so new GP inference is unsupported. Reconstructing the posterior would be a prohibited fit. Archived GP results remain original-record references. CP21's saved cooperative C neural weight is zero; that blend is not called a neural improvement.'''),
      code('''models=csv('frozen_model_registry.csv')
display(models.groupby(['checkpoint','task','family','candidate_inference_available'],dropna=False).size().rename('bundles').reset_index())
display(js('model_audit_summary.json'))
display(js('existing_fusion_weight_audit.json'))
display(csv('archived_GP_validation_results.csv'))
assert not js('model_audit_summary.json')['GP_new_candidate_inference_available']'''),
      md(r'''## 5. Structural input qualification
Fourteen source endpoint pairs pass the strict unique-mover gate; 28 endpoints are encoded. Six ambiguous source pairs, including LCO and LiFeSO4F, are held. NAMP's three records/six endpoints have anomalous P counts and periodic P–P distances near 0.014 Å already in the pinned raw source. They are quarantined as new inputs without rewriting historical labels or models; the original-run/release-conversion cause remains unknown.

Seven original B/C paths retain their exact source/paired inputs. Four existing LMSO proposals retain CP22I/J geometry; the 0→18 edge is 4.463 Å with zero **additional supercell image**. Parent-image translation is already represented by site 18. Endpoints remain unrelaxed, with no verified transition state. No new paths or intermediates are fabricated. NVP still lacks a local exact migration pair; two MP electrode rows supply only electrochemical context.'''),
      code('''display(js('input_preparation_summary.json'))
display(csv('NAMP_structural_quarantine_manifest.csv')[['source_record_id','endpoint','formula','actual_P_O','min_periodic_P_pair_A','matches_22K_minimum','automatic_repair']])
display(csv('candidate_prediction_coverage_final.csv'))
display(js('NVP_pathway_recovery_assessment.json'))
figure('CP22L_03_missing_inputs')'''),
      md(r'''## 6. Actual predictions and model disagreement
143 scalar outputs were executed on 25 existing paths/proposals across eight nominal systems: seven shortlisted systems plus a two-path LiNiPO4 reserve control. The seed count is not an independent-sample count. A separate CP21 C all-data baseline is explicitly seen-record inference.

Source B/C queries use the stored outer fold excluding their coordinate group and three saved seeds. All 108 D/I replay checks reproduce archived values within $2\times10^{-5}$ eV. Model disagreements are preserved; no new ensemble weights, synthetic perturbations or calibration are fitted. Li2FePO4F is a useful representation-comparison example, not an independently validated material optimum.'''),
      code('''display(js('inference_execution.json'))
display(csv('candidate_prediction_summary.csv').query("candidate_id == 'LFPOF'"))
display(csv('model_disagreement.csv'))
r=csv('frozen_prediction_reproduction.csv')
assert len(r)==108 and r.passed.all()
figure('CP22L_05_frozen_BC_predictions')'''),
      md(r'''## 7. Applicability and training overlap
IN_DOMAIN_EXPLORATORY describes support within saved input envelopes, not physical validation. LIMITED_DOMAIN includes legacy training-quality caveats and unrelaxed proposals; one legacy output is OUT_OF_DOMAIN. Missing qualified inputs remain UNSUPPORTED.

Readout-level held-out frameworks, seen nominal chemistry, host composition and publication overlap are separate fields. Frozen bulk-encoder pretraining overlap remains unresolved. Three-seed spread is a heuristic sensitivity measure, **not a calibrated confidence interval**. B/C do not provide Na transfer predictions. All legacy A outputs carry the historical NAMP-training caveat.'''),
      code('''p=csv('candidate_predictions_per_model_seed.csv')
display(p.groupby(['task','family','applicability']).size().rename('outputs').reset_index())
display(p.groupby(['task','family'])[['training_record_seen','training_framework_seen','training_publication_seen','encoder_pretraining_overlap_unresolved']].sum())
assert p.all_required_features_complete.all() and not p.new_training_or_calibration.any()
figure('CP22L_07_applicability')'''),
      md(r'''## 8. Literature comparison and external evidence
Errors are calculated only for the exact same archived sampled-profile target on seven development paths (three nominal systems, including the reserve control). These selected-path diagnostics are not a new leaderboard or an independent external test. They cannot supersede earlier full-population median/GP results.

No new exact external path match was established. Literature diffusion, conductivity, experimental activation energies and unmatched published barriers have no assigned profile-range error. Differences in phase, vacancy, spin/U, sampling and path definition remain explicit rather than forced into numerical agreement.'''),
      code('''display(csv('within_source_replay_metrics.csv'))
display(csv('published_barrier_prediction_compatibility.csv'))
display(csv('literature_prediction_compatibility.csv')[['candidate_id','reference_id','comparison_classification','reason']])
display(js('comparison_summary.json'))
figure('CP22L_08_replay_and_literature')'''),
      md(r'''## 9. Harmonized architecture and future validation
DFT Em, PBE profile ranges, BVSE optimized ranges/preconditioners, BVEL thresholds, MD diffusion, experimental diffusion/conductivity, electrochemical performance and processing/microstructure remain typed separately. No barrier-to-conductivity conversion is made.

Legacy A has four strict connected units (largest 47/61); B/C have 826 coordinate blocks within one Li-only paper. These do not establish unseen-publication/family/ion generalization. External observations are reserved before future fitting but require exact quantity/phase/defect/path/method correspondence. Additional hops in one framework do not replace new independent framework/source coverage.'''),
      code('''display(csv('future_training_data_readiness.csv'))
display(csv('independent_validation_feasibility.csv'))
display(js('validation_readiness_decision.json'))
assert not csv('external_evidence_reservation_registry.csv').independent_DFT_path_validation_ready.any()'''),
      md(r'''## 10. Microstructure and engineering scope
NMC811 adds 31 existing imaging catalogue scans and strong single/polycrystal/cracking literature, but no exact local atomic path or atomistic–specimen linkage. Catalogue scans are not new segmented volumes. LFP/LCO remain strong particle references; NTMO/NVP provide Na morphology questions.

Preserve the 66/69 passed numerical pore cases, the 16.9–20.9% CBD-related normalized transport decrease, and the later RVE **NO-GO**. A finite converged ROI is not a representative electrode; NMC532 geometry is not NMC811.

Future coupling requires a directional rate network, endpoint thermodynamics, carrier populations/correlations, oriented diffusion tensors, phase free energy, interfaces, electronic/pore transport and surface reactions. Low local migration energy alone cannot specify fast charging or effective ionic conductivity.'''),
      code('''display(csv('microstructure_integration_assessment.csv')[['candidate_id','catalogue_scans','morphology_opportunity','limitation']])
display(js('microstructure_preservation_and_readiness.json'))
display(csv('preserved_RVE_acceptance_gates.csv'))
assert js('microstructure_preservation_and_readiness.json')['new_solver_jobs']==0'''),
      md(r'''## 11. Priorities and review decision
The six-dimensional scorecard and explicit scenario analysis keep scientific diversity, computational readiness and engineering value distinct. The portfolio is a research allocation, not a performance or synthesis ranking.

Next: adjudicate source geometries and target/protocol correspondence; obtain independent Na/family/path evidence; preserve deployable GP state during a later approved modeling run; choose a specimen-linked particle study. Keep LMSO's limited structural pilot and the RVE NO-GO intact.

See the [executive report](Checkpoint22L_Executive_Report.md), [fifteen material investigations](materials/), [roadmap](Future_Model_Training_Roadmap.md), [source manifest](source_provenance_manifest.csv), [artifact manifest](artifact_provenance_manifest.csv), [actual time](execution_summary.json), and [automated verification](verification_tests.json). The [README](README.md) gives resumable commands. This notebook reviews executed outputs; it does not repeat model inference. **Stop for review.**'''),
      code('''figure('CP22L_04_priority_sensitivity')
score=csv('six_dimension_evidence_scorecard.csv')
assert score.composite_score.isna().all() and score.numeric_weight.isna().all()
print('CP22L review complete. No retraining or physical calculations authorized or executed.')''')]
    return nbf.v4.new_notebook(cells=cells,metadata={'kernelspec':{'name':'python3','display_name':'Python 3 (CP22L review)','language':'python'},
        'language_info':{'name':'python','version':sys.version.split()[0]},'checkpoint':'22L',
        'study_model_fits':0,'study_physical_calculations':0,'study_frozen_scalar_predictions':143})

def work():
    from jupyter_client import KernelManager
    from nbclient import NotebookClient
    os.chdir(OUT);(OUT/'runtime').mkdir(exist_ok=True)
    km=KernelManager(kernel_name='python3',transport='ipc',cache_ports=False,ip='runtime/k',connection_file=str(OUT/'runtime/kernel.json'))
    km.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}']
    notebook=book();started=now();tick=time.monotonic()
    try:
        NotebookClient(notebook,timeout=120,resources={'metadata':{'path':str(OUT)}},km=km).execute(env=os.environ.copy())
        nbf.write(notebook,OUT/'Checkpoint22L_Review.ipynb')
        dump('notebook_execution.json',dict(started_UTC=started,finished_UTC=now(),actual_seconds=time.monotonic()-tick,
            executed=True,code_cells=sum(c.cell_type=='code' for c in notebook.cells),errors=0,transport='IPC',
            notebook_model_inference=0,study_frozen_scalar_predictions=143,model_fits=0,physical_calculations=0))
    finally:
        if km.has_kernel:km.shutdown_kernel(now=True)

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--execute',action='store_true');args=a.parse_args()
    if not args.execute:raise SystemExit('Use --execute to produce the executed review notebook.')
    import re
    table_names=sorted(set(re.findall(r"csv\('([^']+)'\)",'\n'.join(c.source for c in book().cells))))
    inputs=[OUT/n for n in table_names]+[OUT/n for n in ['selection_decision.json','counting_contract.json','input_preparation_summary.json','inference_execution.json',
        'literature_research_summary.json','existing_fusion_weight_audit.json','model_audit_summary.json','comparison_summary.json',
        'NVP_pathway_recovery_assessment.json','validation_readiness_decision.json','microstructure_preservation_and_readiness.json']]
    inputs=[p for p in inputs if p.name not in ['source_provenance_manifest.csv','artifact_provenance_manifest.csv']]
    inputs+=sorted((OUT/'figures').glob('*'))+[Path(__file__),OUT/'common.py']
    stage('09_executed_review',inputs,['Checkpoint22L_Review.ipynb','notebook_execution.json'],work)
