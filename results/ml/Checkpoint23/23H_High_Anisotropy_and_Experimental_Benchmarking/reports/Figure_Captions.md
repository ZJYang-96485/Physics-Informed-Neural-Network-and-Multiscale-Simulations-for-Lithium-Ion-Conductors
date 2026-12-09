# Scientific figure captions

The journal and 16:9 presentation versions use vector PDF, editable SVG and 600 dpi PNG. The figures distinguish measured tracer values, analytical checks and numerical estimates.

## Figure 7 — Spatial accuracy under high intrinsic anisotropy

**Report caption.** Panel a tracks the error of an analytical periodic wave along the slow principal direction. Panel b varies cell size at 28,000:1. Panel c shows the last \(Q_4\) h-refinement across original LiCoO₂ architectures and tensor/interface cases. Panel d compares an independent quadratic triangle mesh with a higher-order quadrilateral mesh for the nominal tensor with and without normal resistance. The crossed independent-formulation and conservation gates are in the admission table.

**Presentation caption.** Large order-dependent error at 28,000:1 persists despite small linear residuals.

**Takeaway and limits.** Linear convergence does not ensure spatial accuracy. Cross-formulation agreement is particular to a geometry, interface state and tensor. [Analytical ladder](../data/ladder.csv) · [Replay gates](../data/LCO_Final_Numerical_Admission.csv)

## Figure 8 — Bulk pathways and enhanced interface conduction

**Report caption.** Two NMC811-like numerical cases share parent geometry, active orientations, \(r=8\) and normal resistance \(\beta=0.08\). Panels a–c use \(\tau=0\); d–f add \(\tau=0.13\). Columns show the angle of the slow \(c\)-axis to \(x\), the cell-average concentration and the normalized bulk flux magnitude. White lines delineate grains. Turquoise arrows represent the numerical tangential surface flux direction and relative strength.

**Presentation caption.** Conducting interfaces raise \(F\) from 0.325 to 0.731 in one matched synthetic geometry.

**Takeaway and limits.** Boundary conduction can augment an existing bulk path. The interface coefficients are hypothetical. Arrow lengths share a visual scale and depict the integrated excess surface field. [Field index](../data/Design_Representative_Fields.csv) · [Mechanism sweep](../data/Design_All.csv)

## Figure 9 — LiCoO₂ tracer measurements and reserved pellet comparison

**Report caption.** Panel a shows basal, axial and aggregate tracer diffusivities with source-reported uncertainties and directional source fits within measured temperature support. Panel b separates the reserved 400 °C pellet observation from exploratory 3 min simulations. Panel c depicts one synthetic parent’s depth profiles and initial film depth. Panel d separates the changes in fitted diffusivity induced by refinement in time, polynomial order and independent raster.

**Presentation caption.** The LiCoO₂ tracer tensor has extreme anisotropy at 400 °C. The unregistered specimen geometry and spatial discretization currently limit the pellet comparison.

**Takeaway and limits.** The pellet measurement never enters fitting. None of the six refined polycrystalline hypotheses meet the full comparison gate. [Original experiment](https://doi.org/10.1021/acs.chemmater.3c00359) · [Transcription](../data/LCO_Tracer_Experimental.csv) · [Transient refinement](../data/LCO_Transient_Refinement_Separation.csv)

## Figure 10 — Geometry representation and independent GP assessment

**Report caption.** Panels a and b visualize normalized longitudinal tensor projection on independent rasters of the same offset-neck parent on a common dark-to-light scale of 0 to 1. Panel c compares raster shifts to the paired FE-change envelope. Panel d shows parent-macro MAE and simultaneous parent coverage counts on independent 3D split cohorts. Panel e reports risk among retained predictions under calibration-derived support thresholds.

**Presentation caption.** Raster changes can exceed FE changes. Combined distribution shift raises GP MAE to 0.120 log₁₀ units.

**Takeaway and limits.** Resolution and applicability affect numerical reliability. Mesh changes are empirical and the prediction cohorts contain numerically admitted rows. [Geometry](../data/Geometry_Matrix_Contrasts.csv) · [Model metrics](../data/Independent_GP_Metrics.csv) · [Risk curves](../data/GP_Risk_Coverage.csv)

## Figure 11 — Direction-robust design regimes

**Report caption.** Panels a and b summarize resolved plurality architectures for two hypothetical material classes at different grain counts, anisotropies and interface settings. A colored cell requires at least three agreeing parent winners with a unique plurality. Fractions count complete matched comparisons. Panel c shows the worst-direction connected-minus-interrupted contrast. Panel d shows the lower empirical transport quintile by architecture. Panel c and d use the NMC811-like \(r=8\) tensor.

**Presentation caption.** Boundary conductance and grain count change orientation rankings under a worst-direction objective.

**Takeaway and limits.** Orientation rankings depend on the simulated regime. The design experiment uses five matched donors, two in-plane drives and scenario coefficients. [Resolved ranks](../data/Design_Resolved_Ranks.csv) · [Objectives](../data/Design_Robust_Objectives.csv)

## Figure 12 — Integrated transport-facing handoff

**Report caption.** DFT, MD and phase-field inputs are planned. The numerical solver supplies directional flux, stability and resolution checks. The selected GP supplies an uncertainty interval and applicability class. Scenario design supplies worst-direction and sensitivity assessments. The diagram distinguishes constitutive and structural inputs.

**Presentation caption.** Electronic structure, kinetics and morphology supply distinct data for transport prediction and numerical design.

**Takeaway and limits.** A verified synthetic PFM fixture exercises the data contract. Independent state-matched morphology and transport are needed for physical validation. [Contract](../data/Multiscale_Handoff_Contract.json) · [Fixture](../data/Synthetic_PFM_Checks.json)

## Supporting figures

| Figure | Purpose and limitations | Primary data |
| --- | --- | --- |
| S1 | Observed 2D and 3D manufactured convergence rates separate spatial accuracy from algebraic residual. | [Rates](../data/Numerical_Convergence_Rates.csv) |
| S2 | The condition estimate and free residual are shown separately from component CPU timings. | [Replay](../data/replay.csv) |
| S3 | Exact series and parallel controls exercise the independent normal and tangential interface limits. | [Interface verification](../data/Grain_Boundary_Verification.csv) |
| S4 | Changes in neck and interface representation track same-parent raster transport shifts. | [Geometry matrix](../data/Geometry_Matrix_Contrasts.csv) |
| S5 | Ensemble means, approximate 95% sampling intervals and finite–periodic gaps address observable-specific RVE qualification. | [RVE](../data/RVE_Statistical_Screen.csv) |
| S6 | Fit-only GP configuration ablation and a fixed-kernel training-size curve. | [Ablations](../data/GP_Development_CV.csv) · [Learning curve](../data/GP_Development_Learning_Curve.csv) |
| S7 | Exact binomial intervals show sampling uncertainty in joint parent coverage. | [Coverage](../data/GP_Coverage_Counts.csv) |
| S8 | Comparators use overlapping scope; directional ranks require mesh-resolved differences. | [Paired performance](../data/GP_Paired_Parent_Gains.csv) · [Rank accuracy](../data/GP_Matched_Ranking.csv) |
| S9 | Crossed parent, material and geometry estimates keep empirical mesh changes separate. | [Design uncertainty](../data/Design_Crossed_Uncertainty.csv) |
| S10 | A coarse numerical result improves same-raster prediction of mesh-admitted labels. Input cost is explicit. | [Paired fidelity](../data/GP_Paired_Coarse_Correction.csv) |
| S11 | Fixed grain identities and frames expose high-contrast 3D spatial order and raster sensitivity. | [Fixed-frame 3D](../data/Fixed_3D_Raster_Contrasts.csv) |
| S12 | Matched directional and grain-count comparisons capture counterexamples hidden by single-axis or mean optimization. | [Worst-direction transport](../data/Design_Worst_Direction.csv) · [Grain study](../data/Design_Grain_Size_Interaction.csv) |

All flagship and supporting panels use [figures_h.py](../scripts/figures_h.py) or [figures_support_h.py](../scripts/figures_support_h.py). [Reproducible export](../scripts/export_h.py) · [Contact-sheet and format verification](../scripts/verify_figures_h.py)
### S13 — Qualification sensitivity after further numerical refinement

Panels a and b compare the frozen model’s error and grouped coverage on originally admitted, recovered and augmented test labels. The number of responses per parent can change among these evaluations. Panel c separates random high-contrast representative-volume variability and finite–periodic shifts from an empirical Q2/Q3 audit. Panel d shows untuned tracer fits’ latest order and raster changes relative to the 2% screen. The data shown here are numerical; the measured pellet value remains separately reserved. [Admission sensitivity](../data/GP_Admission_Sensitivity.csv) · [RVE follow-up](../data/RVE_Random_60_Refined_Statistics.csv) · [Tracer follow-up](../data/LCO_Transient_High_Order_Audit.csv) · [Plot script](../scripts/figures_followup_h.py)
