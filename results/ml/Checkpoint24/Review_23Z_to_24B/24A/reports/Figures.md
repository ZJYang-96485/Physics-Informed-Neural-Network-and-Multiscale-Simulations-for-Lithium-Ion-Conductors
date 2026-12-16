# Figure guide

Read in atlas order. Each plate has an individual PDF, text-editable SVG, 320 dpi PNG and a local 600 dpi TIFF. Raster microstructure fields remain pixel data. All plots are original. A numbered title below links to the individual plate. The summary sentence is suitable for presentation. Each longer caption identifies the panels, axes and limits.

The generators are plates.py (local) and supplement.py (local). The evidence sources and reuse conditions are in [Scope and evidence](Scope_and_evidence.md). The 16∶9 layout is produced by atlas.py (local).

## [12 · What does the evidence actually constrain?](../figures/12_Evidence.pdf)

**2 tests** of experimental components.

Facet area informs fitted resistance. Electrode reflectance tests a relaxation shape. Neither experiment measures through-particle transport in the modeled geometry.

Panel a places each experimental observation at its measurement scale. Panel b maps dimensionless flux on S1 at equal inventory. Panels c and d separate the completed numerical feedback experiment from the measurement required for physical validation.

The missing observation is a registered, time-resolved lithium map paired with measured wetting and current on the same particle.

[Evidence](../results/Evidence.csv) · [Mechanism_transfer](../results/Mechanism_transfer.csv) · [frame_meta](../results/frame_meta.csv) · display.npz (local)

## [02 · Facet composition helped on three additional particles](../figures/02_Facet_resistance.pdf)

**0.090 dex** error in fitted resistance.

On particles VII–IX, adding facet fractions reduced the area baseline error from 0.161 to 0.090 dex. Particle VII gained only 0.003 dex.

Panel a groups independently reconstructed facet areas by source family. Shading marks the evaluation particles. Panel b compares fitted and predicted total resistance in MΩ. Panel c gives log₁₀(predicted / fitted) for every particle. Panel d shows change in MAE with alternate areas or input perturbations. Segments show the 2.5–97.5% stress quantiles across 2,000 draws, without population inference. Source measurements from Li et al., main Fig. 2 and Supplementary Figs. 3–5 and Table 2.

All three particles exceed the training area range. The spectra were fitted in the source study. This comparison cannot calibrate a slot.

facet_sources (local) · facet_map (local) · facet_train (local) · facet_inputs (local) · facet_labels (local) · [EIS](../results/EIS.csv) · [facet_sensitivity](../results/facet_sensitivity.csv)

## [03 · The slow-rate model missed a reversal at 1C](../figures/03_Optical_relaxation.pdf)

**−0.14** observed late drift in file units.

The signal rose over the first hour at both rates. At 1C it then declined. The slow-rate diffusion model predicted a further rise of 0.24.

Panels a and b show changes from the first post-interruption sample. Vertical ranges differ to expose the high-rate overprediction. The broken zero line is persistence. Panels c and d isolate the late response and compare the sign of the simulated and recorded changes. Sample windows run from one to five hours. Original analysis of the 500.038 nm channel from Pujari et al., Fig. 5 data, CC BY-NC 4.0. No optical-to-lithium calibration was applied.

Electrical and optical calendars disagree by about 51 hours. This is an elapsed-time sensitivity on one sequence. The cause of the reversal remains open.

[drive](../results/drive.csv) · clock_evidence.json (local) · rest_curves (local) · [optical_replay](../results/optical_replay.csv) · [optical_diagnostics](../results/optical_diagnostics.csv)

## [01 · The same oriented grains support three different cuts](../figures/01_Orientation.pdf)

**96.75%** solid retained by the narrow slot.

The opening exposes internal walls while reducing the amount of active material. All three cuts share the parent partition and grain tensors.

Panels a–c show orthographic cutaways through the matched 4 µm S1 solid at the same angle. Grain colors are categorical. Panels d–f show the slow tensor axis on the y–z plane at x = 2.0625 µm. White is outside the active solid. Reported capacity ratios assume uniform usable concentration. The historical narrow cut has a half-master-cell center offset. Centered rerasterizations test this explicitly.

These are constructed axial networks with discrete slow axes. The colors encode geometry and orientation, without assigning measured crystallographic kinetics.

legacy (local) · [remesh](../results/remesh.csv) · [geometry_check](../results/geometry_check.csv) · [frame_meta](../results/frame_meta.csv) · display.npz (local)

## [08 · Coarse physics plus ridge predicted the fine-grid rate](../figures/08_Transfer.pdf)

**0.000358** MAE in dimensionless G*.

Ridge reduced the coarse MAE from 0.00455 on 54 unique transport cases from six new networks. It improved all six parent means.

Panel a tests axial conductance on the initial locked forecasts. Panel b shows errors by held parent on a log scale. Panel c compares peak-spread errors after omitting 16 µm training, retaining matched training counts or using all allowed training rows. The dashed line marks coarse parity. Panel d gives per-parent coverage of nominal 90% latent GP intervals on G*, equal-inventory time, peak SD and late SD. Wetting repeats contribute no extra cap observations.

Both errors refer to a numerical reference. The median refinement movement was 0.00394. GP intervals undercovered transient targets.

[verified_predictions](../results/verified_predictions.csv) · [prospective_scores](../results/prospective_scores.csv) · [prospective_groups](../results/prospective_groups.csv) · [transfer_scores](../results/transfer_scores.csv) · [sim_uncertainty](../results/sim_uncertainty.csv)

## [04 · Equal lithium inventory reverses the slot ranking](../figures/04_Equal_inventory.pdf)

**5.34%** longer for wide versus narrow.

The wide slot reaches 80% of its own capacity first. The narrow slot reaches 80% of intact capacity first in all nine original settings.

Panels a and b use S1 at β = 0.06. The line marks the event and each symbol marks the interpolated crossing. Panel c shows matched results across three parents and three resistance settings, with bars for the sum of mesh and time movements. Panel d contrasts sealed and open slots with intact. Positive saving means earlier transfer. Sealed controls isolate the cost of removal.

The particles share a fixed bath. Under imposed current, elapsed time at fixed transferred charge would follow from charge balance.

history (local) · [Transport_targets](../results/Transport_targets.csv) · [events](../results/events.csv) · [contrasts](../results/contrasts.csv) · [all_pairs](../results/all_pairs.csv)

## [13 · A common clock and common inventory answer different questions](../figures/13_Events.pdf)

**0.4703** narrow-slot inventory at t* = 0.10.

Both open designs have transferred nearly the same amount at the common time. More lithium has entered each than the intact reference. The event times then diverge.

Columns show intact, narrow and wide S1 cuts with one camera. Rows compare a common time and three equal amounts. Numbers under the cuts identify the complementary variable. Magnitude uses all three components. Labels use normalized time and fraction of intact lithium inventory. Signed vectors remain available in the viewer.

The shared flux scale spans all twelve views. The late events look darker because the driving gradients have weakened.

[frame_meta](../results/frame_meta.csv) · display.npz (local) · [vectors](../results/vectors.csv) · [primary_fields](../results/primary_fields.csv)

## [05 · New internal surfaces redirect lithium flux](../figures/05_Flux.pdf)

**0.2712** scaled time for the narrow slot.

Compare the particle at equal inventory. The slot introduces flux at the new liquid interface and shifts the concentration gradients around the tip.

Panels a–c map the magnitude of the full cell-centered vector on matched orthographic cuts. A shared scale and camera expose the slot. Panels d–f map concentration and project the transverse flux at x = 2.0625 µm with a common arrow scale. Every panel uses S1 at β = 0.06 and Q = 0.8 of intact capacity, with design-specific event times. Blank space is outside solid. The viewer includes common-time and earlier events.

Only the in-plane components appear as arrows. The axial component can have either sign during insertion and is available in the section comparison.

display.npz (local) · [frame_meta](../results/frame_meta.csv) · [vectors](../results/vectors.csv) · [primary_fields](../results/primary_fields.csv)

## [06 · The strongest redistribution lies near the cut](../figures/06_Redistribution.pdf)

**0.80** common intact inventory fraction.

The wet walls raise the local concentration. A reduction in flux magnitude in one region can accompany a local increase close to the slot tip.

Panels a–c subtract intact from narrow. Panels d–f subtract intact from wide. Columns show signed changes in concentration, flux magnitude and axial flux on the same y–z plane. The middle column is a difference of norms. Each column uses a symmetric range centered on zero, shared across rows. Values are restricted to the intersection of active cells.

Gray pixels have no matched active material. They do not encode zero flux. The comparison uses different elapsed times.

display.npz (local) · [frame_meta](../results/frame_meta.csv) · [primary_fields](../results/primary_fields.csv)

## [07 · A wet wall helps only if exchange is strong enough](../figures/07_Access.pdf)

**5.55%** slower with a weak wide slot.

With full coverage at quarter strength, the wide opening loses to intact in all nine comparisons. The narrow opening remains unresolved.

Panels a and b compare fully wet slots at β = 0.06. Small horizontal offsets separate seeds. Bars convert the combined absolute numerical movement to percent of intact time. Hollow marks include sign changes. Panels c and d average mouth-band or full-wall savings across nine matched settings. Counts give resolved signs in either direction. Labels use nominal area. Exact face areas and exchange integrals are in the access tables.

The values are sampled scenarios. No measured wetting threshold or continuous switching curve follows from them.

[switch](../results/switch.csv) · [access](../results/access.csv) · [position](../results/position.csv) · [patch_pairs](../results/patch_pairs.csv) · [supply](../results/supply.csv) · [access_requirements](../results/access_requirements.csv)

## [14 · Where exchange occurs can change the result](../figures/14_Sensitivity.pdf)

**10 of 18** quarter bands resolved as slower.

At equal integrated exchange, concentrating activity near the mouth delayed transfer in ten settings. The remaining eight were unresolved. A deeper strip beat a mouth band in four settings.

Panels a and b compare quarter mouth versus full wall and half-area strip versus half-area band. Bars are combined movements relative to each control time. Panel c shows the first ten spatial vector comparisons. The red line marks the 10% threshold. Black is intact, teal is narrow and orange is wide. Panel d subtracts each open spread from intact at peak, own 80% and equal 80% inventory.

The pattern tests are conditional on the discretized geometry. The wall layouts are hypothetical. Spread at equal own filling can change sign.

[position](../results/position.csv) · [spread_check](../results/spread_check.csv) · [frame_tests](../results/frame_tests.csv) · [patch_pairs](../results/patch_pairs.csv)

## [09 · The acquisition round did not improve the choice](../figures/09_Selection.pdf)

**12 cases** added to the GP fit.

The GP bought six complete width pairs. On six untouched parents the time MAE changed from 0.000425 to 0.000426. Three improved and three worsened.

Panel a replaces the common initial GP estimates only where a policy has paid for both widths. Worker time includes the reference and time control. Panel b subtracts updated from initial time MAE by held parent. Panel c groups S4–S9 in threes ordered by increasing β. The nominal best must separate from both alternatives. The panel preserves the initial numerical resolution for scoring, independent of later sensitivity runs.

The coarse screen also identified every nominal winner. Small gaps often failed the numerical decision rule. This result gives no acquisition advantage.

[selection](../results/selection.csv) · [policy](../results/policy.csv) · [round_scores](../results/round_scores.csv) · [prospective_groups](../results/prospective_groups.csv) · [prospective_ranking](../results/prospective_ranking.csv) · [sim_uncertainty](../results/sim_uncertainty.csv)

## [15 · Refinement separates a close partial-access decision](../figures/15_Resolution.pdf)

**2.38%** narrow-slot time saving.

At nominal resistance with a three-quarter mouth band at half exchange, the narrow slot was faster in all six refined tests. Wide was 4.26% slower than intact.

Panels a and b compare the original and refined time differences relative to intact. Each bar shows the summed movement of both designs as a percentage of the intact time. Hollow symbols are unresolved. Panel c gives grid and time settings. All six networks also have sealed twins on both levels.

These new calculations recheck solver resolution on fixed masks. They cannot resolve uncertainty in the physical wall pattern. The initial benchmark remains frozen.

[solver_sensitivity](../results/solver_sensitivity.csv) · [solver_sensitivity_fields](../results/solver_sensitivity_fields.csv) · [solver_pairs](../results/solver_pairs.csv)

## [11 · More open area does not erase the particle size penalty](../figures/11_Scale.pdf)

**19.8%** wide-slot time saving at 16 µm.

The 0.50 µm open slot saved more time relative to intact as size increased. Its absolute scaled time still grew from about 4.6 to 26.5 µm².

Panel a tracks conserved two-cap transfer in S1. Solid lines include the sheet and bulk terms. Dashed lines show the bulk term alone. Panel b uses matched dimensional coefficient products at the three sizes with fixed 0.50 µm width. Points show means and bars span three seeds. The lines guide the eye. Panel c compares the minimum common face area along x to the full footprint and the corresponding net normalized rates.

The larger particles use new size-specific partitions. No narrow-slot ranking was tested at 8 or 16 µm.

[sections](../results/sections.csv) · [Transport_targets](../results/Transport_targets.csv) · [transport_extensions](../results/transport_extensions.csv) · [length_fields](../results/length_fields.csv) · [large_fields](../results/large_fields.csv)

## [10 · The preferred design depends on the engineering priority](../figures/10_Choice.pdf)

**13.0%** narrow-slot time saving.

Choose intact for capacity and axial conductance. Choose the narrow slot for speed when wall activity is confirmed. Choose wide for smaller spread at equal inventory.

Panel a shows time savings against retained axial conductance. Panel b compares late spatial SD to capacity retention. Gray lines link the three designs within one setting. Filled markers are means. Panel c gives the required reference diffusivity for each event, with short segments spanning numerical refinements and thin center lines spanning fine means by setting. All three candidates have distinct benefits. Sealed twins remain scientific controls.

The 900 s conversion moves the kinetic coefficients together. A candidate-specific required diffusivity cannot validate the full cell.

[Transport_targets](../results/Transport_targets.csv) · [joint_refinements](../results/joint_refinements.csv) · [front](../results/front.csv) · [cap_penalty](../results/cap_penalty.csv) · [spread_check](../results/spread_check.csv)
