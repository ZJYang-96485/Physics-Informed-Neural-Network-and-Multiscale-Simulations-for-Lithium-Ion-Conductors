# Figure guide

The atlas follows the research questions. Plate numbers identify the individual PDF, SVG, PNG and TIFF files. Each script path is relative to scripts/ and every data path to results/. Use platesB.py --final for all renderings. Original numerical data are in the run directory. Measured and digitized observables retain source-specific terms in Evidence.csv.

## 01 · Can a microstructure guide a design choice?

[PDF](../figures/01_Design_loop.pdf) · [SVG](../figures/01_Design_loop.svg) · [PNG](../figures/01_Design_loop.png)

**Report caption**  
The cutaways move from the intact P01 labels (a) to the local slow axis in a narrow opening (b) and extraction flux magnitude in a wide opening at Q = 0.80 (c). The arrow returns only development labels. Start from grain geometry and crystal axes. A coarse solve informs a prediction. Verify selected designs with separate finer simulations.

**Slide caption**  
2 + 4 — development + reserved parents.

**Interpretation and limits**  
Each rotated lattice, aperture and access variant stays with its parent. These are synthetic axial structures.

**Source data and processing**  
display.npz · frame_meta.csv · parents.py · showB.py · platesB.py

## 02 · One measured crystal shows broader lattice tilt

[PDF](../figures/02_Measured_lattice_tilt.pdf) · [SVG](../figures/02_Measured_lattice_tilt.svg) · [PNG](../figures/02_Measured_lattice_tilt.png)

**Report caption**  
Panel a shows a cell trace with first voltage crossings. Panel b tests mask erosion. Panels c and d center the two processed maps independently. Bars span ten detector pixels. No pixelwise subtraction or precise synchronization is assumed. Derived from Le Houx et al., 10.5281/zenodo.18348960, CC BY 4.0. The spread of rocking angle increased on the same layer from 3.6 to 3.9 V. The direction survives erosion of the largest connected foreground.

**Slide caption**  
0.024° → 0.056° — within-map 90% span.

**Interpretation and limits**  
Tilt does not determine lithium concentration. The contemporaneous current belongs to the cell.

**Source data and processing**  
map_main.csv · map_sensitivity.csv · DFXM_trace.csv · observations.py · masks_measured.py · platesB.py

## 03 · Facet information improves a within-study resistance estimate

[PDF](../figures/03_Impedance_residuals.pdf) · [SVG](../figures/03_Impedance_residuals.svg) · [PNG](../figures/03_Impedance_residuals.png)

**Report caption**  
Panel a gives signed log resistance residuals and the range under each one-particle training deletion. Panel b gives the resulting change in mean absolute error. Source measurements are from Li et al., 10.1038/s41467-025-65068-5, Fig. 2. The correction reduces mean absolute resistance error. Particles VIII and IX have high predictive leverage.

**Slide caption**  
0.090 dex — ridge MAE versus 0.161 for area.

**Interpretation and limits**  
The three comparisons come from a previously seen study. Training deletions do not quantify independent measurement uncertainty.

**Source data and processing**  
Li_predictions.csv · Li_deletion.csv · Li_sensitivity.csv · historyB.py · supportB.py · platesB.py

## 04 · What does the external cell actually establish?

[PDF](../figures/04_External_cell.pdf) · [SVG](../figures/04_External_cell.svg) · [PNG](../figures/04_External_cell.png)

**Report caption**  
Panel a shows a digitized charge increment. Panel b compares the reported endpoint, two readings and the separate shading marker. The dashed line is the team goal. Zhao et al., 10.1038/s41893-026-01871-2, Supplementary Figs. 38–39. Two independent curve readings give approximately 768 and 766 s under a 3.2 Ah interpretation. The published endpoint is below 900 s.

**Slide caption**  
762 s — reported time to 80% for one protocol.

**Interpretation and limits**  
Initial SOC and the independent usable-capacity basis are unresolved. The result applies to the external pouch cell.

**Source data and processing**  
Zhao.csv · Zhao_trace.csv · expt.py · platesB.py

## 05 · A correct limiting case can still leave a ranking open

[PDF](../figures/05_Verification.pdf) · [SVG](../figures/05_Verification.svg) · [PNG](../figures/05_Verification.png)

**Report caption**  
Panels a and b compare production solvers with the exact separable solution at the analytical removal time. Panels c and d show changes in intact minus wide arrival time across grid, independent time step and raster reconstruction. C and F denote the two time levels. The analytical cube tests the transport law. Both old wide-slot comparisons reverse sign after rebuilding the physical opening.

**Slide caption**  
0.29% — cube removal-time error at 64³.

**Interpretation and limits**  
The last two panels revisit insertion. A fine-grid positive value inside the movement allowance cannot settle a tie.

**Source data and processing**  
cube.csv · tie_runs.csv · tie_resolution.csv · truth.py · ties.py · checkB.py · platesB.py

## 06 · Insulated openings reduce axial throughput

[PDF](../figures/06_Axial_flux.pdf) · [SVG](../figures/06_Axial_flux.svg) · [PNG](../figures/06_Axial_flux.png)

**Report caption**  
Panels a–c show signed axial bulk flux on a shared physical slice at x = 2.03125 µm. Every opening is insulated. White areas lie outside active solid. The vertical axis is y, horizontal axis z and Jx is out of plane. The missing solid narrows the conducting cross-section. Faster exchange with a bath and higher end-to-end conductance are different objectives.

**Slide caption**  
0.774 → 0.714 — intact to wide G* on P03.

**Interpretation and limits**  
A cut through the bulk does not include every tangential sheet current. Conductance uses the total end current.

**Source data and processing**  
cap_plot.csv · cap_cuts.npz · sections.csv · paperdata.py · platesB.py

## 07 · Full contact preserves a narrow design window

[PDF](../figures/07_Speed_and_retention.pdf) · [SVG](../figures/07_Speed_and_retention.svg) · [PNG](../figures/07_Speed_and_retention.png)

**Report caption**  
Panels a and b plot conductance and active capacity relative to the same intact baseline against equal-inventory time. Points at identical capacity may overlap. Crosses mark the mean of the numerical allowances about the mean ratio. The full-depth narrow opening clears the illustrative speed and both retention floors on all four parents. The wide opening fails retention.

**Slide caption**  
13.11% — mean time saved by the 0.25 µm slot.

**Interpretation and limits**  
Shading is a design test. The two 95% floors and 10% saving are illustrative assumptions.

**Source data and processing**  
Transport_targets.csv · inverse_catalog.csv · trade.py · decision.py · platesB.py

## 08 · Equal inventory reveals the direction of lithium flow

[PDF](../figures/08_eq80_3D.pdf) · [SVG](../figures/08_eq80_3D.svg) · [PNG](../figures/08_eq80_3D.png)

**Report caption**  
Columns compare P01 intact, narrow and wide. Rows show signed Jx, Jy, Jz and vector magnitude. Bars have an inverse-hyperbolic-sine mapping with linear scale 0.125. Orientation and limits are fixed across plates 8–11. The openings create additional exchange surfaces and change the sign and magnitude of lateral currents. Each column reaches the same amount at a different time.

**Slide caption**  
Q = 0.80 — common intact inventory.

**Interpretation and limits**  
Interior surfaces are exposed by a virtual cut. The displayed field is a conservative volume average of accepted 128³ solutions.

**Source data and processing**  
display.npz · frame_meta.csv · showB.py · platesB.py

## 09 · Equal-inventory sections separate transverse flow from axial flow

[PDF](../figures/09_eq80_section.pdf) · [SVG](../figures/09_eq80_section.svg) · [PNG](../figures/09_eq80_section.png)

**Report caption**  
Same solution and rows as plate 8 on a central yz slice. Vertical is y, horizontal is z and Jx is perpendicular to the section. Positive x points into the page. The horizontal white segment spans 1 µm. Flow changes direction on opposite sides of the opening. The broad slot removes additional central material.

**Slide caption**  
31.25 nm — native voxel pitch.

**Interpretation and limits**  
The section excludes the sheet current. White indicates absent solid. A single plane cannot give total throughput.

**Source data and processing**  
cuts.npz · frame_meta.csv · showB.py · platesB.py

## 10 · A shared clock shows how the designs diverge

[PDF](../figures/10_sync_3D.pdf) · [SVG](../figures/10_sync_3D.svg) · [PNG](../figures/10_sync_3D.png)

**Report caption**  
The same signed vector components and magnitude as plate 8 now use one common clock. Numbers above the columns give inventory removed relative to intact. All three designs use the same bath drive. The two open particles have already removed more lithium than intact. Their early order differs from the final equal-inventory order.

**Slide caption**  
t* = 0.10 — one common time.

**Interpretation and limits**  
Normalized times require a compatible diffusivity scale. An earlier snapshot cannot certify the 80% endpoint.

**Source data and processing**  
display.npz · frame_meta.csv · showB.py · platesB.py

## 11 · The early field changes most near the new wall

[PDF](../figures/11_sync_section.pdf) · [SVG](../figures/11_sync_section.svg) · [PNG](../figures/11_sync_section.png)

**Report caption**  
The plot follows the row and column order of plate 9 at t* = 0.10. These central yz sections retain the native 31.25 nm resolution. White marks absent solid, and the segment spans 1 µm. The in-plane components turn toward the walls, while the axial component retains grain-scale contrasts. The native slice preserves finer detail.

**Slide caption**  
125 nm — block pitch of companion 3D view.

**Interpretation and limits**  
The displayed particle is P01. Differences in local vector magnitude alone do not determine integrated current.

**Source data and processing**  
cuts.npz · frame_meta.csv · showB.py · platesB.py

## 12 · Equal integrated exchange can have different locations

[PDF](../figures/12_Access.pdf) · [SVG](../figures/12_Access.svg) · [PNG](../figures/12_Access.png)

**Report caption**  
Panels a–d show full, weak, entrance and tip layouts at 0.25 µm. Panels e–h repeat the layouts at 0.50 µm. Horizontal position is x, vertical position y, viewed along z. The displayed product sums local relative rate times face area. Compare a slow entire wall with a fully active entrance or a connected path to the tip. Their integrated exchange strengths match within each width.

**Slide caption**  
¼ — relative integrated wall exchange.

**Interpretation and limits**  
Two opposing walls can project to the same point. Use all faces for physical area. These are prescribed masks.

**Source data and processing**  
mask_plot.csv · wall_ledger.csv · wetB.py · paperdata.py · platesB.py

## 13 · How much access is enough to distinguish the designs?

[PDF](../figures/13_Access_boundary.pdf) · [SVG](../figures/13_Access_boundary.svg) · [PNG](../figures/13_Access_boundary.png)

**Report caption**  
Panels a and b vary exchange over the entire wall on two development parents. Rates are displayed with a small horizontal offset. Panel c compares six access cases, four reserved parents per width at base orientation. Open markers flag unresolved signs. Bars include both time movements, event allowance and station sensitivity. Full contact and the specified supply restriction preserve the narrow lead. At quarter exchange, the advantage is smaller than the resolution allowance or changes sign.

**Slide caption**  
0.83% — weak-exchange narrow saving, unresolved.

**Interpretation and limits**  
Only the sampled points were solved. A bracket between opposite signs does not establish a universal or monotone threshold.

**Source data and processing**  
coarse_boundary.csv · access_boundaries.csv · sign_brackets.csv · scenarios.py · compareB.py · platesB.py

## 14 · How well do frozen models predict unseen simulations?

[PDF](../figures/14_Held_predictions.pdf) · [SVG](../figures/14_Held_predictions.svg) · [PNG](../figures/14_Held_predictions.png)

**Report caption**  
Panel a compares axial conductance with ridge and b compares the signed time difference with GP. Both use the same GP acquisition arm. Negative time differences mean faster extraction. The four parents have equal weight. Ridge corrects the axial bias. GP time predictions lie close to equality, but the uncorrected solution is already close.

**Slide caption**  
0.00068 — ridge MAE on axial G*.

**Interpretation and limits**  
Whiskers are nominal calibration bands from two development groups. The 64³ quantities are scalar training targets.

**Source data and processing**  
paired_predictions.csv · scores.csv · forecast.py · scoreB.py · platesB.py

## 15 · A fast design can fail the conductance test

[PDF](../figures/15_Inverse_test.pdf) · [SVG](../figures/15_Inverse_test.svg) · [PNG](../figures/15_Inverse_test.png)

**Report caption**  
Panel a compares mean frozen GP savings with verified savings under full exchange. Bars average the corresponding forecast and numerical bounds. Panel b counts parents passing 10% time saving and both swept retention floors after numerical allowances for these six examples. The model abstained on the speed request. Directly testing the controls recovered the 0.25 µm design. A rotated proposal, X06, loses most axial conduction.

**Slide caption**  
4 of 4 — narrow controls meet the speed test.

**Interpretation and limits**  
The exploratory X04 comparison is distinct from a successful frozen choice. Numerical bounds describe discretization sensitivity.

**Source data and processing**  
inverse_prediction.csv · inverse_catalog.csv · retention.csv · compareB.py · platesB.py

## 16 · Which measurements separate wall access from kinetics?

[PDF](../figures/16_Observation.pdf) · [SVG](../figures/16_Observation.svg) · [PNG](../figures/16_Observation.png)

**Report caption**  
Panel a compares singular values for current, added spatial profiles, then two external constraints. Panel b shows modelled removal in projected regions with ranges spanning three blur widths and three registration shifts. No measured lithium profile enters this test. Adding regional profiles and independent area and exchange measurements improves conditioning. Supply remains the weakest parameter direction.

**Slide caption**  
189,000 → 57 — local sensitivity condition number.

**Interpretation and limits**  
Noise levels and blur are illustrative. These singular values are local to one model and one operating point.

**Source data and processing**  
identifiability.csv · profile_contrasts.csv · sensors.py · platesB.py

## 17 · More simulations did not consistently improve prediction

[PDF](../figures/17_Acquisition.pdf) · [SVG](../figures/17_Acquisition.svg) · [PNG](../figures/17_Acquisition.png)

**Report caption**  
Open symbols in a and b are equal-weight parent means of errors in G* and time gap. Each group of small points contains four parent errors. Shared calls cost each policy its full budget. Random additions gave the smallest ridge G* error. GP time prediction was slightly better before the additional labels.

**Slide caption**  
3 blocks — one round per acquisition rule.

**Interpretation and limits**  
The comparison has one seed and four test parents. Estimated costs match. Actual run times differ.

**Source data and processing**  
parent_scores.csv · acquisition_cost.csv · acquire.py · forecast.py · platesB.py

## 18 · A fixed current changes the design question

[PDF](../figures/18_Drive.pdf) · [SVG](../figures/18_Drive.svg) · [PNG](../figures/18_Drive.png)

**Report caption**  
Panel a shows the required boundary potential at normalized removal rate 1.5. Panel b compares the last admissible charge fractions for steps of 0.0025 and 0.005. Marks coincide for some designs. At a common total current the time to the same charge is fixed until a limit intervenes. The narrow opening reaches a larger inventory before the bath bound.

**Slide caption**  
0.735 — last feasible removal for narrow.

**Interpretation and limits**  
This drive test uses one coarse P01 particle. The normalized bath bound cannot predict battery voltage.

**Source data and processing**  
drive.csv · drive_trace.csv · driveB.py · platesB.py

## 19 · Restricted supply reduces the benefit of a wetted slot

[PDF](../figures/19_Supply.pdf) · [SVG](../figures/19_Supply.svg) · [PNG](../figures/19_Supply.png)

**Report caption**  
Panel a compares throughput at fixed wall potential with tanh(φ)/φ. Panel b shows time saving as the channel coefficient changes at constant full exchange. The tip is closed. An ideal bath bypasses the channel. The channel subproblem reproduces the analytical response. With poor supply a wetted slot may take longer than intact.

**Slide caption**  
9.55% — refined mean saving at finite supply.

**Interpretation and limits**  
The 9.55% summary is from held 96³ comparisons. The plotted 32³ sensitivity illustrates the trend on P01 only.

**Source data and processing**  
line.csv · supply.csv · access_boundaries.csv · verifyB.py · platesB.py

## 20 · Increasing depth shifts removal toward the internal wall

[PDF](../figures/20_Opening_depth.pdf) · [SVG](../figures/20_Opening_depth.svg) · [PNG](../figures/20_Opening_depth.png)

**Report caption**  
Panels a–c show 125 nm block averages of the vector field before taking magnitude. Panels d–f show remaining concentration on the native x = 2.0208 µm slice. All panels use 80% of intact capacity and full contact. On P03 a deeper opening gives access to more of the interior. More lithium leaves through the internal wall while less active solid remains.

**Slide caption**  
8.4% → 15.8% — wall share from X01 to full depth.

**Interpretation and limits**  
All three designs use the same base texture and width. Removed volume and exchanging area both change with depth.

**Source data and processing**  
proposals.npz · proposal_fields.csv · depth.py · platesB.py

## 21 · The time-model ranking changes on a finer grid

[PDF](../figures/21_Mesh_transfer.pdf) · [SVG](../figures/21_Mesh_transfer.svg) · [PNG](../figures/21_Mesh_transfer.png)

**Report caption**  
Panel a shows conductance error and b shows error in the dimensionless time contrast. The connected pairs compare one frozen forecast against both numerical references. Time differences include four exact self-comparisons. With the same predictions, ridge retains an axial advantage. For the time contrast, coarse physics has smaller error on the refined reference.

**Slide caption**  
0.00136 — coarse time MAE at 96³.

**Interpretation and limits**  
Both references use the same parent geometry. This is a resolution check on a frozen model.

**Source data and processing**  
scores.csv · parent_nonidentity.csv · scoreB.py · platesB.py

## Moving and interactive fields

[Movie](../figures/24B_Extraction.mp4) · [Offline explorer](../figures/Explore.html)

The synchronized movie shows full contact at P01 on the 96³ mesh. Colors are remaining concentration, arrows are Jy and Jz only, and bars use common intact inventory. The first eight samples failed simultaneous qualification. The 56 accepted times from 0.045 to 0.320 have uniform spacing. Each state is repeated for three frames. Playback duration is unrelated to physical time. See motion_checks_*.csv, movie_*.npz, movie_states.py and movieB.py. The offline explorer uses showB.py and the blocked 128³ solutions.
