# Why a nearly perfect terminal voltage can conceal the wrong current

**At 900 s the terminal voltage missed by just −0.125 mV, while the mean current error was +1.118 A.** On all four 3C tests the model was already limiting voltage, so current absorbed much of the model error. Removing 3C from training made the current error +1.568 A at the same mean voltage error. The rates, held cells and C/20 reference all come from the initial characterization in [Kim et al. v1](https://doi.org/10.17632/75dyz5mt6d.1). The [reader and model description](README.md) gives the transformations and units.

## Primary decisions

The table gives mean absolute added-charge error in mAh and taper-current error in A. Four cells contribute to each charge result. Four contribute to each observed taper at 2.5C and 3C. At 2C every observed and predicted onset was censored at 900 s. No missed or false event occurred.

| Calibration and test | 37 modes, area, sphere or seven modes | Electrical | Same-rate mean |
|---|---:|---:|---:|
| All rates, 2C | 0.0370 / undefined | 0.0370 / undefined | 0.0354 / undefined |
| All rates, 2.5C | 3.352 / 0.1674 | 3.372 / 0.1682 | 3.242 / 0.0959 |
| All rates, 3C | 63.375 / 0.7356 | 63.660 / 0.7389 | 7.725 / 0.0841 |
| Lower rates only, 3C | 82.847 / 0.9616 | 86.290 / 1.0017 | Ineligible |

These grouped models agree to the displayed precision. The [full results](scores/summary.csv) include signed biases, medians, worst losses, endpoint errors and secondary metrics. The 2C current command largely fixes charge and the small charge loss coexists with a 28.26 mV suffix voltage MAE. At 2.5C the same-rate control minus 37-mode gains are −0.110 mAh [−3.518, +4.995] and −0.0715 A [−0.1395, +0.0422]. At 3C the corresponding differences are **−55.650 mAh [−63.089, −43.127] and −0.6515 A [−0.7169, −0.5306]**. Every 3C cell favors the same-rate control. It relies on training trajectories at exactly that rate.

The electrical controller does worse at 3C. The 37-mode filter gains 0.285 mAh [0.269, 0.308] and 0.00332 A [0.00309, 0.00367] against it, increasing to 3.443 mAh [3.246, 3.731] and 0.04009 A [0.03739, 0.04447] after excluding 3C. Yet the paired gains against area in both regimes are smaller than 10⁻¹⁰ mAh and 10⁻¹² A in magnitude. Neither regime passes the joint screen. Tiny positive differences against the lower-rate sphere, about 6.5 × 10⁻⁹ mAh and 7.6 × 10⁻¹¹ A, exceed a half-step-only allowance but lie below numerical replay tolerances. They reflect a near-zero fitted sphere gain. The [paired intervals](scores/paired.csv) and [raw cell differences](scores/scatter.csv) retain these values without rounding. Four previously examined cells support a descriptive comparison only.

| Cell | Measured onset, s | Onset all / lower, s | Signed charge error all / lower, mAh | Taper MAE all / lower, A |
|---|---:|---:|---:|---:|
| 5 | 587 | 607 / 603 | +62.99 / +83.30 | 0.724 / 0.958 |
| 6 | 589 | 611 / 608 | +66.26 / +85.95 | 0.768 / 0.995 |
| 7 | 583 | 606 / 603 | +68.81 / +89.58 | 0.781 / 1.017 |
| 8 | 602 | 613 / 609 | +55.45 / +72.56 | 0.670 / 0.877 |

These 3C [forecasts](scores/per_case.csv) use the 37-mode backward Euler law. Plot coordinates in [plot.csv](scores/plot.csv) are every 5 s plus event neighborhoods. Added charge is relative to 240 s, so earlier recorded values are negative. The [half-step test](scores/sensitivity.csv) changed no sampled proxy and moved the two primary scores by at most 0.000571 mAh and 0.00000343 A across controller cases. Switching the 37 modes to exponential updates with their own fit also left results unchanged to the displayed precision. Using a 1% current decline instead of the voltage proxy changed the 3C taper losses to 0.7387 and 0.9659 A.

## Why the new filter did not help

The [37-mode column](forecast/conditioning.csv) has full design rank with six base columns, yet those base terms explain 97.25% of its training variation and 97.45% without 3C. Its [correlation](forecast/correlation.csv) with the old seven-mode feature exceeds 0.99998 in both regimes. Only 0.478 and 0.402 A RMS respectively remain after projection onto the base. With all six area coefficients interior, the derivative of training voltage MSE at zero added gain is twice the mean product of area residual in mV and filter output in A. Its values are +5.158 and +0.835 mV² per mΩ. Positive derivatives at the boundary of this convex fit put the constrained optimum at zero. The [profile](forecast/profile.csv) confirms that a fixed 1 mΩ gain after refitting base terms raises training RMSE from 16.464 to 16.627 mV or from 12.718 to 12.757 mV.

For positive weights w and gain g, the branch voltages u = gwz obey u′ = (τu + hgwJ)/(τ+h). This is the same update as a set of positive RC polarization terms with resistances gw. Zero-weight branches contribute nothing. [Independent voltage-state calculations](forecast/rc_identity.csv) over 64 cases, including a nonzero 1 mΩ probe, agree within 5.0 × 10⁻¹¹ A and 3.35 × 10⁻¹² V. Terminal agreement alone cannot identify a grain mechanism. A gain at zero does not rule out physical solid diffusion.

## Switch timing and decay

At 3C, excluding 3C from fitting reduced onset MAE from 19.0 to 15.5 s while worsening the forecast of current. Signed charge errors split on the original clock as follows. Values in mAh are averages across the four cells.

| Training | Before either onset | Unequal phase | Both tapering | Counter residual | Total |
|---|---:|---:|---:|---:|---:|
| All rates | +0.010 | +1.683 | +61.684 | −0.002 | +63.375 |
| Lower rates | +0.010 | +1.225 | +81.614 | −0.002 | +82.847 |

The first three terms integrate predicted minus measured current on consecutive intervals separated by the two proxy times, divided by 3.6. The residual adds the difference in counter versus integrated charge discrepancies. Aligning each curve by its own taper onset for a secondary comparison on common support gives 0.4652 and 0.7524 A MAE. Aligned decay contributes +37.31 and +61.49 mAh. Unequal duration, including the displaced tail, contributes +26.06 and +21.35 mAh. The primary losses always use the native time axis.

## What voltage limiting conceals

This [post-score accounting](decomposition/summary.csv) uses measured suffixes only after frozen scoring. No parameters change. Evaluate the same law on observed current, counter, temperature and memory to compute the voltage residual r. At observed onset r averaged −17.14 mV with all rates and −11.16 mV with lower rates. At 900 s it had grown to −66.05 and −106.45 mV. The table adds the changes from substituting the free forecast into the law, current first. It shows why a voltage check alone misses the discrepancy.

| 900 s, mean mV | r | Current | Charge including interaction | Temperature | Filter | Net error |
|---|---:|---:|---:|---:|---:|---:|
| All rates | −66.05 | +61.30 | +16.50 | −11.87 | ≈0 | −0.125 |
| Lower rates | −106.45 | +108.34 | +22.35 | −24.36 | ≈0 | −0.125 |

For each sample of shared taper, divide the net error minus r and the noncurrent terms by the positive secant slope of the series and asinh current terms. Integrate the resulting current differences in mAh. The law residual accounts algebraically for +59.42 of +61.68 mAh with all rates and +72.63 of +81.61 mAh without 3C. Changing charge first allocates the current–charge interaction differently, giving +59.25 and +72.12 mAh. [Voltage](decomposition/voltage.csv) and [current](decomposition/current.csv) identities close separately. This diagnostic cannot isolate the causal role of electrolyte, contacts, temperature or either electrode.

## Transfer and physical bounds

The full development ranges are 1.1653–10.5006 A, 0–2.3871 Ah and 25.12–65.13 °C. Removing 3C lowers the upper bounds to 8.7503 A, 2.1626 Ah and 57.64 °C. The four measured 3C steps exceed the reduced current and charge bounds and three exceed its temperature bound. The full calibration also sees a small current exceedance in Cell 6 and a capacity exceedance in Cell 8. All four 37-mode forecasts exceed the corresponding dynamic charge ranges late in the step, within the separate 3 Ah low-rate reference grid. [Measured](scores/support.csv) and [predicted](checks/predicted_support.csv) ranges show the first departures. This is protocol extrapolation.

The conditional all-active positive volume ceiling is 4.19900106 cm³, from 2 × 0.615 m × 0.058 m × 71 µm × (1−0.171). Applying each archived D48 arm's supported current density times wet area per volume yields 5.113216 A. All **12 of 12** held charge steps exceed this ceiling at step start. With unity positive Faradaic share the archived mean concentration range gives 0.63489 Ah, exceeded at 218 s for 3C. [Support checks](scores/domain.csv) cover every arm. Unknown loading, initial stoichiometry, depth distribution, internal temperature, reference and specimen assignment also preclude physical transfer. A decisive test needs new cells with an independent electrode reference and known active loading, recording current, temperature and both electrode potentials through taper on a protocol excluded from all calibration.
