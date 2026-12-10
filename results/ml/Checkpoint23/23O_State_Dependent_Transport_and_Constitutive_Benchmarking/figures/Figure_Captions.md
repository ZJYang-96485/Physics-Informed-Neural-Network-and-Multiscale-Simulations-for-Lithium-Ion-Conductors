# Checkpoint 23O figure captions and provenance

Figures 54–60 use original plotting and illustrations. All figures are available in journal and 16:9 presentation layouts, with vector PDF, editable SVG and 400 DPI PNG. The common plotting source is [figures23o.py](../scripts/figures23o.py).

## Figure 54 · Lithium occupancy changes thermodynamics and ion motion

**Report caption.** (a) Lithium chemical potential in exact finite equilibrium at 480 K for ideal, nearest-neighbor repulsive and trapped cases on the same periodic geometry. (b) Corresponding thermodynamic factors, evaluated from equilibrium Li-number fluctuations. (c) Axial tracer and collective diffusivity for ideal and repulsive cases from the finite canonical configuration generator. (d) Staggered occupation and tracer-to-collective ratio for the same trajectories' equations. Colors retain the same hypothetical state models across panels.

**Presentation caption.** Repulsive interactions increase ordering and thermodynamic susceptibility near half filling while reducing ion motion in this control.

**Takeaway.** Geometry alone cannot specify diffusivity when local occupancy and interactions change. The eight-site lattice is a finite numerical control. Sources: [thermodynamics](../data/Lattice_Thermodynamic_Controls.csv) · [many-ion transport](../data/Interacting_Occupancy_Transport.csv).

## Figure 55 · LiMn₂O₄ tracer evidence across specimens and states

**Report caption.** (a) Published room-temperature step-SIMS thin-film measurements, with reported high-x α-domain shading. Three calibration values establish the one-parameter ideal vacancy curve, and x = 0.94, 0.96 and 0.97 are held within the study. (b) Type B published-program pellet fits by temperature, divided into bulk and nominal-width GB contributions. (c) Independently reserved Type A effective pellet fits and predictions made with Type B inputs and the prescribed sheet model. Percentages indicate prediction relative to the observed fit. (d) Original half-space Robin solution based on the separate x = 1 film bulk diffusivity and varied film–bath exchange, shown at 24 hours.

**Presentation caption.** A parallel sheet transfers across two same-study pellet anneals within 18%. Room-temperature film closure breaks down close to full occupancy.

**Takeaway.** Pellet and film observations have distinct compositions, geometry and rate-limiting steps. Nominal width and segregation affect the physical interpretation of the fitted GB diffusivity. Sources: [thin-film calibration](../data/Thin_Film_Vacancy_Closure.csv) · [experimental database](../data/Experimental_Parameter_Database.csv) · [pellet comparison](../data/Pellet_TypeA_Reserved_Comparison.csv) · [Robin sensitivity](../data/Thin_Film_Exchange_Sensitivity.csv) · [source audit](../sources/Experimental_Study_Notes.md).

## Figure 56 · From periodic pathways to intrinsic diffusion

**Report caption.** (a) One cell of the hypothetical Mg-blocked spinel candidate. Only displayed intracell segments are drawn, and the archived candidate graph also includes periodic-image segments. Orange markers denote candidate intermediate coordination locations. (b) Tracer and collective axes from periodic master equations and long-horizon kinetic Monte Carlo, with ±2 Monte Carlo standard errors. (c) Three tensor components for the supplied layered toy network as the occupancy assumption changes at 500 K. (d) Winding counts among archived LiTraj parents after progressively including more candidate edges by BVSE score.

**Presentation caption.** Geometry proposes pathways. State-specific energetics and rate closure supply the tensor.

**Takeaway.** Winding in an incomplete graph is a topological observation. It cannot certify a directed kinetic rate or physical percolation threshold. Sources: [geometric graph](../networks/Geometric_Spinel_Candidates.json) · [KMC checks](../data/Interacting_KMC_Verification.csv) · [explicit rates](../networks/State_Dependent_Rates_and_Tensors.json) · [BVSE support](../data/BVSE_Geometric_Candidate_Support.csv).

## Figure 57 · Interfacial anisotropy changes morphology and transport

**Report caption.** (a) Isotropic phase-field curvature benchmark on two grids versus the analytical reduced \(R^2\) law. (b) Original smooth fourfold and isotropic grain shapes following curvature evolution. (c) Two sharp capillary footprints become connected or disconnected when the capillarity frame rotates. (d) Independently qualified Q4-FE response of the same two geometries for three prescribed ionic tensor sections. Matrix conductivity is finite.

**Presentation caption.** Changing interfacial energy rotates or breaks a preferred transport pathway even with fixed ionic coefficients.

**Takeaway.** The transport cost of losing contact depends on the tensor and driven direction. The shown controls apply to a hypothetical capillarity model. Sources: [curvature evidence](../data/Quantitative_Curvature_Evolution.csv) · [raw fields](../runs/Curvature_and_Texture_Masks.npz) · [tensor–morphology interactions](../data/Morphology_Tensor_Interactions.csv) · [anisotropic benchmark reference](https://doi.org/10.1103/PhysRevMaterials.6.103404).

## Figure 58 · Numerical correction across independently shifted regimes

**Report caption.** (a) Parent-level qualified Q3 error over five locked final partitions for Q1, the frozen deterministic correction, the Q1 residual GP, and the hybrid. (b) Paired parent bootstrap intervals for raw hybrid gain relative to the frozen deterministic method. (c) Absolute differences arising from same-geometry refined discretization versus explicit re-rasterization at matched cell size. The dashed line is equality. (d) Median measured end-to-end preprocessing plus numerical and model arithmetic time per candidate versus qualified reference error.

**Presentation caption.** The two-order correction transfers across the tested regimes. Raster changes can dominate the remaining error.

**Takeaway.** The raw hybrid's held-out occupancy result does not establish a supported deployment rule. The group-calibration gate enabled zero GP corrections. Sources: [paired model comparison](../data/Heldout_Method_Comparison.csv) · [fine references](../data/Independent_Representation_Comparison.csv) · [gating evidence](../data/Hybrid_Residual_Gate.csv).

## Figure 59 · Generalization to independently generated systems

**Report caption.** (a) Registered attempts and numerical admissions by final fold. (b) New lithium fractions on independent geometry parents, scored using their own explicit constitutive information. (c) Distinct microscopic rate representations yield identical continuum results when their stated constitutive inputs agree. (d) Candidate geometric edges for four locally plausible Level C designs and one invalid contact control. No Level C network has qualified material rates.

**Presentation caption.** Supplied physics supports transfer to unseen states and equivalent networks. Level C provides candidate pathways for qualification.

**Takeaway.** Physical transfer from specified inputs is separate from chemistry-only prediction. Sources: [independent registered responses](../data/Qualified_Prediction_Register.csv) · [equivalence control](../data/Equivalent_Periodic_Continuum.csv) · [Level C gates](../data/Level_C_Structure_Qualification.csv) · [supplemental prospective network topology](../data/Prospective_Network_Topology_Holdout.csv).

## Figure 60 · The preferred transport architecture can change with state

**Report caption.** (a) Verified layered tensor limit with competing connected bulk texture and lower-bulk-projection geometry that contains a driven spanning sheet. The dotted line gives the analytical crossing. (b) Winning idealized pathway geometry by state, tensor and three prescribed sheet strengths. Lower subrows in each group represent higher \(P/(LD_0)\).

**Presentation caption.** A fixed-conductance connected sheet can overtake bulk texture as the bulk vacancy response decreases.

**Takeaway.** The crossover is conditional on site state, tensor, sheet access and conductance. The examples do not choose a universal microstructure. Sources: [design physics table](../data/State_Dependent_Design_Physics.csv) · [architecture ranking](../data/Architecture_Ranking_by_State.csv).
