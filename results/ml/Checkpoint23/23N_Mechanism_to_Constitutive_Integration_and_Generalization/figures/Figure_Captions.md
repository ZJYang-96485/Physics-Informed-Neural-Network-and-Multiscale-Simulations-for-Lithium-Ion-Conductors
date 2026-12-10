# Checkpoint 23N figure captions

All figures use original visual compositions and the plotted values are recoverable from the named data assets. The plots contain hypothetical controls, computed LiTraj metadata or numerically qualified comparisons as specified below. Figures 46–53 have editable SVG, vector PDF and 400 DPI PNG in journal and 16:9 presentation layouts. The common plotting source is [figures23n.py](../scripts/figures23n.py).

## Figure 46 · Migration pathways and periodic connectivity

**Report caption.** (a) An illustrative periodic zigzag network includes two stable sites in each cell. The unwrapped curved path from B to the next A has shift (1,0,0). Curves illustrate a path trajectory, while long-range connectivity is encoded by the node pair and integer image. (b) Winding rank observed among the 867 archived LiTraj parent graphs. Rank reflects periodic connectivity of the subset of indexed edges. It supplies a geometric lower bound with no kinetic rate qualification.

**Presentation caption.** Periodic edge shifts distinguish local geometry from continuous paths through a crystal.

**Takeaway.** Complete, state-matched network information is required even where archived edges display periodic winding. Sources: [canonical fixtures](../networks/Canonical_Kinetic_Networks.json), [provisional graph topology](../data/LiTraj_Provisional_Graph_Topology.csv), [primary LiTraj paper](https://doi.org/10.1038/s41524-025-01571-z).

## Figure 47 · Jump energetics and diffusion tensors

**Report caption.** (a) Hypothetical transition-state profile illustrates shared saddle and different forward and reverse barriers. (b) Long-time diagonal diffusivities from master equations and kinetic Monte Carlo for four representative network controls. Error bars show two Monte Carlo standard errors, and zero components are outside the log axes. (c) A single-hop Arrhenius law with vacancy multiplier \(1-x\), 0.38 eV barrier and \(10^{13}\) s⁻¹ prefactor illustrates temperature and state sensitivity. (d) Exact finite-ring exclusion separates the tagged and collective diffusion observables.

**Presentation caption.** Energetic and occupancy assumptions set the intrinsic tensor, and exclusion separates tracer and collective motion.

**Takeaway.** A correctly parameterized independent network can predict dilute tracer transport. Concentrated Li requires the appropriate collective correlations and thermodynamic derivative. Sources: [network verification](../data/Network_Benchmarks.csv), [finite interacting control](../data/Many_Ion_Exclusion_Benchmark.csv), [transport theory](https://doi.org/10.1021/acs.chemrev.9b00601).

## Figure 48 · Anisotropic interface energy changes transport connectivity

**Report caption.** (a) Smooth fourfold angular energy gives positive stiffness at \(\epsilon=0.049\); the stronger \(\epsilon=0.12\) trial has negative stiffness intervals. (b) Sharp Wulff shapes from half-space intersections and a crystalline faceted comparator. (c) Pairs of hypothetical equilibrium footprints, shown rotated between 0° and 45°, on the 41 × 41 raster. The geometries change connectivity. (d) Independent FV evaluation of the same ionic tensor on two raster sizes. The disconnected pair has zero driven-axis transport up to numerical roundoff. The full PFM relaxation and junction results are in the report.

**Presentation caption.** Rotating anisotropic capillarity switches a spanning path on or off at fixed ionic transport coefficients.

**Takeaway.** Interfacial energy can alter contact geometry without varying local ionic conductivity. The footprint control is 2D and hypothetical. Sources: [angular energy](../data/Angular_Energy_Stiffness.csv), [Wulff shapes](../data/Wulff_Sharp_Morphology.json), [morphology flux controls](../data/Morphology_Transport_Controls.csv), [PFM methods](https://doi.org/10.1103/PhysRevMaterials.6.103404).

## Figure 49 · Sheet conductance depends on how ions reach the boundary

**Report caption.** (a) Separate bulk, bulk–sheet exchange and tangential sheet pathways. (b) Line theory and independent conforming FE points at bulk conductance 0.2. Dotted curves show \(S=0.12\), solid curves \(S=1\). Square and circle markers encode those same cases. Lines omit \(G=0\) on the log axis. (c) 3D control topology represented by spanning and closed sections. (d) Fixed-raster qualified Q3 response for a high-conductance sheet \(\tau=0.32\), swept normal resistance and three topologies. Solid curves give ideal contact at intersected terminals. Dashed curves apply insulated sheet ends.

**Presentation caption.** A conducting sheet carries more flux when its network can access both driven terminals.

**Takeaway.** Boundary area or sheet conductance alone cannot explain the effective response. The 3D model links side exchange to normal jump resistance in an inherited hypothesis. Sources: [independent line controls](../data/Exact_Sheet_Exchange_Controls.csv), [3D interface table](../data/Interface_and_Support_Records.csv).

## Figure 50 · Numerical support across transport regimes

**Report caption.** (a) Sequential frozen 23M deployment gates and resulting strict interval scope. (b) New fixed-raster, conforming qualification controls by nominal tensor shape and ratio. The horizontal line is the existing 2% Q2-to-Q3 threshold. The horizontal jitter separates some repeated anisotropy values. Numerical values below 0.003% are plotted at that display floor. Flux, energy and algebraic checks also apply.

**Presentation caption.** Numerical support depends on tensor shape and active transport geometry as well as anisotropy.

**Takeaway.** A calculated answer is useful for scoring only after it qualifies, including within-raster order convergence. Sources: [overlap and sequential ledger](../data/23M_Overlap_and_Sequential_Rejections.csv), [numerical support](../data/Interface_and_Support_Records.csv), [targeted refinement](../data/Directional_Refinement.csv).

## Figure 51 · Independent constitutive and network benchmarks

**Report caption.** (a) Direct Q1 versus qualified Q3 for fresh Level A constitutive cases and Level B periodic networks. Points indicate terminal sheet protocol and constitutive level. Forty-four of 62 directional responses qualified. (b) Effective diffusivity for an explicit pair with equal aggregate rates and long-scale tensor, propagated through identical heterogeneous continuum input and boundary conditions.

**Presentation caption.** Different microscopic networks can lead to the same effective response when their constitutive inputs agree.

**Takeaway.** Generalization in this case follows independently specified physical inputs. It does not validate the existence or synthesis of the hypothetical structures. Sources: [independent population](../data/Independent_Level_AB_Transport.csv), [Level B graph records](../networks/Independent_Level_B_Networks.json), [matched network transfer](../data/Equivalent_Network_Continuum.csv).

## Figure 52 · Where a learned correction earns its use

**Report caption.** (a) Parent-averaged prediction error on all qualifying references for each displayed cohort. Q1 + Q2 denotes the deterministic correction. (b) Error and wall-time proxy for those cohorts. Small-cohort horizontal differences come from measured batch postprocessing or differing cost strata. (c) Registered candidates, reference-qualified subset and actually scored GP corrections. (d) Simultaneous parent interval coverage by regime at a nominal 90% calibration level. Full parent-paired uncertainty is provided with the exact differences and intervals.

**Presentation caption.** Allow learning only where the calibration evidence supports correction. A finer numerical solve was more accurate across these controls.

**Takeaway.** GP correction is conditional on physically supported input and independently observed gains. Shifted-regime interval coverage remains unresolved. Timing excludes common descriptors and later refinement. Sources: [error and cost](../data/Reliability_Method_Comparison.csv), [paired intervals](../data/Continuum_Paired_Parent_Bootstrap.csv), [group uncertainty](../data/Reliability_Interval_Coverage.csv).

## Figure 53 · Four physical inputs govern effective transport

**Report caption.** (a) Stable-response and negative-curvature regimes of a hypothetical regular solution at stated \(T,\Omega\). (b) Directional intrinsic diffusion with identical geometry and an altered z saddle at 520 K. (c) Original contours from mass-constrained curvature relaxation with distinct smooth energy orientations. (d) Through-plane series-resistance law and conforming mesh controls with no conducting sheet.

**Presentation caption.** Material state, migration energetics, capillarity-driven geometry and interface transport independently shape the effective response.

**Takeaway.** The framework can assemble independently specified quantities with verified links. The controls do not calibrate any real cathode's coefficients. Sources: [regular-solution cases](../data/Regular_Solution_Thermodynamic_Controls.csv), [explicit kinetic graphs](../networks/Canonical_Kinetic_Networks.json), [phase fields](../runs/Anisotropic_Morphologies.npz), [laminate controls](../data/Layered_Interface_Limits.csv).
