# Checkpoint 23A technical report

**Bayesian active learning for ionic transport prediction and cathode structure selection**

Research archive baseline `a7d0567b191ebb1e0f6e2f403c7440757447d487` · December 8, 2026

## Design and mathematical result

See [Mathematical_IVR.md](Mathematical_IVR.md) for the exact fixed-reference IVR rule and [Literature_Review.md](Literature_Review.md) for source-to-method decisions. All GP covariance fits use within-training-domain features. Gaussian conditioning uses only labels released by whole-group observational oracles. Label-free reference domains are disjoint from acquisition and from the actual test population. To keep the dense GP inexpensive, the structural scoring domain uses up to three candidate rows per host and up to two per reference host, spacing the representatives along their available BVSE feature. The downstream readout consumes every archived label in the acquired host. The transport GP uses 12 positions per acquired curve and the XGBoost fit uses up to 70 as in 22Q.

Random, maximin, maximum variance and IVR use identical initial populations and evaluation folds. The structural design also checks row-weighted integration, IVR per pathway, RBF, short length scale, greater observation noise and a physical-feature-only covariance. The 40-host start and the expensive sensitivities use two paired seeds per fold. The 24-host primary policies use four paired seeds per fold. Transport checks four variants across five common seeds per cell. [Frozen protocol](../data/experiment_protocol.json) · [Actual model contracts](Model_Development_Contract.md)

## Objective 1 · XGBoost transport

The 22Q predictors replay at 0.140739 and 0.150269 log₁₀ MAE for LGM50-001 and LGM50-002. The mean is 0.145504. Bias changes sign at approximately +0.096 and −0.103 log₁₀. Ninety-percent empirical absolute-residual quantiles are 0.275 and 0.307 log₁₀ respectively. Those residual scales are descriptive. Two held specimens from one lab cannot calibrate population intervals. The interface exposes the archived residual-scaled protocol interval and declines requests outside its envelope.

The acquisition unit is a full branch-by-temperature curve. Each acquisition cell contributes ten curves. Each of 20 seeded starts begins with one curve per branch. Held donor data enter only evaluation. The mean normalized area under MAE versus number of curves is 0.16328 random, 0.16862 maximin, 0.16936 maximum variance and 0.16393 IVR. Relative to random the IVR area is +0.00396 for LGM50-001 and −0.00265 for LGM50-002. The average first milestone at or below the prespecified 0.20 log₁₀ threshold is 2.85 curves for random and 2.80 for IVR. All policies reach it. Every full acquisition has the same labels. The fresh refits converge to 0.14570 log₁₀, within 0.0002 of the archived replay. These 20 repeats quantify acquisition randomness with two fixed donors. Rows and seeds do not create new independent specimens.

The evaluated XGBoost refinement adds composition × inverse-temperature and composition × branch to the same physical feature contract. In 245 matched comparisons it slightly improved full-budget held-donor MAE (0.14479 versus 0.14550 log₁₀) and the five held-temperature evaluations (mean 0.11112 versus 0.12535). It was weaker at the four-curve budget (0.17363 versus 0.17109). The held-temperature result tests extrapolation or interpolation within the original dataset and can include both cells in training at other temperatures. Material-balanced error here reduces to one material and source. The candidate model does not meet promotion conditions.

The native response is apparent positive-electrode GITT chemical diffusivity. Keep inverse temperature, Li stoichiometry and cycling branch. Defect, topology, AIGINN-derived and microstructure features remain unaudited as transport covariates. Their values are unavailable on the paired LG M50 observations, would be constant within a study, or would duplicate assumptions in the response reduction. The [inference examples](../data/interface_results.json) include valid, out-of-temperature, cross-material and electrical-mobility requests.

### Additional independent measurements

The independent Kuhn LG MJ1 study published six JSONs, comprising 33 delithiation and 30 lithiation coordinates per SPM, SPMe and DFN reduction at 298.15 K. The 189 entries represent a different measured cohort and parameter procedure. On delithiation the three reduction medians range from 3.67×10⁻¹⁶ to 1.52×10⁻¹³ m²/s. The disagreement within a common study highlights the need for consistent observation operators. The published SOC axis and inverse-model parameters do not justify direct comparison to the original Li stoichiometry and GITT-derived response. Treat the six files as correlated views. The Min 21-particle study supplies independent PITT evidence on diffusion and reaction times and motivates crack descriptors. Individually matched three-dimensional geometry labels were not recovered. The enrolled primary training set therefore stays at two LG M50 cells. [MJ1 curated rows](../data/transport_A2_Kuhn_MJ1_parameters.csv) · [Matched inventory](../data/matched_microstructure_inventory.csv) · [Kuhn data](https://doi.org/10.5281/zenodo.15538164) · [Min study](https://doi.org/10.1039/D3EE00953J)

## Objective 2 · BVSE-assisted AIGINN

The exact three archived readout seeds per fold replay at 0.24963, 0.21600 and 0.27514 eV. Their role manifests match the locked outer splits, and cached embedding IDs match the feature rows in order. The model uses physical/pathway descriptors, 16 fitted PCA features from frozen MPT endpoints, and BVSE. Every new structural fit uses historical architecture and train-group weighting. Epochs were selected using a held-group internal split. The selected epoch was then used for a fit on the acquired population. Out of 576 milestone readouts, 12 reached the 100-epoch internal search cap. Every milestone serialized readout reproduced identical held predictions. The neural backbone received zero updates.

| 24-host start policy | Normalized group-budget AULC (eV) | 120-host MAE (eV) | Mean labels at 120 hosts | Mean frameworks at 120 hosts |
|---|---:|---:|---:|---:|
| Random | 0.3157 | 0.2946 | 344.3 | 166.3 |
| Maximin | 0.3282 | 0.3012 | 328.3 | 156.9 |
| Maximum variance | 0.3170 | 0.2933 | 333.8 | 156.6 |
| Host-balanced IVR | 0.2963 | 0.2703 | 456.3 | 194.3 |
| Row-weighted IVR | 0.3039 | 0.2944 | 455.8 | 192.4 |
| IVR per acquired path | 0.3173 | 0.2946 | 226.8 | 148.8 |

The median first observed budget reaching 0.33 eV was 40 hosts for IVR and 48 for random. Maximin also reached a median 40 hosts, with less favorable AULC. At 120 hosts the average paired IVR difference was negative in all three folds (−0.0166, −0.0034 and −0.0529 eV), with a pooled conditional host bootstrap interval of [−0.0336, −0.0145] eV. The bootstrap averages paired seeds by host before resampling the 198 held host components within each fold. It holds the source and fold definitions fixed and treats follow-up secondary comparisons as exploratory. Row-balanced IVR achieved almost the same mean framework coverage at 120 groups. The coverage evidence is therefore stronger relative to random than to row weighting. With a 40-host start the normalized area difference was smaller at −0.0062 eV. At the same 200-path ceiling, mean errors were 0.3129 for IVR, 0.2961 for per-path IVR and 0.2953 for random. Path count quantifies labeling volume. A measured cost study needs CPU/GPU hours, failure rates and common electronic prerequisites.

At matched archived-path ceilings, the paired difference for per-path IVR versus random was −0.0113 eV at 150 paths (conditional 95% interval [−0.0197, −0.0027]) and +0.0008 eV at 200 (interval [−0.0071, +0.0088]). At 200 paths, unpenalized IVR was worse by 0.0176 eV (interval [+0.0087, +0.0265]). One negative conditional interval on the 150-path secondary comparison does not establish a uniform efficiency advantage. [Matched-cost intervals](../data/structural_exact_cost_paired_ci.csv)

The structural population is 1,681 sampled LiTraj DFT profiles, 826 framework groups and 594 host components. It contains Li only in a single source family. The held outer test supports generalization across the specified host-chemistry components. An additional 120 exploratory fits held out all hosts touching each of three space-group-derived crystal systems. At 120 acquired hosts, IVR versus random MAE was 0.266 versus 0.280 eV for triclinic, 0.296 versus 0.292 eV for monoclinic, and 0.264 versus 0.287 eV for orthorhombic structures. Some of the saved space groups describe prepared cells with reduced symmetry. These results establish neither prototype-family transfer nor Li→Na transfer. [Crystal-system experiments](../data/crystal_system_transfer.csv) Neither the 22P frozen candidate predictions nor the Devi directional publication supply qualified independent labels for the sampled-profile-range target. At present the original full-data AIGINN stays the archive reference.

### Related information sources

The 12 paired fold/seed GP diagnostics fit a shared BVSE proxy coefficient and an independent discrepancy covariance with 24 known hosts. Mean held host MAE fell from 0.3767 eV for the single-information GP to 0.3089 eV with the uncertain BVSE coefficient. The average paired-source Spearman correlation in acquired rows was 0.660. This is an exploratory GP discrepancy result. It does not establish a production improvement or a special acquisition regime for BVSE, which is already present as a structural input. The registered types separate BVSE and DFT sampled ranges from UMA, directional NEB, MD tracer diffusion, GITT chemical diffusion, and direct ionic conductivity.

## Decision, exact structures and microstructure

The [15-candidate register](../data/candidate_portfolio_23A.csv) preserves the 22Q evidence grades and tags new average coordinates without upgrading transport readiness. The shortlist is the existing Li-first research portfolio.

| Structure | State in the saved coordinates | Evidence requirement |
|---|---|---|
| NMC811 Mukherjee-v2 | Pristine R−3m average with mixed transition-metal occupancies | Independent same-specimen 3D geometry and GITT |
| LFP Devi275 | Pnma-derived `Li15Fe16P16O64`, one Li vacancy | Oriented, phase-matched independent specimens |
| LCO Devi520-IS | O3-derived `Li17Co18O36` | Recover endpoint correspondence and state-resolved tracer data |
| LMO Devi310 | Fd−3m-derived dilute `LiMn16O32`, x≈1/8 | Known vacancy and Mn valence state for spinel directions |
| LMSO mp-559240-parent32 | Fully lithiated Pmn2₁ parent, separate from 127-atom vacancy pilot | Common magnetic/electronic reference and span-completing pathways |

The LNMO recovery includes Cabana OH700C P4₃32 and OH600C Fd−3m origin choice 2. The CIFs contain 56 symmetry-expanded sites each, with a = 8.1644 and 8.165 Å and shortest noncoincident separations of 1.905 and 1.939 Å. Their nearest Li–O and mixed-TM–O shells agree with tetrahedral and octahedral spinel geometry. For OH700C, the Table 1 4b occupation order conflicts with the results prose. The reconstruction follows the repeated prose assignment (LiNi0.473Mn1.527O₄ using the precise table values). The audit records the conflicting literal table assignment (LiNi0.183Mn1.817O₄). Recover the author refinement or independent chemistry before preparing explicit atomistic configurations. The OH600C printed totals imply `LiNi0.45Mn1.55O4`. Both average models preserve site mixing and identify sixteen geometric near-Li pairs per unit cell by the specified 3.6 Å distance criterion. Exact Li-vacancy identity, transition-metal order, redox and saddle geometry remain unspecified. The reported half-cell capacity and approximate published conductivity provide context, with no phase-matched data suitable for assigning transport to these coordinates. [Structural audit](../data/lnmo_average_refinements.json) · [Cabana et al.](https://doi.org/10.1021/cm301148d)

For the LMSO–LNMO decision, the inherited ungated LNMO score lead is 0.455 under balanced weights, 0.528 under transport/reliability, 0.457 under engineering and 0.124 under physical follow-up. A declared evidence penalty from 0 to 0.65 changes the hypothetical decision. Current eligibility retains LMSO. The most targeted request is to resolve LNMO phase composition and explicit vacancy/TM-state structures and then pair state-specific ionic transport. In parallel, recover LMSO spin/U and a winding-extending mapped edge. Use global IVR for the structural prediction domain, exploitation only on comparable qualified performance, maximum variance for domain coverage checks, and scenario-based regret for the shortlist. This evidence does not support physical top-five probabilities. [Decision sensitivity](../data/LNMO_LMSO_decision_sensitivity.csv) · [Future acquisition order](../data/future_acquisitions.csv)

Directional two-point statistics were computed without wraparound from three archived NCM83 composite cathode crop parents. These curves and inherited phase contact/spanning descriptors establish available variation in geometry. The actual measured grain orientation, solid/electrolyte interfaces, pores and nanoscale cracks should travel with the original specimen and method. Neither the lack of an independent matched set nor three parents supports a supervised morphology ablation. The archive's finite-domain and pore transport calculations use other target and boundary conditions. A bounded future study is specified in [Prospective_Physics.md](Prospective_Physics.md).

Direct electrical mobility remains **NO-GO**. With a measured ionic conductivity and a known mobile-carrier density, the drift mobility magnitude is `μ_ion = σ_ion/(n_mobile |q|)`. In concentrated electrodes, chemical diffusion incorporates the thermodynamic factor, whereas conductivity is a collective charge-response observable. Tracer diffusion requires a correlation correction for such a conversion. DFT energies and particle times do not identify carrier density or the needed response factors.

## Answers for the final review

1. XGBoost0 reproduced at 0.1455 log₁₀ over the two held cells.
2. AIGINN0 reproduced at 0.2469 eV over 594 held host components.
3. Weighted scalar and correlated batch IVR agree with closed-form and direct Gaussian updates in nine tests.
4. The XGBoost experiments give no consistent IVR efficiency gain.
5. AIGINN group-budget AULC improves in the locked archive. Equal-label cost advantages vary.
6. IVR covers more frameworks than random at equal host budget, with similar coverage to row weighting and additional acquired pathways.
7. The main structural group-budget ordering favors IVR. Transport rankings reverse between the two archived cells.
8. Structural differences have conditional paired intervals within the one locked source. Population superiority, cross-material transport and cost superiority remain unresolved.
9. The independent MJ1 dataset adds 189 parameter entries under a different observation model. Min supplies further independent qualitative PITT evidence.
10. Geometry features are available. Their prediction contribution requires matched same-specimen labels.
11. Direct electrical ionic mobility is unsupported.
12. Prioritize independently paired NMC811 geometry/GITT and phase-registered ionic/electronic separation for LNMO.
13. Use evidence-gated decision sensitivity for the fifth slot. Select measurements that can resolve the eligibility and utility difference.
14. Keep the five structures. Retain LNMO as the strongest reserve.
15. Qualify the LMSO common electronic reference and a span-extending directional NEB case first, then a matched comparison across explicit LNMO/LMO configurations. Validate atomistic potentials before MD and use a bounded microstructure transport campaign after tensor inputs pass.
16. Present the two reproduced benchmarks, the conditional structural acquisition result, the path-cost sensitivity and the five qualified research structures with open independent validation.

[Executive report](Executive_Report.md) · [Execution record](Execution_Record.md) · [Figure captions](../figures/Figure_Captions.md)
