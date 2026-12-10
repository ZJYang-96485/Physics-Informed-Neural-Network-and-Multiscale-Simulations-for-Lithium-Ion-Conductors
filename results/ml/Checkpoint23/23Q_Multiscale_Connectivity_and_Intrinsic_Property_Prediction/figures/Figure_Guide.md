# Figure captions and dataset provenance

Journal and 16:9 presentation layouts each export as vector PDF, editable SVG and 400 DPI PNG. [Contact sheets](Contact_Sheets.pdf) · [Plotting code](../scripts/figures23q.py) · [Export verification](Export_Verification.json)

## 68 · Migration pathways and terminal connectivity

**Report caption.** (a,b) One simulated slice of matched blocked zigzag and switchback networks. Crosses mark blocked sites, blue connects longitudinal hops and teal marks transverse bridges. (c) Exact finite conductance references include a disconnected control with active short hops. (d) Available sites and terminal-connected storage across individual fields at 32 sites and 12% blocker fraction. **Presentation caption.** Local availability cannot determine which network reaches both terminals. **Limit.** These are declared hypothetical rate networks. [Graph examples](../networks/Paired_Blocked_Field_Examples.json) · [Finite results](../data/Finite_Network_Responses.csv)

## 69 · Defect and energetic transitions

**Report caption.** (a) Strict independent-channel survival for 20 parallel channels compares exact probability (dashed) with 16 fields per state. (b) At equal counts, blocker clusters protect different paths than independent blockers. (c) Layered and 3D flux depends on transverse rate. (d) Identical spanning topology with narrow/broad energetics changes the minimax saddle and median finite diffusivity. **Presentation caption.** A connected path can survive a defect transition and still conduct slowly. **Limit.** Width, disorder and local energies are prescribed. [Size and connectivity maps](../data/Finite_Size_Connectivity_Maps.csv) · [Energy maps](../data/Energetic_Transition_Maps.csv)

## 70 · Zigzag and vacancy kinetic mechanisms

**Report caption.** (a) Axial tensor solutions and walker estimates at fixed step projection, with 1.96 MC standard errors. (b) Single-step lateral estimates and finite-time walker readouts show bounded transverse motion. (c) Axial motion falls when a deeper reversible pocket traps probability. (d) Vacancy fraction and temperature change the pair branch share. **Presentation caption.** Short-range zigzag motion can coexist with zero transverse winding. **Limit.** Dilute reversible rate networks and hypothetical vacancy opportunities. [Stochastic and periodic controls](../data/Periodic_Stochastic_Controls.csv) · [Vacancy transition map](../data/Energetic_Transition_Maps.csv)

## 71 · Grain tensor, channel length and contact ports

**Report caption.** (a) Median finite grain response and 10th–90th percentile variation across 16 fields. (b) Changing port registration reverses passage despite identical grain coefficients; in-plane connection recovers flux. (c) Median and 10th–90th percentile of explicit/face-equilibrated conductance, with and without seam mixing. (d) Qualified 3D spanning-sheet view sampled at matched orientation/normal resistance with finite grain inputs. **Presentation caption.** Effective grain tensors cannot determine interface connectivity alone. **Limit.** Prescribed seam rates and finite geometry. [Grain lengths](../data/Intrinsic_Grain_Tensor_Catalog.csv) · [Ports](../data/Identical_Grains_Different_Ports.csv) · [Coupling](../data/Atomic_Continuum_Coupling.csv)

## 72 · Interfacial morphology and spatial refinement

**Report caption.** (a,b) Independently varied boundary migration mobility changes fast-phase access at the same reduced time. Pale solid has the same slow tensor throughout the test. (c) Crosses mark first terminal loss of the fast phase. 3D flux is computed on a static extrusion of each mask. (d) Original and refined Q2–Q3 differences on the same 48 retained difficult geometries. **Presentation caption.** Faster boundary migration changes transport by reshaping the available path. **Limit.** Hypothetical reduced 2D capillarity and direct static 3D readout. [Morphology](../data/Morphology_Connectivity_Evolution.csv) · [Recovery](../data/Targeted_Numerical_Recovery.csv)

## 73 · Hypothetical transfer and applicability limits

**Report caption.** (a) Exact independent reachability traversal and summary-model Brier scores. (b) Parent MAE for the separate positive-diffusivity task. (c) Attempted, conducting and supported coverage by test family. (d) Parent empirical coverage of intervals calibrated on independent held calibration cases. **Presentation caption.** Combined physical shift defeats summary learning where explicit graph information can give the topology. **Limit.** Abstract systems with declared rates. [Locked evaluation](../data/Hypothetical_Intrinsic_Evaluation.csv)

## 74 · Upstream PBE sampled-profile energy range

**Report caption.** (a) Three independent grouped cohorts. (b) Paired 95% parent bootstrap intervals for gains over calibrated BVSE. Colors identify the same models as panel a. (c) Nominal 90% maximum-error intervals calibrated by parent and empirical coverage. (d) XGBoost–BVSE Fe-cohort predictions versus archived eV targets. **Presentation caption.** BVSE-assisted learning improves some held-out predictions with substantial single-path uncertainty. **Limit.** Sampled profile range, with zero directed barriers or rate labels. [Metrics](../data/Intrinsic_Profile_Model_Evaluation.csv) · [Predictions](../data/Intrinsic_Profile_Predictions.csv)

## 75 · Material-specific design controls

**Report caption.** Panels a–f cover NMC811 layer/saddle changes, LiCoO₂ mono/pair opportunity, LiFePO₄ blockers/crossovers, LiMn₂O₄ vacancy statistics/blocker arrangement, Li₂MnSiO₄ serial saddles/bridges, and reserve LNMO energy disorder. Medians and 10th–90th percentiles over 16 fields are scaled within each prescribed reference hypothesis. **Presentation caption.** Distinct structures motivate distinct transport tests. **Limit.** These mechanism variants do not estimate or rank real material diffusivities. [Regime data](../data/Material_Regime_Summary.csv) · [Material gaps](../sources/Material_Information_Gaps.csv)
