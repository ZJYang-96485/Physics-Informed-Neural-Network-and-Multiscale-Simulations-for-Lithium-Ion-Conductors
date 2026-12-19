# Evidence assessment | Checkpoint 24F

**The central limitation is experimental transfer.** Three tests reveal different failure modes. A voltage fit can miss current after the voltage limit. A plausible optical profile can predict the wrong direction of a spatial gradient. A correction that improves early flux can drift as a particle loses lithium. Each test needs a different independent reference.

## 1 | Voltage, taper and accepted charge

All issued models reached the primary voltage threshold on common support in the archive. The following are means across the same four withheld Kim cells at each rate. Each entry gives switch-time MAE in s and charge-state MAE in mAh at 900 s. These errors use the historical left-step convention for the forecast charge. The control reproductions and revised analyses use the same observations.

| Command | Empirical rate | Original particle | Combined fast, slow and initial |
|---|---:|---:|---:|
| 2C | 7.25 / 0.05 | 65.75 / 0.05 | 65.75 / 0.05 |
| 2.5C | 10.00 / 4.21 | 75.00 / 26.22 | 79.00 / 26.54 |
| 3C | 16.25 / 25.83 | 85.75 / 85.53 | 93.75 / 87.22 |

The first two columns are frozen baselines. At 2C both controllers are still in CC at 900 s. A small charge error at this rate carries little information about taper. At 3C the empirical control has first-900-s voltage MAE 10.05 mV and temperature MAE 4.61 °C. The original particle response gives 46.14 mV and 4.32 °C. Forcing that response with measured current yields 58.62 mV. An autonomous controller can suppress part of its own voltage error by clipping at 4.2 V.

**The missed transition has two costs.** At 3C the particle forecast switches at 676 s against a measured mean 590.25 s. The signed current integral is +84.875 mAh, split into +0.002 mAh during shared CC, +24.268 during unequal states and +60.604 during shared CV. This last term is an average excess of 0.974 A for 224 s. Using controller departure instead shifts about 0.52 mAh between the latter two intervals while preserving the integral. The state convention adds about 0.65 mAh. The combined fit delays crossing further to 684 s. Its unequal-state contribution rises to +28.579 mAh and the shared-CV term falls to +57.965 mAh. Its net integral is still +86.545 mAh. Integration closes to less than $2\times10^{-14}$ mAh. The empirical control has +25.207 mAh integrated error, including +25.984 mAh in shared CV. Its advantage at 900 s coexists with higher current MAE across the full shared CV interval, 0.351 A against 0.191 A for the particle model. Endpoints and whole-curve errors answer different questions.

The slow mode with initial polarization alone gives 91.75 s and 88.36 mAh at 3C. The fast plus slow variant without that initial offset gives 92.75 s and 102.09 mAh. For the combined revision the mean extra switch error over the empirical control remains 72.67–85.33 s after leaving out one test ID. The largest combined errors occur on cell 7 at 101 s and 97.42 mAh. The paired charge-error increase is nearly constant because the common input forecast overpredicts all four observations. Repetition across rates cannot be used to inflate sample size.

The combined fit selects 4 and 1,200 s at the search edges. The normalized design condition number is 66.35 and $R_0$ sits at its 2 mΩ bound. Fitted temperature-dependent resistance, the reference offset and initial polarization can compensate. Leaving out one development cell moves the predicted 3C switch to 679–686 s. Separate ±5 °C and ±2% inventory checks yield 670–694 and 670–697 s. These are deterministic sensitivities. They do not identify a unique kinetic process or reconcile the observed switch.

**Transfer is domain specific.** In the earlier Schmitt CC comparison the particle model improves voltage MAE from 35.69 to 22.76 mV but worsens voltage-limit timing from 52.55 to 209.25 s. For the independently tabulated complete programs the particle switch MAEs are 334.60 and 101.90 s at 0.5C and 1C. The matched empirical controls give 78.60 and 26.50 s. The repeated ten cells have no shared CV in the first 900 s. There is no eligible, untouched MJ1 2–3C study in this screen. The external fast-rate improvement criterion remains unmet.

### Relaxation helps locate the discrepancy

The clearest F record has explicit 0.1C preparation. The two 600 s entries differ by a median of about −289 mV across ID medians. The first two seconds after the second entry recover about +251 mV. Using that loaded origin would mix the immediate jump with later relaxation. From 2 s, the mean 1,200 s magnitude is 30.041 mV against 6.171 mV. At 60 s the mean normalized recovery is 84.4% against 62.9%. The sampled median half-clocks are 14 and 34 s, or 12 and 32 s elapsed. After moving the origin to 10 s, the terminal values are 17.46 and 4.75 mV. The preceding-history variant raises the 2 s-origin forecast only to 6.98 mV. Both amplitude and timing need attention. The alternate D record, the inferred 0.5C clock and uncertain period order are kept separate.

The four related Kuhn programs contain 144 eligible post-pulse rests, each covering 3,600 s. For the charge-command series, median anode changes from 2 s are +2.10 mV at 60 s and +7.44 mV at 3,600 s. Corresponding cathode changes are +3.14 and +7.73 mV in the archived polarity. Both short and long responses are visible. Four separate impedance files provide 144 spectra from 0.01 Hz to 2 MHz. Treat these as component evidence. Unknown active area and correspondence, reference issues and preparation differences preclude adding the component voltages or assigning an absolute resistance to the full cell. See Figures 1–4, 14 and 15, and the [measurement methods](Methods.md).

## 2 | When signed flux is reliable

The omitted-mixed-term control retains 31.858% vector error at 64³. The full periodic operator reaches 0.162% at 128³ on that tensor and 0.182% on another rotation. A true time-dependent Fourier test falls from 7.93% to 2.02% to 0.507% at 16³, 32³ and 64³ with final observed order 1.99. A half-voxel shift and rotation preserve the error trend. The separate sheet mode has 0.0201% source error at 64 cells per edge.

**Representation of the interface matters.** The cut-cell affine test on 4³, 8³ and 12³ gives relative vector error below $3\times10^{-13}$ and absolute jump error below $9\times10^{-15}$ for both resistance settings, including the transformed tests. The independent volume integration checks 311 cut cubes at 12³. A voxel staircase with finite resistance still has 17.71% error at 12³. Extending to 32³ gives 19.86%, or 16.86% after a half-cell offset. Its interface area is 1.62–1.64 times the physical area. Even at perfect contact, a smaller 4.62% overall vector error on the unshifted 32³ grid cannot qualify a failed component. Keep real inclined interfaces outside a general voxel accuracy claim.

On the extruded section at resistance 0.06 the normalized longitudinal conductance is 0.7081 for the full tensor and 0.8007 with mixed terms removed. Refining the full model gives 0.7150. The transient x and y movements are 0.35% and 1.62%. The z RMS stays below the resolution floor throughout the extrusion sweep. No measured out-of-plane transport follows from this patch. The high-resolution 4 µm controls still use cardinal axes. Figures 5–9 and [Transport.md](Transport.md) define the two distinct simulation domains.

## 3 | Which spatial patterns survive?

The final historical export contains 180 conditional observations of two networks. Only 50 passed the first mesh and time checks together. All 180 passed the refined pair. Five independent D17F open, middle-depth 100 s replays matched stored arrays byte for byte. The signed y movement falls from 11.55% to 9.62% and then 8.27%. The concentration and integrated flux alone would have missed the first component failure.

At 128³ the slot retains about 96.74% of the active volume. Equal inventory requires a count factor about 1.0337. Exchanging areas for i, b and o are 87.164, 86.414 and 101.383 µm² per particle. The nominal extra envelope cost is about 0.0224 of the electrode volume if taken entirely from the outer pore space. No such penalty is charged in this reference. Surface connection and wetting are prescribed.

For twelve repeated trajectories, median wall throughput rises from 15.02% at 100 s to 15.49% at 900 s. Blocked-wall throughput is zero. The 0.25 µm band occupies 9.345% of the common solid. The median fraction of squared open-minus-blocked change there falls from 55.11% to 39.33%, even as the median **absolute RMS difference grows from 3.61 to 5.33 µmol m⁻² s⁻¹**. Redistribution spreads farther from the slot. The earlier display lattice yields 9.153% of sampled points and 52.72% to 37.37% of squared change. Sampling explains most of the discrepancy. The smallest native decline across trajectories is 11.90 percentage points. The largest sum of tested mesh, placement and step sensitivities is 1.89 points. This is a within-simulation effect. The 12 paths share two grain networks. See Figure 10.

The Xu optical line changes sign at the final measured time. At 35 min the observed edge-minus-center contrast is −0.03546, the state-dependent prediction +0.00534 and constant diffusivity +0.04086. Uniform depletion has zero contrast. Blur, registration, current and mask variants of the state-dependent model remain positive. Across four times raw profile RMSE averages 0.0231, 0.0270 and 0.0299 for the state-dependent, constant and uniform models. Peak-normalized RMSE is 0.1573, 0.1464 and 0.2157. State-dependent center and edge half-times of 22 and 16.5 min precede measured sample clocks of 35 and 25 min. Temporal sampling limits exact timing. A better raw profile error cannot rescue the wrong sign. No second particle with matched orientation, 3D geometry, registered lithium-sensitive evolution and a common current clock was found. Direct vector validation remains open. See Figure 11.

## 4 | Learning on unseen networks

D01–08 are the only training families. D19 and D20 forecasts were frozen before their fine responses. D20 evaluation followed D19. The grain networks are independent synthetic seeds. Their electrochemical forcings come from the same historical D17 controls.

| Test | Eligible observations | Coarse MAE | Residual ridge MAE |
|---|---:|---:|---:|
| Historical RMS at 100 s | 12/12 | 0.15650 | 0.04717 |
| Historical texture contrast | 6/6 | 0.06849 | 0.09113 |
| Fresh RMS at 100 s | 9/12 | 0.13068 | 0.03759 |
| Fresh RMS at 900 s | 12/12 | 0.15477 | 5.02923 |
| Fresh axial conductance | 8/8 | 0.0119 | 0.0075 |

Flux MAEs are µmol m⁻² s⁻¹ with equal parent weighting. Conductance is normalized. The 100 s ridge MAEs by new parent are 0.02226 and 0.05292. At 900 s they are 4.998 and 5.060. The first comparison admits four observations from D19 and five from D20. The later targeted 160³ checks recover four withheld early or equal-charge middle frames. Using the finer value for those frames only gives a secondary 100 s comparison of 0.12651 versus 0.03611. This remains the same set of networks.

The historical D18 intact and blocked texture differences have the wrong ridge sign. At 100 s the new texture contrast admits four of six observations, giving 0.0510 for coarse and 0.0767 for ridge. Only one of four new wall contrasts qualifies initially at that clock. At 900 s all four wall contrasts qualify, with 0.0260 coarse against 0.6040 ridge. All six texture contrasts qualify at 900 s, with 0.0375 and 0.3454. See ML_summary for lag and signed moments. Every scalar sign and reference exclusion remains in Forward_tests.

For D19 and D20, 0/16 transverse cases meet the original criterion. A change to finite projected contact area yields 16/16 below 0.5% movement on the refined pair. The boundary-value problem has changed, so these values cannot repair the original benchmark. Axial conductance improves descriptively against the 0.0186 orientation control and the coarse solve. The interval of numerical sensitivity for the ridge advantage over coarse spans −0.00125 to +0.01007. Two parents give no population-level evidence of superiority.

The analogous 100 s RMS advantage remains positive under the additive perturbation check, +0.0168 to +0.1324. By 0.4 Ah the entire range is negative. At 900 s every eligible observation favors the coarse response under this check. The fitted additive correction grows with cumulative loss. It reaches about 5.18 µmol m⁻² s⁻¹ when the needed mean correction is about 0.155. The median cost of the 32³ trajectory to 900 s is 4.26 s, versus 26.79 s for 128³. One fitted RMS inference adds about 0.16 ms, excluding startup and input preparation. Timing the regression alone would hide the dominant cost. See Figure 13 and the separate [coverage audit](Coverage.md).

### What changes across electrode depth?

The five-event study includes all 36 planned combinations of network, texture, shape and depth. Of 180 observations, 171 passed the first mesh and time checks. Seven open-wall fields at 100 s and two at 0.4 Ah exceeded the 10% limit on the y component alone. The largest component change on halving the time step across the full first test was 0.545%. All nine failures passed the finer mesh and step checks. Their worst y movement fell from 10.76% to 9.48%. The total after refinement is 180/180, including the middle-depth observations. These are two new networks under prescribed current histories.

A smaller relative discrepancy later in the charge can be misleading. Across the 12 open-wall trajectories the median absolute y movement between 96³ and 128³ rose from 0.493 to 0.552 µmol m⁻² s⁻¹ between 100 and 900 s. The reference RMS rose faster, from 4.943 to 6.320. Median relative movement fell from 10.10% to 8.59%. Eight of the 12 trajectories showed both trends together. See [Figure 16](../figures/16_Depth.pdf), [component locations](Depth_interpretation.md) and the [sensitivity to adding requalified fields](Reference_sensitivity.md).

The all-depth test gives the same practical decision. With all requalified fields included, coarse and ridge MAE at 100 s are 0.1405 and 0.0826 µmol m⁻² s⁻¹. Even there ridge performs worse for the wall and texture differences. At 900 s, coarse and ridge MAE reach 0.1548 and 5.1587. At this clock all 36 normalized coarse inputs lie below the training range. The median ridge correction adds 5.311 where the median required change is only 0.156. A through-origin fit on D01–D08 gives 0.0554 MAE at 900 s. This alternative was motivated by the observed failure and requires a fresh held-out test. Only the middle-depth forecasts were frozen before seeing the fine responses.

## Fixed cell and next test

The 10% to 80% target needs 3.607239 Ah of the 5.153198326 Ah window. Ten amperes supply 2.500000 Ah at 900 s, or 58.51356% full-cell SOC. The shortfall is 1.107239 Ah and 21.48644 percentage points. The unity-efficiency lower bound is 1,298.61 s. An average of 14.429 A is a mathematical equivalent only. Six historical 10 A controls reproduce. The 24D 16 A requests left property support at 1 s and were excluded. See the [24E erratum](Erratum.md).

All 57 supported control rows remain on CC through 900 s. The full arrays contain 32,180,832 salt-node samples. For the 12 D17/D18 core cases at 900 s, voltage spans 4.0416–4.0752 V, solid lag 2,155–3,862 mol m⁻³, through-electrode concentration standard deviation 280–284 mol m⁻³, minimum salt 0.6513–0.6519 M and temperature 47.37–47.46 °C. Minimum negative potential difference is +7.61 to +7.84 mV. It first turns negative around 1,034–1,038 s and reaches −15.28 to −8.59 mV near the voltage transition at the node 83.87 µm from the negative current collector. This model contains no direct observation of plating. Figure 12 shows one matched example.

**Next measurement.** Obtain untouched MJ1 cell IDs with a capacity check, recorded preparation and rest, synchronized voltage, temperature, commanded and measured current, both controller markers and the complete 2–3C taper through 900 s. Score the issued coefficients and strongest empirical control once. For the particle problem, obtain a second indexed and registered lithium-sensitive time series with independent boundary information. Keep inverse design and all rankings deferred.
