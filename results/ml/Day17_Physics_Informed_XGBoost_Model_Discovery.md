# Day 17 — Physics-informed XGBoost model discovery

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

Searches were performed November 30, 2026 (America/Chicago), using publisher pages, Crossref metadata, JMLR and an author-deposited arXiv manuscript. Queries included “migration barrier local coordination distortion cathode,” “rotation invariant bond orientational order,” “Voronoi materials descriptors,” “VOPO4 Li Na diffusion,” and “nested grouped cross validation model selection.” Primary methods and relevant chemistry were included; unrelated battery papers, unverified identities and inaccessible claims were excluded. Metadata verification does not establish that a scientific claim was read in full text. The search log, evidence matrix and post-gate reading addendum record exact access scope.

Local environments motivate descriptor hypotheses through Jalem2012/Jalem2015; Jalem2012 is solid-electrolyte evidence, not cathode training data. Steinhardt1983 motivates angular invariants, and Ward2017 motivates geometric structural attributes. Baur1974 supplies historical context only because its full text was inaccessible. Lin2017 establishes the importance of VOPO4 framework chemistry in the dominant source group. These sources motivate representation choices; they do not demonstrate predictive improvement in our cohort.

See [full search record](../../references/checkpoint19/README.md), [evidence matrix](../../references/checkpoint19/citation_evidence_matrix.csv) and [reading addendum](../../references/checkpoint19/fulltext_review_addendum.md).

For a specified DFT pathway, the forward barrier is $E_m=\max_s E(s)-E_i$. The source target is retained as reported; no new NEB calculation is performed. A transition-state-theory rate has the schematic form $\Gamma=\nu\exp[-E_m/(k_BT)]$ (Henkelman2000; Vineyard1957). The unknown prefactor, carrier population, network connectivity, hop correlations and temperature prevent deriving conductivity from our labels alone.

For initial-site anion distances $r_i$, define $\bar r=N^{-1}\sum_i r_i$ and radial distortion $D_r=N^{-1}\sum_i|r_i-\bar r|/\bar r$. Neighbors include the complete shell tied with the sixth-smallest periodic distance, using a $10^{-8}$ Å tie tolerance. This is an explicit geometric convention, not an inferred chemical coordination number.

For unit neighbor directions $\mathbf u_i$, $Q_4=\sqrt{N^{-2}\sum_{ij}P_4(\mathbf u_i\cdot\mathbf u_j)}$, where $P_4(z)=(35z^4-30z^2+3)/8$; diagonal pairs are included. The implementation is rotation invariant and checked against spherical harmonics. The third new descriptor is the mover's periodic **point Voronoi volume**, not ionic free volume or a transition-state bottleneck. All three use the exact source initial configuration and identified mover; no target-pathway image or target energy enters these calculations.

## Day-2 controlled experiments

Connected groups link paths sharing a framework or source paper. Original three-fold assignments are preserved; LOGO holds out each entire connected unit. No random row split is used. Candidate M2/M8/M9 and four prespecified configurations are selected by three-fold **inner** grouped validation in each outer training set. M9 removes constant features and $|r|\ge0.98$ correlations using only that training set.

Selection minimizes equal-group inner MAE, with a prespecified 0.01 eV practical band that favors fewer inputs, shallower trees and fewer trees. It is not a confidence interval. Full-data final selection repeats this rule on B. Nested outer scores evaluate the selection procedure, whose choices vary by fold; they do not directly validate the final full-B estimator. Earlier project decisions already inspected this same small cohort, so this is not an untouched external test (VarmaSimon2006; CawleyTalbot2010; Roberts2017).

$\mathrm{MAE}=n^{-1}\sum_i|y_i-\hat y_i|$, $\mathrm{RMSE}=\sqrt{n^{-1}\sum_i(y_i-\hat y_i)^2}$, and $\mathrm{gMAE}=G^{-1}\sum_g n_g^{-1}\sum_{i\in g}|y_i-\hat y_i|$. Group-balanced MAE prevents a large group from determining the result solely through its path count. $R^2$ compares squared error with variation around the held-out target mean; it is undefined for singleton folds.

The experiment used 12 prespecified configurations (M2/M8/M9 × four parameter sets), not an exhaustive search. Repeated grouped inner fitting over 39 outer splits required 1,551 XGBoost fits and 39 Ridge fits. These fast single-thread fits took about 22 seconds; the number of fits is not an independent sample count. M0–M7 reference predictions were read from CP16. One additional final XGBoost fit used all 61 B rows. No GPU or ML acceleration was needed.

| validation_protocol | model_id | mae_eV | rmse_eV | r2 | group_balanced_mae_eV | mae_improvement_vs_median_pct |
| --- | --- | --- | --- | --- | --- | --- |
| LOGO | M0 | 0.2929 | 0.4149 | -0.0981 | 0.2670 | 0.0000 |
| LOGO | M2 | 0.2983 | 0.4232 | -0.1423 | 0.2968 | -1.8705 |
| LOGO | M7 | 0.3144 | 0.4290 | -0.1738 | 0.2844 | -7.3713 |
| LOGO | M8 | 0.3008 | 0.3980 | -0.0102 | 0.2815 | -2.7150 |
| LOGO | M9 | 0.2946 | 0.3998 | -0.0197 | 0.2705 | -0.5948 |
| LOGO | Ridge_M2 | 0.3224 | 0.4714 | -0.4175 | 0.3093 | -10.0808 |
| LOGO | XGB_nested_selection | 0.2949 | 0.4036 | -0.0391 | 0.2699 | -0.6940 |
| threefold | M0 | 0.2858 | 0.4147 | -0.0970 | 0.2607 | 0.0000 |
| threefold | M2 | 0.2935 | 0.4184 | -0.1168 | 0.2763 | -2.6874 |
| threefold | M7 | 0.3103 | 0.4306 | -0.1827 | 0.2949 | -8.5597 |
| threefold | M8 | 0.2906 | 0.3926 | 0.0168 | 0.2719 | -1.6576 |
| threefold | M9 | 0.2820 | 0.3915 | 0.0225 | 0.2539 | 1.3492 |
| threefold | Ridge_M2 | 0.3234 | 0.4706 | -0.4123 | 0.2938 | -13.1291 |
| threefold | XGB_nested_selection | 0.2849 | 0.3970 | -0.0054 | 0.2595 | 0.3372 |

## Decision and diagnostics

The training-only full-B rule selects **M9 / P1_stump**, with 12 retained inputs, 80 trees, depth 1, learning rate 0.05, minimum child weight 5, lambda 20, alpha 0.1, row/column subsampling 0.8, gamma 0, seed 404, one CPU thread and histogram splitting. The estimator is retained as an exploratory, executable artifact because it has compact, audited physical inputs and conservative complexity. It is **not** a validated improvement over the median, and is not selected merely because one outer score is smallest.

Fixed-P0 M9 gives three-fold MAE 0.28197 eV against median 0.28583 eV (1.35% lower), but LOGO 0.29460 against 0.29286 eV. The nested selection procedure gives three-fold 0.28486 and LOGO 0.29489 eV; LOGO group-balanced MAE is 0.26986 against 0.26701 eV. Small three-fold gains are not stable across validation schemes. All primary R² values of the nested procedure are negative. The 5,000-resample paired group-bootstrap LOGO equal-group difference is +0.00285 eV, with conditional nominal 95% range −0.05084 to +0.05269 eV. This resamples saved predictions without refitting and does not provide calibrated uncertainty or guaranteed coverage.

The proper development decision is to freeze this exploratory baseline and wait for independently verified cathode frameworks and path-resolved structural information before increasing complexity. Do not deploy it as a confident materials-selection model. Feature gain, SHAP and held-out permutations are diagnostic outputs, not another feature-selection loop.

The largest nested LOGO residual is source Devi2025:476 in C01: actual 2.308 eV, prediction 0.572 eV. All outliers are retained. Group-balanced and pooled measures disagree because path counts are uneven. Fold importance varies; the original hop is available in the M2-selected fold while robust hop is used in the M9 folds. Absence from one selected set is not evidence of zero physical effect. Permutations across correlated chemistries are sensitivity diagnostics, not real candidate structures.

Native contribution additivity is verified on all three saved outer models. For the final 80-stump estimator an independent cover-weighted leaf algebra reproduces native SHAP contributions within 1.43×10⁻8 eV. This verifies implementation, not physical causation or predictive validity.

## Day-3 finalization

The final native JSON model round-trips all 61 predictions exactly. The interface validates all twelve named numeric inputs, declared units and schema version, with no imputation. It reports in-domain, extrapolative, incomplete or incompatible status; range flags, standardized nearest-neighbor distances and nearest training records; declared family evidence; and explicit limitations. The distance threshold is a training cross-group 95th percentile heuristic (1.4372), not an uncertainty interval. An observed training record exercises functionality only. No fabricated unseen candidate is claimed as a discovery.

Twenty-two tests cover analytic geometry, validation separation and input/serialization behavior. Figure exports and notebooks are presentation stages and do not refit estimators. Full reproduction commands and external-input requirements are in the Appendix and run manifests.

## Limitations and next work

The dataset contains only ten primary connected units; C01 contains 32/61 paths. Li/Na identity and chemistry are confounded. DFT functional, occupancy and original path protocol variation remain source uncertainties. Endpoint cell differences and equally shortest periodic images limit directional interpretation. Geometric proxies omit transition-state relaxation, electronic effects and a complete vacancy network. The model has not demonstrated reliable superiority over the median on unseen groups and must not rank arbitrary Materials Project formulas for synthesis. Materials Project supplies candidate context elsewhere in the preserved project; the present labels and linked endpoints come from the literature-derived DFT source. Stability, synthesizability, conductivity, macroscopic mobility and electrode performance require separate evidence.

Prioritize new independent cathode framework/paper units, especially underrepresented Li and Na families, with verified DFT endpoints, periodic hop images, occupancies, DFT settings and path identifiers. More paths in C01 would increase row count without resolving chemistry generalization. Retain a future external holdout before any new representation/model development. Neural models and material-level transport remain separate future research and were not implemented.

The requested three-day sequence is represented by completed scientific stages; recorded UTC timestamps report actual execution duration. This report does not claim that three calendar days elapsed. The hard submission deadline is December 10, 2026 (America/Chicago). Nothing has been committed or pushed.
