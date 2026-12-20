# Figure guide

Axes, units and panel roles follow each numbered figure. Every group has a vector PDF, editable SVG, 360 dpi PNG and a source table or geometry array in figures/data. All particle maps are numerical. See the [methods](Methods.md) and [measurement audit](Measurements.md).

## 01 · Separate geometry from loading

**Presentation**  A controlled difference before 800 s.

**Report**  Twelve nine-grain networks support two assignments and two binary wall states. The six primary networks also support a quarter-strength state. The same applied loss per solid volume is imposed in every matched arm. The modified curve removes more lithium early. At 800 s it rejoins the archived history. The map colors encode the slow diffusion axis on a D33 section. The slot is white. F favors a slow axis transverse to the grain radius, with only three possible choices.

Synthetic networks share the same external shape. Only the network seeds are independent.

[PDF](../figures/01_Loading_and_grains.pdf) · [Plot script](../scripts/views.py) · [Data with prefix 01 and view arrays](../figures/data/)

## 02 · Absolute gaps improve in both cohorts

**Presentation**  The extra ridge descriptors do not clear the comparison.

**Report**  Each point is an error on one parent network at 900 s. Left and right of the dotted divider are separate six-network tests. The bottom segments connect observed slope gains to their worst numerical endpoints. Under M, the slope cut primary MAE from 96.38 to 28.10 and repeat MAE from 95.43 to 31.91 mol m⁻³. Rb controls changed from 95.04 to 28.93 and 94.71 to 33.13. Worst-case mean gains on M were +53.87 and +45.82 mol m⁻³. The largest slope errors on M were D37 at 49.73 and D43 at 55.98.

Each method still requires a coarse solve, averaging 4.22 s. Five fine solves averaged 160.64 s before comparisons.

[PDF](../figures/02_Prediction.pdf) · [Plot script](../scripts/fig_main.py) · [Data with prefix 02 and view arrays](../figures/data/)

## 03 · A smaller contrast can have either sign

**Presentation**  D34 contradicts the all-positive rule.

**Report**  I subtracts the blocked F minus R contrast from the open contrast. Panel c uses magnitudes. Interval bars are deterministic mesh and step allowances. Bulk SD in panel d is a separate observable. Under M, D34 changed from +231.33 to +116.03 mol m⁻³, giving I = −115.29. Under Rb its interaction was −122.39. D37 and D41 were unresolved. The slope reduced interaction MAE from 18.88 to 14.79 on M in the primary cohort and 16.44 to 10.67 in replication. Worst-case gains were −5.26 and −5.80.

A resolved positive interaction occurred in four primary and five repeat networks under both histories. Neither met six of six.

[PDF](../figures/03_Interaction.pdf) · [Plot script](../scripts/fig_main.py) · [Data with prefix 03 and view arrays](../figures/data/)

## 04 · Equal inventories leave different sections

**Presentation**  The difference changes sign within the solid.

**Report**  D33R at 900 s on the selected 128³ grid. The first two columns use a common concentration scale. The right column subtracts the reference from the modified history. White areas are void. A similar average can hide positive and negative local changes. The x section just below zero passes through the slot. The absolute scale is kmol m⁻³ and the difference scale is mol m⁻³. The full volume, including the half omitted from each cutaway, supplies the reported norms.

The section is simulated. The measured 2D NMC811 map in earlier work does not supply this tessellation.

[PDF](../figures/04_Sections.pdf) · [Plot script](../scripts/views.py) · [Data with prefix 04 and view arrays](../figures/data/)

## 05 · Signed differences persist for 100 seconds

**Presentation**  Every matched wall and orientation pair resolves.

**Report**  The upper panels show thin network-assignment traces and thick medians for M minus Rb. At 900 s, circles and squares distinguish R and F. The dashed lines indicate resolution ratio one and mean near-slot volume share. Across 12 networks, 48 of 48 differences exceeded their allowances at 900 s. RMS ranged from 0.174 to 0.397 µmol m⁻² s⁻¹. The 900 to 800 s ratio ranged from 35.0% to 46.2%. Mean occupancy mismatches stayed below 5.3 × 10⁻¹¹. Concentration difference norms decreased on both common-forcing intervals.

The incoming interval at 800 s differs. The later clocks support persistence. Signed fields were subtracted before taking norms.

[PDF](../figures/05_Memory.pdf) · [Plot script](../scripts/fig_main.py) · [Data with prefix 05 and view arrays](../figures/data/)

## 06 · Quarter exchange exceeds linear interpolation

**Presentation**  The response fraction centers near 0.34.

**Report**  Each mark in a and b is one history and assignment at 900 s. P activates the complete slot at one-quarter the exterior coefficient. The endpoint line joins B to O on the same mesh. All 24 comparisons had resolved denominators and negative curvature beyond the propagated allowance. Fractions were 0.325–0.373. The largest deviation was D33F under Rb at −96.36 ± 10.31 mol m⁻³. The direct coarse P forecast reduced mean error from 173.42 to 97.49 mol m⁻³ versus a coarse endpoint line.

The six networks were reused. The estimate cannot identify a wetted fraction or an absolute interface rate.

[PDF](../figures/06_Quarter_exchange.pdf) · [Plot script](../scripts/fig_main.py) · [Data with prefix 06 and view arrays](../figures/data/)

## 07 · The best predictor depends on the observable

**Presentation**  The empirical mean wins voltage on all 35 files.

**Report**  Measured VTC6 medians and 10th–90th percentile bands cover 35 held files. Both curves were frozen before opening them. The eight development files and the 35 held files use one 3C program. For 10–900 s the mean curve achieved 6.05 mV voltage MAE versus 14.18 for the effective sphere. The sphere gave 0.0171 versus 0.0232 A current MAE. First sampled taper errors averaged 4.57 versus 12.86 s on a 10 s clock. Excluding four shared-channel files preserved the ordering.

Jeong, Mendeley Data, DOI 10.17632/npjy7vdgky.1, CC BY 4.0. Unknown rest and cell temperature limit transfer.

[PDF](../figures/07_Fast_charge.pdf) · [Plot script](../scripts/fig_cell.py) · [Data with prefix 07 and view arrays](../figures/data/)

## 08 · Voltage moves while the charge ceiling holds

**Presentation**  No trace reaches 80% SOC by 900 s.

**Report**  The seven matched sets come from four simulated parent networks. Compare O minus B at identical charge, and B minus intact separately. The vertical guides mark 2.5 Ah and the constant-current time bound. At 2.5 Ah, opening the slot reduced voltage by 13.07–24.52 mV. It delayed entry into CV by 29.9–53.1 s and shortened time to 80% by 13.0–28.2 s. Integration of the original 21 traces recovered first passage at 1,312.42–1,366.17 s. All cases reached only 58.51% SOC at the deadline.

Negative model anode potentials occurred later. These simulated trajectories provide no hardware safety assessment.

[PDF](../figures/08_Reference_cell.pdf) · [Plot script](../scripts/fig_cell.py) · [Data with prefix 08 and view arrays](../figures/data/)

## 09 · Three limits on interpretation

**Presentation**  A small movement can coexist with an unresolved flux.

**Report**  A measured-current replay, an optical projection and an extruded junction address different questions. The sphere in the 3C test has a separate calibration. MJ1 wins changed from 67/80 to 0/80 at either higher offset. The optical projection missed the observed 35 min sign. In the T junction, the transient y movement fell to 2.89% at 4096 cells per edge, yet restricted RMS was only 0.000988 on the scaled axis. The original resolution floor is 0.001.

The extension assumes exact thickness invariance. It tests the junction operator separately from the 3D particle predictions.

[PDF](../figures/09_Limits.pdf) · [Plot script](../scripts/fig_cell.py) · [Data with prefix 09 and view arrays](../figures/data/)

## 10 · The flux difference is directional

**Presentation**  A representative network with a resolved interaction.

**Report**  D33R at 900 s. Rows show modified minus reference for B, for O, and the difference of those two fields. Columns give x, y and z in the fixed specimen frame. Only the x < 0 half is displayed. On the selected 128³ grid, blocked history RMS was 0.3633 against an allowance of 0.0359 µmol m⁻² s⁻¹. Open history RMS was 0.2353 against 0.0274. The maps use the same signed scale for each component. The last row shows how access modifies the history difference.

Face colors saturate at ±0.6. The figure source table records clipping. Numerical results use all native solid cells.

[PDF](../figures/10_Signed_D33R.pdf) · [Plot script](../scripts/views.py) · [Data with prefix 10 and view arrays](../figures/data/)

## 11 · D34F tests the sign interpretation

**Presentation**  The assignment changes which faces conduct readily.

**Report**  The same camera and color limits show D34F on the selected 160³ grid. This example was chosen after observing its negative interaction. It illustrates the failed signed rule. Its 900 s states qualify. Relative to R, the F assignment reduced mean normalized exterior normal diffusivity from 0.771 to 0.760 while increasing slot-normal diffusivity from 0.577 to 0.707. That is consistent with a larger wall benefit for F. The comparison is exploratory and does not isolate cause.

The 100 s rejection on D34F belongs to a different clock. Its status is unchanged.

[PDF](../figures/11_Signed_counterexample.pdf) · [Plot script](../scripts/views.py) · [Data with prefix 11 and view arrays](../figures/data/)

## 12 · Registration can consume the signal

**Presentation**  An independent alignment check is essential.

**Report**  A planning calculation projects the D33R witness along x at 900 s. Solid lines bound the near-slot mask and dashed lines the far mask. Panels c and d change the blur width and alignment separately. For O, the registered contrast at 100 nm blur was +23.44 mol m⁻³. A −25 nm shift of M left +0.08. The modeled sensitivity motivates approximately 5 nm registration precision and a separately demonstrated uncertainty target. Neither value describes an achieved optical resolution.

See the one-page measurement plan for mask definitions, synchronized clocks and a falsifiable comparison.

[PDF](../figures/12_Imaging_test.pdf) · [Plot script](../scripts/fig_main.py) · [Data with prefix 12 and view arrays](../figures/data/)
