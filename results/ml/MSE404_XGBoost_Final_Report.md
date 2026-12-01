# MSE 404 — Physics-informed prediction of Li/Na cathode migration barriers

## Abstract

We tested whether composition, path length and physically defined stable-site geometry can predict individual literature-derived DFT Li/Na migration barriers. Among 61 confirmed-cathode paths in ten framework/paper connected units, a compact XGBoost representation modestly improved three-fold error but did not consistently beat a training-fold median under leave-one-group-out validation. A reproducible exploratory estimator and strict prediction interface were finalized; current evidence does not support confident screening of arbitrary materials or prediction of conductivity.

## Question and scientific context

Battery ions must move between storage sites during charging and discharge. The energy needed for one specified atomic hop helps explain local transport, but does not by itself determine electrode performance. This study asks whether interpretable pre-NEB inputs carry transferable information about DFT barriers. It extends an established dataset through feature and validation engineering rather than adding labels or claiming a new algorithm.

For a specified DFT pathway, the forward barrier is $E_m=\max_s E(s)-E_i$. The source target is retained as reported; no new NEB calculation is performed. A transition-state-theory rate has the schematic form $\Gamma=\nu\exp[-E_m/(k_BT)]$ (Henkelman2000; Vineyard1957). The unknown prefactor, carrier population, network connectivity, hop correlations and temperature prevent deriving conductivity from our labels alone.

For initial-site anion distances $r_i$, define $\bar r=N^{-1}\sum_i r_i$ and radial distortion $D_r=N^{-1}\sum_i|r_i-\bar r|/\bar r$. Neighbors include the complete shell tied with the sixth-smallest periodic distance, using a $10^{-8}$ Å tie tolerance. This is an explicit geometric convention, not an inferred chemical coordination number.

For unit neighbor directions $\mathbf u_i$, $Q_4=\sqrt{N^{-2}\sum_{ij}P_4(\mathbf u_i\cdot\mathbf u_j)}$, where $P_4(z)=(35z^4-30z^2+3)/8$; diagonal pairs are included. The implementation is rotation invariant and checked against spherical harmonics. The third new descriptor is the mover's periodic **point Voronoi volume**, not ionic free volume or a transition-state bottleneck. All three use the exact source initial configuration and identified mover; no target-pathway image or target energy enters these calculations.

## Literature search and data

Searches were performed November 30, 2026 (America/Chicago), using publisher pages, Crossref metadata, JMLR and an author-deposited arXiv manuscript. Queries included “migration barrier local coordination distortion cathode,” “rotation invariant bond orientational order,” “Voronoi materials descriptors,” “VOPO4 Li Na diffusion,” and “nested grouped cross validation model selection.” Primary methods and relevant chemistry were included; unrelated battery papers, unverified identities and inaccessible claims were excluded. Metadata verification does not establish that a scientific claim was read in full text. The search log, evidence matrix and post-gate reading addendum record exact access scope.

Local environments motivate descriptor hypotheses through Jalem2012/Jalem2015; Jalem2012 is solid-electrolyte evidence, not cathode training data. Steinhardt1983 motivates angular invariants, and Ward2017 motivates geometric structural attributes. Baur1974 supplies historical context only because its full text was inaccessible. Lin2017 establishes the importance of VOPO4 framework chemistry in the dominant source group. These sources motivate representation choices; they do not demonstrate predictive improvement in our cohort.

The literature-derived source is Devi2025 (DOI 10.1038/s41597-025-06196-x); the distributed local source contains 619 records, while the publication describes 621. This upstream discrepancy is preserved. The consolidated cathode populations A=71/11, B=61/10 and B-sensitivity=59/9 use existing role review and source-framework connectivity. Only B is primary. B contains 28 Li and 33 Na paths; the dominant VOPO4 source contributes 32 paths. Same-framework/source dependence prevents treating every row as independent. The complete data lineage, CP1–18 history and endpoint recovery evidence are retained in the Appendix.

## Method

A regression tree asks successive threshold questions about input variables and assigns a constant output at each terminal leaf. For example, a learned hop-distance threshold divides paths into two groups; its threshold and leaf values come only from the training data. XGBoost adds many small trees to correct earlier prediction errors (ChenGuestrin2016).

The implementation uses $\hat y(x)=b+\sum_{t=1}^{T}\eta f_t(x)$ and a squared-error training loss with penalties on tree size and leaf weights: $\mathcal L=\sum_i\tfrac12(y_i-\hat y_i)^2+\sum_t[\gamma L_t+\tfrac12\lambda\sum_\ell w_{t\ell}^2+\alpha\sum_\ell|w_{t\ell}|]$. Here $T$ is the number of trees, $L_t$ their leaf count, $\eta$ shrinkage, and $\alpha,\lambda$ weight penalties. Native saved leaf scores already include shrinkage.

The median baseline uses only current training-fold targets. Ridge uses training-only standardization and $\alpha=10$. Final depth-1 trees give additive threshold effects; they cannot learn feature interactions. “Physics-informed” describes verified physical inputs, not a hard equation constraint on the estimator.

Connected groups link paths sharing a framework or source paper. Original three-fold assignments are preserved; LOGO holds out each entire connected unit. No random row split is used. Candidate M2/M8/M9 and four prespecified configurations are selected by three-fold **inner** grouped validation in each outer training set. M9 removes constant features and $|r|\ge0.98$ correlations using only that training set.

Selection minimizes equal-group inner MAE, with a prespecified 0.01 eV practical band that favors fewer inputs, shallower trees and fewer trees. It is not a confidence interval. Full-data final selection repeats this rule on B. Nested outer scores evaluate the selection procedure, whose choices vary by fold; they do not directly validate the final full-B estimator. Earlier project decisions already inspected this same small cohort, so this is not an untouched external test (VarmaSimon2006; CawleyTalbot2010; Roberts2017).

$\mathrm{MAE}=n^{-1}\sum_i|y_i-\hat y_i|$, $\mathrm{RMSE}=\sqrt{n^{-1}\sum_i(y_i-\hat y_i)^2}$, and $\mathrm{gMAE}=G^{-1}\sum_g n_g^{-1}\sum_{i\in g}|y_i-\hat y_i|$. Group-balanced MAE prevents a large group from determining the result solely through its path count. $R^2$ compares squared error with variation around the held-out target mean; it is undefined for singleton folds.

M0–M7 preserve prior ablations. M8 adds the three new local features to M2. M9 combines ion identity, certified shortest hop length, nominal ion density, volume per atom, host atomic-number mean/spread, O/F/P host fractions and the three initial-site features. Raw cell size, arbitrary numeric space-group encoding, source identity, evidence flags, target-pathway images and transport labels are excluded from new selection.

## Results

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

The training-only full-B rule selects **M9 / P1_stump**, with 12 retained inputs, 80 trees, depth 1, learning rate 0.05, minimum child weight 5, lambda 20, alpha 0.1, row/column subsampling 0.8, gamma 0, seed 404, one CPU thread and histogram splitting. The estimator is retained as an exploratory, executable artifact because it has compact, audited physical inputs and conservative complexity. It is **not** a validated improvement over the median, and is not selected merely because one outer score is smallest.

Fixed-P0 M9 gives three-fold MAE 0.28197 eV against median 0.28583 eV (1.35% lower), but LOGO 0.29460 against 0.29286 eV. The nested selection procedure gives three-fold 0.28486 and LOGO 0.29489 eV; LOGO group-balanced MAE is 0.26986 against 0.26701 eV. Small three-fold gains are not stable across validation schemes. All primary R² values of the nested procedure are negative. The 5,000-resample paired group-bootstrap LOGO equal-group difference is +0.00285 eV, with conditional nominal 95% range −0.05084 to +0.05269 eV. This resamples saved predictions without refitting and does not provide calibrated uncertainty or guaranteed coverage.

The proper development decision is to freeze this exploratory baseline and wait for independently verified cathode frameworks and path-resolved structural information before increasing complexity. Do not deploy it as a confident materials-selection model. Feature gain, SHAP and held-out permutations are diagnostic outputs, not another feature-selection loop.

The largest residual occurs in the 2.308 eV Na path from C01; the nested held-out prediction is approximately 0.572 eV. Li/Na and per-group residual summaries reveal chemical coverage effects but do not identify causal ion-size effects. Initial radial distortion, hop length and density/volume appear in fitted explanations, with fold instability and correlated inputs preventing a unique physical attribution. Fixed M8 improves RMSE relative to M2 but not LOGO MAE over the median. Supplementary population definitions change comparisons, reinforcing the preliminary interpretation.

## Integrity, reproducibility and applicability

New features are complete for all 71 paths and pass 852 transformation comparisons. Five equal-distance image ambiguities, eleven endpoint cell differences, and the unresolved β-NaVP2O7 pair are documented and retained. No post-target geometry enters the new features. SHAP additivity and independent stump algebra checks pass. Native JSON serialization is verified exactly; all 22 current tests pass. Full parameter/feature/input hashes, software versions, seeds and split lineage accompany the fitted model.

The input interface requires twelve explicit, unit-checked numbers for a known migration path and a compatible source representation. It rejects missing or mismatched inputs and warns on range, distance and family compatibility. In-domain status is a heuristic, not proof of phase identity, synthesizability or low prediction error. No individual prediction intervals are calibrated. Notebook code reads frozen experimental outputs and verifies the interface without retraining; the separate scripts reproduce feature generation, fitting and diagnostics in the documented order.

## Conclusions and design relevance

The dataset contains only ten primary connected units; C01 contains 32/61 paths. Li/Na identity and chemistry are confounded. DFT functional, occupancy and original path protocol variation remain source uncertainties. Endpoint cell differences and equally shortest periodic images limit directional interpretation. Geometric proxies omit transition-state relaxation, electronic effects and a complete vacancy network. The model has not demonstrated reliable superiority over the median on unseen groups and must not rank arbitrary Materials Project formulas for synthesis. Materials Project supplies candidate context elsewhere in the preserved project; the present labels and linked endpoints come from the literature-derived DFT source. Stability, synthesizability, conductivity, macroscopic mobility and electrode performance require separate evidence.

The useful senior-design outcome is a verified modeling workflow and an honest boundary on present design claims. Acquisition should emphasize independent cathode families and trustworthy path/occupancy metadata, followed by an external grouped test. Structural descriptors may then support path selection for higher-fidelity verification. A top-five materials list is not justified by this model.

## Figures and supporting record

All sixteen figures are in [the figure directory](figures/checkpoint19/), each as PDF/SVG/300-dpi PNG with [captions and provenance](figures/checkpoint19/captions.md). The submission notebook is [Highlights](../../XGBoost_Highlights.ipynb); technical tables, previous conclusions and supplementary analyses are in [Appendix](../../XGBoost_Appendix.ipynb). Stage timing, preservation and no-commit status are reported in the final verification record; stage names do not assert three elapsed calendar days.

## References

- **Devi2025.** Reshma Devi; Avaneesh Balasubramanian; Keith T. Butler; Gopalakrishnan Sai Gautam (2025). A literature-derived dataset of migration barriers for quantifying ionic transport in battery materials. *Scientific Data* 12, 1922. [DOI: 10.1038/s41597-025-06196-x](https://doi.org/10.1038/s41597-025-06196-x)
- **Devi2022.** Reshma Devi; Baltej Singh; Pieremanuele Canepa; Gopalakrishnan Sai Gautam (2022). Effect of exchange-correlation functionals on the estimation of migration barriers in battery materials. *npj Computational Materials* 8, 160. [DOI: 10.1038/s41524-022-00837-0](https://doi.org/10.1038/s41524-022-00837-0)
- **Henkelman2000.** Graeme Henkelman; Blas P. Uberuaga; Hannes Jónsson (2000). A climbing image nudged elastic band method for finding saddle points and minimum energy paths. *The Journal of Chemical Physics* 113, 9901-9904. [DOI: 10.1063/1.1329672](https://doi.org/10.1063/1.1329672)
- **Vineyard1957.** George H. Vineyard (1957). Frequency factors and isotope effects in solid state rate processes. *Journal of Physics and Chemistry of Solids* 3, 121-127. [DOI: 10.1016/0022-3697(57)90059-8](https://doi.org/10.1016/0022-3697(57)90059-8)
- **Jalem2012.** Randy Jalem; Takahiro Aoyama; Masanobu Nakayama; Masayuki Nogami (2012). Multivariate Method-Assisted Ab Initio Study of Olivine-Type LiMXO 4 (Main Group M 2+ –X 5+ and M 3+ –X 4+ ) Compositions as Potential Solid Electrolytes. *Chemistry of Materials* 24, 1357-1364. [DOI: 10.1021/cm3000427](https://doi.org/10.1021/cm3000427)
- **Jalem2015.** Randy Jalem; Mayumi Kimura; Masanobu Nakayama; Toshihiro Kasuga (2015). Informatics-Aided Density Functional Theory Study on the Li Ion Transport of Tavorite-Type LiMTO4F (M3+–T5+, M2+–T6+). *Journal of Chemical Information and Modeling* 55, 1158-1168. [DOI: 10.1021/ci500752n](https://doi.org/10.1021/ci500752n)
- **Baur1974.** W. H. Baur (1974). The geometry of polyhedral distortions. Predictive relationships for the phosphate group. *Acta Crystallographica Section B Structural Crystallography and Crystal Chemistry* 30, 1195-1215. [DOI: 10.1107/s0567740874004560](https://doi.org/10.1107/S0567740874004560)
- **Steinhardt1983.** Paul J. Steinhardt; David R. Nelson; Marco Ronchetti (1983). Bond-orientational order in liquids and glasses. *Physical Review B* 28, 784-805. [DOI: 10.1103/physrevb.28.784](https://doi.org/10.1103/PhysRevB.28.784)
- **Ward2017.** Logan Ward; Ruoqian Liu; Amar Krishna; Vinay I. Hegde; Ankit Agrawal; Alok Choudhary; Chris Wolverton (2017). Including crystal structure attributes in machine learning models of formation energies via Voronoi tessellations. *Physical Review B* 96, 024104. [DOI: 10.1103/physrevb.96.024104](https://doi.org/10.1103/PhysRevB.96.024104)
- **Morgan2004.** D. Morgan; A. Van der Ven; G. Ceder (2004). Li Conductivity in Li[sub x]MPO[sub 4] (M = Mn, Fe, Co, Ni) Olivine Materials. *Electrochemical and Solid-State Letters* 7, A30. [DOI: 10.1149/1.1633511](https://doi.org/10.1149/1.1633511)
- **Nishimura2008.** Shin-ichi Nishimura; Genki Kobayashi; Kenji Ohoyama; Ryoji Kanno; Masatomo Yashima; Atsuo Yamada (2008). Experimental visualization of lithium diffusion in LixFePO4. *Nature Materials* 7, 707-711. [DOI: 10.1038/nmat2251](https://doi.org/10.1038/nmat2251)
- **Lin2017.** Yuh-Chieh Lin; Marc F. V. Hidalgo; Iek-Heng Chu; Natasha A. Chernova; M. Stanley Whittingham; Shyue Ping Ong (2017). Comparison of the polymorphs of VOPO 4 as multi-electron cathodes for rechargeable alkali-ion batteries. *Journal of Materials Chemistry A* 5, 17421-17431. [DOI: 10.1039/c7ta04558a](https://doi.org/10.1039/C7TA04558A)
- **Drozhzhin2019.** Oleg A. Drozhzhin; Ilya V. Tertov; Anastasia M. Alekseeva; Dmitry A. Aksyonov; Keith J. Stevenson; Artem M. Abakumov; Evgeny V. Antipov (2019). β-NaVP 2 O 7 as a Superior Electrode Material for Na-Ion Batteries. *Chemistry of Materials* 31, 7463-7469. [DOI: 10.1021/acs.chemmater.9b02124](https://doi.org/10.1021/acs.chemmater.9b02124)
- **ChenGuestrin2016.** Tianqi Chen; Carlos Guestrin (2016). XGBoost: A Scalable Tree Boosting System. *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining* , 785-794. [DOI: 10.1145/2939672.2939785](https://doi.org/10.1145/2939672.2939785)
- **Lundberg2020.** Scott M. Lundberg; Gabriel Erion; Hugh Chen; Alex DeGrave; Jordan M. Prutkin; Bala Nair; Ronit Katz; Jonathan Himmelfarb; Nisha Bansal; Su-In Lee (2020). From local explanations to global understanding with explainable AI for trees. *Nature Machine Intelligence* 2, 56-67. [DOI: 10.1038/s42256-019-0138-9](https://doi.org/10.1038/s42256-019-0138-9)
- **Roberts2017.** David R. Roberts; Volker Bahn; Simone Ciuti; Mark S. Boyce; Jane Elith; Gurutzeta Guillera-Arroita; Severin Hauenstein; José J. Lahoz-Monfort; Boris Schröder; Wilfried Thuiller; David I. Warton; Brendan A. Wintle; Florian Hartig; Carsten F. Dormann (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography* 40, 913-929. [DOI: 10.1111/ecog.02881](https://doi.org/10.1111/ecog.02881)
- **VarmaSimon2006.** Sudhir Varma; Richard Simon (2006). Bias in error estimation when using cross-validation for model selection. *BMC Bioinformatics* 7, 91. [DOI: 10.1186/1471-2105-7-91](https://doi.org/10.1186/1471-2105-7-91)
- **Bates2024.** Stephen Bates; Trevor Hastie; Robert Tibshirani (2024). Cross-Validation: What Does It Estimate and How Well Does It Do It?. *Journal of the American Statistical Association* 119, 1434-1445. [DOI: 10.1080/01621459.2023.2197686](https://doi.org/10.1080/01621459.2023.2197686)
- **Devi2026.** Reshma Devi; Keith T. Butler; Gopalakrishnan Sai Gautam (2026). Leveraging transfer learning for accurate estimation of ionic migration barriers in solids. *npj Computational Materials* 12, 88. [DOI: 10.1038/s41524-026-01972-8](https://doi.org/10.1038/s41524-026-01972-8)
- **Strobl2008.** Carolin Strobl; Anne-Laure Boulesteix; Thomas Kneib; Thomas Augustin; Achim Zeileis (2008). Conditional variable importance for random forests. *BMC Bioinformatics* 9, 307. [DOI: 10.1186/1471-2105-9-307](https://doi.org/10.1186/1471-2105-9-307)
- **CawleyTalbot2010.** Gavin C. Cawley; Nicola L. C. Talbot (2010). On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation. *Journal of Machine Learning Research* 11, 2079–2107. [Publisher](https://www.jmlr.org/papers/v11/cawley10a.html)
