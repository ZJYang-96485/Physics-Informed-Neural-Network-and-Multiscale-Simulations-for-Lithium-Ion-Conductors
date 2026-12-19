# Checkpoint 24F | Forward models and experimental tests

Read the [one-page verdict](../START_HERE.md) and [evidence assessment](Assessment.md) first. Files cited by basename below are in [results](../results). Numeric units are physical unless marked normalized. The [protocol](../protocol/locked_plan.json) records the fingerprint of the local assignment and the identifiers and hashes of the earlier locks. The standalone original project outline was not located. The archived 23V Senior Design Traceability Matrix and 24C–24E methods give the working scope. The audit of 24D and 24E uses local Git objects at 62566a8 and 4b856e8. Checkpoint 24E's small pilot and its 180-frame final native export have separate roles.

## What counts as an independent observation

| Source and unit | Allowed input and use | Evaluation |
|---|---|---|
| [Kim initial MJ1 workbooks](https://doi.org/10.17632/75dyz5mt6d.1) | Steps 4, 12, 16, 20 and 24 on IDs 1–4 through 1.5C | IDs 5–8 recur at 2, 2.5 and 3C. The outcomes were disclosed previously. |
| [Schmitt charging tests](https://doi.org/10.14459/2022mp1690455) | 3.35 A per C and program only | Ten paired first-period IDs at 0.5 and 1C from one external study, seen in 24E. |
| [MJ1 recovery](https://doi.org/10.17632/p5vbbytz3x.1) | Existing unmodified relaxation predictions | 81 IDs. F and D files, 17 settings and both preparations stay nested. |
| [Kuhn anode](https://doi.org/10.5281/zenodo.15520724) and [cathode](https://doi.org/10.5281/zenodo.15537285) | Voltage recovery and separate complex spectra | One measurement lineage with four directions by electrode. No verified correspondence to a complete cell here. |
| [Xu optical data](https://doi.org/10.17863/CAM.89944) | Fixed mask, dynamics and image projection | One previously disclosed particle line, 69 positions and four times. |
| 23S Site5 | Indexed NMC811 section | One crop from one 2D map. No measured 3D concentrations or flux. |
| Synthetic particles | D01–08 for training. D13 and D16 for checks. D17 and D18 for replay. | D19 then D20 are new grain networks. All descendants share their parent's split. They share prescribed D17 forcing. |

Cell_roster, Grain_roster, Pulse_ID, Evidence, EIS_ledger, Provenance and Dependencies document identifiers, sources and constraints. The search covered the initial 30-minute window. Earlier archives and metadata-only leads are retained with exclusions. A repeated DOI, ancillary code, repeated spectrum or differently prepared trace adds no independently verified cell. A missing study cannot be assigned a zero residual. Omitting either the sole high-rate study or the sole lower-rate study removes that evaluation. The domains cannot be pooled into an estimate of external fast-charge error.

## Whole-cell forecasts

The re-extracted Kim spreadsheets passed nine step-array comparisons per workbook. The charge command is positive. At 3C the Kim program requests 10.5 A. For the Schmitt raw MATLAB members we verified publisher SHA-512 digests, converted hours to seconds and set time zero at the first current sample at least 90% of command. Known outcomes make both comparisons retrospective. Only commands and development-derived starting conditions enter the issued forecasts. The issued hash precedes held workbook re-extraction. Driven.csv uses measured current as a separate diagnostic. Temperatures unavailable in the Schmitt response are missing.

The reference $U(Q)$ is the mean development C/20 terminal curve interpolated every 0.001 Ah, Gaussian-smoothed with a three-sample standard deviation through 3.30 Ah. Its last 0.10 Ah slope extends it to 3.65 Ah. This is a voltage proxy. Current-dependent offsets and initial state remain partly confounded. Separate $Q$ in Ah from inventory-based SOC.

For one-second updates and a positive current $I$ in A, define $a_k=\exp(-1\,{\rm s}/\tau_k)$. A state $z_k$ is a filtered current in A, initialized at zero. With temperature differences in K, resistance in ohms and potential in V, the combined revision uses

$$
z_{k,n+1}=a_k z_{k,n}+(1-a_k)I_n,\qquad Q_{n+1}=Q_n+I_n/3600,
$$

$$
T_{n+1}=T_n+k I_n^2+\ell I_n-m(T_n-T_{\rm amb}),\qquad
R(T)=R_0+R_T\exp[-(T-T_{\rm ref})/20\,{\rm K}],
$$

$$
E_n=U(Q_n/\eta)+b+\sum_k R_k z_{k,n}+V_{\rm init}\exp(-t_n/\tau_{\rm slow}),
\qquad I_n=\min[I_{\rm cmd},(4.2-E_n)/R(T_n)],\quad V_n=E_n+R(T_n)I_n.
$$

The reference inventory multiplier $\eta=1$. Inventory and starting temperature perturbations test sensitivity only. Thermal coefficients are per one-second step. Stop before $I<0.175$ A or $Q/\eta>3.65$ Ah, subject to each model's original time horizon. The controls use the original stop logic. The empirical high-rate control extrapolates median switch capacity and aligned voltage from 1 and 1.5C, followed by an exponential tail fixed by development charge. At lower rates it uses aligned 0.5 and 1C reference programs. Original_CC retains the separate archived Schmitt comparison. Never combine the original and extended baseline IDs.

The original one-RC response uses one mode. The particle response uses a nonnegative weighted sum of seven modes fitted to D01R's normalized constant-extraction lag and a fitted time scale. These reproduce 24E's predictions. The revision tests a single slow mode with initial offset, two modes without offset, and their combination. Select within each revision by leaving out one development cell at a time. The response used for selection is driven voltage RMSE with equal step weights, followed by averaging the four validation folds. Evaluate every sixth point in each step. The design columns are current, a constant, temperature-weighted current, filtered currents and optionally the decaying initial term. Limits are 0.002–0.15 Ω on $R_0$, positive values up to 0.15 Ω on $R_T$, positive values up to 0.30 Ω per mode, ±0.20 V on the offset and ±0.12 V on the initial term. Candidate fast clocks are 4, 12 and 30 s. Slow clocks are 100, 300, 600 and 1,200 s. See Development_folds, Development_selection, Kinetics.json and Sensitivity. Fitted time constants do not identify an electrode mechanism.

### How the taper is scored

The first sampled voltage at or above 4.1995 V is the primary event. The secondary Kim controller marker is the first current below 99.9% of command at or after that event. Schmitt reports a CC capacity from which the nominal controller clock is $3600Q_{\rm CC}/I_{\rm cmd}$. Model departure is recorded separately. A missing event stays censored. Only integration limits are truncated. No score substitutes the deadline for an absent switch.

Let $a,b$ be the earlier and later switches within the common interval ending at $T$. Use the union of native times, both switches and 900 s. Piecewise linear interpolation and trapezoidal integration give

$$
\Delta Q_{\rm mAh}={1\over3.6}\left[\int_0^a+\int_a^b+\int_b^T\right](\hat I-I)\,dt.
$$

Positive values mean overprediction. The three parts are shared CC, unequal controller states and shared CV. A zero-duration CV interval has no current MAE. Stages.csv repeats the calculation under both clock definitions and separates the interval after 900 s. A one-sided tail ends the comparison. No rest was observed on common support after the crossover. Cell_errors compares the forecast's left-step charge state to integrated measured charge, and gives the quadrature difference from the signed current integral. First-900-s voltage MAE uses a 1 s grid. Common_Q_summary additionally scores voltage on 401 equally spaced charge values up to the lesser of the two terminal charges.

Average absolute errors within each rate across physical cells. Compare revisions against the lowest eligible frozen control error per endpoint. A claim needs external improvement on both primary outcomes of at least $\max(2\,{\rm s},\Delta t_{\rm data})$ and $I_{\rm cmd}\max(2,\Delta t_{\rm data})/3.6$ mAh with comparable event coverage and no substantive regression elsewhere. At 3C these margins are 2 s and 5.83 mAh. Cell_paired and Cell_omissions retain signed paired differences and omission ranges. All repeats for each ID remain on the same side of training and testing.

### Pulse and component measurements

Both 600 s rows are retained. The second marks the explicit 0.1C transition and the next sample is 2 s later. The 0.5C origin is inferred from the other block. At origin $o=2$ or 10 s evaluate $A(t)=|V(t)-V(o)|$ at the requested later clocks. Take the first sampled clock $t$ for which $A(t)\ge A(1200)/2$ and report $t-o$ as well. Zero terminal magnitude cannot define a shape. The ratio $A(t)/A(1200)$ is computed for each trace only after forecasting. Settings have equal weight within ID, then IDs have equal weight. Pulse_scores reports both mean ratios and the ratio of means. Sign and preceding-history sensitivities are in Nested_pulses and Pulse_ID.

The four GITT files contain step index, time in s, A, V, temperature in °C and command. Retain Pause immediately after Charge or Discharge, excluding Set-Temp. Center at 2 s, interpolate only inside a monotone recorded rest and preserve polarity. The [associated coin-cell collection](https://doi.org/10.5281/zenodo.15537299) gives lithium counter/reference context. The archived negative cathode readings and active-area mapping prevent absolute full-cell use. The [parameter release](https://doi.org/10.5281/zenodo.15496570) matches the local code but contains a 260 µm separator with porosity 0.93 and placeholder inventory. No substitution was made. No impedance columns occur in the GITT tables. Frequency, real and imaginary impedance and phase come from separate [anode](https://doi.org/10.5281/zenodo.15520734) and [cathode](https://doi.org/10.5281/zenodo.15537281) deposits. Check $\arg(Z)-\phi$ modulo $2\pi$. Compare the distributions without assuming identical specimen, area, SOC or a one-to-one alignment of the two releases.

## Solid transport and the observation model

[Transport.md](Transport.md) gives the tensor discretization, exact solution, boundary conditions, scale transfer, observation model and learning equations. [Reproduction.md](Reproduction.md) describes retained fields, interruptions and replay scope.
