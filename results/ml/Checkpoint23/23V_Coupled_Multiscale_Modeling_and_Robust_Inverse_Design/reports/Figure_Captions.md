# Scientific figure guide

Each entry links to the vector PDF. Editable SVG and 320 dpi PNG files share the same stem. Data tables are in the data directory. Additional arrays are retained in the local archive under fields. Field names below identify those files. The numbers in [the physics guide](Physics_Equations_and_Sources.pdf) link to [equations and implementation](Equation_Code_Index.md).

## [1. Physical information transferred between scales](../figures/Multiscale_Coupling/01_Flagship_Transfer.pdf)

The static potential underestimates the climbing image energy by 0.118 eV. The phase probe responds to conserved redistribution. The design branch measures how much the next forecasts improve after physical verification.

**Panels**  a compares DFT and CHGNet at identical coordinates. b shows basal lithium displacement. c compares two coefficient laws on one evolving phase field. d locates concentrated flux in V9430. e tests two models on 80 parents before and after 126 new references. f compares 64³ conductance at nominal and triple normal resistance.

**For a slide**  Simulations improve the next predictions while material-specific evidence limits parameter transfer.

**Interpretation**  The three materials have distinct states and clocks. No LiCoO₂ diffusion coefficient enters the synthetic design branch.

[Plot code](../scripts/summary_figures.py) · [Potential_Validation](../data/Potential_Validation.csv) · [MSD_Tensors](../data/MSD_Tensors.csv) · [Probe_Admission](../data/Probe_Admission.csv) · [Feedback_Improvement](../data/Feedback_Improvement.csv) · [Independent_Selection](../data/Independent_Selection.csv) · `fields/V9430_base.npz`

## [2. Local anisotropy in stoichiometric LiCoO₂](../figures/DFT/02_Electronic_response.pdf)

A 0.04 Å displacement at 105 Ry and 4 × 4 × 2 costs 1.029 meV in the basal plane and 4.869 meV along c. Reversing the displacement gives the same energy to printed precision.

**Panels**  a resolves the near-site energy. b compares restoring forces. c checks the local force-to-displacement ratio against cutoff and sampling.

**For a slide**  Local stiffness is greater along c.

**Interpretation**  This is a fixed-host small displacement. It neither samples a full vacancy path nor measures diffusivity.

[Plot code](../scripts/atomic.py) · [Stoichiometric_Response](../data/Stoichiometric_Response.csv) · [Charge_Convergence](../data/Charge_Convergence.csv)

## [3. A relaxed basal vacancy path in ordered Li₀.₇₅CoO₂](../figures/DFT/03_Migration.pdf)

Allowing other atoms to move lowers the energy maximum from 1.101 to 0.663 eV. Two close oxygen neighbors remain at the bridge. The climbing stage meets the 0.025 eV Å⁻¹ path criterion.

**Panels**  a identifies the mobile ion and target vacancy in projection. b compares fixed samples and the climbing band. c tracks residuals across the two stages with their stopping thresholds.

**For a slide**  Host relaxation changes the migration estimate by 0.438 eV.

**Interpretation**  One ordered 15-atom cell and a single path cannot specify the full mechanism distribution.

[Plot code](../scripts/atomic.py) · [Straight_Path](../data/Straight_Path.csv) · [CI5](../data/CI5.csv) · [NEB_Iteration](../data/NEB_Iteration.csv) · `fields/vacancy.npz` · `fields/CI5.npz`

## [4. Valence redistribution near the oxygen bottleneck](../figures/DFT/04_Charge.pdf)

The comparison uses the same cell, cutoff and electron count on a 120 × 120 × 100 grid. Both structures integrate to 125 valence electrons. Signed changes nearly cancel while much of the local density moves.

**Panels**  a sections the transition structure. b subtracts the translated endpoint. c renders positive and negative changes on the periodic grid.

**For a slide**  The constricted oxygen environment coincides with a redistribution of valence density.

**Interpretation**  Moving nuclei carry valence density. The integral of an absolute difference is not an ion charge, oxidation state or current.

[Plot code](../scripts/atomic.py) · [Vacancy_Charge](../data/Vacancy_Charge.csv) · [CI5](../data/CI5.csv) · `fields/vacancy_charge.npz`

## [5. Li trajectories and time-window dependence](../figures/MD/05_Atomic_Motion.pdf)

Host drift is removed after unwrapping. Curves use all Li and all valid time origins in each replica. The thermalization setpoint differs from the observed production temperature. The dashed line in e identifies the linear-in-time scaling expected for long-time diffusion.

**Panels**  a projects the full three-dimensional trajectory of Li index zero about its own time mean. Colors progress through consecutive quarters. b and c separate the basal sum and c-axis MSD. d checks NVE energy change. e estimates the basal log slope over three lag windows. f compares maximum excursions to the 2.815 Å site spacing.

**For a slide**  The accessible trajectories test local motion and stability. Long-time mobility remains unqualified.

**Interpretation**  Only independent velocity seeds count as replicas. The plotted displacements and finite-window slopes cannot establish an absolute diffusion tensor.

[Plot code](../scripts/summary_figures.py) · [MD_Trajectory_Manifest](../data/MD_Trajectory_Manifest.csv) · [MSD_Tensors](../data/MSD_Tensors.csv) · [Window_Diagnostics](../data/Window_Diagnostics.csv) · [Residence_Sensitivity](../data/Residence_Sensitivity.csv) · `fields/rep_272_1.0.npz`

## [6. Correlated vacancy exchange in an exclusion lattice](../figures/MD/06_Exclusion.pdf)

With 25% vacancies on the 20 × 20 lattice the tracer correlation factor is 0.666. The return fraction is 0.263, above 1/6 for an uncorrelated choice. Each size and concentration has 12 replicas of 120,000 events.

**Panels**  a shows the six allowed directions into an empty site. b plots the tracer ratio to the independent-hop value with 95% Student intervals and replica dots. c counts reverse moves of the same labeled particle.

**For a slide**  Site exclusion alone can reduce tracer displacement per jump.

**Interpretation**  This ideal kinetic Monte Carlo model has equal energies, one rate per allowed move and no interlayer transport. Site occupancies are scenarios.

[Plot code](../scripts/atomic.py) · [KMC_Replicas](../data/KMC_Replicas.csv) · [KMC_Correlation](../data/KMC_Correlation.csv) · `fields/KMC_paths.npz`

## [7. Phase separation reorganizes a directional transport probe](../figures/Phase_Field/07_Composition_to_probe.pdf)

The 30 nm, 300 K LFP-like model develops composition contrast. The frozen vacancy-law probe becomes spatially concentrated. The finest admitted effective response decreases from 0.58449 to 0.34257.

**Panels**  a–c show conserved lithium fraction at scaled times 0, 0.04 and 0.08. d–f show the separate y-driven response at the same times and camera position.

**For a slide**  A conserved mean composition can coexist with a large loss of through-flow.

**Interpretation**  Cutaways use a common 24³ grid for visual comparison. The probe current never updates the phase field. Its constitutive law is hypothetical.

[Plot code](../scripts/art.py) · [Probe_Admission](../data/Probe_Admission.csv) · [Phase_Field_History](../data/Phase_Field_History.csv) · `fields/baseline_3D_48_50.npz`

## [8. Sensitivity to phase evolution and transport closure](../figures/Multiscale_Coupling/08_Phase_dynamics.pdf)

The baseline, rotated and modified cases separate phase kinetics from the chosen probe law. A thresholded fast network can disappear while finite conductance persists through slower regions.

**Panels**  a compares free-energy decay. b tracks directional conductance. c tests spanning high-coefficient volume.

**For a slide**  Threshold connectivity misses slower parallel routes.

**Interpretation**  The conserved evolution is periodic. The probe has driven caps and no calibrated physical timescale. Snapshots share an initial field.

[Plot code](../scripts/art.py) · [Phase_Field_History](../data/Phase_Field_History.csv) · [Probe_Admission](../data/Probe_Admission.csv)

## [9. Matched grain masks and directional current paths](../figures/3D_Microstructures/09_Grains_and_current_paths.pdf)

Equal bounding lengths and active fractions isolate a useful pair. U12 has a larger mean axial coefficient while U34 presents less contact area normal to the drive. Color in the domain maps identifies grains.

**Panels**  a–c show U34 grain domains, local axial coefficients and current paths. d–f repeat the views for U12.

**For a slide**  The amount of fast material and the number of interfaces crossed answer different questions.

**Interpretation**  Streamlines are instantaneous integrations through a reconstructed steady vector field. Grain colors do not encode a full orientation distribution.

[Plot code](../scripts/art.py) · [Candidate_Physical_Descriptors](../data/Candidate_Physical_Descriptors.csv) · [Directional_Qualification](../data/Directional_Qualification.csv) · `fields/U34_n32.npz` · `fields/U12_n32.npz`

## [10. Directional flux and transient uniformity in matched particles](../figures/Flux_Fields/10_Flagship_Flux_and_Uniformity.pdf)

U34 has a higher independently refined G at nominal resistance. U12 has a smaller peak spatial spread and reaches the same filling fraction earlier. Axial through-flow and all-surface exchange are separate load cases.

**Panels**  a–c compare U34 flux magnitude, midplane vector projection and filling. d–f use identical scales for U12. Both right panels show the reservoir experiment at scaled time 0.12.

**For a slide**  Higher through-current can coexist with less uniform filling.

**Interpretation**  Flux maps use fixed geometry. Uptake panels show the transient reporting mesh. Numerical conclusions use independent steady and transient refinement tables.

[Plot code](../scripts/art.py) · [Directional_Qualification](../data/Directional_Qualification.csv) · [Uptake_Audit](../data/Uptake_Audit.csv) · `fields/U34_n32.npz` · `fields/U12_n32.npz` · `fields/U34_pulse.npz` · `fields/U12_pulse.npz`

## [11. A resistance-dependent reversal between U34 and U12](../figures/Candidate_Comparisons/11_Crossover_and_release.pdf)

The sign of G₃₄ − G₁₂ changes between 0.75 and 0.80 times nominal resistance. Refined comparisons retain this bracket through 80³. The exchange curves use a 24³ grid and switch the reservoir at t* = 0.6.

**Panels**  a varies the normal contact coefficient. b resolves the switch using independently assembled grids. c applies a common uptake and release history.

**For a slide**  The preferred grain arrangement depends on resistance and loading.

**Interpretation**  The bracket applies to this fixed geometry and coefficient law. No material-specific resistance was fitted.

[Plot code](../scripts/art.py) · [Interface_Crossover](../data/Interface_Crossover.csv) · [Independent_Refinement](../data/Independent_Refinement.csv) · [Release_History](../data/Release_History.csv)

## [12. Sensitivity of direction and filling to shared assumptions](../figures/Candidate_Comparisons/12_Joint_Perturbations.pdf)

The 64 common perturbations give V9430 the highest 32³ conductance 63 times. Twenty-five close pairs were refined again. Twelve margins remain smaller than their summed numerical changes.

**Panels**  a plots the U34–U12 contrast by resistance and anisotropy. b shows the median, interquartile and 5th–95th percentile ranges of G. c compares 24³ filling time and peak spread for three representative designs.

**For a slide**  V9430 merits priority for high through-flow, with uncertainty near the crossover.

**Interpretation**  The space-filling sensitivity design has no frequency interpretation in a real particle population. Each candidate recurs under different inputs.

[Plot code](../scripts/figures.py) · [Joint_Matched](../data/Joint_Matched.csv) · [Joint_Time_Audit](../data/Joint_Time_Audit.csv) · [Margin_Check](../data/Margin_Check.csv)

## [13. Sensitivity to experimental orientation assignments](../figures/3D_Microstructures/13_Specimen_Transfer.pdf)

For each of four masks the study pairs ten draws under two assignment rules and two ratios. All 80 low-contrast examples pass. Only two high-contrast cases pass.

**Panels**  a characterizes crystallographic directions from the Site 5 grain bank. b pairs drawn and rank-preserving assignments at low contrast. c reports numerical field admission at each contrast.

**For a slide**  High-contrast extrapolation to measured directions is numerically restricted.

**Interpretation**  One specimen supplies the orientations. Neither the reconstructed volumes nor repeated assignments are independent experimental labels.

[Plot code](../scripts/figures.py) · [Site5_Assignment](../data/Site5_Assignment.csv)

## [14. Directional tracer exchange in a near-stoichiometric LiCoO₂ slab](../figures/Multiscale_Coupling/14_Tracer.pdf)

Measured inputs at 673.15 K give 68.45% in-plane and 0.415% c-axis exchange for a hypothetical 4 μm sheet. Sensitivities propagate reported errors under a lognormal assumption.

**Panels**  a separates temperature fits and same-study holdouts from Uxa et al., Table 2. b varies slab thickness after 900 s. c calculates time to 80% exchange.

**For a slide**  Orientation strongly changes the tracer penetration length at this temperature.

**Interpretation**  The slab has two maintained faces. The source measures isotope diffusion. A particle charging curve requires different physical inputs.

[Plot code](../scripts/figures.py) · [Tracer_Allocation](../data/Tracer_Allocation.csv) · [Tracer_Holdout](../data/Tracer_Holdout.csv) · [Tracer_Slab](../data/Tracer_Slab.csv)

## [15. How physical inputs reduce fine-grid prediction error](../figures/Machine_Learning/15_Residual_Models.pdf)

On 40 held-out parent masks, ridge reduces MAE to 0.00196 and coarse-field XGBoost reaches 0.00176. The interval for their difference includes zero.

**Panels**  a compares contact ridge and reference conductance. b compares absolute errors. c shows paired improvements over ridge with parent bootstrap intervals.

**For a slide**  The main gain comes from correcting the systematic coarse error.

**Interpretation**  The interval describes variation over test parents at fixed fits. Physical calibration and discretization error lie outside its scope.

[Plot code](../scripts/figures.py) · [Predictions](../data/Predictions.csv) · [Paired_MAE](../data/Paired_MAE.csv) · [Model_Comparison_Table](../data/Model_Comparison_Table.csv)

## [16. Learning curves and transport-mechanism transfer](../figures/Machine_Learning/16_Grouped_Transfer.pdf)

The 32-parent calibration subset supports marginal in-domain checks. Under an aligned channel mechanism the field GP covers only 6.25% of the targets. Inherited baseline training used basal conduction.

**Panels**  a varies training parent count. b contrasts errors across shifts. c checks coverage of nominal 90% intervals.

**For a slide**  A changed migration mechanism requires new calibration.

**Interpretation**  Admitted grid responses are the labels. Most oblique channel cases fail numerical checks and are excluded from predictive inference.

[Plot code](../scripts/figures.py) · [Learning_Curves](../data/Learning_Curves.csv) · [Model_Comparison_Table](../data/Model_Comparison_Table.csv) · [Parent_Split](../data/Parent_Split.csv)

## [17. Prospective comparison of acquisition policies](../figures/Bayesian_Optimization/17_Acquisition.pdf)

Each policy starts from the same six references within a pool and obtains ten more. Direct and hybrid expected improvement, coarse screening and the physical heuristic finish with the same four pool winners.

**Panels**  a tracks the incumbent versus additional calls. b shows the first proposal gain. c examines the two-objective area improvement at the final budget.

**For a slide**  There is no demonstrated Bayesian advantage at this budget.

**Interpretation**  Observed responses are shared only when the same deterministic configuration was requested. Four pools provide limited statistical resolution.

[Plot code](../scripts/figures.py) · [Bayesian_Optimization_History](../data/Bayesian_Optimization_History.csv) · [BO_Reference](../data/BO_Reference.csv)

## [18. A conductance and uniformity trade-off on the confirmed shortlist](../figures/Candidate_Comparisons/18_Flagship_Design.pdf)

The 126 evaluated search designs yield a 22-member nondominated subset. The independent 64³ solve gives V9430 a nominal G of 0.60746. U12 has the lowest measured peak spread in the seven nominal simulations.

**Panels**  a–c compare nominal normalized flux cutaways for V9430, V9548 and U12. d projects the observed Pareto set. e repeats through-flow at nominal and triple resistance. f compares the 32³ filling tests.

**For a slide**  Consider V9430 for transport and U12 or V9548 for uniformity.

**Interpretation**  The search projection omits some objective dimensions. Visualizations use 16³ reporting fields. Candidate selection is conditional on hypothetical transport inputs and possible fabrication.

[Plot code](../scripts/figures.py) · [Candidate_Pareto_Front](../data/Candidate_Pareto_Front.csv) · [Independent_Selection](../data/Independent_Selection.csv) · [Uptake_Audit](../data/Uptake_Audit.csv) · `fields/V9430_base.npz` · `fields/V9548_base.npz`

## [19. Where the transport field is sensitive to uncertain parameters](../figures/Concentration_Fields/19_Spatial_Sensitivity.pdf)

Fixed supports allow a direct cellwise comparison. Vector components are restricted from 32³ to 16³ before computing magnitudes. Each row shares its color scale across the three designs.

**Panels**  a–c map the scenario standard deviation in normalized steady concentration for U34, U12 and V9430. d–f map the standard deviation in flux magnitude.

**For a slide**  Parameter changes can redistribute local current even when scalar ordering persists.

**Interpretation**  The spread is over matched synthetic inputs. It provides neither independent specimen uncertainty nor experimental error bars.

[Plot code](../scripts/figures.py) · [Joint_Matched](../data/Joint_Matched.csv) · `fields/spread_34.npz` · `fields/spread_12.npz` · `fields/spread_9430.npz`

## [20. Local stability and the sensitivity to interlayer spacing](../figures/DFT/20_Layer_Spacing.pdf)

The restricted bridge has one negative curvature. Its soft transverse direction was probed separately. Spacing tests use a denser electronic mesh. The fixed-lattice sensitivity measures how strongly the energy difference depends on the cell assumption.

**Panels**  a moves only the bridging Li along each Cartesian direction. b compares the eigenvalues of the symmetrized three-coordinate stiffness matrix at the site and bridge. c compares matched spacing perturbations with the nominal climbing result.

**For a slide**  The chosen jump is locally unstable in its forward direction and sensitive to layer spacing.

**Interpretation**  No full vibrational determinant or variable-cell minimum is available. Varying a cell parameter changes the model state.

[Plot code](../scripts/strain_figure.py) · [Li_Displacements](../data/Li_Displacements.csv) · [Frozen_Host_Curvature](../data/Frozen_Host_Curvature.csv) · [Layer_Spacing](../data/Layer_Spacing.csv) · [Affine_Strain](../data/Affine_Strain.csv) · [Transverse_Diagnostic](../data/Transverse_Diagnostic.csv) · `fields/Li_bridge_curvature.npz` · `fields/Li_site_curvature.npz`

## Time-resolved exports

[U34 and U12](../figures/Animations/U34_U12.gif) show bath-driven filling and release. [Phase and probe](../figures/Animations/Phase_Probe.gif) pairs composition and separate test flux at nine evolution times. The presentation frame rate has no physical meaning.

The measured direction source in Figure 13 is [the NMC811 archive](https://zenodo.org/records/18037703). The tracer source in Figure 14 is [Uxa et al.](https://doi.org/10.1021/acs.chemmater.3c00359). All other curves are calculated, with [additional thermodynamic context](Phase_Field_Evolution_and_Transport_Report.md).
