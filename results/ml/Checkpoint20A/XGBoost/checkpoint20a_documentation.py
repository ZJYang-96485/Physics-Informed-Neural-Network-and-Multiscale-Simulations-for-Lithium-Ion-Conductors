"""Build requested CP20A reports and a concise, separate investigation notebook."""
from pathlib import Path
import json,sys,html
import pandas as pd
import nbformat as nbf
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3];sys.path[:0]=[str(ROOT),str(HERE)]
from checkpoint20a_preflight import verify,sha

def read(name):return pd.read_csv(HERE/f'Checkpoint20A_XGB_{name}.csv')
def table(df):
    def clean(x):
        if pd.isna(x):return '—'
        return (f'{x:.4f}' if isinstance(x,float) else str(x)).replace('|',' / ').replace('\n',' ')
    return '| '+' | '.join(df.columns)+' |\n| '+' | '.join(['---']*len(df.columns))+' |\n'+'\n'.join('| '+' | '.join(map(clean,row))+' |' for row in df.itertuples(index=False,name=None))

def main():
    verify();summary=json.loads((HERE/'Checkpoint20A_XGB_Preparation_Summary.json').read_text())
    expansion=json.loads((HERE/'Checkpoint20A_XGB_Database_Expansion.json').read_text())
    protocol=json.loads((HERE/'Checkpoint20A_XGB_Controlled_Protocol.json').read_text());frozen=json.loads((HERE/'Checkpoint20A_XGB_Frozen_Inputs.json').read_text())
    data=read('Endpoint_Features_71');b=data[data.population_B_confirmed_cathode];roster=read('Source_Audit_619')
    algorithms=read('Algorithm_Comparison');historical=algorithms[algorithms.status=='existing_saved_result_recomputed']
    weights=read('Group_Weight_Diagnostics');errors=read('High_Barrier_Error')
    details=pd.read_csv(ROOT/'results/ml/xgboost_dft_protocol_audit.csv')
    recipes=pd.DataFrame([dict(recipe_id=k,feature_block=v['feature_block'],weighting=v['weighting'],hypothesis=v['hypothesis']) for k,v in protocol['recipes'].items()])
    state='**Scope confirmed by the user:** prepare the next controlled training checkpoint. No new estimator is fitted, no hyperparameters are selected from new outer predictions, and no improvement is claimed. Existing CP19 scores are reproduced from saved predictions; new experiment rows are explicitly `planned_not_trained` with missing scores.'
    neural='The published neural-network study by [Devi et al. (2026)](https://doi.org/10.1038/s41524-026-01972-8) demonstrates feasibility and supplies a literature reference baseline. Its reported test MAE of 0.261 eV uses 619 mixed-chemistry paths and a different split; it is not a minimum error guaranteed on our cathode holdouts. A matched project benchmark requires the same eligible records, target definitions and connected-group splits. No neural model or IonPath-ALIGNN is implemented or assumed superior here.'
    audit=f'''# Checkpoint 20A-XGB — current-model audit

{state}

## Preserved state

Frozen {len(frozen['files']):,} project inputs as received. Git HEAD: `{frozen['git_HEAD']}`. The only difference from the original CP19 bundle is the user-cleared output/execution state in `XGBoost_Appendix.ipynb`; cell types and source text are unchanged relative to HEAD. That current notebook is preserved, not regenerated. All prior CP19 files and current hashes are protected by the new manifest. No commit/push.

## Exact model contract and replay

CP19 final model: 12 ordered features, 61 confirmed-cathode paths, 28 Li / 33 Na, ten original connected groups. Native JSON SHA-256 is `{sha(ROOT/'results/ml/checkpoint19_final_xgboost.json')}`. The 80-tree, depth-1 squared-error model uses learning rate0.05, min-child-weight5, lambda20, alpha0.1, subsample/colsample0.8, gamma0, seed404, one CPU thread, histogram splitting. The initial and endpoint features predict individual reported DFT barriers for already enumerated paths, not conductivity.

Replayed all61 serialized native predictions through the strict interface exactly; replayed all three saved outer models against their OOF CSVs; independently recomputed all72 aggregate population/model/validation results. Existing three-fold nested selection, group-preserving lineage, training-only medians and CP19 stability outputs were inspected. This is a serialization/prediction audit, not a rerun of all 1,551 historical fits; exact fitting repetition is deferred with new training. The final all-B estimator must never be scored as if its training rows were held out.

'''+table(pd.read_csv(ROOT/'results/ml/checkpoint19_final_feature_manifest.csv')[['feature_order','feature_name','units']])+'''

## Existing performance

'''+table(historical[['model_id','validation','mae_eV','group_balanced_mae_eV','rmse_eV','r2']])+'''

`CP19_historical_M9` is fixed-P0 M9 with train-only compact filtering. `CP19_historical_XGB_nested_selection` is a procedure whose selected representation/parameters vary by fold. Neither is a direct OOF estimate for the final all-B M9/P1 fit. Future X0 refits the frozen12-feature/configuration contract only on each training fold.

## Importance and interface

Existing feature stability shows varying selected representations across the three folds. Gain/SHAP are descriptive and correlated features cannot be assigned unique causal effects. Interface/schema/units, incomplete/extrapolative/incompatible handling, nearest-record diagnostics and no-imputation behavior remain unchanged. Domain distances are warnings and CP19 has no calibrated individual prediction interval.

## Installed compatibility

XGBoost3.4.1 and sklearn1.9.0 are installed. Zero-update native configuration validation accepts squared, absolute and pseudo-Huber objectives. Linear booster is available but deprecated; its warning is recorded. GP constructor/import is available. New fitting and convergence were not tested here. Official stable documentation currently identifies XGBoost3.4.2 / sklearn1.9.1, so local checks take precedence for API availability.

'''+neural+'\n'
    (HERE/'Checkpoint20A_XGB_Current_Model_Audit.md').write_text(audit)
    error='''# Checkpoint 20A-XGB — error and data-limit diagnosis

'''+state+'''

## What the saved errors establish

Primary nested LOGO MAE is0.29489 eV against median0.29286 eV; equal-group MAE is0.26986 against0.26701 eV. Three-fold MAE0.28486 against0.28583 eV does not establish superiority when LOGO fails. No fresh external test has been created by reusing previously inspected outer groups.

'''+table(errors[errors.validation_protocol=='LOGO'][['model_id','subset','n_paths','mae_eV','rmse_eV','bias_eV']])+'''

Seven paths have reported barriers >=1eV; nested LOGO MAE there is0.86782eV. This threshold is a post-target error diagnostic, never an input or filtering rule. The largest error remains source476: actual2.308eV versus prediction0.572eV. No high-barrier record is removed. “Score excluding C01” re-averages saved predictions; it is not a model retrained without C01.

## Group dominance and chemical confounding

C01 has32/61 paths (52.5%). Equal-group training weights are w_i=N/(G*n_g), normalized to mean1; each current group totals6.1. C01 paths get0.190625 each while the singleton gets6.1. Kish effective weight count is26.56, a weight-dispersion diagnostic rather than 26.56 independent materials. Equal-group weights align training with group-balanced evaluation but amplify small-group uncertainty. Li has28 paths in four groups; Na has33 in seven groups, with a shared dominant group. Ion/source/framework effects are confounded.

## Collisions and numerical integrity

The beta-NaVP2O7 pair110/488 has labels0.17/0.25eV and remains indistinguishable in every proposed block. Endpoint differences at1e-16 initially produced signed zero differences; derived magnitudes below1e-10 are now normalized to zero, with original values retained in the geometry audit. These numerical differences cannot become path identifiers. Original targets and source features are untouched. A single constant prediction for the pair has at least0.08eV summed absolute error (about0.00131eV over61 paths), far too small to explain the overall0.295eV MAE alone. Rounded collision diagnostics are not universal error-floor proofs.

## Geometry and protocol limitations

The35 candidate columns include the frozen12 and23 newly calculated endpoint/host descriptors. Stable-site scalars are complete on B. Endpoint deltas compare configurations in their own cells; cell strain can contribute, so they do not isolate a local migration mechanism. Direction and straight-line clearance are available on48/61 paths (78.7%); thirteen are missing because endpoint cells differ or shortest images tie. A certified singular-value image bound computes point-to-segment clearance exactly for the declared straight-line proxy; it is not the actual transition-state bottleneck. Missing directional values are retained and future imputation is inside training folds.

Full DFT protocol metadata is absent from the original619 source. Its XC labels are545 GGA,45 GGA+U,19 SCAN and10 LDA. Source settings, U values, magnetic ordering and barrier direction convention cannot be reconstructed from these labels alone. The new154-path reference also lacks detailed calculation metadata in its distributed JSON. [Devi2022](https://doi.org/10.1038/s41524-022-00837-0) supports protocol sensitivity; it does not authorize a universal numerical correction of these labels.

## Model-addressable versus data-addressable issues

Training objectives, equal-group weighting, modest depth, endpoint descriptors, constrained interactions and cross-fitted residuals can be investigated with current data. They cannot supply missing source settings, verify unresolved label attribution, add independent cathode families, determine vacancy concentration or recover a missing path saddle. Robust loss can downweight high residuals during fitting but cannot certify a record as bad. More paths from C01 do not replace new framework/paper units.
'''
    (HERE/'Checkpoint20A_XGB_Error_Analysis.md').write_text(error)
    task='''# Checkpoint 20A-XGB — specialized task contracts

'''+state+'''

| Task | Source population | Inputs and validation | Permitted claim |
| --- | --- | --- | --- |
| XGB-Cathode | Original B61 paths /10 groups | Frozen12 plus separate endpoint blocks; original threefold/LOGO; nested inner grouping | Developmental prediction of known-path reported cathode DFT barriers |
| XGB-General | Original619-row source ledger;468 strict single-mover candidates before full broad feature generation | Separate ion-atomic-number contract for8 recovered ion species; full-corpus connected components | Broad DFT-literature task; no verified-cathode designation |
| XGB-LiNa |284 source Li/Na records;247 strict single-mover candidates before broad geometry generation | Explicit Li/Na input; source-component holdouts; subgroups reported after pooled fitting | Li/Na literature task, not a claim that all284 are cathodes |
| New-source staging |154 FP-DeErr DFT paths,109 Li /45 Na | Separate raw/derived targets and endpoint provenance; excluded from the above training contracts | Additional source records pending role, protocol, direction and overlap review |

All619 original source rows remain visible.151 fail the deliberately strict unique-displaced-site gate;37 of those have existing Li/Na identity and114 do not yet have independently verified mover identity in this audit. Multiple displaced coordinates can reflect relaxation, collective motion or correspondence issues; they are not proof of polluted labels. The broadened general feature generator is prepared but not executed;468/247 are mover-gate counts, not claims of fully featurized training samples.

## Cathode transfer is a different evaluation

The complete619-row graph contains80 conservative components. The component containing C01 has384 rows and touches seven original cathode groups (47 of61 primary paths). These connections use source papers, known host/full-composition blocking and exact serialized endpoint equality, plus preserved CP19 group edges. Formula-level edges conservatively block possible dependence; they do not establish phase or path identity. In the cathode-only induced population the original ten groups remain unchanged. The full-corpus graph is required when adding broad training data.

For each cathode holdout, exclude every overlapping path and the entire corresponding full-corpus component from General/LiNa training, then recompute training preprocessing and inner groups on the remainder. C01 LOGO leaves235 raw source records,129 passing the strict mover gate. Some other cathode groups require the same purge because they occupy the same global component. Do not call61 cathode rows plus619 source rows680 observations: the61 are already inside619.

The prepared transfer runner also refits the CP19 configuration on a matched, globally purged cathode-only training pool when available. Its scores cannot be copied from historical CP19 because the training population changes. Within the General task the Li/Na-only CP19 model is incompatible with Mg/Ca/etc.; its Na=0 code must never silently stand for all other ions.

## Database expansion and source correction

The versioned registry contains773 provenance-separated source-path records (619+154), before cross-source deduplication/harmonization. The new reference has1,078 finite DFT energy/force images and one source-documented excluded incomplete path, which remains outside the154 active rows. Two active paths have exact composition overlaps with old records; one has potential endpoint-structure correspondence. No exact path duplicate is established. StructureMatcher tolerances ltol0.2/stol0.3/angle5°, scaleFalse, primitive-cell normalization are screening criteria, not proof of path identity.

Forward=maxE−E0 and reverse=maxE−E6 are stored separately for the new source. Intermediate energies/geometry are used only for labels and integrity; no transition-state feature is extracted. Two source-to-DFT orientation relations are unresolved. All154 are quarantined from pooled training while conventions, source endpoint relaxation, role and protocol are checked. Original619 Em direction/KRA convention is not encoded, so automatic forward-label pooling is prohibited. No raw barrier is changed, no source formula discrepancy was found and no extra independent cathode framework count is claimed.

Source correction requires an attributable publication/path/structure verification and a record-level before/after reason. Preserve raw evidence, create a new curated version, and quarantine conflicts. Do not average the beta pair, overwrite source labels using model residuals, fill missing DFT settings or treat a source-paper mismatch as a formula-based match. The original619 and new154 raw files are archived with checksums under sources/.

'''+neural+'\n'
    (HERE/'Checkpoint20A_XGB_Specialized_Task_Design.md').write_text(task)
    validation='''# Checkpoint 20A-XGB — prospective validation protocol

'''+state+'''

## Prespecified experiments

'''+table(recipes)+'''

Exactly ten recipes are proposed; there is no Cartesian parameter grid. All80/120/160-tree, learning-rate0.05/0.03/0.02 combinations and depth1/2/3/leaf constraints are fixed before new fitting. The linear booster uses deterministic coordinate descent and training-only scaling; it is deprecated in the installed version and is a sensitivity comparison. The pseudo-Huber transition is fixed at0.25eV; its Hessian-based min-child-weight is not a literal sample count.

Nine feature blocks are compared under one fixed depth2, equal-group,120-tree recipe. Initial/final/delta triplets are algebraically redundant, so model blocks use initial+delta, with full definitions retained in the registry. Outer ablation results never select a new recipe. The compact endpoint candidate is specified now, rather than chosen after inspecting future outer errors.

## Resampling and selection

Preserve original threefold/LOGO for the cathode-only task. Use full-source components for broad tasks and the explicit component purge for cathode transfer. Every outer training set gets three inner connected-group folds. Training-only medians fill numerical feature gaps; all-empty/constant columns are removed except constants retained by frozen CP19. Ridge/GP/linear scaling is fitted on training data. No missingness flags, source/framework IDs, XC/source labels or post-target quantities enter predictors.

Choose by inner equal-group MAE, with0.01eV practical-equivalence band followed by fewer features, simpler recipe, depth/tree count, pooled MAE and stable ID. The band is not an uncertainty interval. The residual recipe fits a Ridge base by inner group cross-fitting, learns residuals only from those OOF base predictions, then fits a full-training base; both stages remain inside the current training fold. No outer residual is used in model construction.

Report pooled MAE/RMSE/R², equal-group MAE, per-fold/per-framework residuals, Li/Na summaries, high-barrier strata, negative raw outputs and dominant-group sensitivity. Keep outliers. Score-only C01 exclusion is labeled distinctly from any future training-ablation run. No clipping of negative predictions or external-test selection is allowed. Separate results by source/task and target definition.

## Baselines and uncertainty

Median uses current training targets only. Ridge alpha10 and a fixed Matérn3/2 GP use the same eligible rows/splits; GP optimizer/restarts are disabled. The GP's conditional standard deviation includes its specified white-noise term in normalized-target units and is converted by sklearn to target units. It is assumption-dependent, not guaranteed calibration on unseen chemistries. XGBoost uncertainty is reported as spread across at most12 training-group-deletion fits of the selected recipe; no outer targets enter this procedure. It is model instability, not a validated prediction interval. CP19 retains predictive_uncertainty=None.

All previous outer results are developmental. Confirmatory claims require new independent frameworks held untouched during model design, after source/role/protocol verification. A threefold improvement with a LOGO failure cannot promote XGBoost2.0. No all-B final model is refitted or replaced in this checkpoint. The current protocol contains a version2 prose-only registry clarification; immutable v1 registry/protocol copies remain available. All feature values, units, equations, recipes and validation rules are identical across these metadata versions.

## Execution contract

The training script defaults to a no-fit dry run, checks protocol-pinned input hashes, and requires explicit --run and a new --output directory for future fitting. It refuses overwriting prior runs. Broad feature generation is a separate explicit script, retaining all619 records and eligibility reasons. The154 new-source records never enter automatically. The new learner has unit-tested preprocessing, purge and selection guards; numerical fitting/convergence of the new recipes is intentionally unrun. API configuration checks alone are not performance validation.

Source guidance: [XGBoost parameters](https://xgboost.readthedocs.io/en/stable/parameter.html), [interaction constraints](https://xgboost.readthedocs.io/en/stable/tutorials/feature_interaction_constraint.html), [sklearn GP](https://scikit-learn.org/stable/modules/gaussian_process.html), and the preserved CP19 Roberts2017/VarmaSimon2006/CawleyTalbot2010 methodological evidence.
'''
    (HERE/'Checkpoint20A_XGB_Validation_Protocol.md').write_text(validation)
    recommendation='''# Checkpoint 20A-XGB — recommendations and decision

**Decision D:** more independent, verified data are required before improvement can be claimed. Preserve the existing CP19 estimator unchanged as the operational exploratory baseline. **C** remains a reasonable hypothesis for a specialized cathode experiment; it is not a measured improvement. **B** is not yet established because new training was explicitly deferred.

The completed work supplies23 additional pre-target endpoint/host columns, nine physical blocks, ten bounded algorithm recipes, strict full-corpus overlap purges, a source-separated773-record staged registry and reproducible next-checkpoint scripts. All new predictive scores remain missing rather than invented. No neural or hybrid architecture is favored in advance.

1. Review the35-column registry and compact19-input endpoint hypothesis. Stable-site geometry is complete; defer or separately test the13 missing primary direction/clearance records using training-only preprocessing.
2. Review both new-source orientation conflicts, its DFT settings and the possible endpoint duplicate. Classify cathode roles from evidence. Harmonize barrier direction conventions before admitting any of the154 records into a pooled task.
3. Generate broad descriptors explicitly for the468 strict-mover candidates and retain all151 unresolved rows with reasons. Recover missing mover/path information from original sources; do not “repair” them using largest displacement or fitted residuals alone.
4. Run the frozen cathode nested experiments once. Require improvement across LOGO, group-balanced error, chemistry strata and group sensitivity. A single favorable pooled MAE is insufficient. Keep the median competitive as a legitimate outcome.
5. Evaluate broad transfer only after the whole-component purge; the C01-related384-row block materially reduces the eligible pool. Then reproduce the published neural benchmark on aligned data/targets/splits before comparing project architectures.

Known source inconsistencies are addressed through a versioned curated layer and a change ledger. No original label correction is scientifically justified by this audit. Adding154 DFT paths is a useful database start, but it does not establish154 new cathode samples or773 independent training examples.

The user chose preparation rather than new training. Both the model choice and evidence claims therefore stop here. No commit or push.
'''
    (HERE/'Checkpoint20A_XGB_Improvement_Recommendations.md').write_text(recommendation)
    leakage=[dict(field=name,classification=kind,predictive_eligible=False,reason=reason) for name,kind,reason in [
      ('migration_barrier_eV / forward_barrier_eV / reverse_barrier_eV','target','Only supervised labels; never a descriptor.'),
      ('highest_energy_image_index / intermediate DFT image geometry','post_target','Requires completed target pathway.'),
      ('endpoint_energy_difference_eV','post_target_energy','Derived from target calculation energies; not geometric endpoint difference.'),
      ('source_record_id / source_paper / framework / global_component','metadata_for_grouping','Split/provenance only.'),
      ('UMA / FP / BVSE / experimental transport labels','different_fidelity_or_target','Not merged into the DFT feature matrix.')]]
    pd.DataFrame(leakage).to_csv(HERE/'Checkpoint20A_XGB_Leakage_Exclusions.csv',index=False)
    references=[
      ('XGBoostAPI','https://xgboost.readthedocs.io/en/stable/parameter.html','official parameter definitions; installed zero-update API validation','Current page3.4.2, installed3.4.1; objective and deprecation claims checked locally.'),
      ('InteractionConstraints','https://xgboost.readthedocs.io/en/stable/tutorials/feature_interaction_constraint.html','disjoint named feature groups','Restrictions encode a hypothesis; no guaranteed benefit.'),
      ('GaussianProcess','https://scikit-learn.org/stable/modules/gaussian_process.html','fixed kernel, optimizerNone, conditional SD','Official1.9.1 docs; installed1.9.0 constructor checked.'),
      ('Devi2022','https://doi.org/10.1038/s41524-022-00837-0','abstract / Migration barriers section','Primary indexed publisher text supports protocol sensitivity, no universal correction.'),
      ('Devi2026','https://doi.org/10.1038/s41524-026-01972-8','dataset and validation scope; inherited verified CP19 reference','Literature neural baseline; unaligned validation scores are not project performance.'),
      ('FPDeErr2026','https://arxiv.org/abs/2609.05714','author benchmark and deposited DFT reference','154 active paths; source-specific target/endpoint integrity checked directly.'),
      ('FPDeErrData','https://github.com/mogroupumd/FP-DeErr/blob/main/Ion_migration_NEB/data/README.md','file checksum/schema/endpoint separation','Compressed SHAe211dc4a… matched; repo archive and Figshare metadata blocks differ.'),
      ('DFT154Deposit','https://doi.org/10.6084/m9.figshare.33332610','author README links this DFT-only deposit','Repository copy acquired; archival license details not independently inspected.'),
      ('DeviDataset','https://doi.org/10.1038/s41597-025-06196-x','original literature source','Existing619-row local release retained; paper621 discrepancy not silently repaired.')]
    pd.DataFrame(references,columns=['reference','URL','reviewed_evidence','scope_limit']).to_csv(HERE/'Checkpoint20A_XGB_Reference_Evidence.csv',index=False)
    readme='''# Checkpoint 20A-XGB review package

Start with [recommendations](Checkpoint20A_XGB_Improvement_Recommendations.md), then [current-model audit](Checkpoint20A_XGB_Current_Model_Audit.md), [error diagnosis](Checkpoint20A_XGB_Error_Analysis.md), [task/data contracts](Checkpoint20A_XGB_Specialized_Task_Design.md) and [validation protocol](Checkpoint20A_XGB_Validation_Protocol.md). The new [investigation notebook](../../../../Checkpoint20A_XGBoost_Investigation.ipynb) documents all changes without editing CP19 notebooks. Feature/algorithm comparison CSVs contain clearly labeled future experiment rows; empty scores mean **not run**, never zero error.

The user authorized preparation and database expansion, not new model-comparison training. All current scripts/notebook execution fit zero estimators. Data source files and derived registries are under this directory; no source label was overwritten. The [773-record staging registry](Checkpoint20A_XGB_Curated_Database_v2.csv) is not an approved pooled773-sample training set. The154 new DFT references are still quarantined from model contracts.

Preparation commands (repository root):

```sh
.venv/bin/python results/ml/Checkpoint20A/XGBoost/checkpoint20a_preflight.py
.venv/bin/python results/ml/Checkpoint20A/XGBoost/checkpoint20a_acquire_reference.py
.venv/bin/python results/ml/Checkpoint20A/XGBoost/checkpoint20a_prepare.py
.venv/bin/python results/ml/Checkpoint20A/XGBoost/checkpoint20a_curate_database.py
```

The reference downloader is cache-aware, size-limited and checks published hashes. It also archives the already available619 JSON; no FP predictions are downloaded. An unavailable or changed raw version fails rather than being substituted. The protocol-writer runs **once** and refuses overwrite; version any scientific change. Version2 clarifies only the twelve inherited physical-interpretation descriptions; v1 copies are retained and every other registry field was checked equal. Recomputed input bytes must match protocol hashes before fitting; re-exports with different numerical serialization require a new version rather than bypassing the gate.

Next-checkpoint commands, shown for review and **not executed here**:

```sh
# Optional broad geometry generation, no training:
.venv/bin/python results/ml/Checkpoint20A/XGBoost/checkpoint20a_prepare_broad_features.py
# Dry run is the default:
.venv/bin/python results/ml/Checkpoint20A/XGBoost/checkpoint20a_training.py --task Cathode
# Explicit future training into a new run directory:
.venv/bin/python results/ml/Checkpoint20A/XGBoost/checkpoint20a_training.py --run --task Cathode --output results/ml/Checkpoint20A/XGBoost/runs/cathode_v1
.venv/bin/python results/ml/Checkpoint20A/XGBoost/checkpoint20a_training.py --run --task General --cathode-transfer --output results/ml/Checkpoint20A/XGBoost/runs/general_transfer_v1
.venv/bin/python results/ml/Checkpoint20A/XGBoost/checkpoint20a_training.py --run --task LiNa --output results/ml/Checkpoint20A/XGBoost/runs/lina_v1
```

New recipes are configuration/guard tested, with fitting convergence and predictive comparisons deferred. `checkpoint20a_tests.py` covers geometry, preservation, source energy labels, group purges and no-fit guards. `checkpoint20a_verify.py` produces the final artifact manifest. No raw data, CP19 output or trained interface is changed. No commit or push.
'''
    (HERE/'README.md').write_text(readme)
    # Correct stale intermediate summary hashes after the metadata-only refresh.
    summary['feature_dataset_sha256']=sha(HERE/'Checkpoint20A_XGB_Endpoint_Features_71.csv')
    summary['registry_sha256']=sha(HERE/'Checkpoint20A_XGB_Feature_Registry.csv')
    summary['numerical_cleanup']='Derived magnitudes <1e-10 -> zero, independent of labels; raw values in endpoint geometry audit.'
    (HERE/'Checkpoint20A_XGB_Preparation_Summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    notebook(state,neural)
    verify();print('Wrote five requested reports, supporting reference/leakage records and investigation notebook; no fitting.')

def notebook(state,neural):
    md=nbf.v4.new_markdown_cell;code=nbf.v4.new_code_cell
    cells=[md('# XGBoost 2.0 — investigation and next-checkpoint preparation\n\n**Checkpoint 20A-XGB · senior design**\n\n'+state)]
    cells.append(code('''from pathlib import Path
import sys,json
import pandas as pd
from IPython.display import display,HTML,Markdown
ROOT=Path.cwd();P=ROOT/'results/ml/Checkpoint20A/XGBoost'
sys.path[:0]=[str(ROOT),str(P)]
from checkpoint20a_preflight import verify
frozen=verify()
def read(name):return pd.read_csv(P/f'Checkpoint20A_XGB_{name}.csv')
def show(frame):display(HTML(frame.to_html(index=False,float_format=lambda x:f'{x:.4f}')))
display(HTML('<style>h1,h2{color:#13294B}th{background:#13294B;color:white}td{max-width:450px;white-space:normal}table{font-size:12px}</style>'))
print(f'Preserved {len(frozen["files"]):,} original files. New models fitted: 0.')'''))
    cells.append(md('## 1. CP19 audit\n\nAll61 serialized/interface predictions and three saved outer models replayed; all72 aggregate results recomputed. The12-feature,80-stump final model and original notebook sources remain unchanged. The Appendix outputs were already cleared when this task began. Existing scores below describe historical configurations/procedures, not a fresh test of the final fitted model.'))
    cells.append(code("a=read('Algorithm_Comparison')\nshow(a[a.status=='existing_saved_result_recomputed'][['model_id','validation','mae_eV','group_balanced_mae_eV','rmse_eV','r2']])"))
    cells.append(md('## 2. Why generalization is weak\n\nOnly ten primary connected units are available; C01 supplies32/61 paths. Seven barriers >=1eV have nested LOGO MAE0.868eV. Li/Na chemistry is confounded with source/framework. Source settings and direction conventions are incomplete. Weighted objectives and better stable-site features may help, but cannot create independent data or verify disputed labels.'))
    cells.append(code("d=read('High_Barrier_Error')\nshow(d[(d.validation_protocol=='LOGO')&(d.model_id=='XGB_nested_selection')][['subset','n_paths','mae_eV','rmse_eV','bias_eV']])"))
    cells.append(md('## 3. Endpoint feature engineering\n\nThe35-column registry contains the frozen12 plus23 endpoint/host candidates. New scalar geometry uses each exact endpoint in its own periodic cell. Delta=final−initial. Coordination is an explicit3.00Å count; angular/radial shapes use the complete shell tied with the sixth neighbor. Point Voronoi volume is geometric. Direction and straight-line clearance require matching cells and a unique shortest image; they are missing for13/61 primary paths.\n\nDerived magnitudes below1e-10 are normalized to zero to prevent round-off acting as a path identifier; originals are logged. The beta pair remains indistinguishable with conflicting labels. No transition-state image or energy is predictive input.'))
    cells.append(code("r=read('Feature_Registry')\nshow(r[['feature_name','units','coverage_B_pct','missing_B']])\ndisplay(Markdown('[Complete definitions, availability and leakage](results/ml/Checkpoint20A/XGBoost/Checkpoint20A_XGB_Feature_Registry.csv)'))"))
    cells.append(md('## 4. Independent XGBoost candidate and planned controls\n\nTen bounded recipes cover frozen CP19, weighting, shallow depths, absolute/pseudo-Huber objectives, constrained interactions, linear booster and cross-fitted residuals. Nine feature blocks are fixed before fitting. Baselines are median, Ridge and GP. All preprocessing, scaling, selection and residual learning stay inside training groups. The linear booster is available but deprecated in XGBoost3.4.1. New comparison scores remain unrun.'))
    cells.append(md(r'Proposed weighted training minimizes $\sum_i w_i\ell(y_i-\hat y_i)$, with $w_i=N/(G n_{g(i)})$. The investigated losses are $\ell_2(r)=r^2/2$, $\ell_1(r)=|r|$ and $\ell_{PH}(r)=\delta^2[\sqrt{1+(r/\delta)^2}-1]$, with prespecified $\delta=0.25$ eV. These are learning objectives, not transport laws. The residual recipe uses group-cross-fitted Ridge errors as XGBoost targets, then predicts $\hat y=\hat y_{Ridge}+\hat r_{XGB}$; both stages remain inside each training fold.'))
    cells.append(code("p=json.loads((P/'Checkpoint20A_XGB_Controlled_Protocol.json').read_text())\nshow(pd.DataFrame([{'Recipe':k,'Block':v['feature_block'],'Weights':v['weighting'],'Hypothesis':v['hypothesis']} for k,v in p['recipes'].items()]))"))
    cells.append(md('## 5. Three separate prediction tasks\n\nCathode retains61 paths/10 original groups. General starts from the619-row source ledger, with468 strict single-mover candidates before broad geometry generation. LiNa has284 known-ion records,247 passing that gate. Neither broad task is a verified cathode dataset. All151 unresolved-mover rows are retained for review.\n\nFor cathode transfer, remove entire overlapping full-corpus components. One384-row component touches seven CP19 cathode groups; those connections make row-only deduplication insufficient. Formula edges are conservative blocking, not structural-identity claims.'))
    cells.append(code("e=read('Cathode_Exclusion_Manifest')\nshow(e.groupby('cathode_heldout_group')[['exclude_from_broad_training','eligible_if_not_excluded']].sum().reset_index())"))
    cells.append(md('## 6. Expanded, versioned data registry\n\nThe source-separated staging registry has773 path records:619 original plus154 newly acquired DFT references (109Li/45Na). All1,078 new DFT images have finite energies/forces and valid structure records. Forward=maxE−E0 and reverse=maxE−E6 are separate labels. Two orientations are unresolved; detailed DFT settings and cathode roles need review. Two new paths overlap in composition with old records and one has potential endpoint correspondence; no path duplicate is verified.\n\nThe154 records are quarantined from pooled training. No raw label was modified. This is a larger evidence registry, not773 independent or fully approved training samples. [New reference documentation](https://github.com/mogroupumd/FP-DeErr/blob/main/Ion_migration_NEB/data/README.md)'))
    cells.append(code("x=json.loads((P/'Checkpoint20A_XGB_Database_Expansion.json').read_text())\nshow(pd.DataFrame([{'Original source':619,'New DFT paths':154,'Staged records':773,'New pooled training rows admitted':0,'Raw labels changed':0}]))"))
    cells.append(md('## 7. Neural-network reference and fair comparison\n\n'+neural+'\n\nXGBoost is an independent final-model candidate. A hybrid architecture will not be favored without aligned evidence. GP SD and training-group-deletion spread are planned diagnostics; calibrated uncertainty remains unestablished.'))
    cells.append(md('## 8. Decision and next step\n\n**D: independent verified data are required before claiming improvement.** Keep CP19 unchanged. Specialized cathode modeling is promising as an experiment; it has not been validated. Review the endpoint contract, new-source provenance and prospective protocol, then execute the bounded training checkpoint once. No new neural model, physical calculation, commit or push was performed.\n\n[Recommendations](results/ml/Checkpoint20A/XGBoost/Checkpoint20A_XGB_Improvement_Recommendations.md) · [Validation protocol](results/ml/Checkpoint20A/XGBoost/Checkpoint20A_XGB_Validation_Protocol.md) · [Source/task contracts](results/ml/Checkpoint20A/XGBoost/Checkpoint20A_XGB_Specialized_Task_Design.md) · [Reference evidence](results/ml/Checkpoint20A/XGBoost/Checkpoint20A_XGB_Reference_Evidence.csv)'))
    nb=nbf.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'Project Python','language':'python','name':'python3'},'language_info':{'name':'python'},'checkpoint':'20A-XGB','new_model_fits':0})
    nbf.write(nb,ROOT/'Checkpoint20A_XGBoost_Investigation.ipynb')

if __name__=='__main__':main()
