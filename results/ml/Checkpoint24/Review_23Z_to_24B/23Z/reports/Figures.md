# Figure guide and attribution

Figures show simulations except for the historical observations and evidence audit in Figure 8. All plotted claims are conditional on the recorded masks, coefficients and acceptance tests. Absolute units for normalized fields are defined in [the field dictionary](Fields.md). Each figure has PDF, SVG and PNG versions in this review.

The public viewer uses newly rendered sections from the archived 23Z fields. The supplied 23Y kit provided the starting projection, style, viewer and movie code. These 23Z plots are new renders of verification tables and calculated fields. Earlier measurement control values are recalculated from cited numerical archives. No published image is embedded. Retain the original creator and DOI credit from [the source register](../data/experimental_ledger.csv) and [the measurement report](Measurement.md). The kit has no separately verified grant for public redistribution. Review its rights, the journal’s final font and RGB/CMYK rules and single- or double-column dimensions before submission.

Orthographic camera points toward the viewer along normalized (−0.82, 0.42, 0.51). The cutaway retains x ≥ L/2. Unit x points away from the reader. The original voxel faces are rasterized without scalar smoothing. White excludes voids. A sector color identifies a local grain only within a given box. Exact panel tables are in data/panels. The plots use scripts/plates.py. Source arrays and camera, normalizations, masks and publication file hashes are indexed in data/Figure_Provenance.json.

## [Figure 1. A fixed opening removes less material in a larger particle](../figures/01_Grain_architecture.pdf)

**Report caption**  
One 0.50 µm slot intersects progressively more grains as box length increases. The axial examples contain 9, 79 and 622 connected grain pieces. The size comparison holds nominal grain density and width fixed. a–c show orthographic cutaways at 4, 8 and 16 µm. Color identifies a nucleus, with facet shading for relief only. d–f show the slow principal axis through each matched section. White lines separate grain labels. The bracket marks the slot, and the area under each section counts potential exchange faces. Solid fraction uses box volume, whereas lost volume is relative to the intact solid. The geometry and slow axes are simulated. Realized grain sizes and cross-sections vary between particle networks.

**Presentation caption**  
A fixed opening removes less material in a larger particle. 6.5% to 1.6% solid volume lost.

**Main takeaway**  
One 0.50 µm slot intersects progressively more grains as box length increases. The axial examples contain 9, 79 and 622 connected grain pieces. The size comparison holds nominal grain density and width fixed.

**Alt text**  
Three cutaways and central sections show a thinner relative slot and more grain contacts as length increases.

**Source and scale**  
01.csv, data/inputs/S1_{4,8,16}_A050.npz. Section through first retained x voxel. Categorical x/y/z axes. Grain color has no scalar meaning.

## [Figure 2. Opening the slot redirects lithium toward the interior](../figures/02_Lithium_redirection.pdf)

**Report caption**  
At the same mean filling, the open slot admits lithium at internal walls. Higher local flux near the slot tip coincides with lower flux in some parts of the outer shell. a,b show the cell-vector magnitude on orthographic half-volumes at 50% mean fill. c shows the difference of magnitudes. d shows the difference of signed out-of-plane components, positive along +x. Both differences are accessible minus sealed. Directly reconstructed face currents are checked in faces.csv. Positive changes can coexist with lower flux elsewhere. The two volumes have identical solid voxels. They reach 50% at different times. These arrows and vectors describe a modeled field, not tracked ions.

**Presentation caption**  
Opening the slot redirects lithium toward the interior. 18.4% less time to half fill.

**Main takeaway**  
At the same mean filling, the open slot admits lithium at internal walls. Higher local flux near the slot tip coincides with lower flux in some parts of the outer shell.

**Alt text**  
The slot tip brightens after access is enabled, with a signed reduction across parts of the exterior.

**Source and scale**  
02.csv and fields/S1_4_A050_{sealed,connected}_fill50.npz. Linear inferno 0–1 and diverging −1 to +1. Central cut x = 2.0625 µm.

## [Figure 3. Compare at a common filling and at a common time](../figures/03_Matched_filling.pdf)

**Report caption**  
In this axial network, slot access lowers the peak concentration spread and shortens the time to 80%. The mean filling and spread histories follow the same elapsed clock. a–c and d–f compare sealed and accessible x sections at 20%, 50% and 80% mean fill. The background gives Li fraction. In-plane arrows use a common linear scale. g shows mean filling at common times. h shows population SD, with markers at the largest sampled common-clock values. The full step maxima used for design decisions are in all_quality.csv. This is one simulated pair. Changes in late spread have both signs across the complete experiment. Flux arrows omit the x component.

**Presentation caption**  
Compare at a common filling and at a common time. 0.236 vs 0.291 normalized time to 80%.

**Main takeaway**  
In this axial network, slot access lowers the peak concentration spread and shortens the time to 80%. The mean filling and spread histories follow the same elapsed clock.

**Alt text**  
At a matched elapsed time the accessible network fills faster. The concentration spread passes through a maximum in each network.

**Source and scale**  
03.csv, data/slices_*.npz and all six S1 field events. Viridis 0–1. The arrow key is one unit of normalized flux. Section x = 2.0625 µm, y upward and z rightward.

## [Figure 4. A similar area distribution can hide large local changes](../figures/04_Contact_currents.pdf)

**Report caption**  
At 50% filling the median absolute change in normal flux magnitude is 0.030. One tenth of the interface area changes by at least 0.122. Wall exchange redistributes current among contacts. a,b show actual contact squares, without external facets, viewed at the same angle. c is the area fraction at or below a normal current density. d measures half the absolute sum over tangential links incident on each face. Curves are block 1, with pointwise quantile ranges over the three blocks. e compares matched signed wall jumps to the identity line. The face count is not a specimen count. The resistance law is prescribed. Reconstructing its jump and through-current checks the discrete equations and supplies no independent calibration.

**Presentation caption**  
A similar area distribution can hide large local changes. 4,212 matched boundary faces.

**Main takeaway**  
At 50% filling the median absolute change in normal flux magnitude is 0.030. One tenth of the interface area changes by at least 0.122. Wall exchange redistributes current among contacts.

**Alt text**  
Both normal-current distributions mostly overlap, but some individual contact jumps shift well away from the diagonal.

**Source and scale**  
04.csv and 04_area_range.csv, all three S*_4_A050 paired midpoint files. Normal density 0–0.75, linear inferno. Integrated sheet currents and wall jumps have distinct units.

## [Figure 5. Access speeds uptake more consistently than it improves uniformity](../figures/05_Access_and_width.pdf)

**Report caption**  
At 0.50 µm fixed width, the mean savings rise from 19.4% to 20.3% to 23.0%. At 80% filling, 27 pairs improve uniformity, 12 get worse and six remain unresolved. a is 100(1 − open/sealed) for time. b,c are 100(open/sealed − 1) for peak and late SD. Dots cluster by block from left to right within each box/slot category. d tests the scaled width against the fixed width at 4 and 16 µm. Bars show the sum of both numerical allowances relative to the fixed-width response. Hollow markers fail sign or movement criteria. The 8 µm point is unique. The 45 pairs share 27 parent networks in three blocks. The 16 µm width contrast does not clear the numerical movement in any access state.

**Presentation caption**  
Access speeds uptake more consistently than it improves uniformity. 45 of 45 time reductions resolved.

**Main takeaway**  
At 0.50 µm fixed width, the mean savings rise from 19.4% to 20.3% to 23.0%. At 80% filling, 27 pairs improve uniformity, 12 get worse and six remain unresolved.

**Alt text**  
Time savings are positive in every pair, while changes in late spread cross zero. Many width comparisons remain unresolved.

**Source and scale**  
05_effect.csv and 05_width.csv from all_pairs.csv. Primary 250/125 nm and independent timestep comparisons. All percentages use a common within-parent denominator.

## [Figure 6. The preferred architecture depends on the transport objective](../figures/06_Design_tradeoffs.pdf)

**Report caption**  
At the 0.50 µm width the axial family favors directional through-flow. Cutting the opening reduces both solid volume and conductance. Faster uptake and lower concentration spread are separate criteria. a compares mean two-cap conductance and full three-block ranges at 4 µm. b plots time to 80% versus cap conductance for intact and accessible particles, with blockwise speed–conductance envelopes. c separates peak from late spread for the same cases. d gives retained solid relative to each intact parent across lengths. The numerical frontier additionally accounts for peak, late spread and retention. The lines describe simulated choices under controlled coefficients. Manufacturability, crack stability, side reactions and wetting have not been qualified.

**Presentation caption**  
The preferred architecture depends on the transport objective. 93.5% solid retained at 4 µm.

**Main takeaway**  
At the 0.50 µm width the axial family favors directional through-flow. Cutting the opening reduces both solid volume and conductance. Faster uptake and lower concentration spread are separate criteria.

**Alt text**  
Axial structures carry greater through-current. Increasing slot width lowers solid retention and trades conductance for access.

**Source and scale**  
06_scores.csv, 06_beta.csv, design_cases.csv and frontier.csv. Cap loads have no bath exchange, so one cap solution applies to both wetting states.

## [Figure 7. A correction trained across sizes transfers to new simulated networks](../figures/07_Simulator_transfer.pdf)

**Report caption**  
Coarse conductance MAE is 0.00613. The ridge correction reduces this error on both held blocks. Removing a family from training weakens the correction, even at the same training count. a compares 48 held predictions with independently refined conductance. b plots signed residuals for the two blocks. c divides omitted-class ridge MAE by its equal-count control for each block and task. d reports nominal latent GP coverage without test-set recalibration. Time means scaled time to 80%. All errors are computed on common qualified support. Only two new seed blocks are held out. GP coverage is a diagnostic on repeated simulated responses. No measured particle was used in this comparison.

**Presentation caption**  
A correction trained across sizes transfers to new simulated networks. 0.000269 held ridge MAE for G*.

**Main takeaway**  
Coarse conductance MAE is 0.00613. The ridge correction reduces this error on both held blocks. Removing a family from training weakens the correction, even at the same training count.

**Alt text**  
Conductance points lie close to parity, with larger residuals for some small particles. Most omitted-class error ratios exceed one.

**Source and scale**  
07_predictions.csv, 07_scores.csv, held_errors.csv, locks/predictions.json and scripts/learn.py. B2 and B3 share neither training parents nor reference outcomes with B1.

## [Figure 8. The experiments still lack a registered transport target](../figures/08_Experimental_support.pdf)

**Report caption**  
On one seen cell, the charge GP and interpolation both give about 0.121 dex MAE. On discharge, ridge performs better. Diffraction and electrochemistry alone cannot validate a voxel-scale lithium field. a,b compare the seen Chien Cell 2 charge and discharge measurements, interpolation and GP with nominal 90% bands. c shows the revised optical core delay and regional sensitivity range in native frames. Hollow marks lack stable ordering by at least one frame. d asks which information is present for the same identified object or study. A drive record means recorded electrochemistry, not a local contact current. The original optical sign test failed. Four stable orderings under a revised sign and axes come from one agglomerate. The revision is exploratory.

**Presentation caption**  
The experiments still lack a registered transport target. 0 new linked test batches.

**Main takeaway**  
On one seen cell, the charge GP and interpolation both give about 0.121 dex MAE. On discharge, ridge performs better. Diffraction and electrochemistry alone cannot validate a voxel-scale lithium field.

**Alt text**  
The seen voltage trajectories are partially predicted, while none of the screened studies supplies all required particle-level variables.

**Source and scale**  
08_voltage.csv, 08_optical.csv, 08_availability.csv and experimental_ledger.csv. Chien and Pandya numerical data under CC BY 4.0. See Measurement.md for DOI links and primary exclusions.

## [Figure 9. The first flux field requires a finer grid](../figures/09_Field_reliability.pdf)

**Report caption**  
At the early common time, all 4 µm primary comparisons fail the vector mesh test. In the selected axial pair, 31.25 nm refinement brings spatial disagreement below 3% and passes the separate time and hotspot tests. a,b compare relative field errors for spatial and temporal changes. Points are responses, the black dash marks the median and vertical lines span the range. c shows the 4 µm S1 A050 early-time test. The 125 nm endpoint uses Δt* = 0.00125. The two finer checks use 0.000625 with separate time controls. d gives the primary local pass count over available loads by size and event. The early time is t* = 0.0025. The tighter startup check covers only this access pair. The original failed fields remain excluded. Qualification at an event cannot be extended to every clock time.

**Presentation caption**  
The first flux field requires a finer grid. 45 of 45 small-box startup maps excluded.

**Main takeaway**  
At the early common time, all 4 µm primary comparisons fail the vector mesh test. In the selected axial pair, 31.25 nm refinement brings spatial disagreement below 3% and passes the separate time and hotspot tests.

**Alt text**  
Vector mesh changes exceed 10% at startup in the smallest boxes. Finer controls reduce the discrepancy in the selected pair.

**Source and scale**  
09_gates.csv, 09_start.csv, all_quality.csv and startup.csv. Historical R06 exclusion remains in prior_startup.csv. The 10% L² gate is necessary but insufficient for local maps.

## [Figure 10. Training coverage matters more than an uncertain first choice](../figures/10_Model_feedback.pdf)

**Report caption**  
Ridge extrapolation gives higher peak error at 16 µm than the coarse solution. Adding the second block helps most final-block predictions. Coarse screening has the lowest mean observed time regret. a,b report model MAE divided by coarse MAE in each held block, with circles for B2 and triangles for B3. All uses full development support. Matched keeps the target class with the same row count as Omit. c compares the separately locked B3 update against the original forecast. d shows excess filling time over the numeric minimum under a shared reference time cap. Each first-round cap admitted one full family. The acquisition replay has six correlated block–size groups. Only one uncertainty-first miss clears both numerical allowances. The data cannot establish a general policy ranking.

**Presentation caption**  
Training coverage matters more than an uncertain first choice. 2.22× coarse peak error if 16 µm omitted.

**Main takeaway**  
Ridge extrapolation gives higher peak error at 16 µm than the coarse solution. Adding the second block helps most final-block predictions. Coarse screening has the lowest mean observed time regret.

**Alt text**  
Error rises above coarse physics when the largest size is omitted. The coarse-first screen usually finds a low-time family.

**Source and scale**  
10_L.csv, 10_family.csv, 10_update.csv and 10_acquisition.csv. See decision_cost.csv for movement-qualified misses and returned_overall.csv for the updated model.

## [Figure 11. Where a slot lands can reverse the uniformity result](../figures/11_Slot_placement.pdf)

**Report caption**  
Shifting a 0.25 µm slot by its own width reverses the direction of the late spread change in three networks. The time benefit remains under both offsets. All wall areas and solid fractions match. a–c show the B1 equiaxed section at x = 2.0625 µm. The percentage is the fraction of three-dimensional wall area where the local slow axis is normal to that face. d,e follow each network across offsets. The center uses the same uncut partition with an exactly centered 125 nm master and a 62.5 nm transport check. The offset endpoints use the primary 250/125 nm pair. Changes are open relative to sealed at each position. The centered control was added after the reversals appeared. The slow-axis fraction describes wall geometry. It cannot identify an experimental exchange rate.

**Presentation caption**  
Where a slot lands can reverse the uniformity result. 3 of 9 late-spread signs reversed.

**Main takeaway**  
Shifting a 0.25 µm slot by its own width reverses the direction of the late spread change in three networks. The time benefit remains under both offsets. All wall areas and solid fractions match.

**Alt text**  
Three matched cuts expose different grain surfaces. Savings remain positive but some late spread curves cross zero.

**Source and scale**  
11_contacts.csv and 11_placement.csv. Inputs listed in slot_contacts.csv. Axis colors follow Figure 1. Offset endpoints have identical master pitch.