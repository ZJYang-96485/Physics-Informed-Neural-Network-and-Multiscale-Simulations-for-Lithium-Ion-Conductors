"""Integrated CP22L research reports; every number has a table/registry source."""
import pandas as pd
from common import *
from portfolio import BASE,REASONS
from selection_validation_micro import MICRO
environment()
def csv(n):return pd.read_csv(OUT/n)
def table(d):return d.astype(object).where(pd.notna(d),'—').to_markdown(index=False,floatfmt='.4g')
def write(n,text):
    p=OUT/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text.strip()+'\n')
def work():
    short=csv('fifteen_material_shortlist.csv');decision=js(OUT/'selection_decision.json');discovery=js(OUT/'discovery_summary.json')
    lit=js(OUT/'literature_research_summary.json');execution=js(OUT/'inference_execution.json');comparison=js(OUT/'comparison_summary.json')
    refs=csv('literature_evidence_database.csv');observations=csv('literature_extracted_observations.csv')
    prediction=csv('candidate_prediction_summary.csv');available=csv('candidate_prediction_coverage_final.csv').set_index('candidate_id')
    micro=csv('microstructure_integration_assessment.csv').set_index('candidate_id');models=csv('frozen_model_registry.csv')
    questions=[
      ('1. Computational universe','13,033 source-qualified computational units: 12,807 BVEL crystal IDs plus source-specific DFT assertions/blocks with overlap handled only where established. The path inventory has 284 literature Li/Na rows, 1,681 LiTraj DFT profiles and 154 quarantined external profiles. No globally certified independent-material count is asserted.'),
      ('2. Next portfolio','15 systems: 11 Li and 4 Na across 9 nominal families; all five CP22K systems retained with limitations. Thirty of 36 curated discovery systems have local computational leads; six are literature extensions. There are10,147 broad redox-composition leads, not 10,147 confirmed cathodes.'),
      ('3. Scientific contributions','Controlled Li/Na olivine and pyrophosphate contrasts; Fe/Mn olivine/silicate contrasts; layered/spinel/fluorosulfate/fluorophosphate/NASICON/tunnel mechanisms. NMC811 anchors the engineering microstructure question. Selection uses six evidence dimensions and explicit scenario sensitivity, never predicted barrier alone.'),
      ('4. Computational evidence','The source/fidelity matrix separates reported Em, PBE profile ranges, optimized BVSE paths, original exact pairs and BVEL thresholds. The 14,525 figure counts checked known-parent source inputs, not complete optimized paths. Local endpoint availability does not establish a stable defect minimum or transition state.'),
      ('5. Literature enrichment',f'{lit["total_references"]} DOI-metadata-verified references, including {lit["primary_references"]} primary papers and {lit["new_primary_references"]} new primary investigations; {lit["typed_numeric_observations"]} typed numeric observations plus computational context and protocol records. Published methods, conditions, original units and access limits are retained.'),
      ('6. Actual predictions','143 actual frozen outputs on 25 existing paths/proposals across 8 systems:7 shortlisted systems plus the two-path LiNiPO4 reserve control. Selected systems with outputs are LMSO, LFP, LMO, LMP, LFSO, Li2FePO4F and olivine NaFePO4. Every unsupported system remains explicit.'),
      ('7. Domain and uncertainty','Exact outer-fold source queries are exploratory within their saved input domain; the four LMSO proposals remain limited by unrelaxed endpoints. Legacy A outputs carry NAMP training-quality limitations; one scalar-envelope violation is out of domain. Three-seed spread is not a calibrated confidence interval.'),
      ('8. Literature comparison','108 replay checks agree with saved outputs within 2 × 10⁻⁵ eV. Same-source profile-range errors are reported separately from external context. Zero new exact external path matches were established; no energy errors are assigned to diffusivity, conductivity, unmatched directional barriers or proposed LMSO paths.'),
      ('9. Future training','The unchanged B/C populations support existing source-specific path questions. Exact paired Li2FePO4F and the limited LMSO archive are useful workflow examples, not new independent datasets. The 61-row legacy cathode corpus requires source adjudication before a revised training population.'),
      ('10. Independent validation','Current A has 4 strict source/framework components, largest47/61; B/C have 826 coordinate groups within one Li-only paper. Publication/family/ion independence is not established by coordinate holdout. New primary observations are reserved before future fitting, but are not qualified DFT test labels.'),
      ('11. Structural/provenance issues','The three NAMP structures are quarantined as new inputs; their anomalous P counts and 0.014 Å P–P distances exist in the pinned raw source and agree with processed geometry. The original DFT/release-conversion cause remains unresolved. NVP still has no recovered local migration pair. LCO/LFSF unique-mover queries are held.'),
      ('12. Microstructure','NMC811 has 31 existing catalogue scans and strong crack/particle literature; LFP/LCO remain strong particle references, with NTMO/NVP useful Na morphology comparisons. No exact new atomistic–particle–electrode tuple is established. Preserve 66/69 numerical pore cases, CBD sensitivity of 16.9–20.9%, and the RVE NO-GO.'),
      ('13. Next priority','Resolve source structures and exact path/protocol correspondence, recover independent same-target Na/family examples, and select a specimen-linked particle study. Persist deployable GP posteriors during a future approved modeling run; no new GP fit is authorized here.')]
    write('Checkpoint22L_Executive_Report.md',f'''# Checkpoint 22L — broad cathode discovery and frozen predictive screening

**Decision: adopt the fifteen-system research portfolio, retain the existing models, and withhold claims of optimized or externally validated effective cathode transport.**

{table(short[['candidate_id','formula','mobile_ion','family','role','actual_ML_inference']])}

{table(pd.DataFrame(questions,columns=['Question','Evidence-based answer']))}

The categories are distinct: scientifically promising family; computationally represented phase/path; a numerically supported frozen-model query; and independently verified transport are separate claims. No candidate is promoted to a synthesis-ready optimum.

Start with the [executed review notebook](Checkpoint22L_Review.ipynb), [selection rationale](Material_Selection_and_Sensitivity.md), [prediction report](ML_Predictive_Screening.md), [literature evidence](literature_evidence_database.csv), [microstructure assessment](Microstructure_Integration_Assessment.md) and [roadmap](Future_Model_Training_Roadmap.md). Each system has a report in [materials/](materials/).

Scope: deterministic descriptor extraction, primary-source investigation and frozen inference only. No model/preprocessing fitting, optimization, physical simulation, installation, historical modification, commit or push. Actual timings and verification are recorded separately; this is not a claimed twelve-hour run. **Stop for review.**
''')
    write('Dataset_Reconstruction_and_Discovery.md',f'''# Dataset reconstruction and broad discovery

The audit re-parses the existing BVEL atomic archive and every stored initial/DFT profile member for 1,681 LiTraj paths. Member hashes, image counts and serialized energy ranges are independently checked. The archive has 1,253 five-image and 428 seven-image profiles; 262 have internal minima. A profile range is therefore not automatically a forward/reverse activation barrier. No calculator is invoked.

{table(csv('authoritative_population_counts.csv')[['population','rows','Li','Na','coordinate_blocking_groups','observation_unit']])}

The 14,525 known-parent BVSE entries are checked source-input frames across 867 literal IDs/826 coordinate groups. They are neither14,525 complete optimized pathways nor DFT labels. The separate optimized BVSE table has 122,421 paths across 11,290 IDs; the original1,681 exact preconditioners remain separate. BVEL thresholds belong to12,807 whole crystals. MP contributes3,190 electrochemical documents, not transport measurements.

The [complete computational inventory](complete_computational_material_inventory.csv) has 13,033 source-qualified material units. The word unit is deliberate: raw source assertions, same-host blocks, literal crystal IDs, polymorphs, SOC states and experimentally independent materials are different objects. Source-qualified coordinate blocking and existing validated parent aliases are retained; formula-only cross-source identity is never asserted. Most BVEL-only crystals still lack globally adjudicated equivalence and cathode role.

A composition screen identifies10,147 redox-element-containing leads. That is a broad discovery filter, not cathode qualification, phase stability or proof of usable transport. [Thirty-six nominal systems](expanded_candidate_discovery.csv) receive explicit source/literature investigation, including 30 with local computational representation and 6 literature extensions. Original electrolyte/unresolved/cathode flags remain unchanged. Every raw path and label is retained.

The local619-record multi-ion source and its621-value publication differ; the local867 LiTraj parent IDs and published876 structures also differ. These remain version/count questions. Repeated calculations, supercells or hops are not counted as new independent synthesized materials. See [framework statistics](independent_framework_statistics.csv), [source path membership](candidate_path_membership.csv) and [formula context leads](candidate_formula_context.csv).

NAMP anomalies are present before the current processing: original source counts disagree with the named host and periodic phosphorus positions are nearly coincident. The new input quarantine preserves the original values and previous results. A fresh unique-mover gate also holds LCO and the three fluorosulfate query records; numerical cached feature completeness does not override structural correspondence.
''')
    write('Literature_Enrichment_Report.md',f'''# Primary literature and extracted evidence

{lit['total_references']} DOI records were independently checked against public Crossref registration metadata; {lit['primary_references']} are primary research and one is a labeled secondary provenance reference. Registration verifies bibliographic identity, not full-text access or physical comparability. {lit['new_primary_references']} primary sources extend CP22K. No full article is copied into the deliverables.

The [evidence database](literature_evidence_database.csv), [typed observations](literature_extracted_observations.csv), [computational protocols](literature_computational_protocols.csv), [published barrier context](literature_published_computational_context.csv) and [category gaps](literature_extraction_gaps.csv) preserve title, full author metadata, journal/year, DOI/URL, composition/phase, method, units, conditions, uncertainty and figure/table locator.

New quantitative evidence includes LiMnPO4 muon jump-model diffusivity at 300K; separate-carrier LNMO conductivity/diffusivity and activation energies; enhanced-sampling LFP/LMP MD; tunnel-oxide MD extrapolations, crystallite sizes and cycling evidence; and silicate preparation/phase conditions. These are typed observations, not newly admitted training labels. Coherent crystallite size is not particle diameter; preparation temperature is not measurement temperature.

Published protocols reveal missing physics. LNMO uses spin-polarized PBEsol+U with Mn 3d 3.9 eV / Ni 3d 6 eV, specified PAWs and a 448-atom defect supercell; it is not the same protocol as nonspin-PBE LiTraj ranges. Enhanced-sampling olivine MD uses a 1120-atom shell model with momentum redistribution and cannot be treated as unbiased experimental diffusion. Tunnel-oxide MD explicitly changes Na-site occupancy and compensation, and its electrochemical trends include morphology/phase effects. Better rate performance need not mean higher intrinsic lattice diffusivity.

Some RSC/Elsevier direct opens/GETs return403, and old author-PDF links redirect. Available primary indexed text, abstracts and one accessible author manuscript supply the stated evidence scope. The [access audit](primary_fulltext_access_audit.csv) records unsuccessful original-page/SI recovery for NVP, NAMP and other targets. No original new atomic path file is admitted. Inaccessible cutoff/U/temperature/trajectory fields remain missing; older DFT values quoted in a new paper are not relabeled as new independent calculations.

The DOI batch initially encountered429 responses. A paced cached retry verified all 66 records. Public bibliographic metadata are retained in `literature/metadata/`; these are not article or dataset payloads. Search/export and measured execution times are distinguished in the execution record.
''')
    write('Material_Selection_and_Sensitivity.md',f'''# Material selection and sensitivity

{table(short[['candidate_id','formula','rationale']])}

Six dimensions are recorded independently: computational availability, structural diversity, atomic transport, cathode/phase relevance, microstructure, and literature/experiment. Evidence levels0–3 describe coverage, not a physical merit scale or probability. No composite weights or fitted ranking are used. The base fifteen were specified independently of prediction magnitudes.

The [scorecard](six_dimension_evidence_scorecard.csv) covers all 36 systems. [Sensitivity scenarios](prioritization_sensitivity.csv) explicitly favor computational readiness or engineering/microstructure through lexicographic priorities. The base portfolio is a controlled-comparison plan. NMC811 can be important despite having no local exact migration path; data-ready Li2FePO4F can be useful despite having only one parent. These are different research roles.

All five prior systems are reassessed and retained. NVP remains acquisition-only; LCO is held for correspondence recovery; LMSO remains the bounded structural pilot; LFP supplies a mature anisotropic comparator; olivine NFP supplies a sparse Li/Na comparison. Li3V2(PO4)3 and NVPF remain strong reserves. The large VOPO4 cohort is a within-paper reserve, not independent publication coverage. LiNiPO4 is an explicitly labeled high-voltage reserve control in frozen replay, not a practical optimized cathode. NAMP stays quarantined as a local input. Full inclusion/exclusion reasons remain in [the qualification matrix](candidate_qualification_matrix.csv).
''')
    write('ML_Predictive_Screening.md',fr'''# Frozen predictive screening

**143 actual scalar predictions, 25 existing paths/proposals, 8 nominal systems; seven are in the final fifteen.** The additional system is LiNiPO4, an explicit reserve control. No target images/energies or conductivity labels are supplied as predictor features.

{table(available.reset_index()[['candidate_id','available_paths','actual_prediction_rows','actual_predicted_paths','actual_inference_executed','explanation']])}

The registry distinguishes three pipelines: legacy CP21 Task A predicts heterogeneous source-reported Em; CP22D B predicts nonspin-PBE sampled-profile range from structural inputs; C predicts the same range with the original exact paired BVSE input. These output contracts are never averaged together. A separate CP21 C all-data neural baseline is seen-record inference, not an OOF comparison.

For a frozen neural model, \(h=f_{{\theta_0}}(\mathcal S)\), \(z=P_{{saved}}S_{{saved}}h\), and \(\hat E=g_{{\phi_0}}(z,x)\). Published encoder, scaler/PCA and readout parameters remain fixed. A uses its original signed endpoint difference; B/C use saved symmetric endpoint features and their original edge/bank inputs. XGBoost uses its saved feature list and native booster. No preprocessing or model is refitted.

NAMP inputs and all unresolved unique-mover records are suppressed. Legacy A's historical training includes three NAMP anomalies, so its new numbers are explicitly diagnostic. The old model’s narrow output spread does not establish physical equivalence or a useful selection ranking. The valid NaFePO4 query uses a Li/Na legacy model; it is not Li-only B/C transfer to Na.

Source B/C queries use the saved outer fold that excludes their coordinate blocking group, with three retained seeds. Four LMSO proposals reuse CP22I's qualified requests and source-verified geometry; endpoints remain unrelaxed and no target is fabricated. 108 replay checks reproduce saved D/I predictions within 2 × 10⁻⁵ eV. New outputs and original raw model values are retained in [the prediction table](candidate_predictions_per_model_seed.csv).

Domain classes are **IN_DOMAIN_EXPLORATORY**, **LIMITED_DOMAIN**, **OUT_OF_DOMAIN**, and **UNSUPPORTED**. The first three classify actual outputs; unavailable material/model rows remain unsupported. Existing training-range and saved projected-coordinate envelopes diagnose support without fitting a new threshold or calibration. Seed standard deviation and model disagreement are heuristic diagnostics, not confidence intervals. Head-training overlap, nominal-material mapping, host composition, source publication, and unresolved encoder-pretraining overlap are distinct fields.

The [four-proposal descriptor contrast](prospective_descriptor_prediction_contrast.csv) links existing LMSO feature variation to frozen outputs. It does not perturb synthetic structures or claim causation. Differences between B/C and XGBoost/neural results preserve disagreements and input/fidelity differences; they are not a new fitted ensemble.

The seven archived development paths support the limited same-target diagnostic below; three seeds do not create 21 independent samples. These selected paths are not a new benchmark, full model leaderboard or external cathode test.

{table(csv('within_source_replay_metrics.csv')[['task','family','paths','candidate_systems','MAE_eV','RMSE_eV','bias_eV']])}

No new exact external path match was established. Experimental/MD diffusivity, ionic conductivity, transport activation enthalpy and unmatched published directional barriers receive no profile-energy error. The [compatibility audit](literature_prediction_compatibility.csv) and [published-barrier audit](published_barrier_prediction_compatibility.csv) document why. Archived GP nominal intervals remain tied to their original records; they are not transferred to new candidates.
''')
    write('Model_Inference_XGBoost.md',f'''# XGBoost inference audit

Native XGBoost boosters and their original feature/preprocessing JSONs are loaded read-only. The [model registry](frozen_model_registry.csv), [artifact hashes](frozen_model_artifacts.csv), [training memberships](frozen_model_training_membership.csv.gz) and [executed lineage](inference_model_artifact_lineage.csv) identify every selected model. All original weights and validation assignments are preserved.

Task A uses12 source-compatible scalar features on 14 new queries; its61-record training has the NAMP quality caveat. D B/C use the saved selected recipes and frozen features, including exact paired BVSE only when C requires it. No new fit, tuning, native feature importance or calibration occurs. Candidate values and failures are retained. The historical non-promotion finding is unchanged; narrow-cohort replay results do not overturn the earlier median/GP comparisons.
''')
    write('Model_Inference_AIGINN_and_Fusion.md',f'''# AIGINN and BVSE-assisted neural inference

The published bulk ALIGNN tensor state remains frozen. Twenty-eight original endpoint structures are newly encoded with the byte-identical CP22D helper, while exact existing B/C/proposal caches are reused where their provenance is verified. No target saddle or midpoint is encoded as a physical transition state. Saved PCA/scalers and trained heads are loaded without fitting.

The term AIGINN refers to the project's neural readouts over frozen ALIGNN features; it does not establish a new PINN or enforcement of a transport PDE. Some heads use only specified-edge scalars beside graph PCs. B/C have Li-only migration supervision. Original signed versus symmetric endpoint conventions are preserved.

The CP21 C baseline is explicitly all-data/seen-path. The older cooperative C ensemble's saved neural weight is {js(OUT/'existing_fusion_weight_audit.json')['neural_weight']}; a zero-neural-weight blend is not described as neural improvement. No new blend weights are created. Separate B/C predictions use the actual retained neural heads and original paired BVSE where required.

Bulk-pretraining structure overlap is unresolved even when a migration readout excludes a parent group. Therefore head-level held-out framework status is not complete cold-structure independence. Seed spread is not predictive calibration. Source IDs, weights, transforms and replay tolerances are exposed in the CSV/JSON manifests.
''')
    write('Model_Inference_GP.md',f'''# Gaussian Process audit and inference limitation

Checkpoint22D's archived equal-group MAEs remain 0.243eV for B and 0.226eV for C on their own evaluated profile-range populations. They are not directly comparable with CP21 neural 0.256 eV or the selected-path replay subset, because populations, inputs and validation differ.

No retained serialized posterior/GP estimator was found in the audited D/C21/20B roots. The worker stores prediction and interval tables but permanently exports XGBoost and neural readouts. Prediction tables alone do not provide (X_{{train}}), posterior coefficients and the covariance factor required for new GP queries. Rebuilding these from training data would be a prohibited fit even with a fixed kernel.

Consequently **new GP candidate inference is unsupported**. [Archived GP/median references](archived_GP_and_median_candidate_references.csv) and [nominal coverage checks](archived_GP_nominal_coverage.csv) remain explicitly archived original-record diagnostics, not executed new GP inference or candidate calibration. See [the search audit](GP_artifact_search.json). Persist a complete GP state in a later approved training/export checkpoint; no surrogate algorithm is silently substituted here.
''')
    write('Independent_Validation_and_Leakage.md',f'''# Independent validation and leakage

The frozen A population retains 61 paths, 23 coordinate blocks and 12 papers, but only 4 strict source/framework connected components; the largest contains 47 paths. NAMP occupies one whole3-path component. No population is revised here. B/C retain826 coordinate blocks in a single Li-only source paper/protocol.

{table(csv('independent_validation_feasibility.csv').iloc[:6][['strategy','population','current_units','practical_support','structural_minimum','limitation']])}

Material-specific proposed counts are in [the feasibility table](independent_validation_feasibility.csv). Withhold all relevant SOC/polymorph/setting aliases, reverse paths, shared endpoints, source publications and low-fidelity parents before future model selection. A formula/host match does not certify a phase and cannot alone prove independence. Family labels are incomplete in the broad corpus; unknown topology is not filled from space group or composition alone.

Every outer-training partition must retain enough independent groups for its inner procedure. At least k disjoint groups is a structural lower bound for k-fold splitting, not a sufficient sample size or power guarantee. B/C lack a second source domain and any Na labels. A purged cross-ion split leaves only 6 Li paths/one unit for testing Na, or8 Na paths/two units for testing Li. These counts cannot support persuasive cross-ion or family-generalization claims.

Source overlap is typed as TRAINING_OVERLAP, RELATED_STRUCTURE_EVIDENCE, METHOD_INCOMPATIBLE or INSUFFICIENT_INFORMATION where applicable. Zero new records qualify as independently matched external DFT path validation. New primary observations are [reserved before future fitting](external_evidence_reservation_registry.csv), but they must pass quantity, phase, defect, path, method and specimen gates first. Encoder pretraining may also contain parent structures; saved migration-head holdout does not remove that representation overlap.
''')
    write('Microstructure_Integration_Assessment.md',fr'''# Microstructure integration and engineering implications

NMC811 is the strongest added engineering anchor: 31 existing catalogue scans plus primary particle/cracking/transport studies. LFP remains the strongest phase-separating/anisotropic particle reference and LCO the strongest orientation/tracer reference. NTMO adds tunnel-axis morphology and site occupancy; NVP adds porous-carbon and process comparisons. Catalogue rows are not downloaded/segmented volumes, and none is linked to an exact atomistic transport specimen.

{table(micro.reset_index()[['candidate_id','catalogue_scans','catalogue_sample_IDs','morphology_opportunity','limitation']])}

All prior numerical results remain unchanged: 66 of 69 bounded pore cases passed; registered CBD reconstruction reduced normalized directional transport by 16.9–20.9%. The later size/spatial/CBD/whole-coating qualification remains **NO-GO**. Numerical convergence of a finite ROI is different from representative whole-electrode transport. NMC532 source geometry is not NMC811. No source coefficient is transferred to another chemistry, and no solver is run.

Physical quantities require separate inputs. An elementary rate has \(k_{{i\to j}}=\nu_{{ij}}\exp[-\Delta G^\ddagger_{{ij}}/(k_BT)]\), consistent with endpoint thermodynamics and reverse events. The current profile-range predictions do not supply that complete rate network. Carrier concentrations depend on defect formation/occupancy, not just nominal mobile-ion atom density. Under a specified carrier convention, \(\boldsymbol\sigma=nq^2\mathbf D_\sigma/(k_BT)\); collective charge diffusion is not automatically tracer or chemical diffusion.

A future particle model needs chemical potential, \(\mathbf J=-\mathbf L\nabla\mu\), thermodynamic/electronic coupling, phase free energy, elastic/interface terms and surface reactions. Rotate an accepted crystal tensor by \(\mathbf D_{{lab}}=\mathbf R\mathbf D_{{crystal}}\mathbf R^T\). Grain boundaries, cracks and CBD/electrolyte phases require their own constitutive and geometric evidence. A pore factor multiplied by an unrelated hop barrier cannot yield effective conductivity.

Practical design variables include channel-direction particle thickness, defect/site populations, cation order, coating connectivity, surface chemistry, grain orientation and crack evolution. Trade-offs must remain explicit: shorter paths can increase reactive area; conductivity gains can be electronic/contact effects; doping can change phase stability and site occupancy as well as geometry. No optimum is claimed from the current model outputs.
''')
    write('NAMP_and_NVP_Structural_Status.md',f'''# Structural issues and recovery status

## NAMP input quarantine

All three original records and six endpoints are compared directly with the CP22K processed geometry. P:O is 0.375 rather than the named compound's0.25; minimum periodic P–P distances are about 0.014 Å. The anomaly exists in the pinned original619 JSON before our processing and agrees numerically with CP22K. This does not prove the published compound or original reported barriers wrong. Whether original run files, occupancy expansion, or source-release conversion caused it is unresolved.

The [quarantine manifest](NAMP_structural_quarantine_manifest.csv) preserves raw hashes, source IDs, formulas, atom pairs, periodic distances and comparison flags. No automatic repair, deletion, new training or query uses these structures. Legacy A models retain their historical training provenance; their outputs carry that caveat. The original publisher page/SI was inaccessible in the bounded access audit, so the causal source question remains open.

## NVP

The local DFT/BVSE path inventory contains no NVP migration pair. Two MP electrode rows are formula-level electrochemical context. Primary Song/Bui/Wang papers identify path/polaron/ordering questions, but original coordinates and exact migration images were not recovered. No Na path or directional barrier is invented. The Li-only B/C contract cannot predict Na directly. NVP remains a useful acquisition/experimental morphology member, not a numerically ready model query.

## LMSO and other source endpoints

Preserve all four 22I/J pathways as qualified with limitations, not NEB-ready. Site 18 already contains the parent image; the verified 0→18 edge remains 4.463 Å with zero additional supercell image. All endpoints remain unrelaxed and no rigorously converged transition state exists. New source queries require a verified unique mover; LCO and LFSF query records fail this gate without being silently discarded from the inventory.
''')
    write('Future_Model_Training_Roadmap.md','''# Proposed next scientific work

This is a review plan, not authorization for new fitting, acquisition or physical jobs.

1. Adjudicate NAMP and recover LCO/LFSF atomic correspondence from original source/run files. Preserve every historical label/result and publish any future corrected population as a separately versioned change set. Resolve the 619/621 and 867/876 snapshot discrepancies without inventing missing records.
2. Establish one path-specific target and phase/defect/electronic protocol. Recover independent endpoints, periodic edges and original images for useful references such as LFP/LMP and Li2FePO4F. Use Li/Na olivine and pyrophosphate contrasts to test mechanisms, with synthesis and phase differences explicit. Obtain actual Na paths for NVP/NTMO/NFPP.
3. Reserve independent framework/material/family/paper evidence before future tuning. Add genuinely new source/framework coverage rather than many hops in one family. Preserve a complete frozen GP posterior during a later approved model export. Keep preprocessing, uncertainty and any low-fidelity pretraining within training partitions.
4. Use the present model disagreements to choose evidence-recovery priorities, not claim an optimized material. Compare frozen structural and paired-BVSE neural predictions only on their compatible range target. Improve missing physical representation—carrier/defect populations, polaron/electronic state, directional connectivity and source preparation—before increasing architecture complexity.
5. Anchor engineering in a specimen-linked study. NMC811 offers the strongest existing image catalogue and crack/orientation literature; LFP/LCO offer clearer particle-transport references. NTMO/NVP provide complementary Na morphology questions. Recover matching SOC/temperature, orientation, interfaces and transport measurement before coupling scales.
6. Preserve the RVE NO-GO. New segmentation, boundary conditions and specimen/volume evidence must satisfy size, spatial, CBD and whole-coating gates before effective coefficients are reported. Qualify rate networks, particle free energy/mobility, electronic/pore phases and reactions separately.

No current candidate is a validated fast-charging or synthesis-ready optimum. The immediate priority is matched structural/transport/specimen evidence and a source-quality decision, followed by a separately approved modeling plan. Stop for review before retraining or physical calculations.
''')
    for cid in BASE:
        row=short.set_index('candidate_id').loc[cid];r=refs[refs.candidate_ids.str.split(';').map(lambda v:cid in v)]
        data=observations[observations.candidate_id.eq(cid)];methods=csv('literature_computational_protocols.csv');methods=methods[methods.candidate_ids.str.split(';').map(lambda v:cid in v)]
        p=prediction[prediction.candidate_id.eq(cid)]
        citations='\n'.join(f'- [{x.reference_id}: {x.title}](https://doi.org/{x.doi}) — {x.evidence_access}; {x.source_limit}' for x in r.itertuples())
        context=csv('literature_published_computational_context.csv');context=context[context.candidate_id.eq(cid)]
        sections=[('DFT/path and phase evidence',f'{row.source_name_DFT_paths} literature scalar records; {row.LiTraj_DFT_paths} LiTraj profiles; {row.source_framework_blocks} source host blocks and {row.LiTraj_coordinate_blocks} LiTraj blocks. They are not experimentally independent phase counts.'),
            ('BVSE and structure inputs',f'{row.BVEL_formula_lead_crystals} BVEL crystal composition leads and {row.exact_original_DFT_BVSE_pairs} original exact pairs. Formula leads do not certify phases, vacancy configurations or hops.'),
            ('MD evidence','Per-paper potential, temperature, time scale and sampling conventions remain separate in the protocol table; unavailable fields are not guessed.'),
            ('Experimental evidence','Typed observations below retain units, temperature, method and conditions. No diffusivity or transport activation energy becomes a migration-energy/conductivity label.'),
            ('Microstructure and stability',micro.loc[cid,'morphology_opportunity']+'; '+micro.loc[cid,'cracking_phase_evolution']),
            ('Particle/PFM readiness',micro.loc[cid,'PFM_particle_inputs_required']+'; '+micro.loc[cid,'limitation'])]
        text=f'''# {row.formula} — material investigation

**Role:** {row.role}. {REASONS[cid]}

{table(pd.DataFrame(sections,columns=['Investigation','Current evidence and limit']))}

## Existing model queries

{table(p[['path_id','task','family','model_series','mean_prediction_eV','seed_SD_eV','applicability']]) if len(p) else 'UNSUPPORTED: no valid local path input for an existing frozen model; no formula-only estimate is generated.'}

Predictions retain their exact task/target contracts. Legacy A has the NAMP training-quality caveat; source B/C replay is from the old development population, not an independent external test. No number is an effective conductivity, diffusion coefficient or proven rate capability.

## Published observations

{table(data[['reference_id','quantity','value_low','value_high','original_units','temperature_K','conditions','source_locator']]) if len(data) else 'Primary evidence is identified, but no fully qualified numeric transport series was recovered for this system. See the evidence database and gaps.'}

## Computational methods and source correspondence

{table(methods[['reference_id','method_class','source_locator','limitation']]) if len(methods) else 'No additional complete per-run protocol/atomic files recovered. Original source labels and phase clues are retained; no VASP/U/temperature defaults are invented.'}

{table(context[['reference_id','method','quantity','values_eV','conditions']]) if len(context) else 'No additional numerical migration barrier is inferred from metadata or a different phase.'}

No newly recovered literature structure/path has verified correspondence to a local target. Composition, polymorph, concentration, charge/spin, method and endpoint/image identity must be reconciled before any numerical comparison or future training admission. Original barriers, MD diffusion, experimental diffusion, conductivity and cell performance remain separate.

## Primary references and access limits

{citations}

See [the evidence database](../literature_evidence_database.csv), [path membership](../candidate_path_membership.csv), [structural input registry](../path_prediction_input_registry.csv), [prediction table](../candidate_predictions_per_model_seed.csv), [microstructure assessment](../microstructure_integration_assessment.csv) and [selection scorecard](../six_dimension_evidence_scorecard.csv).
'''
        write('materials/'+cid+'_Investigation.md',text)
    write('README.md','''# Checkpoint22L — comprehensive cathode discovery

Start with [the executed review notebook](Checkpoint22L_Review.ipynb) and [executive report](Checkpoint22L_Executive_Report.md).

The study includes a reconstructed computational universe, 36 annotated candidate systems, 15 research members, 66 DOI-verified references, typed literature evidence, 67 audited frozen model bundles, 143 actual frozen predictions, input/domain/overlap and comparison audits, 15 material reports, 9 original UIUC figures, microstructure/RVE assessment, quarantine manifest and roadmap. Seven shortlisted systems plus one reserve control have actual predictions. GP has archived results but no retained posterior for new queries. No independent new external path validation is claimed.

From the repository root, using existing environments:

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
.venv/bin/python results/ml/Checkpoint22/22L_Comprehensive_Cathode_Discovery/run_study.py
.venv/bin/python results/ml/Checkpoint22/22L_Comprehensive_Cathode_Discovery/build_review.py --execute
.venv/bin/python results/ml/Checkpoint22/22L_Comprehensive_Cathode_Discovery/finalize.py
.venv/bin/python results/ml/Checkpoint22/22L_Comprehensive_Cathode_Discovery/verify_study.py
.venv/bin/python results/ml/Checkpoint22/22L_Comprehensive_Cathode_Discovery/finalize.py
```

The offline orchestrator resumes completed stages after input/output hashes are verified. It does not rerun network searches, install packages or execute earlier checkpoint mains. Public metadata and primary access audits are cached; `fetch_metadata.py --retry-failed` is an explicit optional network operation. It uses paced requests after 429 responses. Original-page 403 failures remain documented and are not bypassed. Existing isolated ALIGNN Python is used for frozen encoding; no dependency installation occurs. Review notebook execution needs local Jupyter IPC in restricted environments.

Data are separate in [harmonized/](harmonized/) with [a dictionary](harmonized_data_dictionary.csv). Main evidence links: [selection](Material_Selection_and_Sensitivity.md), [models](ML_Predictive_Screening.md), [literature](Literature_Enrichment_Report.md), [validation](Independent_Validation_and_Leakage.md), [microstructure](Microstructure_Integration_Assessment.md), [structural issues](NAMP_and_NVP_Structural_Status.md), [roadmap](Future_Model_Training_Roadmap.md). Source and artifact manifests, actual [execution time](execution_summary.json), [verification results](verification_tests.json) and [test details](verification_test_log.txt) accompany the deliverables. PNG/SVG figures retain source CSVs and captions. Endpoint requests and DOI metadata remain reviewable; transient encoder/publisher/Jupyter caches are ignored.

All historical datasets/models/protocols are read-only. This checkpoint performs frozen inference and deterministic geometry only: no new fits, hyperparameter optimization, physical simulations, software installation, commit or push. Stop for review.
''')
INPUTS=[OUT/n for n in ['fifteen_material_shortlist.csv','selection_decision.json','discovery_summary.json','literature_research_summary.json','inference_execution.json','comparison_summary.json',
    'literature_evidence_database.csv','literature_extracted_observations.csv','candidate_prediction_summary.csv','candidate_prediction_coverage_final.csv','microstructure_integration_assessment.csv','frozen_model_registry.csv',
    'authoritative_population_counts.csv','within_source_replay_metrics.csv','existing_fusion_weight_audit.json','independent_validation_feasibility.csv','literature_computational_protocols.csv','literature_published_computational_context.csv']]
INPUTS += [Path(__file__),OUT/'common.py',OUT/'portfolio.py',OUT/'selection_validation_micro.py']
OUTPUTS=['Checkpoint22L_Executive_Report.md','Dataset_Reconstruction_and_Discovery.md','Literature_Enrichment_Report.md','Material_Selection_and_Sensitivity.md','ML_Predictive_Screening.md',
    'Model_Inference_XGBoost.md','Model_Inference_AIGINN_and_Fusion.md','Model_Inference_GP.md','Independent_Validation_and_Leakage.md','Microstructure_Integration_Assessment.md',
    'NAMP_and_NVP_Structural_Status.md','Future_Model_Training_Roadmap.md','README.md']+[f'materials/{cid}_Investigation.md' for cid in BASE]
if __name__=='__main__':stage('08c_integrated_reports',INPUTS,OUTPUTS,work)
