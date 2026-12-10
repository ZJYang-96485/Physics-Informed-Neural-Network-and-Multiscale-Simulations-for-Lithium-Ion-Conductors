# Figure guide

All seven figures use original project data, in vector PDF, editable SVG and 400 DPI PNG. Both Journal and Presentation exports use the same values and panel letters. Presentation pages have a 16:9 aspect. [Contact sheets](Contact_Sheets.pdf) · [Export verification](Export_Verification.json) · [Plotting program](../scripts/figures23p.py)

## 61 · Blockers and alternative paths in finite lithium networks

**Report caption.** (a) The mean response of parallel 1D channels tracks the independent-survival scaling near low defect fraction. (b) The same quenched defects on 64-site fields diverge when transverse detours are available. Shading gives the 5th to 95th percentile over 24 masks. (c) Fraction of 1D fields with no terminal paths. (d) Brier score for 360 held dimensional outcomes. Exact graph reachability gives zero error, indicated by markers at the axis. Rates on available edges control the remaining amplitude.

**Presentation caption.** A few blockers can cut long 1D paths. Linked transverse paths preserve transport.

**Takeaway and limit.** Count expected blockers and verify terminal connectivity from the actual mask. Applied to independent synthetic defects with prescribed bypass strength. [Data and simulation](../data/Antisite_Connectivity_Thresholds.csv) · [Held hazard scores](../data/Descriptor_Transition_Comparison.csv) · [Script](../scripts/mechanism_controls.py)

## 62 · Vacancy competition and local migration bottlenecks

**Report caption.** (a) The fraction of hopping from paired vacancies rises with the available pair population and the assumed saddle advantage. (b) Tracer and collective axial diffusivities separate in an exact finite canonical rate model with different Li repulsion. (c) Local mean O clearance versus the imposed saddle estimate across affine strain for a periodic spinel geometry. (d) Directional diffusivities of the resulting network for the highest plotted barrier slope. Solid marks axial \(D_{xx}\), dashed marks \(D_{yy}\).

**Presentation caption.** Occupancy and local barriers can switch the dominant migration route.

**Takeaway and limit.** Fit rates within the resolved occupancy and structural regime. The geometric slope and absolute controlled diffusivities are hypothetical. [Vacancy branches](../data/Vacancy_Mechanism_Competition.csv) · [Correlated controls](../data/Correlated_Occupancy_Controls.csv) · [Edge data](../data/Migration_Bottleneck_Edges.csv) · [Script](../scripts/mechanism_controls.py)

## 63 · Phase stability and numerical representation

**Report caption.** (a) Regular-solution free energies show an interaction-dependent double-well. (b) At the highest plotted interaction, the binodal and curvature distinguish stable, metastable and spinodal states. (c) A periodic linearized gradient-penalized calculation gives mode amplification or decay at reduced time 0.012. (d) The same-geometry refinement error is paired with re-rasterization error for 8 hypothetical 3D geometry inputs.

**Presentation caption.** Chemical instability and changes to the digital geometry require tests beyond solver-order convergence.

**Takeaway and limit.** Phase separation is a different dynamical regime. Geometry resolution remains a separate numerical source of error. [Phase controls](../data/Phase_Admissibility_Controls.csv) · [Chemical extension](../data/Chemical_Potential_Linear_Extension.csv) · [Raster sensitivity](../data/Independent_Raster_Artifact_Controls.csv) · [Script](../scripts/qualified_extensions.py)

## 64 · Boundary character, access and capillary morphology

**Report caption.** (a) Comparing connected and insulated sheet terminals shows accessible interfaces can change the flux at a fixed tangential conductance of 0.35. At normal resistance 0.45 the box and patch reverse rank with access. (b) Different placement of equal populations of prescribed boundary resistances shifts transport. Bands are 5th–95th percentiles. (c) Two Wulff-support footprint masks at \(\epsilon=0.053\) are extruded into the controlled 3D model. Green denotes fast solid and pale blue denotes slower solid. (d) Rotating the capillary frame shifts \(F_x\) for the same tensors. The material phase tensor and the capillarity law are independent.

**Presentation caption.** Which boundaries connect and how they are accessed can matter more than their population.

**Takeaway and limit.** Retain boundary topology and normal/tangent parameters. The GB resistances and capillary shapes are hypothetical and the sheet-exchange equation couples normal and side exchange. [Topology data](../data/Boundary_Access_and_Sheet_Controls.csv) · [Character data](../data/Grain_Character_Arrangement.csv) · [Morphology data](../data/Capillarity_Morphology_Transport.csv) · [Script](../scripts/interface_sensitivity.py)

## 65 · Predictive accuracy on seven independent physical shifts

**Report caption.** (a) All methods use the same qualified fixed-raster Q3 simulation targets. (b) Paired parent bootstrap intervals on mechanism GP gain versus the fixed correction show no reliable improvement. (c) Counts separate numerical qualification from GP feature support. (d) Independent parent transfer of the calibrated 80% max-error envelope is empirical and based on 54 qualified final parents.

**Presentation caption.** A fixed numerical correction travels across seven simulated shifts. Calibration selects no GP correction.

**Takeaway and limit.** Use the correction for these qualified numerical settings. Synthetic chemistry and constant-raster comparisons leave experimental error unresolved. [Method comparison](../data/Model_Accuracy_By_Holdout.csv) · [Intervals and coverage](../data/Scope_Coverage_and_Interval_Transfer.csv) · [Script](../scripts/test_generalization.py)

## 66 · Transport sensitivity depends on topology and sheet access

**Report caption.** (a,b) Channel-like transport with insulated and driven sheet terminals. (c,d) Corresponding 3D migration conditions. Bars are median total-order Sobol estimates from eight independent \(2^{13}\) scrambled designs. Whiskers span the reported scramble percentiles. Total-order effects include interactions.

**Presentation caption.** Accessible sheet transport grows in importance while migration barriers lead across all four scenarios.

**Takeaway and limit.** Prioritize knowledge of barrier distributions, vacancy availability and interface accessibility. Ranking depends on declared priors and an analytic proxy, and the whiskers estimate numerical integration variability. [Scramble estimates](../data/Conditional_Pick_Freeze_Sensitivity.csv) · [Ranks](../data/Physical_Sensitivity_Ranking.csv) · [Script](../scripts/interface_sensitivity.py)

## 67 · Experimental scope for testing effective solid transport

**Report caption.** (a) The record audit assigns experimental roles and keeps hypothetical legacy rows labeled. (b) Two reserved LiMn₂O₄ Type A pellet estimates and project predictions from separate Type B fits using a 0.5 nm width and a 50 nm grain assumption. (c) Same-study held thin-film regime including the \(x=0.97\) vacancy-law failure. (d) Analytic squared error in inferred apparent diffusivity when the diameter substitutes for the active transport length.

**Presentation caption.** Pellet and film evidence provide different checks. The near-stoichiometric film prediction fails by 10.24×.

**Takeaway and limit.** Preserve experiment class, observable and length/boundary assumptions. Neither pellet validation across chemistries nor interpretation of particle transient length is established by these controls. [Record audit](../data/Experimental_Data_Admission_Registry.csv) · [Frozen pellet and film provenance](../sources/Experimental_Data_Provenance.json) · [Particle inference](../data/Particle_Length_Inference_Extension.csv) · [Mechanism atlas](../sources/Mechanism_Atlas.md)
