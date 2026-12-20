# What the measurements can test

## Search and independence

We reviewed [24H and new eligibility decisions](../results/Evidence.csv) against the local archives and a [focused DataCite screen](../results/Source_screen.csv) with 140 hits, 138 distinct DOIs and 16 DOI records absent from the comparison ledgers. Versions and related records do not represent new cells. Metadata eligibility excluded mismatched species, anodes, low-rate tests, cycling summaries, module-only protocols and records without linked physical inputs. [The access summary](../results/Public_access.csv) records failed requests as well as successes. [Repository follow-up](../results/Repository_access.csv) recovered Cambridge metadata through its API and retrieved both E66 readmes. We did not request data from authors.

* The [TUM MJ1 study](https://mediatum.ub.tum.de/1745519) used 0.3–1C charging. The [Taycan E66 archive](https://doi.org/10.5683/SP3/7JP3NM) has two relevant readmes. Its 2C single-cell record is discharge. Fast charging is on a module with stepped current and an interrupted file pair. The 2C steps must not be spliced into a continuous single-cell CC–CV trace.
* The [aged nickel-rich cathode article](https://doi.org/10.1039/D5EE00267B) has [Cambridge metadata and attachments](https://www.repository.cam.ac.uk/handle/1810/381949). Its XML places the study data with the authors on request. No indexed, wall-characterized particle with calibrated time-resolved lithium was verified. The [Merryweather archive](https://doi.org/10.17863/CAM.70023) was screened in 24H. The [Xu archive](https://doi.org/10.17863/CAM.89944) supplies one previously examined optical line. The earlier registered edge-minus-center signal at 35 min was −0.03546 in the data versus +0.00534 in the projection. That failure stays in the review.
* We kept the [earlier MJ1 program](https://doi.org/10.17632/75dyz5mt6d.1) and [Kim and Choi partial-charge files](https://doi.org/10.17632/h2y7mj4kt7.2) retrospective. We verified the latter ZIP against its historical SHA-256 and reconstructed the changes from native voltages with the original locked outputs. At 10–300 s, 67 of 80 files favored the particle model over the empirical rate model at the assumed zero charge offset. At +0.7 and +1.4 Ah the count was 0 of 80 in each case. These data condition on current and an initial voltage anchor. The [80-file table](../results/MJ1_pairs.csv) cannot establish a controller forecast or identify an initial state.

## Additional 3C challenge

**Data credit.** Yong Jin Jeong (2025), [A unified deep learning framework for high-performance RUL prediction, version 1](https://doi.org/10.17632/npjy7vdgky.1), Mendeley Data, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The packet contains identified, trimmed and renamed time, current, voltage and delivered-charge columns and our own derived calculations. The original source does not endorse this analysis.

The repository provides a 2,939,686,597-byte ZIP. We read its central directory and protocol tables by HTTP range, processed 43 full D1 fast-start members to verify their stored CRCs, and retained hashed prefixes. We did not download or verify the whole ZIP as a single object. [Member inventory](../results/NCA_members.csv) records compressed offsets. The [ID roster](../results/NCA_split.csv) includes all 48 D1 fast-start program numbers. Five absent members were retained as absent. IDs 01–08 comprise development. The remaining 35 available IDs were locked before opening their fast-charge data. The [prediction receipt](../protocol/NCA_predictions.json) covers all 8,400 time-model-file rows. All held files received the same two predicted curves. No measured test current, voltage, SOC or taper entered them.

D1 is a 3 Ah Sony VTC6 series using an NCA positive electrode and graphite–Si negative electrode, with a nominal 25 °C chamber. The first 9 A, 4.2 V charge after the initial C/5 reference cycle has a 1,200 s limit. [Recorded clock and channel checks](../results/NCA_test_ids.csv) show resets between reference and test. The intervening rest, true lithium inventory, temperatures of the cells, command series, manufacturing lots and physical serial linkage remain unverified. All 35 unique charge traces have 121 rows including a pre-load point. Test channels have 28 unique labels, with four held files using channels represented in development. A channel may be reused. The independent units here are protocol files from this release. This evidence concerns a separate cell model and chemistry.

## Effective sphere and empirical baseline

We averaged only the eight development low-rate charging curves at equal nominal fraction $z=Q/(3\,\mathrm{Ah})$, tabulated at 601 points with a monotone envelope. This is a low-rate terminal-voltage reference $U_{0.6}$, not an equilibrium measurement. For dimensionless radius $\rho$ we solved

$$
\partial_t z = \frac{1}{\tau\rho^2}\partial_\rho(\rho^2\partial_\rho z),\qquad
\partial_\rho z(0)=0,\quad
\partial_\rho z(1)=\frac{\tau I}{3(3600)Q_N}.
$$

Here $Q_N=3$ Ah, $z(0,\rho)=0$ is the operational discharge endpoint, and $d\bar z/dt=I/(3600Q_N)$. The surface uses the last half-shell gradient. With $\tau=515.936$ s, $R=0.0140924$ Ω and $I_*=2.72426$ A,

$$
V=U_{0.6}(z_s)+R(I-0.6)+0.05138\left[
\operatorname{asinh}(I/I_*)-\operatorname{asinh}(0.6/I_*)\right]\quad\mathrm V.
$$

These are effective curve parameters. The 51.38 mV scale approximates $2RT/F$ at 25 °C. No individual electrode kinetic parameter is identified. At each 2 s implicit step on 16 equal radial shells, impose 9 A until that step would exceed 4.2 V. Then solve for a current in [0,9] A at 4.2 V. Parameters minimize the sum of squared deviations from development-mean V and I on the common 10 s samples, scaled by 20 mV and 0.25 A. No controller switch is inferred from a held voltage for prediction. At 64 shells and 0.5 s the maximum differences from the chosen settings were 0.616 mV, 0.00748 A and 0.858 mAh. The empirical alternative is the mean of the eight development V, I and Q series at each clock. Both methods target one assigned program. The sphere is distinct from the 3D grain solver and from the older electrochemical cell model.

## Scores and uncertainty

We exclude the zero-current entry stamp. For variable $y$ integrate $|\hat y-y|$ and $\hat y-y$ by the trapezoidal rule and divide by common duration. Voltage-versus-charge errors use the union of charge knots over the shared positive-Q interval and divide by its length. The measured Q column is checked against integrated current with 9 A immediately after the pre-load stamp. The largest quadrature discrepancy is 0.715 mAh. The taper proxy is the first observed $I<8.91$ A with $V\ge 4.19$ V after onset. Timing resolution is 10 s. Separate 10–900 and 10–1,200 s scores, deciles and signed biases are in [NCA_summary](../results/NCA_summary.csv).

| 10–900 s metric | Mean of eight development curves | Effective sphere |
|---|---:|---:|
| Voltage MAE / bias (mV) | 6.05 / −4.99 | 14.18 / −7.68 |
| Voltage MAE at equal Q (mV) | 6.09 | 14.27 |
| Current MAE / bias (A) | 0.0232 / +0.0228 | 0.0171 / +0.0158 |
| Charge MAE / bias (mAh) | 0.167 / +0.166 | 0.226 / +0.220 |
| First taper stamp MAE (s) | 12.86 | 4.57 |
| Delivered nominal fraction MAE at 900 s (percentage points) | 0.187 | 0.133 |

The empirical curve won voltage in all 35 files. The sphere won the current comparison in 33. Performance remains mixed when four shared-channel files are excluded and when channel labels receive equal weight. See [channel analysis](../results/NCA_sensitivity.csv) and [taper thresholds](../results/Taper_sensitivity.csv). Full-window voltage MAE was 4.65 versus 10.80 mV and current MAE was 0.0645 versus 0.0592 A. Mean measured 900 s delivery was 2.23617 Ah, or 74.54% of nominal capacity replenished. Dividing by the file's earlier capacity gives 74.75% on average. Neither quantity is an absolute SOC measurement. T(t) is unscored.

## Reference design and native traces

We recovered seven intact, blocked and open sets from four parent networks. The 63 CSV, NPZ and metadata hashes are in [Cell_sources](../results/Cell_sources.csv). The archived 24F controls use cross = t80 and 24C Integrated derives t80 by interpolation of charge SOC at 0.8. We independently integrate current over the native floating-point time stamps, retain charge through CV, and stop before the first electrolyte node outside 0.35–3 M or temperature outside 0–50 °C. All 21 histories stayed in this numerical range. The largest t80 discrepancy was under 0.001 s. We use $V-U_{\mathrm{bulk}}$ for polarization. O−B isolates wall exchange on the same solid. B−intact also changes geometry. See [matched effects](../results/Matched_charge.csv) and [first passage](../results/Cell_qualification.csv).

At 2.5 Ah the O−B voltage difference was −24.52 to −13.07 mV, B−intact was −4.09 to −2.52 mV, and O−B temperature changed by −0.074 to −0.072 K. Open access delayed the voltage limit by 29.9–53.1 s yet advanced 80% SOC by 13.0–28.2 s. Model anode-potential minima first became negative at 1,034–1,038 s. This is a model warning. No plating or safety outcome was measured.

At the 5.153198326 Ah reference capacity, a 70 percentage-point change requires 3.607239 Ah. At 10 A the 900 s ceiling is 2.5000 Ah, giving 58.5136% from a 10% start. The constant-current lower time bound is 1,298.61 s and simulated first passage spans 1,312.42–1,366.17 s. No inverse design or charging instruction follows from these results.
