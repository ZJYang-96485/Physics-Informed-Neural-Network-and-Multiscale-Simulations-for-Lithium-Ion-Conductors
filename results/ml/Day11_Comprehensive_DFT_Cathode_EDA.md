# Checkpoint 13 — Comprehensive EDA of DFT Cathode Migration Barriers

## Decision summary

All 71 frozen DFT paths, all 27 canonical descriptors, and all 11 connected validation groups were analyzed without changing the Checkpoint 12 data. The EDA confirms that the dataset contains useful bulk, compositional, and enumerated-path information, but the small and highly unbalanced set of independent groups, strong descriptor dependence, and absence of exact local migration geometry limit mechanistic conclusions and future model complexity.

No XGBoost or other predictive model was trained. No row was removed, no value was imputed, and the canonical features and target were not normalized, standardized, or transformed. Temporary standardization was used only for multicollinearity, leverage, and a two-dimensional feature-space visualization; it was never written back to the canonical dataset.

## 1. Preflight and provenance

- Canonical dimensions: **71 paths × 55 columns**.
- Canonical predictive descriptors: **27**, each complete and finite for all 71 paths.
- Validation units: **11 connected framework/paper groups**.
- Mobile ions: **38 Li** and **33 Na** paths.
- Checkpoint 12 audit: **124 PASS and one WARN**. The WARN is unchanged: exact endpoints and NEB paths are unavailable for all 71 records.
- Structure status: every record remains Tier D composition-only correspondence. MP formula candidates and unmatched UMA paths were not used as structural substitutes.

Input hashes are recorded by the script and the analysis is deterministic with seed 40413. The nine output tables are flat, machine-readable CSV files; figures use UIUC Navy and Orange.

## 2. Target distribution

The overall migration barrier has mean **0.572 eV**, median **0.479 eV**, standard deviation **0.383 eV**, and IQR **0.425 eV**. Values range from **0.110 to 2.308 eV**. Bias-corrected skewness is **1.977** and excess kurtosis is **5.573**; therefore a Gaussian assumption is not adopted. The default KDE peak screen finds **1** peak(s), but this is bandwidth-sensitive and is not formal evidence of separate populations.

The IQR rule flags **5** target observations and the |robust z| > 3.5 screen flags **2**. These are review flags only. The group-cluster bootstrap 95% interval is **[0.460, 0.627] eV** for the mean and **[0.380, 0.640] eV** for the median; only 11 clusters make these intervals approximate.

Li and Na have medians of **0.435** and **0.590 eV**, respectively. The unadjusted Mann–Whitney p-value is **0.0787** and Cliff's delta (Li versus Na) is **-0.244**. This comparison is chemically confounded because ion identity is not balanced independently of group and framework.

![Target distribution](figures/checkpoint13/01_target_distribution.png)

*Figure 1. Histogram/KDE and empirical cumulative distribution of the unchanged DFT barrier target.*

![Mobile-ion comparison](figures/checkpoint13/02_mobile_ion_comparison.png)

*Figure 2. Li/Na barrier distributions and their representation inside connected groups.*

## 3. Connected-group structure

Group **A-C01** contains **32 paths (45.1%)**. The two largest groups contain **59.2%** of all paths, while **6 of 11 groups** have fewer than four paths. Group-specific correlations for those small groups are explicitly marked unstable.

A descriptive sum-of-squares decomposition assigns **9.6%** to differences among group means and **90.4%** to variation within groups. This is not a causal variance-component estimate, but it confirms that paths cannot be treated as 71 independent chemical environments.

![Group target distributions](figures/checkpoint13/03_group_target_distributions.png)

*Figure 3. Target distributions by the original connected framework/paper validation groups.*

## 4. Individual descriptors

All 27 canonical descriptors have 100% finite coverage. The feature-statistics table also carries the other 16 registry entries—eight unavailable pre-target structural descriptors, two independent low-fidelity descriptors, three post-target mechanistic descriptors, and three metadata/target entries—with blank numerical statistics and explicit exclusion reasons.

Scientific categories were assigned using the registry's definitions, calculation methods, availability, and leakage class, not merely their names:

- **Composition and chemistry:** ion identity and normalized host elemental fractions.
- **Bulk geometry and volume:** cell volume, normalized volume quantities, and the bulk cell-length scale.
- **Migration-path and transport:** reported hop length, nominal ion density/spacing, and normalized hop length.
- **Other derived:** cell composition/count quantities.
- **Unavailable structural, independent low-fidelity, post-target, and metadata:** retained in the registry view but not mixed into the 27-feature numerical matrix.

Sparse elemental fractions are zero-inflated and constrained by compositional closure. Cell-level counts and volumes depend on crystallographic cell convention. Nominal mobile-ion density is not experimental carrier density, and bulk volume is not a local bottleneck descriptor.

![Feature distributions](figures/checkpoint13/04_all_feature_distributions.png)

*Figure 4. Distributions of every canonical descriptor. Discrete and zero-inflated variables are shown without transformation.*

## 5. Correlation, redundancy, and multicollinearity

The standardized 27-feature matrix has numerical rank **26 of 27** and a nonzero-singular-value condition number of **8.61e+03**. VIF values are reported cautiously: exact/algebraic construction and the host-fraction closure make several VIFs infinite or very large, so VIF is a dependency diagnostic rather than a feature-removal rule.

Top off-diagonal pairs:

| Feature 1 | Feature 2 | Pearson r | Spearman ρ | Kendall τ |
|---|---|---:|---:|---:|
| `feat_mobile_ion_density_1e22_cm3` | `feat_mobile_ion_mean_spacing_proxy_A` | -0.746 | -1.000 | -1.000 |
| `feat_cell_volume_A3` | `feat_cell_length_scale_A` | 0.973 | 1.000 | 1.000 |
| `feat_cell_volume_A3` | `feat_host_atom_count_in_cell` | 0.993 | 0.989 | 0.944 |
| `feat_host_atom_count_in_cell` | `feat_cell_length_scale_A` | 0.963 | 0.989 | 0.944 |
| `feat_total_atom_count_in_cell` | `feat_host_atom_count_in_cell` | 0.986 | 0.989 | 0.952 |
| `feat_mobile_ion_density_1e22_cm3` | `feat_mobile_ion_atomic_fraction` | 0.995 | 0.986 | 0.940 |
| `feat_mobile_ion_atomic_fraction` | `feat_mobile_ion_mean_spacing_proxy_A` | -0.763 | -0.986 | -0.940 |
| `feat_cell_volume_A3` | `feat_total_atom_count_in_cell` | 0.987 | 0.985 | 0.927 |
| `feat_total_atom_count_in_cell` | `feat_cell_length_scale_A` | 0.968 | 0.985 | 0.927 |
| `feat_mobile_ion_count_in_cell` | `feat_mobile_ion_atomic_fraction` | 0.786 | 0.789 | 0.637 |
| `feat_mobile_ion_count_in_cell` | `feat_mobile_ion_density_1e22_cm3` | 0.763 | 0.763 | 0.582 |
| `feat_mobile_ion_count_in_cell` | `feat_mobile_ion_mean_spacing_proxy_A` | -0.625 | -0.763 | -0.582 |

Cell volume and volume per atom are related but not interchangeable because atom count varies. Mobile-ion density, atomic fraction, count, volume, and the spacing proxy share algebraic inputs. Hop length and the hop-to-cell-scale ratio share a numerator. Host fractions are compositional and cannot vary independently. These relationships can split or destabilize tree-based importance even when both variables remain physically interpretable.

![Correlation heatmaps](figures/checkpoint13/05_clustered_feature_correlation_heatmaps.png)

*Figure 5. Pearson and Spearman matrices in one hierarchical order based on absolute Spearman association.*

![Feature pairs](figures/checkpoint13/07_selected_feature_pair_relationships.png)

*Figure 7. Selected definition-linked feature pairs; correlation alone does not prove redundant predictive information.*

## 6. Descriptor–barrier relationships

The strongest pooled rank associations are summarized below. Within-group values remove each connected group's mean from both feature and target; between-group values use 11 unweighted group means. LOGO ranges recalculate the descriptive correlation after omitting each group.

An `NA` within-group coefficient means that a descriptor has no remaining variation after group centering; it does not indicate missing source data.

| Descriptor | Pooled ρ | Within-group ρ | Between-group ρ | LOGO ρ range |
|---|---:|---:|---:|---:|
| `feat_hop_length_A` | 0.240 | 0.357 | -0.027 | [0.083, 0.320] |
| `feat_hop_to_cell_scale_ratio` | 0.235 | 0.320 | -0.018 | [0.015, 0.301] |
| `feat_mobile_ion_density_1e22_cm3` | 0.229 | 0.151 | 0.382 | [0.154, 0.378] |
| `feat_mobile_ion_mean_spacing_proxy_A` | -0.229 | -0.148 | -0.355 | [-0.378, -0.154] |
| `feat_host_fraction_Si` | 0.224 | 0.192 | -0.200 | [0.225, 0.351] |
| `feat_mobile_ion_atomic_fraction` | 0.218 | 0.154 | 0.396 | [0.142, 0.389] |
| `feat_mobile_ion_Na` | 0.211 | 0.285 | -0.133 | [0.041, 0.266] |
| `feat_mobile_ion_count_in_cell` | 0.206 | 0.167 | 0.333 | [0.124, 0.286] |

Group-cluster bootstrap confidence intervals, unadjusted p-values, descriptive Benjamini–Hochberg q-values, Kendall statistics, Li/Na-specific associations, and quadratic-versus-linear descriptive R² screens are in `eda_feature_target_associations.csv`. Multiple-testing quantities are provided for transparency, not as proof of physical mechanisms.

The prespecified Simpson sign-reversal screen flags: **none under the prespecified |ρ| ≥ 0.2 sign-reversal screen**. The descriptive nonlinear screen flags: **none under the descriptive ΔR² ≥ 0.10 screen**. Both screens are sensitive to the 11-group composition and are hypothesis generators only.

![All feature-target relationships](figures/checkpoint13/06_all_feature_target_scatterplots.png)

*Figure 6. Every descriptor against the target, colored by ion. Lines are pooled descriptive trends, not trained predictors.*

![Association decomposition](figures/checkpoint13/09_pooled_within_between_associations.png)

*Figure 9. Comparison of pooled, within-group-centered, and between-group rank associations.*

## 7. Chemical-family and coupled effects

Crystal class is context metadata rather than one of the 27 numeric descriptors. Its target summary is:

| Crystal class | Paths | Mean (eV) | Median (eV) | SD (eV) | Range (eV) |
|---|---:|---:|---:|---:|---:|
| PHOSPHATES | 32 | 0.643 | 0.528 | 0.483 | 0.156–2.308 |
| SPINEL | 7 | 0.423 | 0.434 | 0.087 | 0.280–0.544 |
| BORATES | 6 | 0.392 | 0.401 | 0.100 | 0.223–0.491 |
| TAVORITE | 6 | 0.514 | 0.490 | 0.317 | 0.208–0.976 |
| OXIDES | 5 | 0.676 | 0.680 | 0.063 | 0.590–0.750 |
| NASICON | 3 | 0.609 | 0.256 | 0.654 | 0.207–1.363 |
| ALLUADITE | 2 | 0.585 | 0.585 | 0.219 | 0.430–0.740 |
| CARBONOPHOSPHATES | 2 | 0.679 | 0.679 | 0.052 | 0.642–0.716 |
| ORTHOSILICATE | 2 | 0.930 | 0.930 | 0.071 | 0.880–0.980 |
| PYROPHOSPHATE | 2 | 0.210 | 0.210 | 0.057 | 0.170–0.250 |
| LAYERED | 1 | 0.110 | 0.110 | NA | 0.110–0.110 |
| OLIVINE | 1 | 0.350 | 0.350 | NA | 0.350–0.350 |
| POST-SPINEL(CF) | 1 | 0.380 | 0.380 | NA | 0.380–0.380 |
| SPINELS | 1 | 0.810 | 0.810 | NA | 0.810–0.810 |

Class differences are inseparable from group, composition, and source coverage in this small dataset. Ion-specific plots for hop length, volume per atom, and nominal mobile-ion density show that pooled slopes can differ by ion, but these are not interaction tests and do not justify separate primary models.

![Group feature distributions](figures/checkpoint13/08_group_feature_distributions.png)

*Figure 8. Selected physical descriptors across groups; narrow ranges in small groups should not be overinterpreted.*

![Selected interactions](figures/checkpoint13/11_selected_interactions.png)

*Figure 11. Descriptive ion-specific trends for three prespecified physical descriptors.*

## 8. Group-aware sensitivity and feature-space coverage

Every feature's pooled Pearson and Spearman association was recalculated after omitting each connected group. Record-level flags combine target robust z-scores, per-feature IQR screens, and leverage in a temporary standardized feature matrix. **10 records** meet at least one target-IQR or high-leverage screen; none is automatically a data error or excluded.

The five IQR target extremes are `Devi2025:476` (2.308 eV, A-C01); `Devi2025:153` (1.547 eV, A-C01); `Devi2025:18` (1.431 eV, A-C01); `Devi2025:485` (1.409 eV, A-C01); `Devi2025:252` (1.363 eV, A-C07). High-leverage review flags include `Devi2025:77` (leverage 0.996, A-C11); `Devi2025:420` (leverage 0.899, A-C07); `Devi2025:549` (leverage 0.851, A-C04); `Devi2025:227` (leverage 0.809, A-C02); `Devi2025:437` (leverage 0.809, A-C02). These formula/path records should be checked against their cited sources, but their physical extremity alone is not an exclusion reason. Omitting **A-C01** causes the largest single feature-association change (**Δ|ρ|=0.384** for `feat_host_fraction_V`) and shifts the remaining target mean by **-0.058 eV**.

The feature-space projection explains **22.0%** and **19.0%** of standardized variance on its first two axes. It is an EDA visualization—not a transformed modeling dataset—and shows that several small groups occupy narrow or isolated regions. This supports group-preserving validation and conservative complexity.

![Outlier sensitivity](figures/checkpoint13/10_outlier_and_group_sensitivity.png)

*Figure 10. Record-level extremes and the largest association shift caused by omitting each group.*

![Feature-space coverage](figures/checkpoint13/12_group_feature_space_coverage.png)

*Figure 12. Temporary standardized two-axis projection used only to visualize group coverage.*

## 9. Physical hypotheses

### H1. Reported hop distance may affect the barrier, but the direction and magnitude depend on chemical/path environment.

- **Pattern:** Pooled Spearman rho=0.240; within-group centered rho=0.357; between-group rho=-0.027; LOGO range [0.083, 0.320].
- **Mechanism:** A longer endpoint displacement can require a longer or more constrained migration path, but topology and local bottleneck geometry can dominate distance alone.
- **Alternative:** Framework-specific path enumeration, source-paper conventions, or unobserved local coordination may generate the pooled trend.
- **Limitation:** Exact endpoints, local coordination, anion arrangement, and transition-state geometry are unavailable.
- **Feature implication:** Retain hop length and normalized hop length; later add verified endpoint coordination and bottleneck descriptors without using target-path transition-state data.

### H2. Bulk packing proxies may distinguish framework families but should not be treated as local free space.

- **Pattern:** Pooled Spearman rho=-0.062; within-group centered rho=-0.055; between-group rho=-0.045; LOGO range [-0.152, 0.118].
- **Mechanism:** More open average packing could correlate with wider diffusion channels in some families, while local topology determines the actual saddle geometry.
- **Alternative:** Cell convention, elemental size, ion identity, and chemistry may jointly drive both volume and barrier.
- **Limitation:** Only bulk volumes are available; no local Voronoi or bottleneck volume is verified.
- **Feature implication:** Use one normalized volume descriptor initially and test interactions with ion identity/framework family under grouped validation.

### H3. Nominal mobile-ion density combines stoichiometry and cell packing and may have chemistry-dependent effects.

- **Pattern:** Pooled Spearman rho=0.229; within-group centered rho=0.151; between-group rho=0.382; LOGO range [0.154, 0.378].
- **Mechanism:** Occupied-site density can reflect available-site spacing and ion-ion interactions, but it is not the operating carrier or vacancy concentration.
- **Alternative:** The quantity is algebraically coupled to mobile-ion count and cell volume and may primarily identify families.
- **Limitation:** No state-of-charge, vacancy ordering, or experimentally relevant defect concentration is available.
- **Feature implication:** Keep density or its spacing proxy, not both automatically; investigate ion-identity and geometry interactions.

### H4. Li and Na should remain explicitly distinguished, but the present data do not justify fully separate primary models.

- **Pattern:** Li n=38, median=0.435 eV; Na n=33, median=0.590 eV; Cliff's delta=-0.244.
- **Mechanism:** Li and Na differ in size and preferred coordination, so the same bulk geometry can correspond to different local landscapes.
- **Alternative:** Ion identity is entangled with chemical-family and source-group coverage.
- **Limitation:** Only 11 independent connected groups are available, and group composition is unbalanced.
- **Feature implication:** Use ion identity categorically and consider selected ion-by-geometry interactions; reserve separate-ion models for sensitivity analysis.

### H5. Pooled feature-barrier trends may combine within-family behavior and family contrasts in descriptor-dependent proportions.

- **Pattern:** Between-group differences account for 9.6% of target sum-of-squares; Simpson screen: No descriptor met the prespecified sign-reversal screen.
- **Mechanism:** Different framework chemistries occupy distinct regions of feature and barrier space.
- **Alternative:** Group definitions also connect source papers, so protocol differences may contribute.
- **Limitation:** Six groups contain three or fewer paths and one group contains a single path.
- **Feature implication:** Preserve connected-group validation, report pooled and within-group behavior, and avoid random splits.

### H6. Several descriptors carry overlapping algebraic information and may split tree importance without adding new physics.

- **Pattern:** Largest off-diagonal absolute Spearman correlation is feat_mobile_ion_density_1e22_cm3 versus feat_mobile_ion_mean_spacing_proxy_A: |rho|=1.000.
- **Mechanism:** Shared definitions and compositional closure produce mathematical dependence even when each quantity has a useful interpretation.
- **Alternative:** High pairwise correlation can still hide different nonlinear or interaction information for trees.
- **Limitation:** Seventy-one paths are too few to estimate subtle conditional effects reliably.
- **Feature implication:** Organize descriptors into physical blocks and compare parsimonious representatives only in the later grouped modeling checkpoint.

### H7. Missing local migration geometry is the principal physical-information gap.

- **Pattern:** All 71 paths have bulk/compositional descriptors but zero verified exact endpoint or NEB structures.
- **Mechanism:** Migration barriers are controlled by local coordination changes and saddle-point bottlenecks that bulk proxies cannot uniquely determine.
- **Alternative:** Some framework and composition proxies may still capture average trends.
- **Limitation:** No exact local structures can be fabricated or substituted from formula-only MP/UMA records.
- **Feature implication:** Prioritize exact structure/path recovery; use independent low-fidelity pathways only with verified record/path correspondence and fidelity labels.


## 10. Implications for physics-informed XGBoost

1. **Validation governs architecture.** Preserve the 11 connected groups for grouped cross-validation and LOGO sensitivity. Random splits would leak framework/paper-specific information.
2. **Use conservative tree complexity.** Eleven independent groups, one dominant group, and six groups with fewer than four paths do not support a deep or highly tuned ensemble.
3. **Represent ion identity categorically.** Retain Li/Na identity in a combined primary model and examine a small set of physically motivated ion-by-geometry interactions. Separate Li and Na models are more appropriate as secondary sensitivity analyses than as the main analysis.
4. **Organize features into physical blocks.** Composition, bulk packing, path geometry, and mobile-ion occupancy should be interpreted as blocks. Strongly related derived variables may split importance; later comparisons should be prespecified and group-validated, not chosen from this EDA alone.
5. **Do not use post-target features.** Transition-state coordination, path-minimum distance, and target-derived bottleneck quantities remain mechanistic-only. Source IDs, paper IDs, connected groups, and opaque formula strings are not prospective inputs.
6. **Treat nonlinear screens as hypotheses.** Descriptors with quadratic screens or ion-specific slope differences deserve limited interaction testing, but the present sample cannot support broad interaction expansion.
7. **Monotonic constraints are not yet strongly supported.** Features meeting the stringent exploratory sign/cluster-bootstrap screen are: **none**. Even these are not sufficient for a monotonic constraint without a defensible physical direction and grouped-model sensitivity analysis.
8. **The largest physics gap is local geometry.** Exact stable-site coordination, anion arrangement, and bottleneck geometry are unavailable for all 71 paths. Bulk volume descriptors must not be described as direct local bottleneck measurements.

## 11. Limitations

- The 71 paths correspond to only 11 connected chemical/source environments and are highly unbalanced.
- Multiple paths within a group are correlated; nominal path count overstates independent evidence.
- Source-paper effects and framework chemistry are connected in the grouping and cannot be cleanly separated.
- Elemental fractions are sparse and compositionally constrained.
- Cell size/count descriptors depend on crystallographic representation.
- No exact DFT endpoint or NEB geometry is available, preventing local coordination and bottleneck analysis.
- Bootstrap intervals contain only 11 resampling clusters and should be interpreted as rough uncertainty summaries.
- Correlations, p-values, q-values, nonlinear screens, and interaction plots are exploratory and non-causal.

## 12. Reproducibility and deliverables

Run:

```bash
python results/ml/checkpoint13_comprehensive_eda.py
```

The script validates all frozen inputs before analysis, uses seed 40413, and regenerates nine CSV tables and 12 figures. Software: Python 3.12.7, pandas 2.2.2, NumPy 1.26.4, SciPy 1.13.1, Matplotlib 3.9.2, and seaborn 0.13.2.

Input SHA-256 hashes:

- `dft_cathode_modeling_dataset_v1.csv`: `b8d18afc5f93fef63e3a8c4d74e1f42146390421c6c46c4d1e58d1a74ff936cc`
- `dft_cathode_feature_registry_v1.csv`: `3300f37c6cde352f337ceeb2072eb48436ff95807dab7a53cfb1b4e9116715a0`
- `dft_cathode_path_manifest_v1.csv`: `ed616f93f0677e50834fe54e7311ed337e65f56eadf76b159cee5d4f1120ff71`
- `dft_cathode_group_manifest_v1.csv`: `f844b01c7172f38a073a62918c2e43218890613f778b6b387440eee077d4753e`
- `dft_cathode_structure_recovery_status_v1.csv`: `b5e8a3ccb88c58c6eca00be72eead72ee4fd9ab1e0c955d9954e1b7e58beccfb`
- `dft_cathode_data_quality_audit_v1.csv`: `609e4ea73476e378c0ed4bcac7dc3b0e8321dd913099f12ac0ea6fb0349f5a18`
- `Day10_DFT_Data_Consolidation_and_Readiness.md`: `fd1e13d1ca5dae05ec6a23c6c8ff7cd823e968a1924e97cab0ed31c0f02928b2`


Checkpoint 13 stops here. No modeling, hyperparameter optimization, feature ablation, or predictive feature selection was performed.
