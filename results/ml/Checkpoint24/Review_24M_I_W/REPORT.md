# Does the reduced particle retain the surface response that matters for charging?

**For the two 900 s synthetic schedules, yes. For a short pulse or an experimental taper forecast, the evidence is insufficient.** A blocked or wet slot changes how much grain orientation affects surface lithium. The averaged response reproduces most of that contrast even where pointwise flux remains unresolved. This distinction matters when using a model to choose among structures.

[One-page decision](DECISION.md) · [Physical equations](METHODS.md) · [Experimental evidence](ELIGIBILITY.md) · [Checks](checks.csv) · [Offline replay](REPLAY.md) · [Poster decision](POSTER_DECISION.md)

## 1. What the measured cell tells us

Four previously studied LG MJ1 cells first reached the sampled voltage-limit proxy after 584–602 s at 3C. The proxy came later at 2.5C and remained absent through 900 s at 2C. A model that could predict this transition would help explain why commanded current cannot always be sustained. Several sources of polarization affect terminal voltage. The measurements do not identify the role of any particular simulated grain network.

During charging, lithium leaves the cathode. Define surface lag as bulk mean lithium concentration minus the solid-side mean over reacting facets. At the same inventory, a larger positive lag means greater surface depletion. The analysis keeps its magnitude, the local signed flux and the cell voltage as three separate observables.

## 2. How much does access change the orientation effect?

D48 is a single nine-grain geometry. F and R assign different slow axes, giving volume-mean radial mobility fractions of 0.800 and 0.650 relative to the fast diffusivity. B blocks the slot. O admits exchange over its whole wall. Positions, solid volume, intrinsic diffusivity, uniform initial state and external law are fixed. The wet area rises by 20.01%, so the mean current density falls by 16.68% at equal extraction. Each Pulse25 case delivers exactly 0.053580 Ah for the artificial layer. Equal charge is imposed by the forcing.

**At 900 s the magnitude of the F minus R lag difference fell by about 64% on wetting.** Values below are in mol/m³, with separate mesh placements. The interaction is the open difference minus the blocked difference. The last column spans both pointwise numerical sensitivity intervals.

| Pulse25 contrast | 64³ placement 0 | 64³ placement 0.5 | Reduced v1 | Direct envelope |
|---|---:|---:|---:|---:|
| F − R, blocked | −87.29 | −87.20 | −84.10 | −89.08 to −85.40 |
| F − R, open | −31.72 | −31.64 | −31.10 | −32.67 to −30.69 |
| Change on opening | +55.58 | +55.56 | +53.00 | +52.81 to +58.32 |

The model gets the direction right. Its blocked contrast lies outside the direct envelope even though the interaction falls inside. Whole-curve success does not guarantee exact recovery of each contrast. [All events and equal-inventory comparisons](results/contrasts64.csv) retain both placements and the [first reference](results/contrasts48.csv).

The altered solution matters more than which facets enter the average. At placement zero, opening reduces F lag by 20.09 mol/m³. A 26.15 reduction at the exterior is partially offset by a −6.06 slot weighting term. In R these contributions reinforce each other, 65.02 + 10.65 = 75.67 mol/m³. With the same wet area but one-quarter slot exchange, the 48³ R lag at 900 s rises from 84.84 to 108.54 mol/m³. F changes from 53.38 to 54.24, less than the sum of the allowances. This [sensitivity](results/weak48.csv) is conditional on the inherited linear interface.

### Why the recent history matters

At 240 s both histories have the same bulk concentration, 48,953.67 mol/m³. Pulse25 had a stronger initial extraction followed by 120 s at rest. Loop25 continued at the lower rate. [Across both placements and all four arms](results/matched_inventory64.csv), resting reduced lag by 365.50–577.87 mol/m³. The largest summed allowance was 6.42 mol/m³ or less. A bulk-only state would miss this difference.

At 122 s the R open slot carries +0.708 pA and the exterior −0.708 pA on the nominal placement at 64³. Summed locally positive and negative currents are +2.248 and −2.248 pA. The blocked wall carries exactly zero. A common bath permits redistribution at zero terminal current. This is an [integrated consequence of the model](results/access64.csv), without a validated local trajectory or an assigned electrolyte.

## 3. Surface qualification and sensitivity to feedback

The fixed [analysis plan](PLAN.md) requires every case to pass at both placements, with reference signal above eleven times its allowance. The relative test adds the mesh and step allowance to the error and subtracts it from the signal. The endpoint criterion is 631.04 mol/m³. The first two columns below identify the higher grid and schedule. Means average the eight arm and placement pairs per row. Maxima are worst individual values.

| Reference | Drive | Cases passing | Mean raw RMS error | Max guarded error | Max guarded event error (mol/m³) |
|---|---|---:|---:|---:|---:|
| 48³ | Pulse25 | 4/4 | 1.45% | 4.13% | 104.61 |
| 48³ | Loop25 | 4/4 | 1.08% | 3.05% | 52.31 |
| 64³ | Pulse25 | 4/4 | 2.04% | 3.71% | 96.02 |
| 64³ | Loop25 | 4/4 | 1.62% | 2.89% | 48.02 |

[Primary](results/scores48.csv) and [refined](results/scores64.csv) tables preserve the errors and reference movement. The largest guarded error across every tick was 119.34 mol/m³ on the primary comparison and 112.69 mol/m³ on the refined comparison. The raw error rises under refinement even as the guard contracts. The reduced response was fitted to a coarse representation. No continuum guarantee follows from this sequence. Halving and [subdividing steps at changes](results/jumps48.csv) to 0.125 s shifts transient lag by up to 15.37 mol/m³. Inventory is unchanged. Full signed differences are available under `results/intervals`.

The independent seven-mode implementation and the original reference agree over 3,600 interval-depth rows. Loop25 uses an artificial 4.2 V law. Its reduced switch endpoints are 420, 454, 366 and 432 s in FB, FO, RB, RO order. One-second stepping moves the endpoint by at most 1 s. Replaying the currents directly fixes delivered charge by construction. At 48³ the resulting toy voltages peak 0.083–0.161 mV below the limit. Re-solving the controller with direct states shifts the switch by 0–2 s and adds 0.0349–0.0529 mAh. [Feedback](results/feedback.csv) and [common time and charge](results/feedback_overlap.csv) test the controller implementation only. A new drive must be checked on its own history.

## 4. A counterexample at short times

The full-window score dilutes early error. The [64³ prefixes](results/prefix64.csv) clear the relative test in 0/16 cases at 10 s, 6/16 at 30 s and 16/16 at 60 s. Those are repeated prefixes, with no universal minimum duration established. A five-depth plumbing test replayed the first, middle and last depths directly. A 6 s extraction and 6 s rest in FO missed even with 0.25 s steps and the 64³ reference, yielding 16.95% and 22.36% guarded error. See [shift zero](checks/short0.csv) and [shift one half](checks/short1.csv).

A [separately locked test](FAST_PROTOCOL.md) fitted nine nonnegative modes on a single step per arm at both 32³ placements. The four fits used approximately 62.45 sampled CPU seconds. The coefficients and forecasts were [frozen](FAST1/lock.json) before a new 24 s doublet. Mean raw error fell from 17.46% to 13.21%, but the worst guarded error fell only from 27.14% to 24.67%. **Both models failed all eight arm-placement tests** despite absolute errors below the absolute limit. The [short contrast MAE](FAST1/contrasts.csv) fell from 9.60 to 5.88 mol/m³, while long Pulse25 and Loop25 contrast errors rose from 1.67 to 1.92 and 0.80 to 2.88. The original v1 remains restricted to the tested long schedules. FAST1 is a failed transfer test. No post-test retuning was done.

## 5. What a sphere fit can and cannot identify

Using the 64³ placement-zero Pulse25 lag, fit only the first 240 s and continue with memory intact. The [independent fits](results/sphere_sensitivity64.csv) change apparent diffusivity at fixed crystal mobility.

| Arm | Volume radius D | Area radius D | Later lag error |
|---|---:|---:|---:|
| FB | 2.684 | 1.991 | 10.73% |
| FO | 3.668 | 1.889 | 13.22% |
| RB | 1.824 | 1.353 | 9.73% |
| RO | 3.041 | 1.566 | 15.66% |

D is in 10⁻¹⁵ m²/s. A homogeneous sphere identifies the combination radius squared over diffusivity. Replacing the volume radius with 3/a reverses the inferred wetting trend for F while reproducing the same fitted time scale. Neither apparent value should replace the intrinsic tensor. [Fit and later traces](results/sphere) support an independent Mac comparison. No real voltage was fitted.

## 6. Why no local flux map qualifies

The signed vector test compares the 32³ prediction with higher grids at matching clocks. Native comparisons use common intersection volumes. Binned comparisons conserve integrals onto common coarse cells. All entries below are medians for all solid. Resolution counts refer to the reference and guarded passes require both resolution and error criteria.

| Drive and reference pair | Native resolved | Native raw error | Binned raw error | Binned resolved | Binned passes |
|---|---:|---:|---:|---:|---:|
| Pulse25, 48³/64³ | 0/36 | 17.54% | 10.03% | 30/36 | 0/36 |
| Loop25, 48³/64³ | 0/32 | 14.74% | 8.20% | 32/32 | 0/32 |
| Pulse25, 64³/96³ | 0/24 | 18.51% | 10.07% | 24/24 | 0/24 |

The 96³ subset covers all four arms at 120, 122, 240, 480, 720 and 900 s, one placement. It revisits the same solid and clocks. The [spatial results](spatial/comparisons.csv) do not support treating these counts as independent replications. Median 96³ native raw vector discrepancy rises from 18.51% overall to 30.73% near grain boundaries. For Jx it rises from 20.85% to 36.20%. Median angular difference above the floor is 5.55° and upper-decile intersection over union is 0.673. Good directional alignment alone cannot validate amplitudes.

[Facet reconstruction](spatial/high_faces.csv) gives median RMS normal discrepancies of 0.073 µmol m⁻² s⁻¹ on inclined surfaces and 0.172 on slot surfaces at 96³. Use exact conservative face currents for balances. A cell moment projected onto a dry face can imply a spurious normal current. In the [manufactured oblique test](checks/oblique.json), the full tensor gives −0.26374 against −0.32051 with the two-point normal closure. The omitted tangential term can persist after refinement. Reference movement, piecewise representation and constitutive approximation are confounded here. Assigning a residual to ML alone would be unjustified.

For planning imaging, nominal edge-minus-core concentration ranges from −1979 to −1161 mol/m³ at 120 s and −550 to −179 at 900 s. Averaging the four projected standard deviations at 120 s gives 543 mol/m³ without blur and 470 at 149.6 nm assumed Gaussian width. [Radial](results/radial.csv), [angle](results/gradient_angles.csv) and [projection](results/projection.csv) outputs are numerical observables. No optical or X-ray calibration maps these diagnostics onto a held specimen.

## 7. Which model preserves a design comparison?

D119–D124 form six previously exposed numerical networks. Training used D48 and D111–D118. Reanalysis keeps whole networks together, with 48 histories and 24 orientation comparisons per method. Both placements contribute to each comparison.

| Frozen predictor | Lag NRMSE | Texture MAE | Wall MAE | Texture within both allowances | Setup per arm |
|---|---:|---:|---:|---:|---:|
| 16³ | 5.71% | 3.26 | 1.66 | 19/24 | 1.04 s |
| 16³ + ridge | 3.47% | 4.83 | 2.07 | 12/24 | 1.05 s |
| 24³ | 2.99% | 2.30 | 1.25 | 21/24 | 3.54 s |

MAE is in mol/m³ at 900 s. All three got 22 resolved orientation signs correct. Both D123 ramp signs remain unresolved. The historical ridge fit used a further 192.9 s. Two-history inference took about 0.85 ms per arm. [Per-network results](history/by_network.csv) and [paired resampling](history/bootstrap.csv) put the ridge change versus 16³ at −2.23 percentage points for curve error (95% interval −2.65 to −1.79) and +1.57 mol/m³ for orientation MAE (−0.75 to +3.59). A population-wide increase in contrast error remains uncertain. The 24³ predictor has the lowest observed errors on both criteria. These small retrospective samples do not establish general superiority or predictive interval calibration.

The [24L audit](history/legacy24L.csv) keeps both underlying 192-row tables and their original subgroups. The legacy direct64 subset passed 1/24 with four unresolved and a 13.28% median guarded error. Matching fixed labels in a separate comparison gave 24/24 and 7.36%. Those different comparisons cannot replace the present local test. All 8,250 [poster source values](history/poster_checks.csv) were independently checked. Keep the supplied evidence and its unresolved markers.

## 8. Evidence boundary and decision

All [57 control checks](checks/controls.csv) succeeded, including deliberate sign, topology, area and state faults. Across 200 audited numerical trajectories or trajectory groups, 89,256 steps met the physical gates. Maximum independent inventory discrepancy was 3.95 × 10⁻¹⁴ or less in fractional capacity. Passing conservation cannot rescue a poorly resolved field. Geometry regenerated exactly on Windows. A previous platform discrepancy remains open until the same comparator runs on that platform.

[Eligibility](ELIGIBILITY.md) excludes the measured pulse and full-cell candidates. A real coupling claim needs common active volume, physical interface, material, temperature, starting history, local currents and an unchanged controller. The independent Mac packet was unavailable at closure. No combined forecast, experimental texture attribution or fast-charge ranking follows. [Run metadata](run.json) and [reproduction steps](REPLAY.md) identify the inputs, computational limits and checks.

### Execution record

Work began 28 December 2026 at 14:18:19 UTC. At the 70-minute reporting cutoff, the monitored workers had consumed 3.625 CPU-hours and the two preservation audits another 0.048 CPU-hours. This is a measured lower bound. The launcher samples omit the CPU time of child processes created inside wrappers. The maximum observed resident memory for one worker was 1,051 MiB. Available system RAM stayed above 13,385 MiB during monitored jobs. Initial free space was 6,030 MiB on C and 5,175 MiB on D, on a shared physical disk. The 10 GiB scratch requirement ruled out GPU work. GPU time was zero. Windows run data, waveforms and selected snapshots remain outside the original archives. The ZIP, its external digest, execution ledger and closing wall-time receipt are beside the packet in the dated run folder.

The first two clean-copy attempts failed in the replay wrapper because an imported module hid the subprocess name and a required JSON import was missing. Both errors were fixed and the third attempt reproduced the nominal surface values exactly on the blocked and open F pair. No acceptance limit changed. Two independent hashes of the protected input inventory and both checkout states agreed. See [job timings](checks/jobs.csv) and [replay results](checks/clean_replay.csv).

**One next experiment.** Obtain one held, reference-electrode cathode pulse and rest on the same indexed specimen with independently observed wall access, active loading, known equilibrium preparation, synchronized temperature and calibrated lithium imaging. Freeze the area-only, sphere and texture predictions before releasing potential. Test the whole transient and the paired difference under a supported material law before attempting cell taper prediction.
