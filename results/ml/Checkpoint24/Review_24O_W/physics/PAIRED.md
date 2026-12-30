# Paired D48 history challenge

**The earlier loading order still affects the voltage after 60 s of identical final current.** For the coupled calculation the four-arm average A−B at end of load was −111.96 ± 20.83 µV. The interruption jumps differed by only +0.14 ± 110.39 µV. The recovery contrast cleared the numerical screen at 120 s and remained unresolved at 30 s. These are simulations on one synthetic parent. The four assignments are conditional scenarios, with no experimental assignment to a grain network.

A applies 1, 0.25 and 0.5 mA for 90, 90 and 60 s. B swaps the first two levels. Both start at x = 0.7949617296261753, remove 142.5 mA·s and end at mean x = 0.793207237128465. At 240 s both draw 1.824079 pA per representative particle before the zero-current solve. The equal-arm nominal coupled end voltages were 4003.101 and 4003.213 mV. The area-mean concentration lag was 7.07 ± 1.32 mol/m³ smaller after A. A had more time to relax from the high-current segment.

## Recovery from +2 s

Define D(t) = V(+2 s) − V(+t). Each entry below is D_A − D_B in µV. The center is 48³ with 0.5 s steps at placement zero. The adjacent column gives the second placement. Allowances measure numerical sensitivity, with no statistical interpretation.

| Law, equal arm weights | 30 s | Shifted 30 s | 120 s | Shifted 120 s |
|---|---:|---:|---:|---:|
| Robin transport with one-way observation | −39.05 ± 64.56 | −39.06 | −91.69 ± 70.52 | −91.70 |
| Coupled BV at tangent-matched exchange | −39.23 ± 65.45 | −39.25 | −92.20 ± 71.55 | −92.22 |
| Coupled BV at 1 A/m² | −35.83 ± 48.59 | −35.82 | −81.94 ± 51.82 | −81.91 |

At 120 s the nominal coupled drops were 403.08 µV for A and 485.02 µV for B. All four [individual coupled contrasts](paired/history.csv) passed the sign screen, with FO marginal. At 30 s only FB passed, and that exception disappeared under the stricter endpoint sum below. The three boundary models agree on the direction of the mean 120 s response. Their **differences between history contrasts** remain unresolved. Coupled minus Robin gives +3.22 ± 113.15 µV at 30 s and +9.75 ± 122.34 µV at 120 s. By contrast, under history A the absolute loaded coupled voltage was 147.17 ± 24.50 µV below the one-way observer. The tangent control uses a lower exchange scale matched at x = 0.60. Its larger interruption jump reflects a different kinetic law. All laws assume an equipotential single layer with no depth-dependent electrolyte polarization.

## Texture and wet access

The [paired contrasts](paired/contrasts.csv) show conditional F−R and O−B at each fixed value of the other factor. Main effects average over the other factor. The interaction is (FO−RO) − (FB−RB). Positive interaction means opening the slot makes the F−R difference more positive. Values below are µV for the nominal coupled law.

| Observable | F−R | O−B | Interaction |
|---|---:|---:|---:|
| A, last load | −158.62 ± 21.22 | −388.09 ± 21.22 | +156.38 ± 42.43 |
| B, last load | −184.18 ± 20.44 | −448.50 ± 20.44 | +183.54 ± 40.88 |
| A, D(120) | −76.13 ± 51.35 | −153.77 ± 51.35 | +80.36 ± 102.69 |
| B, D(120) | −90.12 ± 52.30 | −192.58 ± 52.30 | +97.83 ± 104.59 |

At fixed blocked access, the A recovery F−R was −116.31 ± 49.30 µV. Opening access reduced its magnitude to −35.95 ± 53.39 µV. The change itself did not clear the screen at recovery. The A−B change in the O−B effect was +60.41 ± 41.66 µV at last load and +38.81 ± 103.64 µV at 120 s recovery. Resolving a history effect by itself therefore provides limited discrimination between geometries or reaction laws.

## Numerical scope and portable replay

The [audit](paired/audits.csv) covers 120 of 120 existing JSON records, 103,680 accepted steps, zero rejected. Each of three laws, four arms and two histories has five numerical settings. These are 32³ and 48³ at the two placements (0 and half a cell) with h = 0.5 s, plus 32³ at zero shift with h = 0.25 s. Only these settings are in this packet. No 64³ or 48³ half-step series supports a 24N substitution claim here.

For each observable, arm and history, take the largest absolute 32³ to 48³ movement across shifts, the absolute half-step movement available at 32³, and the largest placement movement across meshes. Add these and a proxy floor of 10⁻⁶ mV per voltage or 10⁻⁴ mol/m³ per lag ordinate. Count two floors for a jump or drop. Neither the one available clock contrast nor the algebraic floor establishes a rigorous error bound. Add allowances using absolute weights across arms, histories and laws. The sign screen requires agreement of both 48³ signs and both magnitudes above the allowance. For D(120), the coupled mean allowance includes 23.806 µV mesh, 2.268 µV clock, 25.744 µV placement and 0.004 µV algebraic contributions. Repeating with separate absolute endpoint allowances gives 54.06 µV at 120 s and 55.29 µV at 30 s. These leave the mean conclusions unchanged.

The [event ledger](paired/events.csv) distinguishes the last loaded state and fixed-inventory first zero at the same clock. Positive signed current denotes extraction. All 720 rest events show opposing surface currents with peak absolute net current below 6.07 × 10⁻²⁸ A. At first zero, nominal FB after A at placement zero and 48³ has ±0.20984 pA in the two signed sums. Blocked slots have zero current. The stored fraction extrema were 0.789324 and 0.794962. Maximum normalized local and sheet residuals were below 1.71 × 10⁻⁹, kinetic residual below 2 × 10⁻⁸, integral and inventory defects below 1.8 × 10⁻¹⁴ and balance and rate defects below 1.11 × 10⁻¹⁰. These are stored solver audits plus independent event checks of schedule, volume scaling, signed current, net extraction and inventory. They do not reconstruct interior fields.

Run `python -B paired.py` here to recalculate and verify all tables in memory from [the compact original receipts](paired/source.json.gz). The initial tabulation checked source stamps and geometry IDs against the locked 24N geometry index. [Summary](paired/summary.json) records input identities and contrast weights in FB, FO, RB, RO order. In [contrasts](paired/contrasts.csv) and [law differences](paired/laws.csv), shift0 and shift1 are 48³ values, coarse0 and coarse1 are 32³, and coarse_half0 is the half-step result. Units are mV or mol/m³. The jump is last load minus first zero, and drop entries subtract the later rest sample from +2 s. The history plot table converts the signed voltage differences to µV. Tabulation and verification took place during closeout using existing simulation results only.
