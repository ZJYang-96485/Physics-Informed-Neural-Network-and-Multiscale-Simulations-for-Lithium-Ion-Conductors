# What the 3D fields establish

[Three depths at the deadline](../figures/10_Local_fields.pdf) · [Offline viewer](../Flux_viewer.html) · [Signed-vector tests](../results/Direct_checks.csv) · [Qualified snapshots](../results/Qualified_fields.csv)

A particle-scale shortcut and a layer-scale gradient can increase together. In all eight synthetic texture cases, the accessible wall reduced the mean lag between a particle and its reacting surface but increased variation of the layer means at 100 s. The signs also held at 0.4 Ah, which corresponds to 90 s under the shared 16 A command. These are two observations of the same trajectories. [Figure 11](../figures/11_Two_scales.pdf) separates the scales.

## An inventory test independent of the fitted response

The coupled solution predicts layer currents using a reduced positive particle model. We integrated those currents in the original three-dimensional graph at three depth locations on D13R. This is a one-way replay. It tests the local response approximation given the cell history. It cannot independently predict that history or calibrate the electrolyte.

The representative nodes are 1.18, 36.62 and 74.42 µm into a 75.6 µm cathode measured from the separator. In the cell frame the coordinates are 98.38, 133.82 and 171.62 µm from the negative collector. The clocks are 90 s, 100 s, 320.10 s before either switch, each controller's own limit (325.10 s intact and 344.35 s open) and 900 s. Only the switch snapshots are at unequal times.

* The 18 full replays use two masks, three depth-specific histories per mask and three mesh or time settings. The 12 early refinements and six pulse records do not provide additional independent specimens. [The 36 run receipts](../results/Direct_runs.csv) give local residuals, filling bounds, surface errors and timings.
* The 96³ full histories give time-weighted mean absolute errors in surface filling of 0.00046–0.00055 open and 0.00069–0.00086 intact. The independent pulse includes a rest, another pulse, a taper and a second rest. Its mean absolute surface errors at 64³ were 0.00066 open and 0.00099 intact, with peaks 0.00420 and 0.00573. The pulse is the same prescribed rate at each depth. Its three copies test repeatability.
* [Integrating the flux](../results/Inventory.csv) on each raster using its **own solid volume** gave a maximum relative disagreement with inventory change below $2\times10^{-14}$. The comparison with the layer drive differed by at most 0.0231%. Using the nominal 96³ volume to check other rasters mixes discretizations. That separate volume ratio is recorded. The current history and the flux vector have distinct dimensional scales.

## Six failures and a separate refinement

The initial 64³–96³ comparisons passed 24 of 30 local checks. All six failures involved the open twin at 90 and 100 s. Signed-vector movements ranged from 10.08% to 10.45%. Every primary step comparison passed. Refining the early comparisons to 96³–128³ gave a maximum vector movement of 8.58%, maximum concentration movement of 0.167% and minimum top-decile and bottom-decile overlaps of 0.786 and 0.951. All 12 early mesh and 12 matched step tests passed separately. The viewer selects the finer result at those events. All 30 event–depth–mask combinations have a qualifying field on one of the two levels. Only one parent received these direct checks.

## Is the reduction caused by averaging over a different surface?

At 100 s the matched 128³ exterior contained 88,488 face elements in both twins. Restricting both averages to these same registered faces reduced the effect but preserved its sign. The [face comparison](../results/Common_surface.csv) gives changes in mol/m³.

| Positive layer | Open − intact lag using all active faces | Open − intact lag using identical exterior |
| --- | ---: | ---: |
| Separator side | −1,513 | −1,138 |
| Middle | −1,239 | −994 |
| Collector side | −1,179 | −959 |

The 96³ uncut surface was 87.85 µm². The opening removed part of the exterior, leaving 87.10 µm². Its connected walls added 15.10 µm² in the fully wetted scenario, for a total of 102.20 µm². A quarter-wall mouth patch wetted 3.78 µm² of the additional wall. Lowering the wall exchange to a quarter instead left the wetted set unchanged. Finite supply used the archived 32-station channel with normalized conductance parameter 10.939. These are separate assumptions. None is identified by the CT image.

At 900 s uniform wall current would put 14.78% of total current on the new faces. The archived transport law put 16.78–16.83% there. The fixed-total local Butler–Volmer sensitivity gave 16.22–16.26%. The whole wetted surface averaged 0.558–0.705 A/m². At that clock the tip neighborhood mean and 95th percentile of vector magnitude were 6.55 and 10.70, 7.46 and 12.27, and 7.82 and 12.97 µmol m⁻² s⁻¹ from separator to collector. [Boundary results](../results/Boundary_tests.csv) report the counts and unscaled SI values. No inference relies on a singular maximum.

**Interpretation.** The added area changes both the surface depletion and where reaction occurs through the electrode. The common-exterior result supports a real change in the computed diffusion response. The local nonlinear reaction control redistributes a given total current without feeding back to the cell or transport fields. Experimental confirmation still requires an independent measure of registered wetting, loading and spatial response.
