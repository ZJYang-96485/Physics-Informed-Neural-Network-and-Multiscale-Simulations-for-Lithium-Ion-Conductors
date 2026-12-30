# From signed facet current to charging voltage

[Decisions](DECISION.md) · [Mechanics and scoring](METHODS.md) · [D48 contrasts](physics/PAIRED.md) · [Electrode diagnostics](scoring/FINDINGS.md) · [Taper diagnosis](cell/diagnosis.md)

## What changed since 24N

We tested three links separately. First, changing how the particle exchanges lithium changes its surface distribution. Second, an electrode voltage model can use that distribution to predict a waveform under a known current. Third, a full-cell controller must infer its own current after the voltage limit becomes active. Only the first link has a clear mechanistic demonstration here. No measurement assigns our synthetic D48 grain geometry to the Kuhn or Kim records.

The 24N surface reduction and its earlier rest-only and terminal models remain frozen. This checkpoint couples the exterior kinetics to solid diffusion, tests continuous signed histories against the measured charging waveform, and asks whether the candidate adds information after refitting the same electrical terms. It also tests a separately calibrated 37-mode filter after removing 3C from training.

## Charging voltage under a known current

![Voltage and charge on 2327](figures/02_Loaded.png)

**Figure 2. The apparent gain is concentrated near the start of a pulse.** Row a shows measured working potential versus lithium and four prefix-assisted predictions over sustained extracted charge. Row b resolves the reversal and the first 30 seconds. The reversal is about 2 ms before onset and appears at the left edge. Row c gives signed errors at the same times, with the integrated coupled error in orange. Row d shows the model's equal-arm surface voltage excess before fitting. Time zero is the first sustained extraction sample. Vertical scales in a and b vary by pulse. The electrical and both spherical predictions often coincide with the fitted 3D curve. [PDF](figures/02_Loaded.pdf) · [Coordinates](scoring/final/load.csv.gz)

The lowest matched evaluation error was 3.214 mV for coupled 3D. The area sphere had 3.289 mV and the volume sphere had 3.261 mV. The area sphere was selected in development. Against it, the gain in the first third was 0.227 mV. The middle third changed by +0.002 mV and the last by −0.004 mV. Pulse 25 had the largest integrated error at 9.584 mV. Pulse 36 finished roughly 15 mV below measurement. The similar surface signal on 10, 27 and 36 cannot explain the changing loaded voltage at a repeated 0.5 mA command. The 1 mA pulses also last longer, so current and duration are confounded.

The coupled model improved 10 of 12 later pulses, but the paired margin over the selected sphere spans −0.0315 to +0.1812 mV under the specified sensitivity screen. Temperature, mesh and placement contribute 0.0547, 0.0337 and 0.0120 mV. Broader physical assumptions expand the allowance to 1.764 mV. The constant-property fitted model already had worse development validation loss than the electrical baseline. Extrapolating an affine slope plus a state-dependent gain further raised its later error to 4.634 mV.

The prescribed 3D calculation alone had 271.396 mV absolute error and 6.317 mV with the prefix anchor. The nominal fitted model relied on that anchor. Using only the first anchor throughout the record gave 120.732 mV. An absolute voltage prediction would require an independently supported equilibrium curve and initial state. A related OCP extraction would reuse the target record.

## What the particle actually predicts

![Signed normal current and surface concentration](figures/01_Surface.png)

**Figure 1. Zero net current permits local exchange.** Panels a and b show reaction current density and surface depletion on the same end face, from identical initial inventory under history A. F and R are alternative slow-axis assignments on the same nine grains. B blocks the internal slot and O wets it. The 48³ shifted-zero mesh has 2,008 displayed end-face facets. Clipped cells are colored at their host position with no smoothing. Shared scales preserve the sign. The scale bar applies to all maps. Net particle current includes every wet face, including any wet slot. None of these coordinates are measured. [PDF](figures/01_Surface.pdf) · [Integrated values](physics/maps.csv)

In the blocked F case, immediately after interruption the integrated positive and negative currents are +0.210 and −0.210 pA. Opposing flows remain after 2 s. No lithium disappears. The surface trace can change at interruption because the surface law is solved again while stored solid composition remains fixed. This is a surface result. There is no registered measurement of an interior vector field.

A and B exchange the first 90 s high and low current segments, ending with the same final 60 s at 0.5 mA and the same 0.1425 C removed. The mean A−B difference is −111.96 ± 20.83 µV at last load. The earlier high step gives more time to relax. At 120 s the A−B recovery contrast is −81.94 ± 51.82 µV. Robin also retains memory. The two laws differ in this contrast by just +9.75 ± 122.34 µV. Thus a detectable history effect need not identify the boundary law. These are numerical screening allowances on one parent. A strict paired replay checks one arm. The other arms share its algebraic allowance as a proxy. The 48³ half step, new 64³ challenge and second-parent transport were unavailable at closeout.

## How recovery changes the interpretation

![Recovery and matched history](figures/03_Recovery.png)

**Figure 3. The fitted curve and its endpoint give different answers.** Panels a–c show measured and fitted changes from the +2 s value on three evaluation pulses. Panel d compares the drop at 120 s for all pulses. Panel e shows improvement relative to the area sphere, with positive values favoring coupled 3D. Panels f and g show the separate synthetic paired histories with mesh, placement, time and algebraic allowances. These bars have no sampling interpretation. [PDF](figures/03_Recovery.pdf) · [Curves](scoring/final/rest.csv.gz) · [Paired contrasts](physics/paired/history.csv)

**Reconciliation with 24N.** On pulses 25–36, the previous mean one-way drop of 0.611054 mV used 64³ and both placements. Keeping only placement zero gives 0.607500 mV. The previous 48³ and 32³ values there were 0.601587 and 0.583438 mV. The continuous 24O Robin clock gives 0.584332 mV at 32³ and 0.602488 at 48³. The residual 32³ difference is 0.894 µV and shrinks to 0.448 µV with both clocks halved. This implicates step size, although implementation differences remain. See the [paired resolution table](physics/bridge.csv).

With the same 24O forcing, tangent-matched kinetics gave 0.584923 mV. Fully coupled nominal kinetics gave 0.487857 mV, 0.487518 on half steps, 0.501929 on the other placement and 0.500401 at 48³. The assumed exchange scale matters. The mean physical result accounts for just 22% of the observed 2.208856 mV. The fitted mean is approximately 4.44991 × 0.487857 + 0.09337 = 2.26429 mV. The first term rescales the transport feature and the second comes from the refitted electrical response. The absolute drop error still exceeds the sphere's. With a shared, predicted electrical endpoint the sphere wins on waveform error too, 0.270 versus 0.305 mV.

Doubling the equilibrium slope raises the unscaled coupled mean to 0.914 mV, halving diffusivity to 0.785 mV and decreasing loading by 20% to 0.619 mV. None independently closes the gap. Electrolyte gradients, reference drift, nonuniform reaction depth, uncertain inventory and state-dependent equilibrium remain candidates. The available record cannot identify them separately.

**Reduction check.** The archived flat and matched-end replays reproduce all 16 prior wave screens across placements. The prior doublet exception stays in force. Across 144 arm–pulse combinations the 37-mode RMS discrepancy against the 48³ Robin lag is 0.530 mol m⁻³ at last load, 0.813 at +2 s and 0.056 at +120 s. At last load alone changing from Robin to coupled dynamics changes the lag by 23.53 mol m⁻³ RMS. The reduction's error near onset is much larger relative to the small signal there. These event checks cannot qualify a new full waveform or recover local directions. [Event analysis](physics/lag_errors.csv)

## Current prediction under a voltage limit

![MJ1 taper response](figures/04_MJ1.png)

**Figure 4. A voltage clamp can hide a large current error.** Panels a–c follow Cell 5 at 3C from its measured prefix through the free forecast. The cutoff is 240 s, and the markers locate the 4.1995 V onset proxy. Added charge uses the 240 s counter as origin. Panels d–f show individual onset times, taper MAE and signed charge errors. An orange triangle marks a forecast with no 3C calibration trajectories. The bottom arithmetic refers to the separate 5.1532 Ah design. [PDF](figures/04_MJ1.pdf) · [Coordinates](cell/scores/plot.csv)

All four cells favored the historical same-rate trajectory at 3C. The 37-mode controller matched the area controller because the nonnegative memory gain reached its lower bound. Electrical and state terms already explain 97.25% of that feature, rising to 97.45% without 3C. A small advantage over the two-pole electrical model alone does not clear the other controls. At 2C no taper appeared before 900 s. At 2.5C the paired intervals versus the same-rate mean include zero.

Excluding 3C reduces the mean onset error from 19 to 15.5 s yet increases the shared-taper overdelivery from 61.68 to 81.61 mAh. Even after aligning by onset, current errors are 0.465 and 0.752 A. The model at the measured states underpredicts voltage at 900 s by 66 and 106 mV. During free prediction the controller compensates in part by driving excessive current. This accounting explains the near-perfect voltage at the limit without attributing the discrepancy to a particular material. All 12 test commands exceed the archived 5.1132 A conditional D48 applicability ceiling. The terminal experiment tests a mathematical memory filter only.

## Decisive measurement

1. Reserve independent indexed electrodes and hold access blocked. Measure loading, wetted area, initial stoichiometry and temperature independently. Preregister measured orientation groups, include blank and reference-drift controls, and keep each electrode together across all splits. No eligible second record emerged from the [local audit](scoring/ELIGIBILITY.md).
2. Cross current and duration at the same initial inventory, then add equal-charge A/B histories. Record native signed current, electrode potential against an independent reference, temperature and precise interruption times. The area sphere has no orientation term at fixed area. For A and blocked access, the simulated F−R contrast is −116.31 µV at 120 s. Conservative summation over separate endpoints leaves 64.17 µV after numerical sensitivity. At 30 s only 2.14 µV remains. These are planning scenarios for D48. The median absolute difference between fitted sphere and coupled recovery predictions on the measured late record is 114.82 µV at 120 s and 116.18 µV at 30 s. Neither difference establishes a true signal in another specimen.
3. Four readings enter a difference of drops. A 5 µV allocation **per reading** costs 20 µV worst case. On the measured ±1 s secants, 476.74 µV/s at +2 s and 95.35 µV/s at +120 s imply 10.49 and 52.44 ms respectively for a 5 µV timing contribution per reading. Native sample brackets can imply 0.524 ms because a roughly 191 µV step spans one sample. Independently verify sub-millisecond synchronization, voltage resolution and drift. A separate 20 µV timing allowance and 20 µV reading allowance leave about 24 µV for all other effects at 120 s. This budget fails at 30 s. The [planning table](physics/design.csv) gives an alternative equal split of the entire residual budget. No population variance or defensible power estimate follows from one electrode.
4. Freeze models and score independent specimens before interpreting flux. For a cell claim, also require both electrode potentials, independently measured active loading and thermal data through a genuinely new taper protocol. Local vector validation would additionally require registered spatial observations.
