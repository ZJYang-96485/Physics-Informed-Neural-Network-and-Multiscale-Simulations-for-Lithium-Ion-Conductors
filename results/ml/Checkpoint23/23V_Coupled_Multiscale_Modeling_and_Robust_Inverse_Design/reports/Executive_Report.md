# Checkpoint 23V | What to predict and which cathode architectures to test

**Review decision** — Use the coarse-informed models to screen simulated configurations. Verify each finalist with the transport solver. Prioritize V9430 for through-flow, and U12 and V9548 for more uniform uptake. Absolute chemical diffusivity and independent particle validation remain unqualified.

[33 equation groups and 26 sources](Physics_Equations_and_Sources.pdf) · [Equation-to-code index](Equation_Code_Index.md) · [Copyable references](Physics_References.txt) · [20 figures](../figures/Contact_Sheets.pdf) · [Executed notebook](../notebooks/Checkpoint23V_Review.ipynb) · [All decisions](../data/Decision_Register.csv)

## Engineering choice

Seven finalists received independent 64³ two-cap checks at nominal and triple normal resistance, plus independent mesh and timestep tests for bath uptake. All passed these nominal checks. Their governing equations, loading and response scales differ. G is a normalized directional conductance. The uptake time is measured in units of L²/D₀.

| Priority | Candidate | Evidence | Remaining question |
|---|---|---|---|
| Directional transport | V9430 | G = 0.60746, falling to 0.57753 at triple resistance | Can the low x-normal contact area be manufactured at matched solid fraction? |
| Uniform filling | U12 and V9548 | Peak spread 0.11013 and 0.11195 at the finest nominal time setting | Which assignment survives measured texture and surface exchange? |
| Resistance benchmark | U34 versus U12 | U34 leads at nominal β. The ranking changes between β = 0.045 and 0.048 | What is the normal resistance at matched composition and temperature? |
| Uptake control | U32 | Smallest nominal t*₈₀ = 0.30174, compared with 0.30294 for U12 | The small gap remains within the numerical movements |

The five designs are complements. The five primary material systems remain NMC811, LiCoO₂, LiFePO₄, LiMn₂O₄ and LNMO. NMC532 supplies related-chemistry evidence and Li₂MnSiO₄ remains exploratory.

Across 64 matched parameter combinations V9430 led in 63 at 32³. The 25 closest pairs retained their ordering at 64³, though 12 margins remained smaller than the combined grid movements. All 320 finer transient repeats passed the numerical gates, yet no winning time margin exceeded the corresponding combined numerical movements. The [robustness assessment](Microstructure_Robustness_Assessment.md) explains why the result supports a shortlist.

[Matched U34 and U12 fields](../figures/Flux_Fields/10_Flagship_Flux_and_Uniformity.pdf) · [Design and Pareto front](../figures/Candidate_Comparisons/18_Flagship_Design.pdf) · [Selection guidance](Revised_Microstructure_Design_Guidelines.md)

## Objective 1 | Predict the fine transport response

Forty withheld synthetic parents give MAE 0.03910 for direct GP prediction, 0.03182 for the 8³ solve and 0.00318 after a mean correction. Contact ridge gives 0.00196, the field GP 0.00218 and field XGBoost 0.00176. The paired interval for the XGBoost gain over ridge includes zero. Pooled, message-passing and attention models did not establish a clear benefit. Prefer ridge as the low-cost correction with the physical solve available for verification.

The strongest feedback test freezes predictions before calculating 80 new labels. Adding the 126 references obtained during search reduces GP MAE from 0.00327 to 0.00227, with a paired parent bootstrap interval of 0.00048–0.00157 for the reduction. Updated ridge gives 0.00226. Both use the same coarse prior. Nominal 90% GP coverage drops to 6.25% on an aligned channel mechanism. Outside the qualified population, return to simulation and recalibrate.

[Learning study](Physics_Informed_ML_Report.md) · [Frozen forecast audit](../data/Feedback_Improvement.csv) · [Generalization](../figures/Machine_Learning/16_Grouped_Transfer.pdf)

## Objective 2 | Use simulation feedback to select structures

Six policies shared a screen and six initial labels in each of four independent pools. Each chose ten additional references. The two expected-improvement policies, coarse screening and the physical heuristic converged to the same four winners. The five-objective Pareto set includes 22 of the 126 individually simulated designs. No Bayesian advantage was established. The improvements after adding simulation labels do not identify which policy produced the benefit.

[Prospective comparison](Prospective_Bayesian_Optimization_Report.md) · [Proposal receipts](../data/Bayesian_Optimization_History.csv)

## Physical connections and limits

- **LiCoO₂.** A converged five-image climbing band for one ordered x = 0.75 vacancy gives 0.66338 eV. An unrelaxed straight midpoint costs 1.10124 eV. At a denser grid, using a pinned bridge with host relaxation, a −2%, 0 and +2% change in c gives 0.83608, 0.67207 and 0.51772 eV. This sensitivity makes a matched lattice state essential. Changes in these constrained energy differences cannot be equated to measured changes in diffusivity.
- **Kinetic admission.** Four 20 ps trajectories cover 1,920 ion·ps. No sustained site changes occurred. The CHGNet potential also underestimates the same fixed climbing energy by 0.118 eV. The model and the exposure are insufficient for absolute diffusion. A separate 5.76-million-event exclusion calculation tests correlation assumptions. Absolute chemical tensor entries from MD are blank.
- **LiFePO₄.** Six primary 3D phase fields supply evolving compositions at nine times. After refinement, 171 directional or constitutive probe responses meet numerical criteria. Baseline fast-axis conductance falls from 0.58449 to 0.34257, a 41% reduction. The evolving concentration is conserved. The test current is one-way and provides no second evolution clock. Six further initial fields test the phase-specific correction.
- **Experiment.** Measured directional tracer diffusion at 673.15 K feeds a separate slab and 3D laminate control. Two retrospective same-study holdouts test temperature interpolation. High-contrast orientation assignment passes only 2 of 80 tests using one NMC811 EBSD specimen. Independent particle charging, manufacturability and 900-second full-cell performance remain NO-GO.

[Transfer figure](../figures/Multiscale_Coupling/01_Flagship_Transfer.pdf) · [DFT](DFT_Convergence_and_Migration_Report.md) · [MD](MD_Kinetic_Qualification_Report.md) · [Phase evolution](Phase_Field_Evolution_and_Transport_Report.md) · [900 s requirements](Multiscale_Parameter_Transfer_Report.md) · [External evidence](Experimental_Validation_Assessment.md)

## What to measure next

At a single NMC811 state, independently measure surface exchange and normal grain-boundary resistance, register the orientation field and measure spatial lithium uptake on separate particles. That separates the two effects most likely to change a design recommendation. Before applying measured high-contrast textures, address the failure of the reconstructed wall concentration bounds. See the [roadmap](Next_Research_Roadmap.md) and [physical limitations](Physical_Limitations.md).

## Audit trail

The pre- and post-run checks cover 9,905 distinct protected files including the Friday PDFs. The separate 23U replay verified 707 indexed files and its bundle retained its checksum. Physical calculations ran on external power. The [resource summary](../logs/Resource_Summary.json) records the measured interval, device power estimates, temperature and overlapping costs. [Expenditure](../logs/Campaign_Expenditure.csv) separates methods, and [failures](../logs/Failed_Calculation_Log.csv) include rejected numerical cases and recovered errors. The [local release receipt](../bundle/Release_Verification.json) records elapsed time through compression, clean extraction and regression. The [review guide](../README.md) explains what is included on this branch.
