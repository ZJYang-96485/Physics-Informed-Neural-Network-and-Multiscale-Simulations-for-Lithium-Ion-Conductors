"""Read frozen outcomes and write the integrated scientific interpretation."""
from pathlib import Path
import json,sys
import numpy as np
import pandas as pd
OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT))
from preflight import verify,log

def mdtable(frame):
    frame=frame.copy()
    for c in frame.select_dtypes(include='number'):frame[c]=frame[c].map(lambda x:f'{x:.4f}' if isinstance(x,(float,np.floating)) else str(x))
    return '| '+' | '.join(frame.columns)+' |\n| '+' | '.join('---' for _ in frame.columns)+' |\n'+'\n'.join('| '+' | '.join(str(v).replace('|','/') for v in row)+' |' for row in frame.itertuples(index=False,name=None))+'\n'

def main():
    verify();b=pd.read_csv(OUT/'Validation/cathode_modeling_table.csv');x=pd.read_csv(OUT/'XGBoost/model_comparison.csv');h=pd.read_csv(OUT/'Hybrid/hybrid_model_comparison.csv');p=pd.read_csv(OUT/'XGBoost/fold_predictions.csv');hp=pd.read_csv(OUT/'Hybrid/fold_predictions.csv')
    xmain=x[(x.seed==404)&x.model_id.isin(['Median','BalancedMedian','Ridge','GP','X0_CP19_fixed','Nested_selected'])].copy();xmain['population']='B61_endpoint'
    maincols=['population','protocol','validation','model_id','n_paths','n_groups','mae_eV','group_balanced_mae_eV','rmse_eV','r2']
    combined=pd.concat([xmain[maincols],h[h.population=='B61_endpoint'][maincols]],ignore_index=True);combined.to_csv(OUT/'Model_Comparison_v1.csv',index=False)
    logo=combined[combined.validation=='LOGO'];historical=logo[logo.protocol=='A_historical'];groups=pd.read_csv(OUT/'XGBoost/group_metrics.csv');ions=pd.read_csv(OUT/'XGBoost/ion_metrics.csv')
    grouped=groups[(groups.protocol=='A_historical')&(groups.validation=='LOGO')&(groups.model_id=='Nested_selected')&(groups.seed==404)]
    selected=json.loads((OUT/'XGBoost/selected_model_manifest.json').read_text())['selected_recipe'];test=json.loads((OUT/'Tests/test_results.json').read_text())
    def write(name,text):(OUT/name).write_text(text.strip()+'\n')
    write('README.md','''# Checkpoint20B — integrated migration-barrier modeling

**Result:** the software and pretrained encoder work; neither the nested XGBoost search nor the cooperative model has earned promotion for unseen-material design. All results are exploratory known-path DFT barriers, in eV.

Start with [the executive report](Checkpoint20B_Executive_Report.md) or [the executed review notebook](Checkpoint20B_Integrated_Analysis.ipynb). The notebook documents the complete change set without rerunning model searches. [Decisions](Checkpoint20B_Go_NoGo_Decision.md), [model comparison](Checkpoint20B_Model_Comparison_Report.md), [data audit](Checkpoint20B_Data_Readiness_Report.md), [grouping](Checkpoint20B_Grouping_and_Validation_Report.md), and [limitations](Checkpoint20B_Scientific_Limitations.md) give the evidence.

## What changed

| Area | New work | Preserved |
|---|---|---|
| Dependence | Typed record/path/endpoint/structure/paper/composition relationships; four validation protocols | Historical CP19 folds and old conservative blocks |
| Data |619-record audit,467 complete strict-core rows,247 Li/Na auxiliary rows;154 new DFT references quarantined | Source values, original619/154 files, CP19/20A outputs |
| Model A |16 bounded recipes; median/Ridge/GP controls; nine blocks; training-only nested selection; standalone native XGB export | Old fitted models and scores |
| Model B | Isolated CPU environment; actual bulk-MPT weight loading; frozen global/mover embeddings; standalone linear-readout probe | Author source/attribution and original bulk weights |
| Cooperation | Fold-local PCA; matched physical/embedding/fusion controls; inner-OOF ensemble; ordered44-path sensitivity | Independent model interfaces |
| Integrity | Periodic invariance correction, export replay, geometry and leakage tests, checksums, scoped gitignore | No commit or push |

## Reproduction and independent inference

From the repository root use the main `.venv/bin/python` for CP20B scripts. The isolated neural interpreter is `results/ml/Checkpoint20B/IonPath_ALIGNN/.venv/bin/python`; install the recorded `IonPath_ALIGNN/requirements-lock.txt` there if rebuilding. Author source blobs and both weights are hash-pinned. No cloud/GPU service is required.

Order: `preflight.py` → `build_validation.py` → `verify_data_features.py` → `audit_transfer_features.py` → `make_training_protocol.py` → `train_xgboost.py` → `prepare_embeddings.py` → isolated `IonPath_ALIGNN/encoder.py` → `assemble_embeddings.py` → `train_hybrid.py` → `run_tests.py` → `write_reports.py` → `make_figures_notebook.py` → `finalize.py`. Review script CLIs before running. Completed evaluations and frozen requests refuse overwrite; reproduce in a fresh checkout/output copy rather than editing an immutable manifest. The source-retrieval helper and restricted tensor-state converter are retained for rebuilding the encoder; do not run author training scripts.

`predict.py --request request.json --mode xgboost|neural|hybrid|ensemble|all` provides independent routes. Request schema: `initial` and `final` source-format periodic structures, integer `mover_index`, `mobile_ion` Li/Na, `lattice_units: "angstrom"`, and `final_endpoint_independently_available: true`. Geometry availability is the caller's responsibility; the flag does not prove it. No target quantities are accepted. Missing required candidate features are rejected. The neural route requires no tabular-model weights; the XGB route requires no encoder process. Ensemble uses fixed X2 plus the probe, whereas standalone Model A is all-training-selected X1.

All new work is contained here. `.gitignore` excludes environments/runtime caches while retaining CSVs, weights, source attribution, figures, failed-version evidence and review outputs. [Artifact manifest](Checkpoint20B_Artifact_Manifest.json) and [execution log](Checkpoint20B_Execution_Log.md) identify exact versions and actual elapsed time.
''')
    write('Checkpoint20B_Executive_Report.md',f'''# Executive report

The integrated system is implemented and tested, but the evidence does **not** yet support reliable unseen-material selection. The useful outcome is an auditable benchmark and a functioning pretrained neural representation, with clear evidence about what fails.

- **Data:**61 established cathode paths,28 Li/33 Na. Separate validation units:10 historical groups,12 papers,23 host-coordinate correspondence groups. The old four conservative components are not four frameworks. All619 original and154 newer source records remain visible; the154 are not pooled into training.
- **XGBoost:**historical LOGO MAE0.2934eV for nested selection versus0.2929eV for the fold median. Its equal-group MAE is worse,0.2735 versus0.2670eV. Some fixed recipes help, but the selection procedure does not consistently generalize.
- **Neural:**published bulk-MPT tensors load strictly and generate frozen endpoint features for all61 paths. The tested standalone neural result is a frozen encoder plus Ridge readout—not published full barrier fine-tuning. Its historical LOGO MAE is0.3145eV.
- **Cooperation:**physical X2 gives0.2897eV; feature fusion gives0.2916eV. A small pooled framework-holdout gain does not improve equal-group error. Training-only final ensemble selection chooses neural weight0. No hybrid is promoted.
- **Integrity:**{test['passed']} scientific/software checks pass. Failed periodic-image preprocessing and mixed-precision export checks were corrected and preserved as versioned evidence. Historical files/weights remain byte-identical to the initial frozen state; the documented cleared-notebook discrepancy remains unchanged.

**Recommendation:**continue focused development, but delay broad neural fine-tuning and material-ranking claims. Prioritize independent reviewed cathode frameworks, directional barrier/protocol harmonization, independently available relaxed endpoints, and verified local pathways. The implementation is ready for those inputs; the data are not yet a confirmatory benchmark. No DFT/MD/kMC simulation, commit, or push was performed.
''')
    write('Checkpoint20B_Data_Readiness_Report.md','''# Data readiness

| Population | Count | Status |
|---|---:|---|
| Established primary cathode B |61 paths,28Li/33Na | Retained unchanged;10 historical groups |
| Original literature source |619 records | All retained;468 strict one-periodic-position candidates and151 unresolved |
| Strict core descriptors |467 records | One strict Mg record lacks a recognized anion proxy; not declared a bad structure |
| Li/Na strict-core auxiliary pool |247 records | Feature-compatible auxiliary review pool, not247 verified cathode frameworks |
| FP-DeErr DFT references |154 paths,109Li/45Na,1,078 images | All quarantined; no new training labels |
| Combined source ledger |773 records | Before harmonization/deduplication, not773 independent training samples |

The data live in `Data/02_*`; original source files remain in Checkpoint20A. Target labels and source-record namespaces are preserved. `02_Original619_Record_Audit.csv` records identities, mover interpretation, XC, targets, geometry and provenance. `02_Curated_Database_v3.csv` is a source-separated ledger. It does not silently equate fidelity levels, conductivity and barriers.

The619 XC labels comprise545GGA,45GGA+U,19SCAN and10LDA. Detailed per-record calculation metadata is absent locally.76 source entries use the literal `SELF` marker instead of recoverable BibTeX; their paper relationships remain unresolved. The final grouping registry leaves those paper-group IDs blank with an explicit evidence status, rather than treating missing references as one known paper. This metadata correction changes none of the61 cathode memberships, split IDs, training records or model outputs; the earlier grouping CSV is preserved as v1.

## Endpoint availability and unresolved geometry

The original619 workflow independently reconstructs configurations using reported path information. Those record-linked inputs support a known-path, pre-target development experiment, but equivalence to original source-NEB endpoints and detailed per-record DFT protocols is not verified. See the [original data paper, Methods Workflow](https://www.nature.com/articles/s41597-025-06196-x). No target intermediate or peak index is a predictor. New deployment candidates must supply independent endpoints and an identified mover.

All151 generic strict-gate failures have different endpoint cells. The audit labels62 dominant-hop candidates,17 multiple-large-displacement cases and72 unresolved cases using fractional differences interpreted in the initial cell. These categories cannot uniquely identify relaxation versus strain or collective motion. They remain review candidates. Eight established B records already have mover indices from the earlier path-specific recovery audit; they support separate endpoint descriptors/embeddings, but not common-cell interpolation. The broad strict generator does not silently admit them. See `02_Geometry_Interpretation_Addendum.md`.

## New154 audit

There are152 direct source-to-DFT orientations and two unresolved orientations. All154 seven-image sequences retain atom ordering. Forward max(E)−E₀ and reverse max(E)−E₆ are preserved separately in `02_FPDeErr154_Review.csv`; continuity displacements are diagnostic, not proof of converged NEB. Source inputs are unrelaxed and are distinguished from finalized DFT reference images. Detailed DFT settings, cathode roles, independent relaxed endpoints and equivalence to the older reported Em convention remain unverified. Potential endpoint correspondences from20A are not verified path duplicates. No automatic label conversion or pooling is justified.

Sources: [FP-DeErr author data documentation](https://github.com/mogroupumd/FP-DeErr/blob/main/Ion_migration_NEB/data/README.md), [associated work](https://arxiv.org/abs/2609.05714), [data DOI](https://doi.org/10.6084/m9.figshare.33332610). These previously acquired files were inspected locally, not reacquired.

## Feature audit

`02_Feature_Registry_v3.csv` preserves the35-feature definitions, units, input requirements and leakage categories with clarified provenance. Group distributions and≥0.95 absolute Spearman redundancy pairs are saved separately. Initial/final/delta triplets are algebraically dependent; model blocks use initial plus delta. Cell-changing endpoint differences may include strain. Numerical differences below1e−10 are canonicalized to zero in tabular descriptors.

Point Voronoi volume partitions atomic points; it is not ion-accessible free volume. Occupied-ion number density is not vacancy/carrier density. Endpoint shortest displacement is not the true relaxed path. Straight-line clearance is not a transition-state bottleneck. The13 missing direction/clearance values among61 paths are handled by training-only imputation for recipes that need them; the19-feature compact set is complete. New-candidate inference rejects missing required features instead of silently imputing them.

Broad transfer has not been fitted. `Validation/broad_transfer_purge_audit.csv` audits174 primary/composition/conservative scenarios across58 splits. Typed gates are implemented and tested; original-source protocol/role harmonization and an immutable transfer experiment remain necessary. Binary Li/Na encoding cannot represent Mg/Ca/etc. as if they were Li.
''')
    write('Checkpoint20B_Grouping_and_Validation_Report.md','''# Grouping and validation

The typed edge registry separates exact source identity, source path identity, exact initial/final geometry, full-coordinate structural correspondence, host-coordinate correspondence, papers, host/full compositions and historical group membership. Sparse spanning edges represent classes rather than listing every pair. Composition edges are similarity evidence only and never establish a path identity.

Exact endpoint fingerprints sort species/coordinates, wrap periodic images and round lattice/fractional coordinates to eight decimals. They do not themselves normalize arbitrary origin/rotation. Full/host `StructureMatcher` comparisons use ltol0.05, stol0.10, angle3°, primitive normalization, no volume scaling or supercell attempts. Host matching removes the explicit mobile species. These are coordinate-evidenced blocking groups under fixed tolerances, not certified ICSD phase identities. The connected closure of tolerance matches does not prove every pair is an identical framework. Unknown mobile species remain unavailable. No cross-record exact NEB-path duplicate was established.

| Protocol | B61 groups | Outer evaluations | Interpretation |
|---|---:|---|---|
| A historical |10 | Original3fold+10LOGO | Reproduces original train/test membership; identity purge removes0 historical training rows |
| B paper |12 |3fold+12LOGO | Entire source papers excluded; different question from host-framework generalization |
| C coordinate framework |23 |3fold+23LOGO | Host-coordinate correspondence holdout; papers may be shared |
| D conservative |4 |4LOGO only | Old composition/paper-transitive blocks; not four crystallographic frameworks |

All58 splits protect source/path identity, exact endpoint and full-structure correspondence. B additionally protects papers, C protects host groups. D has only three training blocks per outer fold and is a severe sensitivity, not a robust new benchmark. The old GLOBAL-004 includes384 records across43 papers and47/61 B paths; that transitive dependency component is never renamed a framework.

Three inner grouped folds select recipes using equal-group MAE and the frozen0.01eV simplicity rule. Preprocessing, weights, filtering, PCA, residual cross-fitting and ensemble selection use the allowed training partition only. Protocol-specific grouping is respected inside selection. `fit_lineage.csv`, transform lineage and inner-ensemble lineage are numerically audited against every permitted outer training set. No identifier, paper or evidence flag enters a feature matrix.

The future broad-transfer purge function excludes held-out records/path IDs, endpoint/full-structure matches, paper matches forB and host matches forC. Composition-only and old-global exclusion are separately labeled sensitivities. Remaining Li/Na pool counts range208–247 for typed primary purges,189–247 for composition sensitivity and55–244 for conservative sensitivity across all listed splits. These counts are source records, not independent frameworks. No broad-transfer model is claimed.

Sources: implementation and generated registries in `Validation/`; exact historical memberships/old global components from preserved19/20A artifacts. Separate observed-data results remain developmental because multiple comparisons share this small literature sample.
''')
    write('Checkpoint20B_Model_Comparison_Report.md',f'''# Model comparison

Every row below uses the same primary61 paths and the stated outer validation. Groups are evaluation units, not an inferred count of physical mechanisms. No seed or model was chosen from these outer scores. `Model_Comparison_v1.csv` includes threefold results and full precision. All target-high records remain.

{mdtable(logo.drop(columns=['population','validation']))}

## What can be concluded

Nested XGBoost does not improve the historical median:0.2934 vs0.2929eV pooled MAE,0.2735 vs0.2670eV equal-group MAE. Paper LOGO is also worse than median; coordinate-framework LOGO has0.2960 vs0.2935eV and worse equal-group error. Threefold-only gains are insufficient. Fixed X1 helps historical pooled/group MAE but does not consistently beat references across protocols, and it was not selected as a winner using outer results.

The standalone neural entry is the published bulk encoder plus a fixed-PCA/Ridge barrier readout. It is not a supervised reproduction of MODEL-3/4. Embedding-only XGB and simple ensemble do not consistently outperform physical X2. Hybrid fusion slightly improves coordinate-framework pooled MAE0.2778 vs0.2800eV but worsens its equal-group error0.2746 vs0.2717eV; historical and paper pooled errors are worse. This is insufficient to promote fusion.

All-training inner selection produces standalone recipe **{selected}**. That estimator is an exploratory61-record refit, not an OOF model and not an automatic replacement for CP19. The final ensemble's all-training inner alpha is0, so its numerical prediction equals its fixed-X2 component. Keep the independent neural probe for diagnostics, not as a validated added predictor.

## Historical benchmark and uncertainty

Saved CP19 LOGO MAEs0.2929 median,0.2949 nested and0.3224 Ridge are replayed separately in `Tests/CP19_historical_replay.json`. A new fixed configuration, newly nested selection, and a final all-data fit are different estimators/procedures. The present Ridge control uses the present12-input preprocessing; its historical LOGO0.2851 is not an exact replay of old Ridge_M2. Original CP19 threefold native predictions replay exactly; no historical estimator is overwritten.

GP conditional SD is0.138–0.411eV in historical LOGO, conditional on its fixed kernel/noise choices. Selected-XGB group-deletion spread is0.016–0.075eV, far smaller than typical residual errors; it measures conditional model instability and omits label/physics uncertainty. Seeds404/405/406 for the fixed CP19 recipe yield historical MAEs0.2862/0.2846/0.2842; X2 yields0.2897/0.2888/0.2893. No seed is selected. The neural backbone is frozen and deterministic; no supervised neural multi-seed uncertainty experiment was performed. No displayed spread, SD or disagreement is a calibrated prediction interval.

The44-path ordered experiment is reported separately in `Hybrid/hybrid_model_comparison.csv`, with matched44-path endpoint controls. Ordered features improve some historical/paper comparisons but degrade the framework-held-out Ridge probe. Population filtering prevents comparison of those scores with the61-path headline. No architecture is promoted based on this sensitivity.
''')
    ablation=pd.read_csv(OUT/'XGBoost/feature_ablation.csv');ab=ablation[(ablation.protocol=='A_historical')&(ablation.validation=='LOGO')]
    write('XGBoost/error_analysis.md',f'''# Error analysis

The nested procedure generalizes weakly. Historical group errors vary substantially:

{mdtable(grouped[['evaluation_group','n_paths','mae_eV','bias_eV']])}

Bias is actual minus predicted: positive values indicate underprediction. Li MAE is0.2558eV with bias−0.0929; Na MAE0.3253eV with bias+0.1494. Ion effects are confounded with framework/source coverage; this is not an isolated causal ion-size effect.

A-C01 contains32/61 paths and six of seven barriers≥1eV. Its nested MAE0.3229 is slightly better than the median0.3332, while scoring the other29 retained OOF records gives0.2609 versus median0.2483. This latter diagnosis excludes C01 only from scoring, not training. It is not a new refit. The high-barrier subset's nested MAE remains0.9245eV versus median0.9884; all seven errors are underpredictions. Conservative trees cannot extrapolate reliably beyond represented leaf values, and the large group's absence removes much of the high-barrier support.

## Descriptive ablations, same fixed X2 recipe

{mdtable(ab[['model_id','mae_eV','group_balanced_mae_eV']])}

Adding every endpoint descriptor is not uniformly beneficial. Cation/host blocks help some historical scores, while compact endpoint expansion does not reliably improve the strongest group-based controls. These results were not fed back into outer model selection. Correlated feature blocks and a few groups prevent a causal interpretation or a stable universal descriptor ranking.

Equal-group weighting improves core X1 over the unweighted fixed core in historical LOGO, but a group-balanced median is worse, and weighting gains do not persist in all protocols. Tempered sensitivities and interactions are reported separately. The matched20-input within-block/cross-motif/unconstrained MAEs are0.2847/0.2826/0.2886eV historically; these small descriptive differences do not establish robust physics constraints. Actual tree paths on an analytic fixture verify the interaction-constraint semantics.

Potential causes are limited independent labels, source/protocol variation, missing exact path topology and vacancy/network state, endpoint reconstruction mismatch, and numeric/representation limitations. These are evidence-supported risks, not experimentally isolated causes. No outliers or difficult frameworks were deleted.
''')
    write('XGBoost/experiment_report.md','''# Controlled tabular experiment

The immutable `training_protocol.json` records ten inherited recipes plus six bounded weighting/interaction sensitivities, nine descriptive block comparisons, seeds and inner selection. No Cartesian search or outer-score tuning was performed. All58 outer splits pass the declared overlap gates.

For a training partition with N paths and G groups, equal-group weights are w_i=N/(G n_g); tempered weights are n_g^(−1/2) normalized to mean1. Weighted median minimizes training weighted absolute loss, averaging the two boundary minimizers at an exact half-weight tie. All weights are recomputed in each current fit, including inner folds and group-deletion fits. `fit_lineage.csv` records effective weight counts and actual features.

An XGBoost tree partitions descriptor space with threshold decisions and assigns a constant value to each terminal leaf. The ensemble is Ê(x)=b+Σ_t η f_t(x), where each f_t is a shallow regression tree. The regularized objective is Σ_i w_i L(y_i,Ê_i)+Σ_t[γT_t+λ||v_t||²/2+α||v_t||₁]. Recipes compare squared, absolute and pseudo-Huber loss, conservative tree depths, a linear booster, and group-cross-fitted Ridge residuals. Min-child weight constrains Hessian mass, not a fixed row count.

Disjoint chemistry/geometry interaction sets prevent cross-set features sharing a tree path. The prespecified motif sensitivity allows ion×coordination, chemistry×anion clearance and hop/cage interactions in separate exhaustive blocks. No monotonic relationship is imposed. See [XGBoost's official interaction documentation](https://xgboost.readthedocs.io/en/stable/tutorials/feature_interaction_constraint.html). Constraints restrict fitted feature combinations; they are not proofs of a transport equation.

There are6,078 recorded estimator fits in the completed scientific evaluation, including bounded inner selection, controls, ablations, residual bases, group deletions, seeds and final refit. Only ten to23 primary validation units are available, so this computational count is not a statistical sample-size gain. The threefold/LOGO procedures, fold and group metrics, raw negatives and uncalibrated diagnostics remain reviewable. Training used about105s on this host.

The independent native model and numerical transform round-trip exactly. Its manifest remains exploratory; [root comparison](../Checkpoint20B_Model_Comparison_Report.md) and [error analysis](error_analysis.md) define the limits. `train_xgboost.py` in the parent directory is the reproducible entry point. Zero warnings were emitted; a header-only CSV format correction is documented with the original manifest/bytes preserved in `format_history_v1/`.
''')
    write('Checkpoint20B_Cooperative_Model_Design.md','''# Cooperative design

Model A uses explicitly defined geometry/composition. Model B independently maps two periodic structures through the frozen published encoder, mover-local/global pooling, fold-local PCA and a Ridge readout. Fusion and ensemble are optional separate routes. See [dimensions and equations](IonPath_ALIGNN/architecture_design.md) and [published-code audit](IonPath_ALIGNN/published_model_audit.md).

Physical-only fixed X2, embedding-only XGB and physical19+PCA XGB use identical outer partitions and fixed tree complexity. PCA standardizes1024 endpoint features in each training partition and retains at most8 components. The optional44-path sensitivity concatenates five ordered512-component snapshot vectors before the same training-only reduction. No target NEB image is used. This is physics-informed representation, not a hard-constrained PINN.

For ensemble Ê=(1−a)Ê_X2+aÊ_probe, a∈{0,.25,.5,.75,1}, inner grouped OOF equal-group MAE selects a using outer-training labels only. Its final all-training value0 is retained; neural weight is not forced. Standalone all-training-selected X1 is distinct from the ensemble's fixed-X2 physical component.

XGBoost diagnostics suggest local chemistry/path topology and high-barrier context are missing. They motivate testing migration-local graph pooling and better verified endpoint/network information; they do not justify teaching the neural model to reproduce tabular errors. Any future distillation requires inner/outer cross-fitted teachers, DFT labels remain primary, and pseudo-labels must be separately flagged.

Both tabular and neural routes reject missing independent final endpoints, wrong units and target information. Tabular inference rejects missing required features; raw negative barriers are flagged rather than clipped. No automatic Materials Project composition-only prediction or materials shortlist is generated.
''')
    write('Hybrid/cooperative_prediction_analysis.md','''# Cooperative prediction analysis

The completed evaluation uses58 outer splits,330 training-only embedding transformations and636 recorded tabular estimator fits; the linear probes are fitted separately within those bundles. The frozen encoder receives zero migration-barrier-supervised updates. `hybrid_model_comparison.csv`, group metrics, raw predictions, alpha trials and cross-fitting lineage contain the evidence.

On historical LOGO, physical X2/embedding XGB/fusion/neural probe/ensemble MAEs are0.2897/0.2945/0.2916/0.3145/0.2951eV. Fusion is not a consistent gain. Source-held-out fusion is also worse than its physical control. Coordinate-framework pooled fusion improves0.0022eV but its equal-group error worsens; no promotional conclusion follows. Final inner ensemble alpha0 is a valid result and preserves the physical component.

The44-record ordered experiment has exactly matched endpoint controls and separately recorded eligibility/splits. Synthetic ordered snapshots help some scores and worsen others; five-point interpolation is neither a relaxed pathway nor a complete collision-free corridor certificate.

Historical OOF disagreement has Spearman association about−0.069 with physical-X2 absolute error across61 correlated paths. This does not support disagreement as a demonstrated error estimator. Group counts are small, so no independence-based significance claim is made. Disagreement is retained only as one future acquisition signal, alongside novelty, diversity and feasibility.

The first extraction's periodic gauge test failed because author neighbor search expected wrapped fractional coordinates. No embeddings from that stopped process were used for training. The corrected adapter wraps coordinates and includes tied neighbor shells; final tests pass. A first hybrid export detected float32/float64 PCA replay inconsistency; those partial outcomes remain under `serialization_failure_v1/`. Explicit float64 preprocessing fixed the serialization contract and the unchanged bounded protocol was rerun. This was a numeric integrity correction, not outer-score tuning.

`numeric_precision_replay_comparison.csv` compares the preserved float32 run with the corrected run. Physical controls are identical; primary61-path hybrid predictions change by at most0.000149eV, embedding-only XGB by0.001542eV, and frozen probes by about1e−6eV. A matched44-path embedding-only tree changes by up to0.0181eV, illustrating threshold sensitivity in the small representation experiment. No model was selected using this comparison.
''')
    write('Hybrid/crossfitting_and_leakage_audit.md','''# Cross-fitting and leakage audit

The only neural weights are the checksum-pinned bulk-property checkpoint. No migration-fine-tuned model is loaded; no barrier-supervised backbone updates occur. Global feature extraction is target-independent, but pretraining crystal overlap cannot be ruled out.

For each outer training partition, new StandardScaler/PCA transforms are fitted only to that partition. For each ensemble inner fold, transforms and both predictors are refitted using only its inner training records. Outer targets never select recipe, alpha, seed, dimension count or feature block. Physical controls replay identically across the XGBoost and hybrid evaluations. `transform_lineage.csv` and `ensemble_crossfit_lineage.csv` are checked against the frozen split manifest.

The ordered sensitivity filters records with geometry-only rules, then uses the same eligible records for endpoint/path controls. It is not compared to61-path scores. No actual target intermediate configuration, force, energy, saddle label, paper ID or framework ID is an input.

Serialized neural readout uses explicit float64 scaler/PCA math and JSON coefficients; XGB models use native JSON. Round-trip checks pass. Future supervised encoder adaptation requires fully nested cross-fitting; globally fine-tuning before creating folds would invalidate this audit.
''')
    write('Hybrid/active_learning_protocol.md','''# DFT/NEB acquisition protocol — design only

Do not select candidates solely by the lowest predicted barrier or model disagreement. First require a documented Li/Na cathode role, exact periodic structure, realistic state of charge/vacancy configuration, independently available endpoints, atom mapping and identified path. Track formula, structure provenance, calculations and synthesis evidence separately.

Use a staged shortlist: physical feasibility → novelty/diversity coverage → diagnostic acquisition value → computational budget. Cached thermodynamic/stability information and synthesis evidence may guide triage, but zero-kelvin energy above hull does not prove synthesizeability or operational stability. Include oxygen/electronic/redox/environment concerns and experimentally relevant composition/temperature where evidence exists. Missing evidence remains unknown.

Within the feasible pool, report separate ranks for (i) distance from training geometry/chemistry, (ii) underrepresented host/paper groups, (iii) disagreement, (iv) within-model instability, and (v) expected label usefulness. Select a diverse batch across coordinate-evidenced frameworks using a declared budget and avoid repeatedly adding equivalent paths to the dominant family. No tuned weighted acquisition sum is justified by the present61 paths. Expected information gain remains a proposed calculation, not a measured quantity.

Before acquisition, purge exact/verified endpoint/path duplicates and check the literature for already available barriers. Prioritize new independent reviewed cathode frameworks over numerous extra paths in the same framework; include both Li/Na families and hard/high-barrier cases. Record proposed forward/reverse definitions and common DFT settings before calculation. New labels return with complete provenance and remain quarantined until geometry/target gates pass.

This checkpoint generated no new candidate structures, no acquisition ranking claimed to be optimal, and no new DFT run. Existing held-out residuals are diagnostic evidence, not prospective predictions on unlabeled candidates. Disagreement is not calibrated uncertainty and currently has no demonstrated positive error association.
''')
    write('Hybrid/simulation_feedback_protocol.md','''# Simulation feedback and transport handoff — no simulations run

1. Accept independently relaxed endpoint minima for a specified charge/vacancy/electronic/magnetic state; document the DFT cohort and force/energy tolerances. Verify the atomic mapping and periodic path before NEB. A geometric initializer is not an accepted minimum.
2. Obtain converged NEB/saddle evidence and separate directional barriers. Store total energies, path topology, image convergence, atom mapping, XC/U, charge, supercell and uncertainty/provenance. Source target convention must match the chosen learning target.
3. Obtain justified vibrational/free-energy prefactors and temperature-dependent activation free energies. Harmonic TST gives k_ij(T)=ν_ij(T)exp[−ΔG‡_ij(T)/(k_B T)]. A0K electronic barrier is only one input and does not determine a rate without assumptions.
4. Build a sufficiently complete site/hop network with multiplicities, vacancy/carrier populations and interactions. Detailed balance requires compatible forward/reverse site and saddle energies. Do not estimate macroscopic transport from one favorable path; check directional connectivity and competing barriers.
5. Run authorized kinetic Monte Carlo only after network/rate validation. For tracer motion, D*=lim⟨|r(t)−r(0)|²⟩/(2dt); collective charge transport depends on cross-correlations and differs from tracer diffusivity. A Nernst–Einstein σ=nq²D/(k_B T) requires an appropriate charge-diffusion definition or explicitly justified uncorrelated assumptions/Haven correction. Mobility, diffusivity and conductivity retain separate units and targets.
6. Validate against appropriate MD/experiment and propagate barrier/prefactor/network/carrier uncertainty. Coarse phase-field modeling additionally needs electrochemical potentials, anisotropic transport, interfaces and boundary conditions; the current barrier predictor does not supply all of them.

Feedback to ML uses only verified new source-separated labels and pre-target geometry features. Actual NEB intermediates remain mechanistic/retrospective evidence rather than prediction inputs. Refit under the same typed source/structure exclusions and reserve new independent frameworks for confirmatory testing. No DFT, MD, kMC or phase-field simulation result is invented here.
''')
    write('Checkpoint20B_Scientific_Limitations.md','''# Scientific limitations

The learned target is an individual reported DFT migration barrier for a known path. It is not experimental ionic conductivity, diffusion, effective electrode transport, synthetic feasibility, stability or cell performance. These data cannot directly validate material-design rankings under experimental conditions.

Only61 established cathode records and10/12/23 alternative validation blocks are available; path count and number of fitted models do not increase independent chemical coverage. Groups contain as few as one path. Source-specific DFT conventions and missing original-path details confound attribution. The154 new references remain quarantined;773 ledger records are not773 exchangeable labels.

Original619 endpoints are record-linked reconstructions; equivalence to exact original target-NEB configurations is unverified. Cross-cell displacement proxies can contain strain. Host-coordinate matching under fixed tolerances is a validation relation, not a definitive crystallographic phase assignment. Endpoint correspondence does not prove identical actual migration paths. Unresolved records are retained with reasons.

The physical descriptors are proxies, not exact governing constraints. Nominal density, point Voronoi geometry and straight-line clearance must not be called carrier density, ionic free volume or transition-state bottleneck. Frozen embeddings can amplify small float32 numerical differences after standardization; invariance is numerically tested on representative structures, not proven for all possible crystals. Five-point collision checks do not certify a continuous relaxed trajectory.

The working neural barrier model is a frozen bulk encoder with a regularized linear head. Published migration-model performance was not reproduced. Pretraining structure overlap and property-head normalization/order remain unresolved. Raw property outputs are never interpreted as migration barriers. Generic attention is published prior work; our adaptation is not an invention of ALIGNN.

Outer results are developmental, with many prespecified correlated comparisons and no untouched external confirmatory cohort. Fixed-recipe gains are not substitutes for honest nested procedure performance. Negative neural OOF predictions remain flagged, not clipped. GP SD, deletion spread, disagreement and feature-range flags are uncalibrated diagnostics.

No exact transport-law loss, detailed-balance fit, supervised neural fine-tuning, transport simulation or prospective materials selection was performed. Mathematical transport relationships in the handoff protocol specify future requirements rather than calculated outputs. Additional independent frameworks and harmonized directional labels are necessary before stronger claims.
''')
    write('Checkpoint20B_Go_NoGo_Decision.md','''# Go / conditional / no-go decision

| Direction | Development decision | Promotion / scientific claim |
|---|---|---|
| XGBoost2 | **CONDITIONAL**: working bounded benchmark and independent exploratory predictor | **NO-GO** for claiming a consistently improved generalization model; nested LOGO does not beat median |
| Published bulk-MPT inference | **GO**: strict weights, finite embeddings and repeat/invariance tests pass | Encoder inference reproduced; published barrier fine-tuning/test score not reproduced |
| IonPath supervised fine-tuning | **CONDITIONAL**, wait for more independent reviewed labels | No large supervised neural training now; frozen probe is not a final neural predictor |
| Physical+embedding cooperation | **CONDITIONAL** as a tested research interface | **NO-GO** for promotion: fusion/ensemble gains are inconsistent, final inner neural weight0 |
| Ordered synthetic pathway | **CONDITIONAL** diagnostic representation on44 eligible paths | No relaxed-NEB or universal path-generalization claim |
| New154 pooled training | **NO-GO** until role, endpoint/protocol and target-contract gates pass | All154 quarantined |
| Conductivity / prospective materials shortlist | **NO-GO** with current evidence | Need validated rates/networks/carriers and experimental/stability constraints |

Next effort should first harmonize the existing reported barriers and independently reconstructed endpoints, review new-source cathode roles/protocols, and secure genuinely new cathode frameworks. Then test broad-to-cathode transfer with the prepared typed purges and a new frozen protocol. Small supervised migration-local readouts can follow; unfreezing a large encoder or adding elaborate attention now is not supported by the present results. Retain median, Ridge/GP, standalone tabular and frozen-neural controls in subsequent checkpoints.
''')
    write('IonPath_ALIGNN/neural_training_readiness.md','''# Neural readiness

**GO for frozen encoder inference; CONDITIONAL for further supervised development.** All bulk tensor entries match the source architecture and the isolated CPU environment is reproducible. Endpoint features are extracted for61 paths;44 pass common-cell/unique-image/gross-collision interpolation gates. No target intermediate is used.

The frozen encoder plus Ridge readout is independently executable but does not consistently improve the physical model. It must not be presented as reproduced published migration-model performance. Supervised backbone fine-tuning should wait for harmonized independent cathode frameworks, checked endpoint provenance and a reserved evaluation cohort. Property-head units/order and pretraining structure overlap remain unresolved. A later limited local readout/unfreeze experiment needs a new protocol and nested cross-fitting.
''')
    write('Hybrid/hybrid_model_readiness.md','''# Hybrid readiness

**CONDITIONAL for research; NO-GO for promotion.** Frozen embeddings, fold-local PCA, physical fusion and inner-OOF ensemble are functional and serialized. Matched controls do not show consistent improvement across historical, paper and coordinate-framework holds. Final all-training inner alpha0 is preserved. Model disagreement is not a calibrated or empirically successful error estimator here.

Independent Model A and frozen-neural-probe routes remain available. The hybrid adds no conductivity/stability/synthesis capability. Further work requires additional independent reviewed data and confirmed path-local information, not a larger unconstrained hyperparameter search on these same61 targets.
''')
    log('scientific_reports_written',command=' '.join(sys.argv),XGBoost_promotion=False,hybrid_promotion=False,pretrained_encoder_inference=True);verify()

if __name__=='__main__':main()
