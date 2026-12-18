# Checkpoint 24E | What transfers and what remains unverified?

**Keep the current numerical method for controlled comparisons. Defer design selection.** The signed-field calculation responds to both the mesh and the contact definition. A small coarse-physics correction improves some held spatial summaries. The experimental tests expose errors in polarization, transition time and the optical profile that preclude ranking particles for a charging deadline.

## 1. The experiment changes the interpretation of the model

On ten paired Schmitt cells, early CC voltage MAE was 22.76 mV for the frozen particle response and 35.69 mV for the same-rate control. The mean paired improvement was 12.93 mV, with a leave-one-cell range of 12.82–13.02 mV. Shared-CC MAEs were 13.00 and 13.36 mV. The empirical ampere-interpolated control gave 31.05 and 15.86 mV respectively. The early voltage result persists after removing the first 60 seconds. All curves were disclosed in the kit.

Startup residuals of +314 and +340 mV at 0.5C and 1C became −28.03 and −27.64 mV at the observed threshold. A fixed startup correction left all 20 switches censored. Using a measured capacity ratio after scoring reduced timing MAE from 209.25 to 43.15 s, while shared-CC voltage MAE worsened from 13.00 to 19.80 mV. The controller-end clock alone raises timing MAE to 214.25 s. Temperature, resistance and initial-state changes move the apparent switch without a unique identification. See Schmitt_sensitivity.csv. The two slow-rate programs provided a further protocol check, with particle first-900 s MAE of 31.50 mV at C/6 and 31.73 mV at C/8.

The Kim training set uses cells 1–4. Cells 5–8 are held within study. The empirical rate control dominates the main high-rate comparison.

| Rate | Switch MAE in s, empirical / RC / particle | Archived 900 s MAE in mAh, empirical / RC / particle |
|---|---|---|
| 2C | 7.25 / 61.75 / 65.75 | 0.048 / 0.048 / 0.048 |
| 2.5C | 10.00 / 75.00 / 75.00 | 4.21 / 26.67 / 26.22 |
| 3C | 16.25 / 87.75 / 85.75 | 25.83 / 99.04 / 85.53 |

At 3C the particle model remained in CC too long. Of +84.875 mAh of signed native charge error, +0.002 mAh accrued under common CC, +24.269 mAh under unequal control, and +60.604 mAh after both switched. Shared-CV current bias and MAE were +0.974 A and 0.974 A, versus +0.300 and 0.332 A for the rate control. The 2C shared-CV interval before 900 s is absent. All measured 0.175 A cutoffs are right-censored by the one-hour program. At 3C leaving one cell out still gives 64.67–77.33 s more switch error and 59.67 mAh more native charge MAE for the particle model. The measured-current replay has 58.62 mV voltage MAE through 900 s. Its current input prevents treating it as a forecast.

An additional MJ1 study provided 81 nominal cell IDs with a 2C pulse lasting only 10 s. Its observed rest recovery at 1200 s was 30.04 mV relative to 2 s, compared with 6.17 mV predicted. See [Additional tests](Additional_tests.md). No independent protocol-qualified 2–3C charge and taper study was found. The source ledger includes partial matches and exclusions. The two primary outcomes therefore remain unverified for high-rate cross-study use.

## 2. The optical experiment tests a profile, not the signed flux vector

One Xu particle shows increasing edge depletion followed by a late change of contrast sign. Observed contrasts at 5, 15, 25 and 35 min were +0.03419, +0.07314, +0.05727 and −0.03546. The state law gave +0.02720, +0.04548, +0.01055 and +0.00534. All 13 symmetric trim choices preserve a negative final measurement, although its magnitude falls to 0.00249. None of the model sensitivities recovers a material negative final contrast.

Mean raw proxy RMSE was 0.0231 for the nominal state law, 0.0270 with constant diffusivity and 0.0299 under uniform depletion. The comparison depends on calibration. After peak normalization, constant diffusivity gave 0.1464 against 0.1573 for the state law. Mean finite-difference gradient angle was about 85° for the nominal response. The observed center first reaches half peak at 35 min and the edge at 25 min. Predicted samples reach that level at 22 and 16.5 min. No superiority, concentration validation, flux reversal or transfer to NMC811 follows from this line.

## 3. Reliable signs require both correct equations and adequate support

The independent Fourier reference converged from 9.56% to 2.46% to 0.62% vector error. On the production diagonal case at 64³, vector and divergence errors were 0.527% and 0.245%. A test-only mixed term recovered 0.620% and 0.347% on the full tensor. Omitting the mixed term left 31.86% and 24.93% error despite refinement. The series slab, zero-gradient and lateral blocking checks met the 10⁻⁶ limits.

All 84 historical mesh and time comparisons were recomputed. The primary D13R screen passed 24/30. Following its documented refinements, 30/30 passed the historical vector rule and 9/30 passed all three components. Open-slot y movement spanned 10.15–12.03%. The largest archived absolute change was z, using a volume-weighted mean absolute difference. D13R at 16 A is a numerical sensitivity outside property support.

For the middle 100 s open case, y movement fell from 13.38% to 11.05% to 8.79% at successive mesh pairs through 160³. The worst archived collector pre-switch condition fell from 12.03% to 9.90% to 8.02%. The 0.25 µm opening spans 4, 6, 8 and 10 voxels. At the middle 96³–128³ comparison, all boundary cells contribute 69.3% of squared y discrepancy on 6.58% of overlap volume. The slot-adjacent fraction alone contributes 31.98% on 1.29%. The integrated slot fraction is near 16.26%. A half-voxel shift changes y by up to 14.53% while physical rotation leaves near-roundoff movement. Time halving alone changes the full vector by less than 0.25%. This localizes a raster sensitivity even when net transfer is stable.

### Held structures at 10 A

There are two held seeds, not 180 independent samples. Each event covers 2 parents × 2 textures × 3 twins × 3 depths. Each joint pass requires the original screens, three component tests and time-step verification.

| Clock | Primary 64³–96³ | Follow-up 96³–128³ |
|---|---:|---:|
| 100 s | 1/36 | 36/36 |
| 0.4 Ah | 2/36 | 36/36 |
| 900 s | 16/36 | 36/36 |
| Before the first matched switch | 15/36 | 36/36 |
| Each controller’s own switch | 16/36 | 36/36 |

The primary screen gave 158/180 original passes, 50/180 joint passes and 68/180 even under the optimistic component allocation. Only 2/60 open-slot primary fields met the joint screen. All 180 half-step controls passed. Maximum vector and y movements were 10.63% and 11.95%. At 100 s, the average boundary share of squared y discrepancy across twins and depths ranged from 38.4% to 59.3% by network, so the D13R mechanism varies with parent.

The follow-up produced **180/180 original and 180/180 joint passes**. Worst movements were 8.815% vector, 6.655% x, 9.621% y and 9.604% z. Maximum half-step vector movement was 0.502%. At least 99.32% of each active volume was shared. The highest within-field 95th percentile angle was 6.50 degrees. The lowest hot and cold overlaps were 0.702 and 0.927. Matched 100 s runs and their extended counterparts were rechecked on 72 complete arrays. The open-slot wall fraction was 13.93–16.55% at 100 s. See All_case_decisions.csv and Mesh_extrema.csv for full flags and denominators.

Across 284 direct trajectories including D13R and repeated refinements, 64,654 recorded steps were checked. Peak local residual was 3.41e-09, maximum absolute per-grain algebraic residual 1.06e-10 and peak inventory residual 2.78e-16. Step and face diagnostics remain in the run. This does not measure the experimental wall law.

## 4. Physics-informed learning is useful within scope

On eight accepted axial responses, orientation averaging, coarse physics and ridge residual MAE were 0.01454, 0.01178 and 0.00914. No original transverse reference met 5%. None of the three controls gave a nonpositive response, an axial Voigt violation or a point-estimate false acceptance. All four axial ratios were above 95%, so negative discrimination is untested. D18F remains ambiguous after 160³. The fixed-patch follow-up has separate outcomes and no influence on original scores.

Only four middle-depth fields passed the primary vector gate at 100 s. On those fields the RMS prediction MAEs were 0.206, 0.156 and 0.040 µmol m⁻² s⁻¹ for the orientation, coarse and corrected controls. All 12 middle-depth spatial fields passed on refinement. Against that follow-up the same estimates gave 0.266, 0.157 and 0.047 µmol m⁻² s⁻¹, with lag MAE 191.7, 114.2 and 17.0 mol m⁻³. Both parents improved on RMS and lag. The D18 y moment error grew from 0.0226 to 0.0233 µmol m⁻² s⁻¹. These summary predictions are conditional on the DFN forcing, geometry model and synthetic interface parameters. A two-parent comparison cannot support population-level claims.

## 5. The target still needs cell-scale evidence

The 10 A branch remained inside the assumed R02 envelope at all 32,180,832 primary recorded node-times, including rest. Minimum salt was 0.4629 M, peak temperature 49.73 °C and maximum current discrepancy 0.1355 mA. On new 4 µm cases the full trace ends between 4754.9 and 5075.7 s. Common-time voltage verification found 13/36 raw differences above 5 mV at the transition to rest. All 13 align with the current discontinuity. The phase-specific maximum is 1.965 mV for charge and 0.174 mV for rest. Switch, t80 and final cutoff movements reach 2.21, 1.04 and 8.46 s. Both raw and phase-specific tables are retained.

Opening a blocked wall on the same geometry lowers the 900 s voltage by 13.1–24.1 mV and the average solid lag by 664–1221 mol m⁻³. It delays the 4.2 V switch by 29.9–53.1 s and shortens time to 80% by 13.0–26.1 s. Each matched request delivers 2.5 Ah by 900 s. The earliest new crossing occurs at 1318.25 s and the latest at 1354.41 s. All are 418.25–454.41 s late. Changing size weakens the wall effect in the homothetic check. See Size_effects.csv.

The target requires 3.60724 Ah and 14.42896 A average. The 10 A model reaches 58.51356%, leaving 0.82946 Ah or 21.48644 percentage points. The previously simulated 14.43 A conditions leave the common support after about 34.37–36.06 s. Their later endpoints cannot qualify 900 s performance. These are model-domain statements only.

## Recommended next decision

First measure the polarization response through a short pulse, rest, and the voltage-limited taper in a new, fully documented MJ1 study. Record initial inventory, prior discharge, current, voltage, temperature and exact transition clocks. Use the frozen empirical rate model and score both deadlines by cell. For the geometry decision, acquire one more independently indexed particle series with a known observation plane, registered concentration response and a constrained local reaction distribution. Revisit the active wall fraction and the local kinetic law before a design search. Preserve blocking and open twins as controls. No candidate ranking is supported.
