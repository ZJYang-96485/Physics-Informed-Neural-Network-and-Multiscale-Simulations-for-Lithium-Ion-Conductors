"""Build CP19 reports and two presentation notebooks without fitting models.

The notebooks read saved experiments, check integrity and exercise prediction.
Expensive/source-dependent reproduction is explicit and separate from rendering.
"""
from pathlib import Path
import html
import json
import sys
import nbformat as nbf
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]; R=ROOT/'results/ml'
sys.path.insert(0,str(R))
from checkpoint19_preflight import verify

def csv(name):return pd.read_csv(R/f'checkpoint19_{name}.csv')
def mdtable(frame):
    # No optional tabulate dependency; escape pipes/newlines in scientific tables.
    def val(x):
        if pd.isna(x):return '—'
        if isinstance(x,float):return f'{x:.4f}'
        return str(x).replace('|','\\|').replace('\n',' ')
    return '| '+' | '.join(frame.columns)+' |\n| '+' | '.join(['---']*len(frame.columns))+' |\n'+'\n'.join('| '+' | '.join(val(x) for x in row)+' |' for row in frame.itertuples(index=False,name=None))

SEARCH='''Searches were performed November 30, 2026 (America/Chicago), using publisher pages, Crossref metadata, JMLR and an author-deposited arXiv manuscript. Queries included “migration barrier local coordination distortion cathode,” “rotation invariant bond orientational order,” “Voronoi materials descriptors,” “VOPO4 Li Na diffusion,” and “nested grouped cross validation model selection.” Primary methods and relevant chemistry were included; unrelated battery papers, unverified identities and inaccessible claims were excluded. Metadata verification does not establish that a scientific claim was read in full text. The search log, evidence matrix and post-gate reading addendum record exact access scope.''' 
LITERATURE='''Local environments motivate descriptor hypotheses through Jalem2012/Jalem2015; Jalem2012 is solid-electrolyte evidence, not cathode training data. Steinhardt1983 motivates angular invariants, and Ward2017 motivates geometric structural attributes. Baur1974 supplies historical context only because its full text was inaccessible. Lin2017 establishes the importance of VOPO4 framework chemistry in the dominant source group. These sources motivate representation choices; they do not demonstrate predictive improvement in our cohort.'''
PHYSICS=r'''For a specified DFT pathway, the forward barrier is $E_m=\max_s E(s)-E_i$. The source target is retained as reported; no new NEB calculation is performed. A transition-state-theory rate has the schematic form $\Gamma=\nu\exp[-E_m/(k_BT)]$ (Henkelman2000; Vineyard1957). The unknown prefactor, carrier population, network connectivity, hop correlations and temperature prevent deriving conductivity from our labels alone.

For initial-site anion distances $r_i$, define $\bar r=N^{-1}\sum_i r_i$ and radial distortion $D_r=N^{-1}\sum_i|r_i-\bar r|/\bar r$. Neighbors include the complete shell tied with the sixth-smallest periodic distance, using a $10^{-8}$ Å tie tolerance. This is an explicit geometric convention, not an inferred chemical coordination number.

For unit neighbor directions $\mathbf u_i$, $Q_4=\sqrt{N^{-2}\sum_{ij}P_4(\mathbf u_i\cdot\mathbf u_j)}$, where $P_4(z)=(35z^4-30z^2+3)/8$; diagonal pairs are included. The implementation is rotation invariant and checked against spherical harmonics. The third new descriptor is the mover's periodic **point Voronoi volume**, not ionic free volume or a transition-state bottleneck. All three use the exact source initial configuration and identified mover; no target-pathway image or target energy enters these calculations.'''
MODEL_MATH=r'''A regression tree asks successive threshold questions about input variables and assigns a constant output at each terminal leaf. For example, a learned hop-distance threshold divides paths into two groups; its threshold and leaf values come only from the training data. XGBoost adds many small trees to correct earlier prediction errors (ChenGuestrin2016).

The implementation uses $\hat y(x)=b+\sum_{t=1}^{T}\eta f_t(x)$ and a squared-error training loss with penalties on tree size and leaf weights: $\mathcal L=\sum_i\tfrac12(y_i-\hat y_i)^2+\sum_t[\gamma L_t+\tfrac12\lambda\sum_\ell w_{t\ell}^2+\alpha\sum_\ell|w_{t\ell}|]$. Here $T$ is the number of trees, $L_t$ their leaf count, $\eta$ shrinkage, and $\alpha,\lambda$ weight penalties. Native saved leaf scores already include shrinkage.

The median baseline uses only current training-fold targets. Ridge uses training-only standardization and $\alpha=10$. Final depth-1 trees give additive threshold effects; they cannot learn feature interactions. “Physics-informed” describes verified physical inputs, not a hard equation constraint on the estimator.'''
VALIDATION=r'''Connected groups link paths sharing a framework or source paper. Original three-fold assignments are preserved; LOGO holds out each entire connected unit. No random row split is used. Candidate M2/M8/M9 and four prespecified configurations are selected by three-fold **inner** grouped validation in each outer training set. M9 removes constant features and $|r|\ge0.98$ correlations using only that training set.

Selection minimizes equal-group inner MAE, with a prespecified 0.01 eV practical band that favors fewer inputs, shallower trees and fewer trees. It is not a confidence interval. Full-data final selection repeats this rule on B. Nested outer scores evaluate the selection procedure, whose choices vary by fold; they do not directly validate the final full-B estimator. Earlier project decisions already inspected this same small cohort, so this is not an untouched external test (VarmaSimon2006; CawleyTalbot2010; Roberts2017).

$\mathrm{MAE}=n^{-1}\sum_i|y_i-\hat y_i|$, $\mathrm{RMSE}=\sqrt{n^{-1}\sum_i(y_i-\hat y_i)^2}$, and $\mathrm{gMAE}=G^{-1}\sum_g n_g^{-1}\sum_{i\in g}|y_i-\hat y_i|$. Group-balanced MAE prevents a large group from determining the result solely through its path count. $R^2$ compares squared error with variation around the held-out target mean; it is undefined for singleton folds.'''
LIMITS='''The dataset contains only ten primary connected units; C01 contains 32/61 paths. Li/Na identity and chemistry are confounded. DFT functional, occupancy and original path protocol variation remain source uncertainties. Endpoint cell differences and equally shortest periodic images limit directional interpretation. Geometric proxies omit transition-state relaxation, electronic effects and a complete vacancy network. The model has not demonstrated reliable superiority over the median on unseen groups and must not rank arbitrary Materials Project formulas for synthesis. Materials Project supplies candidate context elsewhere in the preserved project; the present labels and linked endpoints come from the literature-derived DFT source. Stability, synthesizability, conductivity, macroscopic mobility and electrode performance require separate evidence.'''

def bibliography(keys=None):
    refs=pd.read_csv(ROOT/'references/checkpoint19/reference_master.csv').fillna('')
    if keys:refs=refs[refs.citekey.isin(keys)]
    lines=[]
    for row in refs.itertuples():
        year=int(row.year); vol=str(row.volume).removesuffix('.0')
        identity=f'{row.authors} ({year}). {row.title}. *{row.journal}* {vol}, {row.pages}.'
        link=f'[DOI: {row.doi}]({row.DOI_url})' if row.doi else f'[Publisher]({row.official_url})'
        lines.append(f'- **{row.citekey}.** {identity} {link}')
    return '\n'.join(lines)

def reports():
    overall=csv('model_comparison');overall=overall[(overall.population=='B')&(overall.aggregation_level=='overall')]
    key=overall[overall.model_id.isin(['M0','Ridge_M2','M2','M7','M8','M9','XGB_nested_selection'])][['validation_protocol','model_id','mae_eV','rmse_eV','r2','group_balanced_mae_eV','mae_improvement_vs_median_pct']]
    selection='''The training-only full-B rule selects **M9 / P1_stump**, with 12 retained inputs, 80 trees, depth 1, learning rate 0.05, minimum child weight 5, lambda 20, alpha 0.1, row/column subsampling 0.8, gamma 0, seed 404, one CPU thread and histogram splitting. The estimator is retained as an exploratory, executable artifact because it has compact, audited physical inputs and conservative complexity. It is **not** a validated improvement over the median, and is not selected merely because one outer score is smallest.

Fixed-P0 M9 gives three-fold MAE 0.28197 eV against median 0.28583 eV (1.35% lower), but LOGO 0.29460 against 0.29286 eV. The nested selection procedure gives three-fold 0.28486 and LOGO 0.29489 eV; LOGO group-balanced MAE is 0.26986 against 0.26701 eV. Small three-fold gains are not stable across validation schemes. All primary R² values of the nested procedure are negative. The 5,000-resample paired group-bootstrap LOGO equal-group difference is +0.00285 eV, with conditional nominal 95% range −0.05084 to +0.05269 eV. This resamples saved predictions without refitting and does not provide calibrated uncertainty or guaranteed coverage.

The proper development decision is to freeze this exploratory baseline and wait for independently verified cathode frameworks and path-resolved structural information before increasing complexity. Do not deploy it as a confident materials-selection model. Feature gain, SHAP and held-out permutations are diagnostic outputs, not another feature-selection loop.'''
    (R/'checkpoint19_model_selection_report.md').write_text('# Checkpoint 19 — model-selection decision\n\n'+selection+'\n\n'+mdtable(key)+'\n\n'+VALIDATION+'\n\n'+LIMITS+'\n\nFull training-only trials: [sensitivity CSV](checkpoint19_hyperparameter_sensitivity.csv). Split lineage: [manifest](checkpoint19_outer_selection_manifest.csv). No additional configurations were introduced after inspecting outer predictions.\n')
    discovery='''# Day 17 — Physics-informed XGBoost model discovery

The project now has an audited initial-site representation, controlled grouped experiments, a serialized exploratory predictor and a strict input interface. Held-out-group superiority remains unestablished. “Day 17” is the requested artifact name, not a claim that seventeen execution days elapsed.

## Preservation and provenance

All 1,173 frozen project files and three external inputs were hashed as received, including pre-existing uncommitted Checkpoint 18 documentation changes. CP1–18 files are reused, never overwritten or refitted without reason. Original targets, 71 identifiers, connected groups and frozen fold assignments remain intact. The actual CP16 runtime metadata agrees with the present package versions; contradictory older narrative version strings are not treated as a reason to rerun historical models.

Population B has 61 paths, 28 Li and 33 Na, in ten connected units. A has 71/11; B-sensitivity has 59/9. No UMA, BVSE, experimental, diffusivity or conductivity targets were merged. Exact source endpoints and mover indices are record-linked; no formula-only structure substitution was used.

## Day-1 feature discovery

Three new initial-site features were calculated for all 71 paths: radial distortion, Q4 and point Voronoi volume. Compact chemistry adds host atomic-number mean and spread. M8 is M2 plus the three geometric inputs (21 features); M9 has twelve candidate physical inputs, with filtering trained inside each split. The CP18 85-variable registry is cross-referenced on this distinct DFT cohort: 64 full-coverage variables, one subset variable, eight diagnostics, one superseded variable and eleven unavailable proposals. Recomputed definitions do not transfer LiTraj labels.

The shell, mover and periodic geometry calculations are explicit. Four representation transformations across 71 structures give 852 descriptor comparisons, with zero failures and maximum difference 6.04×10⁻14. All periodic Voronoi calculations carry completeness certificates. Analytic octahedral/cubic cases and an independent spherical-harmonic Q4 check are included in the test suite.

Geometry audit retained five shortest-image ambiguities and eleven differing endpoint cell matrices (eight in B). JID 213 changes cell volume by 23.49%. These are limitations on path correspondence, not automatic label rejection. Two initial shells contain seven/eight tied neighbors; complete ties are retained. New descriptors use only the initial configuration. The β-NaVP2O7 pair remains descriptor-identical with targets 0.17/0.25 eV; it is neither averaged nor relabeled. Its individual path attribution remains unresolved.

The gate-pinned registry preserves historical definitions verbatim, including CP11 “endpoints absent” statements. Those describe an earlier checkpoint. A separate clarification table documents recovered CP15 endpoints and naming differences without changing the frozen gate.

## Literature-supported hypotheses

'''+SEARCH+'\n\n'+LITERATURE+'\n\nSee [full search record](../../references/checkpoint19/README.md), [evidence matrix](../../references/checkpoint19/citation_evidence_matrix.csv) and [reading addendum](../../references/checkpoint19/fulltext_review_addendum.md).\n\n'+PHYSICS+'\n\n## Day-2 controlled experiments\n\n'+VALIDATION+'''\n\nThe experiment used 12 prespecified configurations (M2/M8/M9 × four parameter sets), not an exhaustive search. Repeated grouped inner fitting over 39 outer splits required 1,551 XGBoost fits and 39 Ridge fits. These fast single-thread fits took about 22 seconds; the number of fits is not an independent sample count. M0–M7 reference predictions were read from CP16. One additional final XGBoost fit used all 61 B rows. No GPU or ML acceleration was needed.

'''+mdtable(key)+'\n\n## Decision and diagnostics\n\n'+selection+'''

The largest nested LOGO residual is source Devi2025:476 in C01: actual 2.308 eV, prediction 0.572 eV. All outliers are retained. Group-balanced and pooled measures disagree because path counts are uneven. Fold importance varies; the original hop is available in the M2-selected fold while robust hop is used in the M9 folds. Absence from one selected set is not evidence of zero physical effect. Permutations across correlated chemistries are sensitivity diagnostics, not real candidate structures.

Native contribution additivity is verified on all three saved outer models. For the final 80-stump estimator an independent cover-weighted leaf algebra reproduces native SHAP contributions within 1.43×10⁻8 eV. This verifies implementation, not physical causation or predictive validity.

## Day-3 finalization

The final native JSON model round-trips all 61 predictions exactly. The interface validates all twelve named numeric inputs, declared units and schema version, with no imputation. It reports in-domain, extrapolative, incomplete or incompatible status; range flags, standardized nearest-neighbor distances and nearest training records; declared family evidence; and explicit limitations. The distance threshold is a training cross-group 95th percentile heuristic (1.4372), not an uncertainty interval. An observed training record exercises functionality only. No fabricated unseen candidate is claimed as a discovery.

Twenty-two tests cover analytic geometry, validation separation and input/serialization behavior. Figure exports and notebooks are presentation stages and do not refit estimators. Full reproduction commands and external-input requirements are in the Appendix and run manifests.

## Limitations and next work

'''+LIMITS+'''

Prioritize new independent cathode framework/paper units, especially underrepresented Li and Na families, with verified DFT endpoints, periodic hop images, occupancies, DFT settings and path identifiers. More paths in C01 would increase row count without resolving chemistry generalization. Retain a future external holdout before any new representation/model development. Neural models and material-level transport remain separate future research and were not implemented.

The requested three-day sequence is represented by completed scientific stages; recorded UTC timestamps report actual execution duration. This report does not claim that three calendar days elapsed. The hard submission deadline is December 10, 2026 (America/Chicago). Nothing has been committed or pushed.
'''
    (R/'Day17_Physics_Informed_XGBoost_Model_Discovery.md').write_text(discovery)
    final='''# MSE 404 — Physics-informed prediction of Li/Na cathode migration barriers

## Abstract

We tested whether composition, path length and physically defined stable-site geometry can predict individual literature-derived DFT Li/Na migration barriers. Among 61 confirmed-cathode paths in ten framework/paper connected units, a compact XGBoost representation modestly improved three-fold error but did not consistently beat a training-fold median under leave-one-group-out validation. A reproducible exploratory estimator and strict prediction interface were finalized; current evidence does not support confident screening of arbitrary materials or prediction of conductivity.

## Question and scientific context

Battery ions must move between storage sites during charging and discharge. The energy needed for one specified atomic hop helps explain local transport, but does not by itself determine electrode performance. This study asks whether interpretable pre-NEB inputs carry transferable information about DFT barriers. It extends an established dataset through feature and validation engineering rather than adding labels or claiming a new algorithm.

'''+PHYSICS+'\n\n## Literature search and data\n\n'+SEARCH+'\n\n'+LITERATURE+'''

The literature-derived source is Devi2025 (DOI 10.1038/s41597-025-06196-x); the distributed local source contains 619 records, while the publication describes 621. This upstream discrepancy is preserved. The consolidated cathode populations A=71/11, B=61/10 and B-sensitivity=59/9 use existing role review and source-framework connectivity. Only B is primary. B contains 28 Li and 33 Na paths; the dominant VOPO4 source contributes 32 paths. Same-framework/source dependence prevents treating every row as independent. The complete data lineage, CP1–18 history and endpoint recovery evidence are retained in the Appendix.

## Method

'''+MODEL_MATH+'\n\n'+VALIDATION+'''

M0–M7 preserve prior ablations. M8 adds the three new local features to M2. M9 combines ion identity, certified shortest hop length, nominal ion density, volume per atom, host atomic-number mean/spread, O/F/P host fractions and the three initial-site features. Raw cell size, arbitrary numeric space-group encoding, source identity, evidence flags, target-pathway images and transport labels are excluded from new selection.

## Results

'''+mdtable(key)+'\n\n'+selection+'''

The largest residual occurs in the 2.308 eV Na path from C01; the nested held-out prediction is approximately 0.572 eV. Li/Na and per-group residual summaries reveal chemical coverage effects but do not identify causal ion-size effects. Initial radial distortion, hop length and density/volume appear in fitted explanations, with fold instability and correlated inputs preventing a unique physical attribution. Fixed M8 improves RMSE relative to M2 but not LOGO MAE over the median. Supplementary population definitions change comparisons, reinforcing the preliminary interpretation.

## Integrity, reproducibility and applicability

New features are complete for all 71 paths and pass 852 transformation comparisons. Five equal-distance image ambiguities, eleven endpoint cell differences, and the unresolved β-NaVP2O7 pair are documented and retained. No post-target geometry enters the new features. SHAP additivity and independent stump algebra checks pass. Native JSON serialization is verified exactly; all 22 current tests pass. Full parameter/feature/input hashes, software versions, seeds and split lineage accompany the fitted model.

The input interface requires twelve explicit, unit-checked numbers for a known migration path and a compatible source representation. It rejects missing or mismatched inputs and warns on range, distance and family compatibility. In-domain status is a heuristic, not proof of phase identity, synthesizability or low prediction error. No individual prediction intervals are calibrated. Notebook code reads frozen experimental outputs and verifies the interface without retraining; the separate scripts reproduce feature generation, fitting and diagnostics in the documented order.

## Conclusions and design relevance

'''+LIMITS+'''

The useful senior-design outcome is a verified modeling workflow and an honest boundary on present design claims. Acquisition should emphasize independent cathode families and trustworthy path/occupancy metadata, followed by an external grouped test. Structural descriptors may then support path selection for higher-fidelity verification. A top-five materials list is not justified by this model.

## Figures and supporting record

All sixteen figures are in [the figure directory](figures/checkpoint19/), each as PDF/SVG/300-dpi PNG with [captions and provenance](figures/checkpoint19/captions.md). The submission notebook is [Highlights](../../XGBoost_Highlights.ipynb); technical tables, previous conclusions and supplementary analyses are in [Appendix](../../XGBoost_Appendix.ipynb). Stage timing, preservation and no-commit status are reported in the final verification record; stage names do not assert three elapsed calendar days.

## References

'''+bibliography()+'\n'
    (R/'MSE404_XGBoost_Final_Report.md').write_text(final)
    registry=csv('physics_feature_registry'); clar=[]
    for row in registry.itertuples():
        if any(s in str(row.definition).lower() for s in ['absent','impossible','no exact record-linked']):
            if row.feature_name=='feat_hop_length_A':
                current='Historical canonical source hop preserved for M1–M8. Exact source endpoints were recovered in CP15; robust_hop_length_A is independently certified and used by M9. Historical value is not silently replaced.'
            else:
                current='Historical CP11 alias/proposal, not an active input under this name. CP15/19 exact endpoint geometry is now available under explicit distance/count names; coordination depends on a declared shell/cutoff. No alias equivalence or bottleneck definition is inferred.'
            clar.append(dict(feature_name=row.feature_name,historical_definition=row.definition,current_interpretation=current,
                reason='CP19 registry deliberately preserves inherited taxonomy text; this overlay prevents interpreting historical unavailability as current endpoint absence.',
                active_in_selected_final_model=False))
    pd.DataFrame(clar).to_csv(R/'checkpoint19_registry_clarifications.csv',index=False)

BOOT='''from pathlib import Path
import sys, json, html
import numpy as np
import pandas as pd
from IPython.display import display, HTML, Image, Markdown
ROOT=Path.cwd()
if not (ROOT/'results/ml/checkpoint19_final_xgboost.json').exists():
    raise RuntimeError('Open this notebook from the repository root.')
R=ROOT/'results/ml'
sys.path[:0]=[str(ROOT),str(R)]
from checkpoint19_preflight import verify
frozen=verify()
def read(name): return pd.read_csv(R/f'checkpoint19_{name}.csv')
def table(frame,title='Supporting table',expanded=False):
    content=frame.to_html(index=False,float_format=lambda x:f'{x:.4f}',escape=True)
    if len(frame)>15 and not expanded:
        content='<details><summary>'+html.escape(title)+f' — {len(frame)} rows (expand)</summary>'+content+'</details>'
    display(HTML('<div class="cp19-table">'+content+'</div>'))
captions=json.loads((R/'figures/checkpoint19/captions.json').read_text())
def figure(number):
    item=next(x for x in captions if x['number']==number)
    display(Image(filename=str(R/'figures/checkpoint19'/f"{item['stem']}.png"),width=850))
    display(Markdown(f"**Figure {number}.** {item['caption']}"))
display(HTML('<style>.cp19-table{overflow-x:auto;max-height:600px;overflow-y:auto;margin:12px 0}.cp19-table th{background:#13294B;color:white}.cp19-table td{max-width:440px;white-space:normal;vertical-align:top}h1,h2,h3{color:#13294B}summary{color:#13294B;font-weight:bold;cursor:pointer}</style>'))
data=read('modeling_dataset'); b=data[data.population_B_confirmed_cathode].copy()
comparison=read('model_comparison'); overall=comparison[comparison.aggregation_level=='overall']
assert len(data)==71 and len(b)==61 and b.connected_group.nunique()==10
print(f'Checked {len(frozen["frozen_files"]):,} preserved project files; B: 61 paths / 10 connected units. No model fitting in this notebook.')'''

API_CODE='''from src.models.migration_barrier_predictor import predict_migration_barrier
features=read('final_feature_manifest')
row=b.iloc[0]
payload={
    'features':{name:float(row[name]) for name in features.feature_name},
    'units':dict(zip(features.feature_name,features.units)),
    'feature_schema_version':'CP19_barrier_input_schema_v1',
    'structural_family':row.connected_group,
    'family_evidence':f"Observed training record {row.source_record_id}; no external phase identity asserted."}
result=predict_migration_barrier(payload)
assert result['status'] in ['in_domain','extrapolative']
display(HTML('<p><b>Functional demonstration only:</b> observed training record '+html.escape(row.source_record_id)+'. This is not a new candidate or validation result.</p>'))
display(HTML('<pre>'+html.escape(json.dumps(result,indent=2))+'</pre>'))'''

def notebooks():
    def md(text):return nbf.v4.new_markdown_cell(text.strip())
    def code(text):return nbf.v4.new_code_cell(text.strip())
    def write(name,cells):
        nb=nbf.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'Python (project .venv)','language':'python','name':'python3'},'language_info':{'name':'python','version':'3.12.7'},'checkpoint':19,'execution_policy':'Read saved experiments; validate preservation and inference, no implicit refitting.'})
        nbf.write(nb,ROOT/name)
    main=[]
    def section(title,text,commands=None):
        main.append(md('## '+title+'\n\n'+text))
        if commands:main.append(code(commands))
    main.append(md('# Physics-informed XGBoost for Li/Na cathode migration barriers\n\n**MSE 404 · Senior design · Checkpoint 19**\n\nA functional exploratory model with explicit generalization limits. The principal result is a verified workflow; reliable improvement on unseen groups remains unestablished. UIUC navy and orange are used throughout. This notebook records the CP19 changes; original notebooks and CP1–18 artifacts are preserved.'))
    section('1. Why this project matters','We want to help battery researchers understand how easily lithium or sodium can move between storage sites. Predicting the energy needed for one specified atomic hop is a practical first step; it does not alone establish a good or synthesizable battery material.')
    main.append(code(BOOT))
    section('2. Research question and physical target',PHYSICS.split('\n\n')[0]+'\n\nCan composition and pre-NEB structure describe differences between individual DFT barriers across **unseen framework/paper groups**? The target is `migration_barrier_eV`; no conductivity, voltage or mobility labels are fitted.')
    section('3. Literature search and design evidence',SEARCH+'\n\n'+LITERATURE+'\n\nThe [search log](references/checkpoint19/reference_search_log.csv), [claim evidence matrix](references/checkpoint19/citation_evidence_matrix.csv) and [full-text reading addendum](references/checkpoint19/fulltext_review_addendum.md) distinguish metadata verification from actually reviewed evidence. Devi2026 supplies a useful modern comparison, but its different population and split do not provide a directly comparable benchmark.',
      "refs=pd.read_csv(ROOT/'references/checkpoint19/reference_master.csv')\nchosen=['Jalem2012','Steinhardt1983','Ward2017','Lin2017','ChenGuestrin2016','VarmaSimon2006','Devi2026']\ntable(refs[refs.citekey.isin(chosen)][['citekey','doi','official_url','evidence_location']], 'Selected evidence')")
    section('4. Dataset and provenance','The primary population B contains **61 paths, 28 Li / 33 Na, ten connected groups**. Exploratory A has 71/11; B-sensitivity 59/9 removes the unresolved β-NaVP₂O₇ pair together. The literature-derived Devi2025 labels and exact record-linked endpoints are retained. Formula similarity is not used as proof of structure identity. No new labels or datasets were acquired.',
       "table(pd.DataFrame([['A',71,11,38,33],['B (primary)',61,10,28,33],['B sensitivity',59,9,28,31]],columns=['Population','Paths','Connected units','Li','Na']))\nfigure(3)")
    section('5. Feature representation',PHYSICS.split('\n\n',1)[1]+'\n\nM2 has 18 established inputs; M8 adds the three new initial-site features. M9 combines geometry with compact chemistry (host Z mean/spread and O/F/P host fractions). All new inputs are complete on 71 paths. Nominal density describes the source configuration, not the experimental vacancy concentration.',
       "table(read('final_feature_manifest')[['feature_name','units','definition']], 'Twelve final input definitions', True)")
    section('6. Physical hypotheses and integrity','Distorted cages may change local migration energetics; angular invariants distinguish cages with similar radial sizes; point Voronoi volume describes local partitioned space. These are testable hypotheses, not constraints forcing a transport law. All 852 transformation comparisons passed. Five shortest-image ties and eleven endpoint-cell differences are retained and documented. New geometry uses the initial configuration so that ambiguous final-cell mappings do not silently generate directional features.',
       "table(read('physics_feature_hypotheses')[['hypothesis','candidate_feature','physical_rationale','support']], 'Feature hypotheses')")
    section('7. Exploratory data analysis','The target has a long upper tail and uneven group coverage. C01 supplies 52.5% of primary paths. Correlations and Li/Na differences describe this cohort and do not establish causal chemistry effects. Full EDA and redundancy tables are in the Appendix.',
       'figure(1)\nfigure(5)')
    section('8. Model construction and underlying mathematics',MODEL_MATH)
    section('9. Controlled feature and parameter discovery','M0–M7 are preserved historical experiments. New fixed-P0 M8/M9 and Ridge are compared on identical splits; selection considers only M2/M8/M9 × four prespecified parameter sets. This requires 1,551 repeated XGBoost fits and 39 Ridge fits across all populations; it is still only ten independent primary groups. The native final fit is additional. All fits ran on one CPU thread; acceleration was unnecessary.',
       'figure(14)')
    section('10. Validation and model-selection rule',VALIDATION)
    section('11. Held-out performance','Fixed M9 modestly improves three-fold MAE but fails to improve LOGO MAE. The nested selection procedure is essentially tied with the median in three-fold evaluation and slightly worse under LOGO. Negative R² and group-bootstrap ranges crossing zero prevent a strong predictive claim.',
       "key=overall[(overall.population=='B')&overall.model_id.isin(['M0','M2','M8','M9','XGB_nested_selection'])]\ntable(key[['validation_protocol','model_id','mae_eV','rmse_eV','r2','group_balanced_mae_eV']], 'Primary grouped results', True)\nfigure(7)")
    section('12. Model interpretation','The final fit uses hop distance, ion identity and radial distortion prominently. Exact SHAP contributions explain fitted outputs, not physical causation. Correlated features share information; fold importance varies. Native additivity and independent stump algebra passed; that is implementation evidence, not generalization evidence (Lundberg2020; Strobl2008).',
       'figure(13)')
    section('13. Error investigation','The largest LOGO residual is Devi2025:476 in C01: actual 2.308 eV versus predicted 0.572 eV. High barriers are systematically difficult. All records are preserved. Groupwise errors and Li/Na biases are confounded with source chemistry. Conditional bootstrap ranges use saved predictions, without refitting; they are not individual prediction intervals.',
       'figure(10)\nfigure(11)')
    section('14. Final estimator and usable prediction interface','Final training-only selection chose **M9 / P1**, twelve inputs, 80 depth-1 trees, learning rate 0.05, min-child-weight 5 and lambda 20 (seed 404). It is an exploratory artifact, not a proven improvement. Depth-1 trees learn additive threshold effects without interactions. Native JSON serialization round-trips exactly. The interface requires named finite inputs, exact units and schema version; it returns compatibility status, range/distance flags, nearest training records and warnings. Missing values are not imputed. Family metadata requires explicit evidence and is never used as a predictor.',
       API_CODE)
    section('15. Conclusions and practical next step',LIMITS+'\n\nFreeze the present estimator and collect genuinely independent, path-verified cathode framework/paper units before increasing complexity. Keep an external holdout untouched during the next development cycle. No top-five material discovery list is supported. All CP19 changes, equations, experiments, limitations and interface behavior are documented here and in [the Appendix](XGBoost_Appendix.ipynb); hashes and actual timing are in the final verification record. No commit or push was performed.')
    section('16. References',bibliography()+ '\n\nComprehensive access scope, exact evidence locations and screening records are in [the reference directory](references/checkpoint19/). Historical references are preserved; inaccessible full text is not presented as reviewed.')
    write('XGBoost_Highlights.ipynb',main)
    app=[md('# Technical Appendix — Physics-informed XGBoost\n\n**Checkpoint 19 · MSE 404 · A–U supporting record**\n\nHistorical artifacts remain authoritative for what was concluded at each stage. Superseded availability claims are labeled explicitly. All new CP19 changes are recorded below; this notebook reads saved experiments and runs integrity/inference checks without training.'),code(BOOT)]
    def a(title,text,commands=None):
        app.append(md('## '+title+'\n\n'+text))
        if commands:app.append(code(commands))
    history=[
      ('1','Repository and source inspection','Existing project source inventories; no new CP19 source acquisition.'),
      ('2','Migration-barrier EDA','284 auxiliary paths; classifications retained, not conductivity labels.'),
      ('3','Readiness and grouping','71 provisional cathode paths; 11 framework/paper connected groups.'),
      ('4','First baseline','Grouped XGBoost versus training-fold median; exploratory performance.'),
      ('5','Model diagnosis','Coverage and structural-information limitations, not solved by row count.'),
      ('6','LiTraj audit','Independent fidelity; not merged into DFT labels.'),
      ('7','Dataset expansion audit','Separate evidence/target populations and source citations.'),
      ('8','Descriptor pilot','Energy profiles available; atomic images initially unavailable.'),
      ('9','Five-trajectory extraction','UMA structural explanation; highest image is not proven saddle.'),
      ('10','Periodic/linkage audit','Triclinic validation and no formula-only DFT–UMA path matches.'),
      ('11','DFT structural availability','Historical endpoint absence later superseded by exact source recovery.'),
      ('12','Consolidation','Frozen 71-path canonical dataset and target/group integrity.'),
      ('13 / 13B','Comprehensive EDA / presentation','Distributions and polished report figures.'),
      ('14','Readiness / figure QA','Explicit training inputs and figure refinements.'),
      ('15','Exact endpoint descriptors','Recovered DFT initial/final structures; no transition-state features.'),
      ('16','Ablation / generalization','M0–M7, A/B/B-sensitivity and robust-hop sensitivity retained.'),
      ('17','Mobility-physics preparation','Not additional migration-barrier labels; no current mobility fit.'),
      ('18','Network preparation','Existing preparation only; CP19 does not implement a neural model.'),
      ('19','Present work','New audited initial-site geometry, controlled XGBoost selection, serialized API, 16 figures and two new notebooks.')]
    history_df=pd.DataFrame(history,columns=['Checkpoint','Development','Current interpretation']);history_df.to_csv(R/'checkpoint19_development_history.csv',index=False)
    a('A. Development history and preservation','All CP1–18 files are preserved as received, including pre-existing uncommitted CP18 revisions. Previous model conclusions remain visible. The full frozen file index provides exact paths and hashes. Earlier “endpoint unavailable” statements describe that stage, not present availability.',
      "table(read('development_history'), 'Checkpoint history', True)\nreports=sorted([p for p in (ROOT/'results').rglob('Day*.md') if 'checkpoint18_sources' not in str(p)])\ndisplay(Markdown('\\n'.join('- ['+p.name+']('+str(p.relative_to(ROOT))+')' for p in reports)))\ndisplay(Markdown('Historical notebooks: [migration barriers](XGBoost_Migration_Barrier_Analysis.ipynb), [mobility study](Ionic_Mobility_XGBoost.ipynb), [CP18 preparation](Checkpoint18_Complete_Network_Preparation.ipynb).'))")
    a('B. Data-source and DFT provenance','Devi2025 distributes the literature-derived DFT records; the local source has 619 entries (publication: 621). CP15 exact JID/endpoints and mover recovery is reused. Source JSON SHA-256 is `fe8347abbbdb6d941805f645b7d5651eb919ecd3649c12f44535b948a737d8cd`. No new labels are downloaded. MP candidates remain context rather than a substituted structure source.',
      "cols=['source_record_id','material_formula','mobile_ion','connected_group','source_bibtex_key','source_title','target_provenance','migration_barrier_eV']\ntable(data[cols], 'Full 71-path provenance')")
    a('C. Data integrity and structure correspondence','Targets and recovered identities agree for all 71 paths. The source initial and final cells differ for eleven paths, including eight primary records; five shortest hops have equally short periodic-image choices. Cell/geometry flags are not automatically invalid labels. New features use only the source initial configuration. Invariance audits cover rotation/translation, atom permutation, unimodular bases and exact replication.',
      "table(read('source_geometry_audit'),'Exact geometry audit')\ntable(read('registry_clarifications'),'Historical-definition clarification')\ndisplay(HTML('<pre>'+html.escape((R/'checkpoint19_feature_invariance_summary.json').read_text())+'</pre>'))")
    a('D. Complete EDA','All high barriers and small groups remain. Framework/paper groups are connected units, not necessarily single phases. Correlations are descriptive and do not determine the final feature set.',
      "table(read('eda_group_summary'), 'All population/group distributions')\ntable(read('eda_feature_associations'), 'Full descriptive feature associations')\nfigure(1)\nfigure(2)\nfigure(3)\nfigure(4)\nfigure(5)")
    a('E. Descriptor registry and definitions',PHYSICS+'\n\nThe 151-row registry includes historical variables, metadata and unavailable proposals, not 151 training inputs. Consult the clarification overlay for historical availability text. Nominal density and mobile-ion content are source-configuration descriptors; vacancy fractions are not invented.',
      "table(read('physics_feature_registry'), 'Full registry')\ntable(read('registry_clarifications'), 'Current interpretation overlay')\ntable(read('cp18_registry_crosswalk'), 'All 85 CP18 registry entries on DFT cohort')\ntable(read('cp18_recomputed_feature_audit'), 'Full CP18-definition recalculation values')")
    a('F. Physical hypotheses',LITERATURE+'\n\n'+MODEL_MATH,
      "table(read('physics_feature_hypotheses'),'All physical hypotheses', True)")
    a('G. Availability and redundancy','New geometry is complete on A/B/B-sensitivity. M9 filters constants and highly correlated pairs in a fixed physical order inside the current training data. No global target association is used for selection. More descriptors need not supply independent information.',
      "table(read('feature_availability'),'All feature/population availability')\ntable(read('feature_redundancy_audit'),'Full descriptive redundancy audit')\nfigure(6)")
    a('H. Preserved M0–M7 configurations','Historical CP16 reference features, parameters, folds and outputs are reused. M3 raw cell descriptors are historical sensitivity inputs, not candidates in new selection. CP16 actual environment metadata matches the current runtime; historical refitting was unnecessary.',
      "table(pd.read_csv(R/'checkpoint16_feature_set_manifest.csv'),'Complete historical feature manifest')\ndisplay(Markdown('[CP16 source script](results/ml/checkpoint16_physics_informed_xgboost_ablation.py) · [CP16 report](results/ml/Day14_Physics_Informed_XGBoost_Ablation.md)'))")
    a('I. M8/M9 construction and feature gate','M8 adds radial distortion, Q4 and local point Voronoi volume to the eighteen M2 variables. M9 uses the twelve compact candidates, certified shortest hop and inside-training filtering. New final-site/directional variants were withheld because of endpoint-cell and periodic-image ambiguities. This decision preceded outer evaluation; no new representations were added afterward.',
      "table(read('final_feature_manifest'),'Final ordered feature contract', True)\ndisplay(HTML('<pre>'+html.escape((R/'checkpoint19_feature_gate.json').read_text())+'</pre>'))\ndisplay(Markdown('[Feature construction script](results/ml/checkpoint19_feature_engineering.py) · [geometry implementation](src/models/checkpoint19_geometry.py) · [invariance audit](results/ml/checkpoint19_validate_features.py)'))")
    a('J. Complete three-fold results',VALIDATION,
      "table(comparison[comparison.validation_protocol=='threefold'],'Complete population/model/fold three-fold metrics')\nfigure(7)\nfigure(8)")
    a('K. Complete LOGO results','All groups are withheld intact. R² is undefined for the singleton held-out group; pooled R² is defined over all held-out predictions. Every candidate is compared with the corresponding training-fold median.',
      "table(comparison[comparison.validation_protocol=='LOGO'],'Complete LOGO metrics')\ntable(read('group_error_summary'),'All population/group/model errors')\ntable(read('paired_group_bootstrap'),'Paired conditional group-bootstrap differences')\nfigure(9)\nfigure(10)")
    a('L. Population A/B/B-sensitivity','A contains ten additional provisional-role Li paths; it is not pooled into the confirmed primary fit. B-sensitivity removes the two unresolved β-NaVP₂O₇ records together. Population shifts are sensitivity evidence, not an opportunity to select whichever population gives the best score.',
      "table(overall,'All 72 population/model/validation aggregate results')\nfigure(15)")
    a('M. β-NaVP₂O₇ attribution sensitivity','JIDs 110 and 488 retain source labels 0.17 and 0.25 eV. Their selected descriptors are identical, and no representation can distinguish identical inputs. The pair is supported by Drozhzhin2019, corrected DOI 10.1021/acs.chemmater.9b02124, but individual original label-to-path attribution remains unresolved. No averaging, swapping or repair is performed.',
      "table(data[data.upstream_jid.isin([110,488])][['source_record_id','material_formula','migration_barrier_eV','connected_group','cp19_initial_radial_distortion','cp19_initial_anion_q4','cp19_initial_point_voronoi_A3']], 'Unresolved pair', True)\ntable(read('descriptor_collision_audit'),'Descriptor collision audit')")
    a('N. Triclinic hop sensitivity','Certified periodic-image distances replace component rounding for M9. Historical M1–M8 preserve the original canonical scalar for comparability. The shortest scalar does not resolve which periodic path was followed when several images tie. Source fractional displacement is interpreted in the initial cell; mismatched endpoint cells are flagged. CP16 already performed the paired robust-hop sensitivity below; these are preserved results, not new retraining.',
      "table(pd.read_csv(R/'checkpoint16_hop_sensitivity.csv'),'Preserved full hop sensitivity')\ndisplay(Markdown('[CP15 endpoint report](results/ml/Day13_Endpoint_Structure_Descriptor_Engineering.md) · [CP16 sensitivity source](results/ml/checkpoint16_hop_sensitivity.csv)'))")
    a('O. Hyperparameter sensitivity and selection','Only four prespecified parameter configurations are used, crossed with M2/M8/M9. Inner-group scores are selection data, not outer-test metrics. The full-data selected M9/P1 model is retained for compact interpretability with acknowledged weak generalization, rather than chosen by the smallest outer pooled error.',
      "protocol=json.loads((R/'checkpoint19_preregistered_protocol.json').read_text())\ndisplay(HTML('<details><summary>Prespecified protocol</summary><pre>'+html.escape(json.dumps(protocol,indent=2))+'</pre></details>'))\ntable(read('hyperparameter_sensitivity'),'Full inner selection trials')\ntable(read('outer_selection_manifest'),'All outer split selections and lineage')\ntable(read('fold_variability'),'Fold variability (descriptive)')\ndisplay(Markdown((R/'checkpoint19_model_selection_report.md').read_text()))")
    a('P. Full importance and SHAP','Gain is model-structural importance; permutations are held-out sensitivities and may violate conditional chemical relations (Strobl2008). The native exact contribution API supplies SHAP values without adding a package. Contributions sum to predictions within 2.8×10⁻7 eV in saved outer models. Independent final-stump algebra agrees within 1.43×10⁻8 eV. For a stump, contribution equals its observed leaf score minus its cover-weighted mean leaf score; the bias adds those means to the base score. No causal interpretation is warranted (Lundberg2020).',
      "table(read('feature_stability'),'Selection/gain stability across primary folds')\ntable(read('fold_gain_importance'),'All fold gain values')\ntable(read('permutation_importance'),'All held-out feature permutations')\ntable(read('block_permutation_importance'),'Joint block permutations')\ntable(read('oof_shap_values'),'All outer SHAP contributions')\ntable(read('final_model_shap_values'),'All final-model in-sample SHAP contributions')\nfigure(12)\nfigure(13)\nfigure(14)")
    a('Q. Residuals, outliers and domain diagnostics','Largest errors concentrate among high barriers in the dominant group. No record is removed because of its residual. Range/distance diagnostics use outer training data only, so they do not disguise feature leakage. They do not certify chemistry equivalence or predictive coverage.',
      "table(read('residual_investigation'),'All primary nested residuals with geometry flags')\ntable(read('ion_error_summary'),'Ion-stratified errors and signed bias')\ntable(read('heldout_domain_diagnostics'),'All held-out range/distance diagnostics')\nfigure(11)\nfigure(16)")
    a('R. Serialization, prediction and reproduction','Native JSON avoids pickle dependencies. The schema pins units, feature order, representation and model/reference hashes. All 61 API predictions equal serialized native predictions exactly. A known observed row is used below solely to exercise input handling. Test payloads with impossible or missing values are software tests, never material observations.',API_CODE)
    app.append(code("import xgboost as xgb\nmanifest=json.loads((R/'checkpoint19_final_model_run_manifest.json').read_text())\nfeatures=read('final_feature_manifest').feature_name.tolist()\nbooster=xgb.Booster();booster.load_model(R/'checkpoint19_final_xgboost.json')\nreference=read('prediction_domain_reference')\nassert manifest['model_sha256']==__import__('hashlib').sha256((R/'checkpoint19_final_xgboost.json').read_bytes()).hexdigest()\nassert len(booster.get_dump())==80\nfor row in reference.itertuples():\n    payload={'features':{f:float(getattr(row,f)) for f in features},'units':dict(zip(read('final_feature_manifest').feature_name,read('final_feature_manifest').units)),'feature_schema_version':'CP19_barrier_input_schema_v1','structural_family':row.connected_group,'family_evidence':'Observed source training record '+row.source_record_id}\n    native=float(booster.predict(xgb.DMatrix(pd.DataFrame([payload['features']],columns=features)))[0])\n    assert predict_migration_barrier(payload)['predicted_migration_barrier_eV']==native\nprint('All 61 real-record predictions match native model serialization; no fitting or training-error claims.')\ndisplay(HTML('<details><summary>Model run manifest</summary><pre>'+html.escape(json.dumps(manifest,indent=2))+'</pre></details>'))\ndisplay(HTML('<pre>'+html.escape((R/'checkpoint19_test_results.json').read_text())+'</pre>'))"))
    app.append(md('''### Reproduction commands and input requirements

Use the repository `.venv` and run commands from its root. The notebooks only render and verify saved experiments; they do not silently refit. Full regeneration is an **explicit** operation in the order below and overwrites CP19 outputs only. The preflight/protocol scripts refuse inconsistent frozen inputs. Feature generation requires the pre-existing `/tmp/EM-COMPLETE-DATASET.json` with the recorded SHA and all source CSVs; if absent, recover that exact version under a separately approved source-recovery step. No download is performed here. Kernel execution needs local loopback access. Package versions and source/model hashes are in the run manifests.

```sh
.venv/bin/python results/ml/checkpoint19_preflight.py
.venv/bin/python results/ml/checkpoint19_feature_engineering.py
.venv/bin/python results/ml/checkpoint19_validate_features.py
.venv/bin/python results/ml/checkpoint19_close_day1.py
.venv/bin/python results/ml/checkpoint19_model_discovery.py --evaluate
.venv/bin/python results/ml/checkpoint19_finalize_model.py
.venv/bin/python results/ml/checkpoint19_model_diagnostics.py
.venv/bin/python results/ml/checkpoint19_run_tests.py
.venv/bin/python results/ml/checkpoint19_figures.py
.venv/bin/python results/ml/checkpoint19_documentation.py
.venv/bin/python results/ml/checkpoint19_execute_notebooks.py
.venv/bin/python results/ml/checkpoint19_verify_deliverables.py
```

Do not initialize the frozen baseline again, change the prespecified protocol after seeing results or refetch reference metadata to pass a gate. Cached references and the original feature gate preserve the selection chronology. Exact estimator bytes may depend on package versions; recorded predictions are the primary reproducibility check. References can be rebuilt offline by the reference-research script; new searches require a separately versioned addendum. The final verification script audits the existing bundle, not model fitting.
'''))
    a('S. Full literature-search methodology',SEARCH+'\n\n'+LITERATURE+'\n\nInclusion required relevant physics, structural representation, chemistry or evaluation methodology and verified bibliographic identity. Publisher abstracts and full texts are distinguished; no exact equation is attributed to an unread paper. Crossref verifies bibliographic metadata rather than scientific statements. Literature informs hypotheses, and the experiments determine whether they improve prediction.',
      "search=pd.read_csv(ROOT/'references/checkpoint19/reference_search_log.csv')\ntable(search,'Complete search and screening log')\ndisplay(Markdown((ROOT/'references/checkpoint19/fulltext_review_addendum.md').read_text()))")
    a('T. Reference evidence and full bibliography',bibliography(),
      "table(pd.read_csv(ROOT/'references/checkpoint19/reference_master.csv'),'Complete reference metadata')\ntable(pd.read_csv(ROOT/'references/checkpoint19/citation_evidence_matrix.csv'),'Scientific claim evidence matrix')\ntable(pd.read_csv(ROOT/'references/checkpoint19/reference_verification_audit.csv'),'Reference verification/access audit')")
    a('U. Limitations and future research',LIMITS+'\n\nThere is no conductivity/mobility model here. A future transport study needs independently established vacancy concentrations, prefactors, connected networks, correlation factors and operating conditions. A future neural-model decision should follow genuine expansion of independent framework coverage, not more tuning of these same ten groups. The final exploration is review-ready only with its generalization limitations. No new DFT/MD/phonon/PFM, neural model, repository cleanup, commit or push is performed.\n\nThe user’s approximate three-day plan is organized into scientific stages, with actual UTC start/end and duration recorded separately. No statement implies that three days passed. Final submission deadline: December 10, 2026 (America/Chicago).')
    write('XGBoost_Appendix.ipynb',app)
    print(f'Created Highlights ({len(main)} cells / 16 sections) and Appendix ({len(app)} cells / 21 sections), plus reports. No models fitted.')

if __name__=='__main__':
    verify();reports();notebooks();verify()
