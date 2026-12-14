# Figures 96–105 | Slide and report text

All fields are simulations. Colors represent dimensionless values with white outside the solid on sections. Orthographic surface views expose voxel staircases. Grain colors distinguish identities. Only categorical surfaces use illumination. L is the enclosing cube edge. Cutaways remove material from the view after solving. Front and back refer to the viewing direction. Section x runs right and y up. This review contains 360 dpi PNGs and vector PDFs. Editable SVGs, arrays and the plotting scripts remain in the full archive. Numerical tables appear under data. The common renderer is src/cathode_transport/fields/visual.py. Figures 96–101 use scripts/art.py and 102–105 use scripts/more.py.

## 96 · From crystalline grains to lithium flow

**Slide** — Measured crystal frames can constrain a 3D transport scenario without determining the actual internal pathways.

**Report** — Panels a–c map grain identities, absolute c-axis projection onto the drive and local Dxx/D₀. The complementary contrasts in b and c follow the basal tensor, with slow c-axis transport. Panels d and e expose the normalized concentration gradient and heterogeneous vector magnitude. Panel f follows 97 instantaneous streamlines from regularly subsampled incoming faces. The volume contains 15 grains at 36³ and uses the G41 orientation draw from one NMC811 EBSD section. Saturation begins at 1.6 in e and f. L is conditionally 0.917 µm. The 3D geometry is stochastic. Streamlines show a bulk vector field and cannot track individual ions or transport along sheets.

**Source** — G41_X_fine.npz, Detailed_Geometries and 23S Site 5 frames. The field scale is a sensitivity scenario.

## 97 · Radial basal direction at fixed morphology

**Slide** — Radial alignment increased through-flow in five of six matched geometries.

**Report** — Panels a and b show the random and basal-axis-aligned fields of G00 on 36³, using the same seeds, external domain and boundary coefficients. Magnitudes saturate at 1.6. Panel c connects the six 12³ parent pairs. The orange response declined. The mean gain exceeds the median because G05 benefits much more than the others. The rotation changes both texture and boundary character. This is not evidence of universal radial optimization.

**Source** — G00_X_fine and G00_radial_fine, Simulation_Manifest and Matched_Contrasts. The paired count is six, independent of voxel count.

## 98 · Flux concentration and interface loss at a neck

**Slide** — A narrow connected region redirects flow and localizes interfacial losses.

**Report** — Panel a exposes the constriction in G35. Panel b shows log₁₀ of the cell sum of β times squared half-face current density divided by two, a normalized normal-contact loss per face area. The color floor is 10⁻⁶ including zero and the upper saturation is 10⁻¹. Panel c presents the first x–y layer above the midplane with projected vector arrows, sampled every second cell. Panels a and c saturate at magnitude 2. The loss does not include tangential dissipation or measure boundary energy. Neck width is particularly resolution sensitive.

**Source** — G35_X_fine.npz, jump_beta and face_flux. The field is an illustration of localization at a finite raster.

## 99 · Through-flow and exchange probe different roles of a slit

**Slide** — A slit obstructed the cap drive but exposed additional area to a lithium reservoir.

**Report** — Panels a and b compare central sections of the 36³ G00 steady fields using a common 0–1.6 scale. Panel c compares all six 12³ pairs. Panels d and e show 16³ volume cutaways at the end of the uptake half-cycle. Panel f follows volume-mean concentration through uptake and release. The dotted line marks reservoir reversal. The time pair uses a separate surface condition and a normalized Robin coefficient of 0.9. It represents one parent. The comparison does not assess fracture safety or cell cycling.

**Source** — G00_X_fine, G00_crack_fine, pulse_X, pulse_crack, Simulation_Manifest and Transient_Balance. The [animation](Animations/Surface_Pulse.gif) shows every second fine time step with no synthesized intermediate states.

## 100 · Local comparison of physical and learned fields

**Slide** — Conservative projection reduced vector error in the G05 example, with a comparable benefit for the numerical baseline.

**Report** — Panels a–c show the reference, residual transformer and projected residual at z/L = 0.542. Panels d–f show vector-error norms for direct, residual and projected residual predictions. Percentages are full-volume errors. Upper and lower limits are 1.5 and 0.6. Values above each limit saturate. The corrected field passes the discrete joint test here. Its normal currents differ from those given by the predicted potential. This case is one member of the unseen-parent split.

**Source** — G05_X and corresponding direct, residual and residual+project files. Model_Comparison_Table includes CG12 plus projection and CG24 plus projection controls.

## 101 · Resolution, port compression and prediction error

**Slide** — A small scalar error can coexist with a large spatial error.

**Report** — Panel a compares 12³ and 24³ calculations for 12 parents with fixed or regenerated geometry. Dotted lines are the 5% scalar and 10% vector diagnostics. Panel b plots the high-flux decile overlap on 14 parents for pooled, rank-4, rank-16 and exact lift. Horizontal offsets separate observations. Panel c shows equal-parent mean errors on five new parents and six unseen necks. Res. means residual and 24 denotes CG24. P adds a conservative projection. No approximate method has unconditional support.

**Source** — Resolution_Probe, Port_Recovery and Model_Group_Means. Follow-up refinement and paired intervals are in Focused_Refinement and Paired_Group_Bootstrap.

## 102 · Mechanism controls and experimental evidence

**Slide** — The five cathodes constrain different parts of the model. They cannot be ranked by these fields.

**Report** — Panels a–c use one matched G05 geometry, common β and τ and fast diffusivity scaled to one. The tensors specify basal contrast 8, b-channel contrast 32 and a cubic limit. These are mechanism scenarios, with color saturation at 1.5. Panels d–f show separately sourced LiCoO₂ tracer directions, two alternative fits to the same nine LiMn₂O₄ pellets, and the matched primary LNMO discharge scans. Temperature, composition and protocols differ. The two pellet fits are dependent. Operando voltage is a state marker, not diffusivity.

**Source** — G05_X, G05_channel, G05_cubic, Intrinsic_Parameter_Sources, Material_Specific_Physical_Parameter_Database, LNMO_Operando_State_Scan_Qualification and registry records S08, S12, S15.

## 103 · A measured phase mask is not a grain map

**Slide** — A local tomography crop can lose connectivity that is present in the larger electrode.

**Report** — Panels a and b show central 18³ active-phase masks of two loading-1 treatment states. The 2 µm bars use the recorded pitch. Only the calendered crop spans the three axes. Panel c illustrates an isotropic x-drive solution on that mask. The cutaway scale runs from 0 to 1.8. These crops are not registered to the same physical grains. The result does not establish a causal effect of calendering.

**Source** — CT_uncal_X and CT_cal_X from the archived NLR TIFFs. The complete-volume connectivity checks are in NMC532_Tomography_Active_Phase_Controls.

## 104 · Ensemble spread and spatial calibration

**Slide** — Three fits can agree with each other while missing the reference field.

**Report** — Panel a maps the norm of componentwise sample standard deviations across three residual fits. Panel b maps vector-error magnitude on the same G35 section. Both saturate at 0.14. Panel c gives per-case cell coverage for a radius of twice the spread and a validation-scaled radius. Horizontal offsets separate cases. EBSD cases share one experimental source. High post-calibration coverage comes from inflating a small spread, without an independent coverage guarantee.

**Source** — G35_X, G35_X_residual and Spatial_Uncertainty. The spatial unit remains nested in its parent.

## 105 · Instantaneous lithium flux in three dimensions

**Slide** — Local directions and magnitudes vary within a globally x-driven solid.

**Report** — Panel a exposes the interior of G41 using an alternate cut. Panel b projects 3D vectors onto the camera plane at five-cell stride. The projected arrow scale is 0.1 L per flux unit before foreshortening. Panel c integrates the face-normal extension inside each cell for every fifth incoming x-face. All 97 traces reached the outlet in this example. Colors use a common upper limit of 1.6. Streamline density follows seeding, not particle density or transport probability.

**Source** — G41_X_fine and VTK/G41_Streamlines.vtk. Use the VTK active mask before inspecting volume fields. A stationary streamline cannot predict an ion trajectory during lithiation.
