# Figure guide | simulated and measured transport
The one-line takeaway under each title doubles as a presentation caption. The longer caption identifies each panel and its interpretation. Each figure has a separate PDF, editable SVG and 400 dpi PNG.

[Contact sheet](../figures/Contact_sheet.pdf) · [Typeset review](Decision_and_figures.pdf) · [Experimental attribution and limitations](Methods_and_evidence.md)

## 1. What does voltage leave unresolved?

**On the same test cell, the GP ties interpolation on charge and trails ridge on discharge. A separate study shows a particle-class contrast.**

a, Errors for the raw-trained models use 35 charge and 31 discharge pulses from a single previously seen Chien cell. b, A retrospective reconstruction of Raju Fig. 3c compares single-crystal and polycrystalline electrodes at 25% porosity. Points use nearby lithium-removal fractions within each branch. Whiskers sum two symbol-reading allowances. Three of four intervals exclude zero. Matching lithium fraction does not ensure equal relaxed potential. The two studies cannot support a common absolute regression.

Chien et al.  ·  10.1038/s41467-023-37989-6     /     Raju et al.  ·  10.1149/1945-7111/ad6378

[PDF](../figures/01_Cell_and_class.pdf) · [SVG](../figures/01_Cell_and_class.svg) · [PNG](../figures/01_Cell_and_class.png) · [Plot code](../scripts/figs.py)

Sources include [experimental_scores](../data/experimental_scores.csv), [Raju_contrasts](../data/Raju_contrasts.csv), [Raju_marker_ledger](../data/Raju_marker_ledger.csv).

## 2. Does the outer region respond first?

**The frozen optical sign test failed. After a sign and axis audit, four of six branch delays remain larger than one frame across region choices.**

a, Measured normalized reflectance at 2C across ten depths in a single NMC811 agglomerate. b, Outer and central planes define regional zero crossings. c, The measured contrast is shown with a uniform control and an isotropic slab proxy after the sign audit. Intensity and simulation have different normalizations. d, Bars span four region choices. Shading marks delays smaller than one time sample in either direction. The same object supplies all three rates. Branch labels assume reversal at mid-cycle.

Pandya et al.  ·  10.1038/s41565-023-01466-4     /     Cambridge data  ·  10.17863/CAM.96940, Fig. 4a

[PDF](../figures/02_Depth_response.pdf) · [SVG](../figures/02_Depth_response.svg) · [PNG](../figures/02_Depth_response.png) · [Plot code](../scripts/figs.py)

Sources include [profile_ai](../data/profile_ai.csv), [retrospective_depth](../data/retrospective_depth.csv), [optical_summary](../data/optical_summary.csv), [predicted_delay](../data/predicted_delay.csv), [observed_delay](../data/observed_delay.csv), [optical_axes](../data/optical_axes.csv).

## 3. When is the startup map reliable?

**The first 32³ field fails the vector test even though the total uptake is close. The 64³ to 128³ comparison clears the field and regional tests.**

a, An analytical oblique-diffusion solution at t* = 0.00125 isolates time-step sensitivity. b, R06 U12 startup at 32³ and step 0.00125 is compared with a corrected 64³ calculation at step 0.0003125. c, Matched mesh changes at step 0.0003125 and separate time halvings at fixed grid show where each field meets the 10% limit. d, Integrated uptake relative to the same 64³ reference differs by less than 2%. Original runs violate bounds and are diagnostic controls only.

Numerical controls  ·  exact half-space solution and R06 U12  ·  relative L² uses conservatively averaged vector components

[PDF](../figures/03_Startup_flux.pdf) · [SVG](../figures/03_Startup_flux.svg) · [PNG](../figures/03_Startup_flux.png) · [Plot code](../scripts/figs.py)

Sources include [early_comparison](../data/early_comparison.csv), [oblique_control](../data/oblique_control.csv), [startup_resolution](../data/startup_resolution.csv), [large_startup](../data/large_startup.csv).

## 4. How does an open slot redistribute flux?

**At half uptake the accessible slot admits flux deep inside the particle. Equal mean filling is reached earlier in both accessible geometries.**

a–b, Sealed and accessible surfaces on the same 4 µm axial realization. c–d, The paired 8 µm realization has a fresh grain network. Top, cutaway views of simulated cell-centered flux. Bottom, the mid-x section shows the full vector norm in color and unit arrows for the in-plane direction above 0.028. The common nonlinear color scale spans 0–2.5. Flux is normalized by the diffusivity and concentration scales divided by box length. These fields cannot be read as measured currents.

S01 simulated fields  ·  125 nm grid  ·  50% average filling  ·  coordinates in µm  ·  color power 0.58

[PDF](../figures/04_3D_flux.pdf) · [SVG](../figures/04_3D_flux.svg) · [PNG](../figures/04_3D_flux.png) · [Plot code](../scripts/vol.py)

Sources include [field_recovery](../data/field_recovery.csv), [all_access_checks](../data/all_access_checks.csv), [resolution_values](../data/resolution_values.csv).

## 5. Does one orientation win throughout?

**At reference resistance, U12 has lower spread in 23 of 24 reserved blocks at 80% filling. Earlier stages require their own comparisons.**

a, Conductance of V9430 minus V9548. b–d, Spread of V9548 minus U12 at the discrete peak and 20% and 80% filling. A positive gap favors V9430 in a and U12 in b–d. Points show individual orientation blocks, offset horizontally. Bars show summed absolute mesh and time movements of both members. Counts give positive, negative and unresolved comparisons. These are numerical screening margins. Resistance levels reuse the same draws. The supplementary 64³ rerun is tabulated separately.

Primary screen  ·  O09–O32  ·  exact masks and paired perturbations  ·  three resistance scenarios

[PDF](../figures/05_Resistance_and_rank.pdf) · [SVG](../figures/05_Resistance_and_rank.svg) · [PNG](../figures/05_Resistance_and_rank.png) · [Plot code](../scripts/figs.py)

Sources include [margins](../data/margins.csv), [orientation_counts](../data/orientation_counts.csv), [second_margins](../data/second_margins.csv), [robust_across_beta](../data/robust_across_beta.csv).

## 6. Particle size changes the uptake clock

**Opening the slot cuts average time to 80% uptake by 17.3%, 20.2% and 23.5% at 4, 8 and 16 µm. The length-scaled time still grows.**

a, Normalized time to 80% mean filling. b, Multiplication by squared length restores the physical size factor. Absolute seconds require a calibrated bulk diffusivity. Means and sample standard deviations use three synthetic networks per family and size. c–d, Each point gives the accessible-minus-sealed change relative to sealed for a matched network. Short lines give family means. Opening a slot changes area and distance to an exchanging surface. The slot width scales with the box.

S01–S03  ·  axial, radial and equiaxed networks  ·  125 nm screening pitch  ·  changes relative to sealed exchange

[PDF](../figures/06_Size_and_access.pdf) · [SVG](../figures/06_Size_and_access.svg) · [PNG](../figures/06_Size_and_access.png) · [Plot code](../scripts/figs.py)

Sources include [clock](../data/clock.csv), [exchange](../data/exchange.csv), [access_decision](../data/access_decision.csv), [family_statistics](../data/family_statistics.csv).

## 7. Can ML predict a mesh correction?

**On reserved blocks ridge reduces conductance MAE from 0.00875 to 0.00034 and peak-spread MAE from 0.000440 to 0.000052.**

a, Conductance error. b, Peak-spread error. Each line connects the same reserved orientation block across coarse physics, ridge and a Gaussian process. Each circle averages absolute errors over eligible designs and resistance settings within one block. Bars and numbers give the block mean in the displayed units. Models trained on O01–O08 predict the next-grid simulation. The comparison measures solver approximation. It cannot establish accuracy on independent measured particles or the value of selecting a simulation.

Sealed O09–O32 estimates  ·  16³ to 32³  ·  paired block uncertainty and acquisition costs in the data tables

[PDF](../figures/07_Held_out_ML.pdf) · [SVG](../figures/07_Held_out_ML.svg) · [PNG](../figures/07_Held_out_ML.png) · [Plot code](../scripts/figs.py)

Sources include [hold_forecasts](../data/hold_forecasts.csv), [predictions_scored](../data/predictions_scored.csv), [prediction_scores](../data/prediction_scores.csv), [active_cost](../data/active_cost.csv).

## 8. What would identify normal resistance?

**Spatial information helps separate parameters. Even the joint synthetic measurements leave the local resistance interval open.**

a, Sensitivity after removing nuisance directions. Add depth profiles, wall jumps, a separate current measurement, then bulk and surface constraints to the inventory observations. Circles use the base assumed noise and squares use threefold noise. b, Local profile changes for the base noise under three measurement sets. The dotted line marks the one-parameter reference. Fits remain below it over the displayed log range. Large nuisance shifts can also violate local linearity. No experimental interval was fitted.

V9548 local sensitivity study  ·  synthetic observables  ·  32³ grid  ·  nuisance parameters include the physical clock

[PDF](../figures/08_Resistance_information.pdf) · [SVG](../figures/08_Resistance_information.svg) · [PNG](../figures/08_Resistance_information.png) · [Plot code](../scripts/figs.py)

Sources include [profile_summary](../data/profile_summary.csv), [joint_profile](../data/joint_profile.csv), [sensitivity_physical](../data/sensitivity_physical.csv).

## 9. Resistance can reverse the conductance rank

**Five of 24 reserved blocks switch from V9548 at low resistance to V9430 at high resistance on the 64³ check.**

a, Each vertical line links the same orientation draw across three resistance settings. Both axes show V9430 minus V9548. The horizontal coordinate is the difference in volume-averaged axial bulk projection. b, The five blocks whose low and high endpoints clear the numerical margin with opposite signs. Error bars show the sum of absolute mesh movements. The middle level can be unresolved. These are dimensionless model scenarios, with no fitted physical resistance.

Supplementary 32³ to 64³ check  ·  24 reserved orientation blocks  ·  same masks and weights as the primary screen

[PDF](../figures/09_Paired_reversals.pdf) · [SVG](../figures/09_Paired_reversals.svg) · [PNG](../figures/09_Paired_reversals.png) · [Plot code](../scripts/reversal.py)

Sources include [second_margins](../data/second_margins.csv), [texture_effects](../data/texture_effects.csv), [second_counts](../data/second_counts.csv), [resolution_value](../data/resolution_value.csv).
