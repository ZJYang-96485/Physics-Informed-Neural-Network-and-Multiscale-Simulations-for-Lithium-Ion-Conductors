# A change of orientation is measurable in the calculation, but its sign depends on the network

[Signed flux, voltage and detection](physics/orientation.pdf) · [Grain contributions](physics/compensation.pdf) · [Governing equations and data dictionary](physics/METHOD.md) · [Full signed comparisons](physics/screen.csv.gz) · [Solver audit](physics/audit.csv.gz)

## Fixed intervention without experimental voltage calibration

F and R assign the slow diffusion axis differently in the **same** nine-grain solid. B keeps the slot blocked and O wets its walls. The active solid, charged inventory and final current are identical. A and B in the **history** column denote two orders of the first two current levels, independent of access. The comparison is synthetic. Changing access changes both reaction location and accessible area.

The first table gives history A at 240 s. Each entry lists unshifted and half-cell-shifted 64³ estimates, followed by the common numerical allowance, all in µV. The interaction is the wetted contrast minus the blocked contrast. It is evaluated within parent before any comparison across networks.

| Network | F−R blocked | F−R wetted | Interaction |
|---|---:|---:|---:|
| D48 | −234.90 / −234.21 ± 11.95 | −79.71 / −79.80 ± 9.98 | +155.19 / +154.41 ± 21.93 |
| D240415 | −150.84 / −150.74 ± 9.50 | −44.07 / −44.30 ± 10.45 | +106.77 / +106.44 ± 19.95 |
| D240416 | +31.49 / +30.80 ± 9.58 | **−5.08 / −5.40 ± 9.58** | −36.57 / −36.20 ± 19.16 |
| D240417 | −233.19 / −232.86 ± 10.04 | −40.96 / −41.26 ± 9.50 | +192.23 / +191.60 ± 19.54 |

All four blocked contrasts and interactions clear their sign screens. The D240416 wetted sign is **unresolved**. The same pattern holds under history B, with unshifted blocked F−R of −274.38, −179.25, +43.79 and −270.55 µV. Its D240416 wetted values are −9.56 and −9.87 µV with a 10.20 µV allowance. A universal advantage for F would contradict this test.

The A−B history effect is more consistent. Across networks the four-arm mean A−B at load ranges from −111.96 to −97.73 µV. The +2 to +120 s voltage-drop difference ranges from −82.03 to −73.07 µV and keeps its sign using separate endpoint allowances. Moving the first rest observation to +10 s yields −69.54 to −61.93 µV. Earlier high current in A allows more redistribution before interruption. These are equal-arm summaries of imposed histories, without independent replications within a network.

## Absolute response and signed exchange

D48, history A, 64³ placement 0. All arms have mean occupancy 0.79320724 and loaded net current 1.82408 pA per modeled particle. The last column is the surface integral over **only the positive-current faces** at the first zero. An equal inward current cancels it.

| Arm | Loaded potential (mV) | Area-mean surface concentration (mol m⁻³) | Slot current under load (pA) | Outward exchange at zero (pA) |
|---|---:|---:|---:|---:|
| FB | 4003.173 | 50013.8 | 0 | 0.215 |
| RB | 4003.408 | 49998.9 | 0 | 0.257 |
| FO | 4002.863 | 50025.2 | 0.294 | 0.221 |
| RO | 4002.943 | 50020.2 | 0.396 | 0.255 |

The wetted wall carries part of the applied current, reducing depletion on the rest of the surface. The instantaneous zero-current constraint allows local lithium exchange. The first figure shows **signed normal flux** on a 32³ end face, the separate 64³ voltage calculation, and the observation screen. Grain outlines come from cell assignments. White represents near-zero flux. The spot checks include 872 end-face locations and 141 slot locations per arm. Reconstructing the nonlinear surface law from saved concentrations and potentials agreed to better than $10^{-9}$ A m⁻². Reconstructing the same owner concentration from loaded and zero-current traces agreed within $10^{-7}$ mol m⁻³.

## Why D240416 reverses

The [secondary plan](physics/DIAGNOSTIC_PLAN.md) was recorded after the 48³ reversal was seen. It does not change the primary decision. For each network, let $v(S)$ be the last-load voltage for the set of grains changed from R to F. Only the $k$ grains with unequal assignments enter. The [code](physics/grains.py) averages the marginal change over all orders

$$
\phi_i=\sum_{S\subseteq G\setminus\{i\}}
\frac{v(S\cup\{i\})-v(S)}{k\binom{k-1}{|S|}}.
$$

The sum equals the full F−R change. The [352 endpoints](physics/marginals.json.gz) comprise both access conditions on 64, 16, 32 and 64 subsets respectively, including four reused D48 endpoints. All use 32³ placement 0 under A. The [grain table](physics/grains.csv) records every contribution and its range over the other assignments. The [sums](physics/attribution.csv) close within $3\times10^{-14}$ µV at stored precision before display rounding.

- On blocked D240416, changing the slow axis of grains 2 and 4 from y to x contributed +46.44 and +38.34 µV. Grain 3 contributed −47.57 µV. The positive and negative totals were +86.44 and −52.55 µV. Their +33.89 µV net is consistent with the positive fine-grid result.
- With the same slot wetted the positive total fell to +23.29 µV against −27.53 µV. The −4.24 µV coarse net is small. The 64³ allowance covers zero. The [second figure](physics/compensation.pdf) shows how substantial opposing terms can coexist with a small terminal difference.
- The geometric sum $\sum_{f}A_f[(n_f\cdot e_F)^2-(n_f\cdot e_R)^2]$ measures how much more of the wet surface projects onto the slow axes. On D240416 it is positive for both blocked and wetted surfaces, +1.79 and +1.88 µm². A surface-only sign rule misses the competing terms after wetting. This coarse attribution is conditional on the grain partition and transport law. Its individual terms have no demonstrated fine-grid precision.

## Numerical and physical reliability

The [exposure screen](physics/exposure.json) checked 724 prior registry and method files, the 120 archived 24O cases, local solution names and the prior job ledger. D240415 matched its earlier site and geometry digests. Prior work had generated its geometry. No transport exposure for the three added parents appeared in those checks. This conclusion is limited to the inspected catalogs.

The archived D48 32³ pilot matched geometry and signed events. Both histories and four arms passed the same gate. All 120 historical event records remained reproducible at the receipt level. The [independent forward-law solve](physics/independent.py) on the four 32³ A arms differed from the production run by at most $1.09\times10^{-10}$ mV, $6.84\times10^{-9}$ mol m⁻³ of lag and $8.08\times10^{-28}$ A. Its geometry is shared. The manufactured two-volume case includes load, redistribution, rest and reverse forcing.

The 512 distinct event records include historical controls, 32³ variants and complete 48³ nominal, 48³ half-step and 64³ nominal paired panels. There were no rejected steps in these records. Peak dimensionless absolute errors were $2.83\times10^{-14}$ in mean inventory and integrated extraction, $1.71\times10^{-9}$ for local balance, $2.22\times10^{-9}$ on sheets and $2.00\times10^{-8}$ for boundary kinetics. The largest normalized global balance discrepancy was below $1.28\times10^{-10}$. Recorded occupancy extrema were 0.78910 and 0.79496. No case required clipping. These checks establish discrete consistency only.

The [mesh and clock screen](physics/screen.csv.gz) sums worst absolute changes and algebraic allowances arm by arm. For example, D48 blocked A moved from −241.51 µV at 32³ to −236.81 at 48³, −236.86 at the 48³ half step, then −234.90 at 64³, all unshifted. Parent-to-parent spread is a separate quantity. At 32³, reducing or increasing exchange by a factor of ten changed the blocked value to −329.20 or −196.70 µV. Halving or doubling diffusion gave −364.91 or −153.90 µV. These are one-at-a-time sensitivities without fits or probabilities. [All settings](physics/effects.csv.gz) include both histories.

The specific-area-matched sphere has zero F−R by construction. The legacy [Robin boundary](physics/robin.csv.gz) gave −304.62, −185.73, +41.61 and −275.74 µV for the four unshifted blocked A cases. Its direct [coupled-minus-Robin difference](physics/boundary_difference.csv.gz) was +69.71 ± 26.70 µV on D48. The −10.12 ± 21.76 µV law difference on D240416 was unresolved. The signs of the blocked contrasts agree across those laws even though the amplitudes can differ substantially. The additional matched-resolution law study is secondary. It sums the two law allowances, using the common solver floor and the tightening test on coupled D48. It cannot decide which kinetics a real electrode follows.

## Can a measurement detect the effect?

The [blind challenge](detection/README.md) locks development to an older D48 mesh. Truth is from separate 48³ half-step and 64³ simulations of D48 and D240415, each at two placements. The two additional networks test physical generalization only. Each simulated condition uses 4,096 trials and both sphere and RC nulls. A successful design requires the upper 95% false-positive bound at or below 5% and the lower detection bound at or above 80%. The thresholds below are the smallest passing **tested** magnitudes, without interpolation. Larger injected multiples are design scenarios.

| Blocked A, 64³ placement 0 | ±5 µV reading | 191 µV quantization | Combined nuisance |
|---|---:|---:|---:|
| D48 detection | 100% | 33.54% | 5.54% |
| 95% Wilson range | 99.91–100% | 32.12–35.01% | 4.88–6.29% |
| Smallest passing magnitude | 23.5 µV | 469.8 µV | 704.7 µV |
| D240415 detection | 100% | 13.04% | 1.51% |
| 95% Wilson range | 99.91–100% | 12.04–14.10% | 1.18–1.94% |
| Smallest passing magnitude | 30.2 µV | 452.5 µV | 1206.7 µV |

At 191 µV steps neither null generated calls at these settings. Coverage of the nominal intervals still fell to 90.9% and 87.0%. Separate arm drift degraded detection even when common drift canceled. A constant reference offset cancels in a pre-subtracted rise. A hidden −300 µV reference **step** on both F channels after the initial reading generated false alarms in every null trial. Its apparent 100% detection is unusable. These calculations describe the [declared scenarios](detection/PLAN.md) and their [per-test outcomes](detection/tables/summary.csv.gz). Neither interval coverage nor success on a quiet synthetic signal establishes measurement accuracy.
