"""Review-ready scientific decisions, model cards and reproducibility instructions."""
import pandas as pd,numpy as np
from common import *
environment()
def csv(n):return pd.read_csv(OUT/n)
def table(d):return d.astype(object).where(pd.notna(d),'—').to_markdown(index=False,floatfmt='.4g')
def write(n,text):
    p=OUT/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text.strip()+'\n')
def work():
    metrics=csv('model_metrics.csv');data=js(OUT/'data_readiness.json');summary=js(OUT/'analysis_summary.json');cand=js(OUT/'candidate_inference_summary.json')
    show=metrics[metrics.model.isin(['Median','Ridge','Historical_fixed_GP','XGBoost','GP','AIGINN'])][['scheme','task','model','paths','groups','group_macro_MAE_eV','MAE_eV','RMSE_eV','R2']]
    questions=[
      ('1. Interchangeable data','Only exactly typed, source-consistent records support a shared supervised target. The 1,681 original PBE profile ranges form a separate benchmark; they do not qualify as strict directional barriers.'),
      ('2. Separate sources','Reported Em, external unresolved DFT, BVSE, BVEL, MD, experimental diffusion/conductivity, electrochemical performance and previous ML outputs stay separate. No numerical bias offset or target imputation is applied.'),
      ('3. Qualified DFT population','Strict directional Dataset A: zero qualified records, NO-GO. Separate Dataset P: 1,681 source-verified profile ranges, 826 coordinate groups, 594 conservative host components, one Li-only source; all retained without outlier removal.'),
      ('4. BVSE usefulness','Observed original paired BVSE improves all three model classes under both split schemes; same-source paired bootstrap intervals exclude zero. Direct auxiliary inputs outperform the tested delta/two-stage alternatives. This is not proof of external multi-fidelity transfer.'),
      ('5. Literature compatibility','Zero exact independent path matches are admitted to primary training or quantitative external testing. New LNMO mechanism-specific cNEB values are useful context but incompatible with the current target/protocol.'),
      ('6. XGBoost','New nested-group XGBoost improves over same-population fold-median and mean baselines. This does not overturn historical non-promotion findings on different cathode populations.'),
      ('7. GP','A new optimized exact GP is trained, with all fitted posterior matrices retained. Reloaded predictive means and SD reproduce in-memory inference. Nominal 95% coverage is imperfect and intervals remain broad.'),
      ('8. AIGINN','A frozen-ALIGNN representation plus newly trained physical readout improves strongly over the fixed graph-only ablation. Auxiliary-BVSE three-seed mean gives group MAE 0.228 eV (framework) and 0.244 eV (host). Its difference from GP is unresolved by paired bootstrap.'),
      ('9. Multi-fidelity','Adding observed paired BVSE is supported within this source. Paired delta correction is not consistently better, and the cross-fitted two-stage tree is worse than the direct structural tree. No favorable result is manufactured.'),
      ('10. Framework transfer','Three-fold nested validation covers all 826 coordinate groups. Related source paths/endpoints stay grouped. This is readout-level within-source framework testing.'),
      ('11. Material/family transfer','A stricter union of normalized non-Li composition and coordinate groups tests 594 held-out host components. Verified nominal-family holdout remains NO-GO because topology annotations and independent family/material coverage are incomplete.'),
      ('12. Li/Na transfer','NO-GO. The qualified profile task has zero Na labels. Heterogeneous historical Li/Na Em cannot be silently pooled to manufacture cross-ion training.'),
      ('13. Independent literature','No valid external energy-error calculation exists yet. The locked 28-row literature context is reserved before training but contains no exact path labels. Newly read mechanism/microstructure aggregates are explicitly post-lock context, never external test labels.'),
      ('14. Candidate reliability','136 successful new-model outputs on 11 existing paths/proposals: LMSO, Li2FePO4F and the LiNiPO4 control. Seven source paths are all-data training-overlap inference; four LMSO proposals are limited known-parent geometry. None is a validated synthesis-ready optimum.'),
      ('15. Applicability','Training-scalar envelope checks distinguish support from extrapolation. Known source queries are IN_DOMAIN with training overlap; unrelaxed LMSO proposals are LIMITED_DOMAIN. Missing qualified inputs remain UNSUPPORTED. Zero external calibration is claimed.'),
      ('16. Required physical data','Exact directional minima/TS/path, charge/spin/U and vacancy states; carrier/defect populations; independent Na/source families; directional rate networks; specimen-linked particle and interface parameters.'),
      ('17. Literature figure basis','Seven battery primary papers receive deeper full-text or indexed-Methods/caption review, including four downloaded private reading copies and four visually inspected pages. All 66 prior references are triaged; it is not claimed that all 66 full articles or SI were read.'),
      ('18. Best scientific figures','The paired-fidelity, nested model comparison, host-transfer, GP uncertainty, strategy comparison, LMSO geometry and multiscale requirements panels form a seven-figure storyboard.'),
      ('19. Presentation assets','Fifteen original major figures are exported as 300-DPI PNG and vector PDF/SVG, with captions, interpretations, source hashes and model versions. Final raster/vector QA is separately recorded.'),
      ('20. Unsupported visuals','No new MD/MSD trajectory, strain-response sweep, experimental conductivity parity, verified family/Na/publication leaderboard, real crack evolution, matched 3D specimen or external-accuracy plot can be generated from current evidence.'),
      ('21. Atomic to microstructure','Rates require directional free energies/prefactors and connectivity; particle models need oriented mobility, free energy, interfaces and reactions. Apparent diffusion can change when cracking changes exposed area; it is not an intrinsic barrier measurement.'),
      ('22. Physical investigation priority','Retain LMSO as the geometry pilot, and prioritize matched LFP/LMP directional references for chemistry controls. LNMO offers explicit gate/defect mechanisms; NMC811 remains the strongest imaging/microstructure anchor. Recover exact inputs before launching calculations.'),
      ('23. Integrated optimization priority','Resolve the target/protocol and independent-source gap, then obtain a specimen-linked atomic/particle/electrode dataset. More paths from the same source or a more complex head alone will not validate effective cathode transport.')]
    write('Checkpoint22M_Executive_Report.md',f'''# Checkpoint 22M — model development and scientific figures

**New models successfully learn the existing same-source migration-profile target. Strict directional cathode-barrier training and independent external validation remain NO-GO.**

The completed, independently versioned study includes {summary['completed_fit_calls']} recorded successful fit calls, 18 nested outer task jobs, three deployment task jobs, training-group learning curves, a reproduced historical fixed-GP recipe on new splits, persisted optimized GP posteriors, three neural seeds, and 136 successful candidate outputs. A 24-fit failed pilot is recorded separately and is not part of the final result population. Neural backbone weights remain frozen. No physical simulation or historical modification occurs.

{table(show)}

These are new comparisons on identical 1,681-record populations, not a leaderboard combining CP19, CP21 and CP22D results. Auxiliary-BVSE AIGINN has the smallest point estimate among the three current main models; paired uncertainty does **not** establish it as better than GP. Adding original BVSE improves all three models within both split schemes. External-source and Na claims remain unsupported.

{table(pd.DataFrame(questions,columns=['Required question','Evidence-based answer']))}

Start with [the executed review](Checkpoint22M_Review.ipynb), [compatibility](Data_Interchangeability.md), [model comparison](Model_Comparison.md), [model cards](model_cards/), [candidate table](candidate_predictions_per_seed.csv) and [presentation storyboard](figures/08_Presentation_Selection/README.md). The [README](README.md) gives resumption and verification commands. **Stop for review before further development or physical work.**
''')
    write('Data_Interchangeability.md',fr'''# Scientific compatibility and versioned datasets

{table(csv('target_compatibility_matrix.csv'))}

Dataset A is an explicitly empty, schema-preserving strict directional-barrier table. This is an evidence qualification decision, not a statement that published NEB calculations are invalid. Dataset P is the separately named same-source sampled-profile benchmark: 1,681 original labels and exact original BVSE preconditioners, 826 coordinate groups and 594 host components. The raw release contains 1,253 five-image and 428 seven-image profiles; 262 have internal minima. No rigorously converged saddle/directional convention is independently established across the population.

The [fresh authoritative recount](authoritative_source_counts.csv) reads the original 619-record JSON, Li/Na source audit, original ZIP indexes/member names and source registries. All 284 source Em labels agree with the raw JSON. Unchanged ZIP hashes link to the complete independent CP22L image/energy audit; CP22M does not claim a second full atomic-image energy parse.

For stored image energies, $y=\max_i E_i-\min_i E_i$. A directional activation barrier instead needs $E^\ddagger-E_{{initial}}$ or $E^\ddagger-E_{{final}}$, with verified stable endpoints and transition state. These are generally different quantities. Profile maxima, endpoint differences, defect formation energies, MD activation energies and experimental transport are not pooled.

Dataset B retains literature DFT context and an empty strictly comparable admission table. The exact-pair Dataset C preserves the original independent preconditioner; optimized BVSE (122,421 paths), BVEL (12,807 crystals) and 14,525 known-parent source-input frames remain distinct products. Dataset D has eight experimental diffusion observations and one conductivity observation, with temperature/conditions retained; MD and activation energies are separate. Dataset E records processing/morphology evidence and explicit specimen gaps. These small transport registries are not forced into a neural task.

Electronic protocol, PAW, U, magnetism, charge/vacancy state and convergence differences are exposed as missing metadata and source strata. Since only one source is admitted to P, a learned protocol-offset feature is not identifiable; no arbitrary correction is applied. NAMP's three records are excluded from every new training population; original bytes/labels and old results remain intact. The 143 CP22L predictions are never used as supervised labels. See [the source-to-admission manifest](data_admission_and_exclusion_manifest.csv) and [feature provenance](feature_provenance_and_leakage.csv).
''')
    write('Validation_and_Generalization.md',f'''# Locked validation and generalization limits

The split and external-context files were hashed before final training. Framework splits keep coordinate aliases, repeated paths and shared source endpoints in one group. Host-chemistry splits union these groups with identical normalized non-Li composition, giving 594 disjoint components. Three outer folds and two inner folds use deterministic GroupKFold. Scalers, graph PCA, kernel optimization and feature/model selection fit inside training partitions. Neural epoch selection uses a separate 15% group holdout within the current fit partition, followed by refitting that partition for the selected epoch count.

The primary 826-group split measures readout-level within-source framework transfer. The 594-component split is a conservative chemistry test; it is not a certificate of experimentally independent phases or full structural-family generalization. Both cover all 1,681 records. Family labels are incomplete and are not invented from formula or space group. Publication holdout and Li/Na transfer are NO-GO: one compatible source and zero Na target records.

The frozen bulk ALIGNN encoder may have seen parent structures in its original pretraining. This unresolved overlap is distinct from supervised migration-target holdout. Neural heads and PCA are trained without outer labels, but a readout-level held-out group is not guaranteed complete cold-structure independence.

Reported intervals resample validation-group errors 1,000 times. They summarize same-source evaluation variation and do not capture every source, split or training uncertainty. Three neural seeds do not triple the sample count. The external context is locked but contains zero exact independent path targets. Post-lock literature extraction remains descriptive and is never used to tune or verify numerical energy accuracy.

Learning curves refit subsets using configurations selected from the full outer-training population. They show fixed-configuration data-subset sensitivity, not a fully nested estimate of performance attainable with only that smaller labeling budget.

See [feasibility](validation_feasibility.json), [outer assignments](locked_outer_splits.csv), [inner assignments](locked_inner_splits.csv), [fit lineage](all_fit_lineage.json) and [paired bootstrap comparisons](paired_bootstrap_vs_median.csv).
''')
    write('Model_Comparison.md',f'''# Same-population model comparison

{table(show)}

XGBoost, optimized GP and the three-seed AIGINN mean improve over median/mean baselines on this source-specific profile task. The graph-only neural and three-scalar tree ablations are prespecified fixed recipes, while the full models use nested selection. Thus the comparison supports the usefulness of richer physical representation, without claiming a perfectly isolated architecture-only effect. Ridge and the reproduced fixed GP remain useful complexity controls.

The historical GP implementation is recovered from CP21/22D: constant amplitude one, Matérn 3/2 length scale equal to the square root of the variable feature count, fixed white-noise 0.05, normalized targets and no optimizer. It is refitted on the newly locked partitions; its old 0.243/0.226 eV scores are preserved as historical results and are not expected to reproduce under different splits/recipes.

The new GP chooses Matérn 3/2 versus RBF in inner grouped validation and optimizes kernel amplitude, isotropic length scale and noise by bounded marginal likelihood within each fit partition. All {summary['GP_optimized_fits']} optimized fits report convergence in their stored optimizer records. Its posterior is exported and restored directly without fitting. Neural models train new regularized heads on a fixed published encoder; this is not end-to-end GNN fine-tuning or a PINN.

Point estimates alone do not select an overall winner. AIGINN-versus-GP paired differences cross zero in the bootstrap intervals. All models still miss some high-range paths; negative extrapolations in unconstrained classical/delta variants are retained and counted, not silently clipped. Direct neural range heads enforce nonnegative outputs through softplus. No source-independent, family, Na or effective-conductivity model is established.
''')
    write('Multi_Fidelity_Ablation.md',fr'''# Paired-fidelity and feature ablation

{table(csv('multi_fidelity_paired_comparisons.csv'))}

The three tasks share exactly the same outer paths. Structural models use 27 reversal-safe physical scalars; neural readouts additionally use training-only PCs of frozen endpoint embeddings. Auxiliary models add the **original exact paired BVSE input**. Delta models learn $y_{{DFT}}-y_{{BVSE}}$ and add the observed BVSE value back at prediction. These are distinct fidelity levels, not mixed labels.

The common DFT fold-median and mean references are identical across all three tasks. Raw-BVSE plus a fitted residual intercept is separately labeled Residual_Median/Residual_Mean; it is not confused with a constant DFT baseline.

The two-stage tree first predicts BVSE from structural inputs. Its high-fidelity residual training targets subtract group-out-of-fold low-fidelity predictions, avoiding training on in-sample low-fidelity outputs. The query uses only structure. This is a controlled paired-fidelity stacking experiment on the 1,681 exact pairs, not a claim of pretraining on all 122,421 optimized BVSE paths.

Observed-BVSE auxiliary information improves XGBoost, GP and AIGINN under both schemes. The tested delta formulations do not outperform their direct auxiliary counterparts consistently; the two-stage tree is worse than direct structural XGBoost. More elaborate fusion is therefore not promoted. These outcomes and all disagreements remain visible.
''')
    write('External_Verification_and_LiNa.md','''# External verification and Li/Na readiness

**NO-GO for numerical external DFT verification, publication holdout, verified family holdout and Li-to-Na transfer.**

The pre-fit literature lock contains 28 typed observations but no exact matched directional/profile target. Experimental diffusion, conductivity, activation enthalpy and electrochemical performance are method-incompatible with the current profile-range output. The two older literature barrier-context rows lack exact local phase/defect/path correspondence. No misleading energy errors are computed.

Four additionally read LNMO cNEB values distinguish vacancy and interstitialcy mechanisms and gates. They are explicitly post-lock descriptive evidence, incompatible with nonspin-PBE profile ranges, and never admitted to training or external test scoring. NMC811 particle-defect percentages likewise describe specimens rather than atomic energy labels.

The qualified P task is Li-only. Historical mixed-ion source Em records preserve Na evidence but lack harmonized target/protocol qualification and sufficient independent connected units; they are not pooled to manufacture a Na neural network. Eight experimental diffusion values and one ionic-conductivity value cannot independently support the proposed multi-material transport model.

Future external admission must verify phase/SOC, charge/spin/U, vacancy state, endpoint/edge/image identity and target definition, then lock the record before any tuning. Related-structure context and training overlap remain separate from independent evidence.
''')
    write('Candidate_Predictive_Screening.md',f'''# Candidate-level new-model screening

{table(csv('candidate_model_availability.csv'))}

There are {cand['actual_scalar_outputs']} successful outputs on 11 existing paths/proposals across three nominal systems. Two are in the fifteen-system portfolio: LMSO and Li2FePO4F. LiNiPO4 remains the explicit reserve/control. Seven original paths are all-data training-overlap inference, with separate outer OOF errors available; four LMSO paths are prospective geometry from a seen parent/material.

No new formula-only or arbitrary MP-crystal estimate is generated. The fourteen legacy-A source endpoint pairs from 22L are a different input/target contract: an identified mover alone does not supply every verified proposed-edge and paired-BVSE input of P. Their historical predictions remain preserved, not reinterpreted as new profile outputs. Thirteen portfolio systems remain unsupported by the new pipeline.

Every output records path/framework/polymorph, model-state hash, input completeness, training overlap and scalar-range support. GP gives conditional observation SD; neural seed spread is not a confidence interval; XGBoost has no calibrated interval. All four unrelaxed proposals remain LIMITED_DOMAIN, never NEB-ready or validated directional barriers. No migration path/intermediate/label is invented. Values cannot rank synthesis readiness, effective conductivity or electrode rate capability.
''')
    write('Literature_Figure_Research.md','''# Literature-led figure selection

All 66 prior reference entries and access/evidence annotations are triaged, including the 32 new CP22L papers. Seven battery primary papers receive deeper full-text or publisher-indexed Methods/caption review. Four public reading copies are available privately; four pages containing key figures/tables were visually inspected. Direct Flack PDF retrieval and some publisher/SI opens failed. **It is not claimed that all 66 full papers or supplementary documents were read.** The review registry exposes the access level for every reference.

The figure inventory records exact identifiers, variables, mechanisms and available project analogs. LiTraj's edge/profile/parity and feature panels motivate matching our geometry and fidelity comparisons. Jia's direction/strain panels motivate a verified LMSO geometry view while an unsupported strain sweep is withheld. Flack and Quinzeni show why correlated, directional and temperature-dependent dynamics cannot be reduced to one static path. Cen's gate/defect diagrams motivate mechanism-specific source contracts. Trevisanello's morphology/area/apparent-diffusion comparison and Heenan's pre-operation defect categories motivate the microstructure gate.

Varma and Simon's nested-selection methods (DOI 10.1186/1471-2105-7-91) support keeping tuning entirely within outer training populations. No figures are copied, traced or adapted. The original 15-figure library uses project results, independently plotted published numerical facts or an explicitly conceptual schematic. Reading copies and rendered source pages stay ignored and are not redistributed. Source locators and SHA hashes accompany the new aggregate observations.

No synthetic MD/MSD, missing strain response, digitized apparent-diffusion series, experimental conductivity parity or fictitious crack evolution is created to fill a figure slot. The seven-figure presentation storyboard links actual generated assets and captions.
''')
    write('Physical_Mechanisms_and_Microstructure.md',r'''# Physical interpretation and engineering connection

The evidence supports local geometry and independent low-fidelity inputs as useful predictors within one computational source. The auxiliary tree often uses the original BVSE range, local space, hop geometry and neighboring chemistry. SHAP describes fitted associations with correlated features; it does not prove causal control of a real material. Training explains scalar profile ranges, not a complete directional transport network.

An elementary event needs $k_{ij}=\nu_{ij}\exp[-\Delta G^\ddagger_{ij}/(k_BT)]$ and compatible reverse rates/endpoint thermodynamics. Defect formation and association determine mobile carrier populations; nominal Li number density is not a measured carrier density. A macroscopic diffusion tensor also depends on correlated hops, occupation and connectivity. Under a stated carrier convention, $\boldsymbol\sigma=nq^2\mathbf D_\sigma/(k_BT)$ uses collective charge diffusion, not automatically tracer or chemical diffusion.

Particle transport needs oriented mobility, chemical potential and surface reactions. Phase-field work additionally needs free energy, interface and elastic parameters. A changing exposed area can change an apparent diffusion estimate without changing intrinsic lattice mobility. NMC811 published aggregate defect percentages show why specimen processing and morphology must be measured. Their reported totals are not renormalized; they are not universal constants or new local tomography.

The established 66/69 finite pore-transport cases and 16.9–20.9% CBD-related normalized decrease remain historical numerical results. The later size, spatial, CBD and whole-coating RVE qualification remains **NO-GO**. NMC532 source geometry cannot be relabeled NMC811. No RVE factor is multiplied by a predicted hop energy to manufacture effective conductivity.

Design variables for a later specimen-linked study include channel-direction particle thickness, site/defect populations, orientation, grain boundaries, surface chemistry, exposed area and crack evolution. No current output establishes an optimized stable/synthesizable or fast-charging material. Keep LMSO as a limited geometry pilot, mature LFP/LMP as controlled references, LNMO as a gate/defect mechanism reference, and NMC811 as the particle/microstructure anchor. Physical calculations remain outside this checkpoint.
''')
    write('Future_Research_Roadmap.md','''# Next scientific priorities

1. Recover exact directional endpoints, transition-state convergence, phase/charge/spin/U and source run files for independent cathode references. Keep the profile benchmark separate. Resolve NAMP without guessed repairs and preserve NVP's missing-path status.
2. Lock new external source/framework targets before further tuning. Add genuinely independent Li and Na families rather than more hops within the same source. Verify topology and source provenance before family/publication/cross-ion tests.
3. Retain the new GP deployment posterior and the neural/physics readouts as reproducible profile tools. Observed-BVSE auxiliary inputs are the supported refinement; the tested two-stage/delta alternatives are not a demonstrated advance. Use additional source coverage to test whether this result transfers.
4. Qualify one specimen-linked particle study. LFP/LMP offer controlled anisotropic chemistry; LNMO offers explicit gate/defect mechanisms; NMC811 offers imaging/cracking evidence. Obtain direction, SOC, temperature, carrier/defect and surface/interface information before coupling scales.
5. Preserve RVE NO-GO until size/spatial/CBD/whole-coating qualification is demonstrated. Acquire valid particle constitutive/free-energy and interface data before any phase-field or effective-transport simulation. No physical job is authorized by this report.

Stop for review. The next useful step is independent physical/structural evidence and a source-quality decision, not simply a larger neural head.
''')
    for family in ['XGBoost','GP','AIGINN']:
        text={'XGBoost':'Two conservative depth-2/3 boosted-tree configurations, selected only by inner group MAE. Equal-group training weights; 27 physical inputs, optional original paired BVSE. Native TreeSHAP additivity is checked.',
          'GP':'Exact normalized Gaussian process with training-only StandardScaler, constant × Matérn 3/2 or RBF plus learned WhiteKernel and small jitter. Kernel class chosen inside inner groups; bounded likelihood optimization uses no outer labels. Persisted X_train, alpha, packed Cholesky, normalization and kernel parameters support direct no-fit inference.',
          'AIGINN':'New regularized MLP heads over a frozen published bulk ALIGNN representation. Training-only scaling/randomized 16-PC projection plus symmetric physical scalars; three seeds. Positive softplus direct head enforces only nonnegative range, not a kinetic PDE. Paired residual heads are unconstrained and may yield negative final extrapolations. Epoch selection is nested inside each fit partition.'}[family]
        write('model_cards/'+family+'.md',f'''# CP22M {family}

**Target:** nonspin-PBE sampled-profile max-minus-min energy range (eV). Not directional NEB, diffusivity, conductivity, synthesis probability or electrode rate capability.

{text}

Training population: 1,681 exact source paths, 826 coordinate groups, 594 conservative host components, Li-only, one publication. No new external DFT label, NAMP record or CP22L prediction is used as ground truth. Whole qualified computational population is used, not only the fifteen-system portfolio.

Outer comparison: three grouped folds, two inner folds, framework and host-chemistry schemes. Model/protocol versions and exact training IDs are in each `jobs/*/models/*/model.json`. All-data deployment refits are distinct from OOF models. Use `models.predict_saved(folder, feature_frame, frozen_embeddings, return_std=True)` for inference; this restores state without fitting. Missing inputs are errors, not imputed zeros.

Uncertainty: GP supplies conditional Gaussian observation SD. Neural three-seed spread is a sensitivity diagnostic. Trees do not provide a calibrated interval. No uncertainty is externally calibrated. Frozen-encoder pretraining overlap remains unresolved for neural models.

Known limits: heterogeneous cathode role, source/snapshot and electronic-protocol dependence; no Na/family/publication validation; unrelaxed LMSO proposal limitations; unresolved stable-site/TS qualification; unsupported new structures without exact input descriptors. Training success is separate from external physical reliability.
''')
    dictionary=[]
    for file in sorted((OUT/'data').glob('*.csv*')):
        for col in pd.read_csv(file,nrows=0).columns:
            dictionary.append(dict(dataset=str(file.relative_to(OUT)),column=col,units='eV' if col in ['target_eV','BVSE_input_eV'] else ('angstrom' if col.endswith('_A') else ('angstrom^3' if col.endswith('_A3') else 'source-defined or identifier; see provenance')),
                semantic_role='supervised target, profile range only' if col=='target_eV' else ('independent low-fidelity input/target' if col=='BVSE_input_eV' else ('identifier/group/context; excluded from predictor' if col in ['source_record_id','material_id','structure_group','candidate_id','family','composition_group','publication_id','formula','normalized_composition','spacegroup_number','spacegroup_symbol'] else 'typed source descriptor or metadata')),
                definition_source='CP21 feature definitions, CP22D symmetry aliases, source record or CP22L typed evidence; feature_provenance_and_leakage.csv'))
    pd.DataFrame(dictionary).to_csv(OUT/'harmonized_data_dictionary.csv',index=False)
    write('README.md','''# Checkpoint 22M

Start with [the executed review](Checkpoint22M_Review.ipynb) and [executive report](Checkpoint22M_Executive_Report.md). The new models predict a separately named **DFT sampled-profile range**. Strict directional Dataset A and numerical external verification remain NO-GO.

From the repository root, using existing environments:

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
.venv/bin/python results/ml/Checkpoint22/22M_Multi_Material_Model_Development/run_study.py
.venv/bin/python results/ml/Checkpoint22/22M_Multi_Material_Model_Development/build_review.py --execute
.venv/bin/python results/ml/Checkpoint22/22M_Multi_Material_Model_Development/finalize.py
.venv/bin/python results/ml/Checkpoint22/22M_Multi_Material_Model_Development/verify_study.py
.venv/bin/python results/ml/Checkpoint22/22M_Multi_Material_Model_Development/finalize.py
```

The offline orchestrator resumes only when input/output hashes agree. Changed scientific code invalidates its stages. Network reading-copy acquisition is optional and explicit in `fetch_reading_copies.py`; it is not run by the offline orchestrator. The literature curation remains usable if private reading copies are unavailable; the original inspected source hashes and public URLs remain recorded. No package installation is needed.

New models live under `jobs/`; each model state has exact training IDs, transforms and target metadata. GP has a portable packed-Cholesky posterior; neural heads have tensor weights and frozen-feature transforms; XGBoost has native booster JSON. `models.predict_saved` does not fit. Deployment models are all-data refits selected by their own inner grouping, not outer-score winner selection. `all_fit_lineage.json` records successful fits; stage attempt history and execution issues preserve failures and actual timing.

The seven-figure [presentation storyboard](figures/08_Presentation_Selection/README.md) links original 300-DPI PNG, vector PDF/SVG and captions. Full article copies and intermediate render caches stay ignored; final tables, model states, posterior arrays, figures and review evidence remain visible for supplementary review.

Main reports: [compatibility](Data_Interchangeability.md), [validation](Validation_and_Generalization.md), [models](Model_Comparison.md), [fidelity experiments](Multi_Fidelity_Ablation.md), [external/LiNa limits](External_Verification_and_LiNa.md), [candidates](Candidate_Predictive_Screening.md), [literature figure research](Literature_Figure_Research.md), [mechanisms/microstructure](Physical_Mechanisms_and_Microstructure.md), [roadmap](Future_Research_Roadmap.md), [model cards](model_cards/).

Source/artifact manifests, [hardware](hardware_resources.json), [actual time](execution_summary.json), [tests](verification_tests.json), [raster/vector QA](figure_review.json) and [preservation](preservation_verification.json) accompany the result. New ML fitting is authorized and executed. No DFT/NEB/MD/phonon/KMC/PFM or other physical simulation, installation, historical change, Git commit or push occurs. Stop for review.
''')
INPUTS=[OUT/n for n in ['model_metrics.csv','data_readiness.json','analysis_summary.json','candidate_inference_summary.json','target_compatibility_matrix.csv','multi_fidelity_paired_comparisons.csv','candidate_model_availability.csv','feature_blocks.json','literature_research_status.json','common.py']]+[Path(__file__)]
INPUTS+=sorted((OUT/'data').glob('*.csv*'))
OUTPUTS=['Checkpoint22M_Executive_Report.md','Data_Interchangeability.md','Validation_and_Generalization.md','Model_Comparison.md','Multi_Fidelity_Ablation.md','External_Verification_and_LiNa.md','Candidate_Predictive_Screening.md','Literature_Figure_Research.md','Physical_Mechanisms_and_Microstructure.md','Future_Research_Roadmap.md','README.md','harmonized_data_dictionary.csv']+[f'model_cards/{m}.md' for m in ['XGBoost','GP','AIGINN']]
if __name__=='__main__':stage('10_integrated_reports_and_model_cards',INPUTS,OUTPUTS,work)
