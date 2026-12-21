# What independent observations can test

## Particle evidence

The [new ledger](../results/Evidence.csv) and [earlier decisions](../results/Earlier_evidence.csv) separate data from papers, reused specimens and inaccessible records. [Literature requests](../results/Literature_access.csv) and [imaging requests](../results/Imaging_access.csv) retain unsuccessful accesses. The targeted screen found no unused particle with verified grain orientations, measured internal-wall access, preparation, temperature, synchronized loading and a calibrated, registered lithium response. This is a limit of the sources checked. No requests were sent to authors.

* The [oriented polycrystal study](https://doi.org/10.1038/s41467-019-13884-x) offers data and code on request. The [Pandya archive](https://doi.org/10.17863/CAM.96940) was already used for a profile in [23Y](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/blob/3f45e97322d676d7095d195f7477f176f514e55d/results/ml/Checkpoint23/Review_23W_to_23Y/23Y/reports/Methods_and_evidence.md). Keep the prior [Xu](https://doi.org/10.17863/CAM.89944) optical sign mismatch at 35 min, with measured edge-minus-center −0.03546 versus projected +0.00534 in the earlier optical convention.
* The [single-crystal NMC111 study](https://doi.org/10.1038/s41467-025-64068-9) supplies a different observable. We inspected the article, 53-page supplement, structure files and Figure 4 worksheet. The published trend was known. [Analysis choices](../protocol/nmc.json) preceded scoring the workbook. Columns B–C give one STXM series at 0, 1, 2 and 4 h. E–F give the authors' hypothetical concentration-gradient simulation, sampled at matching times. Measured heterogeneity declines from 0.0314 to 0.0185, retaining 58.9%. The paper's simulation falls from 0.03129 to about 0.000008. This discrepancy motivates a relaxation experiment that can distinguish concentration-driven transport from other driving forces. It cannot isolate strain or grain-wall exchange.
* The 19 common Q–T line samples cover 973.5 nm. Their centered RMS changes from 0.00933 at 0 h to 0.00545 at 4 h. The uncentered RMS stays near 0.670. The worksheet line values have a substantial offset despite the deviation label. Neither the article's approximate mean of 0.64 nor the calculated line means are substituted for a particle-average initial condition. [Descriptive statistics](../results/NMC_summary.csv) retain the two definitions and P90−P10. A single crystal has no matched nine-grain intervention. The article is under CC BY-NC-ND 4.0. This review omits the article, source workbook and source images.

## Projection and registration

At 900 s integrate along x through solid, zero elsewhere. Let $A_h=\int 1_s c_h\,dx$, $P=\int 1_s\,dx$, G a Gaussian with 100 nm FWHM and $T_d$ a translation along z by d using first-order interpolation with constant exterior. No intensity fitting is applied. Define

$$
m_h(d)=\frac{T_d(G*A_h)}{T_d(G*P)},\qquad
S(d)=(\langle\cdot\rangle_N-\langle\cdot\rangle_F)[m_M(d)-m_{\rm Rb}(0)].
$$

Use fixed geometric masks with path ≥2 µm in the unshifted particle. Projected distance to the slot is $\sqrt{\max(-0.25-y,0)^2+\max(|z|-0.125,0)^2}$ in µm. Near means ≤0.25 µm, far ≥0.75 µm. Test 0 and ±5, 10 and 25 nm. The original ten D33R comparisons replayed. For every natural R and F evaluate 160³ with 128³ lower and half-step controls separately from the primary grid choice. The numerical budget is $a(d)=|S_h-S_l|+|S_{1/2}-S_l|$. The nominal contrast precision goal is $|S_h(0)|/3$ in mol m⁻³. For a set of tested offsets take one third of the smallest signed margin $\mathrm{sign}(S_h(0))S_h(d)-a(d)$, clipped at zero. Zero means unqualified. These are planning targets for contrast standard error under an assumed three-to-one separation. They do not describe measured instrument capability.

An independent synthetic phantom uses six asymmetric analytic marks integrated at six subpixels per dimension, 25 nm camera pitch and the same blur. Each noisy frame has independent additive Gaussian noise on a normalized intensity scale. A bounded least-squares registration estimates relative z displacement without the ground-truth parameter. With seed 240010 and 100 repetitions at each of seven displacements, pooled absolute-error p95 is 1.82 nm at SD 0.005 and 9.16 nm at SD 0.020. Clean worst error is 0.034 nm. Interpolation and noisy reference frames can move the minimum. The phantom excludes rotation, deformation, thickness error and clock skew. [Phantom data](../results/Phantom_summary.csv) and [per-particle targets](../results/natural/Precision.csv) are separate.

## Previously unscored charge programs

Jeong et al., [Mendeley Data v1](https://doi.org/10.17632/npjy7vdgky.1), CC BY 4.0. Source columns were selected, converted to elapsed seconds, cropped to one charge per file, screened and joined with predictions. Source metadata reports 90, 12 and 28 cells. Filenames, test channels and program labels do not supply verified serials. The [workbook ledger](../results/Programs.csv) keeps absent entries, prior D1 fast-start files, development, held and unused slow-start groups. Each available prefix retains the preceding sequence and hashes on the workstation. Duplicate checks compare standardized charge and preceding diagnostic traces against historical, training and previously read records. The [channel crosswalk](../results/Channel_crosswalk.csv) links repeats without assuming that a channel is a physical cell.

The chronological order was program and split lock, development calibration, [file-specific issue](../protocol/cell_issue.json), then held transfers and reading. A first download job encountered servers ignoring range requests. The replacement verified full compressed members against the ZIP CRC and kept bounded prefixes locally. All 53 held files passed. See [access](../results/Access_held.csv), [development IDs](../results/development_ID.csv), [held IDs](../results/held_ID.csv) and [forecasts](../results/Issued_charge.csv).

| Nominal program | Cell and current | Development | Held | Shared time |
|---|---|---:|---:|---:|
| D1 first fast after slow block | VTC6, 3 Ah, 9 A | 9 | 37 | 10–1190 s |
| D2 first fast | VTC6, 3 Ah, 9 A | 2 | 4 | 10–1020 s |
| D3 first fast | 25R, 2.5 Ah, 7.5 A | 4 | 12 | 10–1200 s |

D1 development 03 had only one verified initial slow charge against eleven declared. It was excluded. D1 held histories have 1–11 preceding slow cycles, a 1C discharge to approximately 2.5 V and 600 s of rest before the target. The terminal clock check removed one final sample in 21 held D1 files. D2's nominal subsequent cutoff is 3.2 V. Its first fast cycle follows C/5 preparation ending near 2.5 V. The first-step clock resets in D2 and D3 preclude verification of prior rest across the file boundary. The reported 25 °C is chamber metadata. No internal temperature time series, controller-state marker or independently verified initial SOC was available. The 53 records span 32 channel labels. The D1 voltage gain of 0.307 mV per file becomes a loss of 0.040 mV with equal weight per channel. D1 uses 22 channels, D2 four and D3 twelve with some overlap across programs. The D1 and D3 held channels have been used elsewhere. No independent specimen count is claimed.

### Matched forecast

The baseline is the within-program development mean at each clock. For the sphere, normalize delivered charge by nominal capacity. The zero state denotes the beginning of a modeled step. Initial voltage is never matched to the held trace. Take the nondecreasing envelope of the mean development C/5 charge curve on 601 points as $U_{0.2C}(z)$, a polarized reference. In n equal radial shells of volume fractions $w_j=(j/n)^3-((j-1)/n)^3$ and internal first-difference matrix B, define

$$
A=-\mathrm{diag}(w)^{-1} B^T\mathrm{diag}(3n(j/n)^2)B,\quad
u_{k+1}=(I-\Delta t A/\tau)^{-1}\left[u_k+\frac{e_n I_k\Delta t}{3600 Q w_n}\right].
$$

Here Q is nominal Ah, current is positive for charging, $\tau$ is in s, and $u$ is a normalized filling coordinate. The surface estimate is $z_s=u_{n,k+1}+\tau I_k/(6nQ\,3600)$. With $I_0=Q/5$ numerically in A,

$$
V=U_{0.2C}(z_s)+R(I_k-I_0)+0.05138\left[\mathrm{asinh}(I_k/I_*)-\mathrm{asinh}(I_0/I_*)\right].
$$

Use nominal 3C while $V\le4.2$ V, otherwise solve for current in the interval from zero to the nominal command. The model uses 16 shells and 2 s steps. Fit to development mean voltage and current with residual scales 20 mV and 0.25 A. Bounds were 75–1900 s, 0.001–0.045 Ω and 0.3–100 A. D2 hits both the high time constant and low current scale, suggesting poor identifiability. The 64-shell, 0.5 s D2 sensitivity reaches 5.56 mV and 0.0137 A. No fit was changed after reading held values. The fitted parameters are effective program parameters. [Constants](../results/Cell_models.csv) and [numerical sensitivities](../results/Cell_numeric.csv) are included.

### Scoring and interpretation

Trapezoid-average absolute and signed voltage, current and charge errors over 10–900 s and 10 s to shared end. Compare V(Q) on the common interval of all three records, linearly interpolating at the union of charge knots. Q is the recorded charge channel. A right-endpoint current integral differs by up to 8.66 mAh. Keep the recorded target. Mean delivered charge at 900 s was 2.21908, 2.04223 and 1.87490 Ah, respectively. The D3 measurement remains in the nominal-current segment through 900 s. The tiny current discrepancy there offers little discrimination.

The proxy is the first 10 s sample with voltage ≥4.19 V and current below 99% of the nominal value. [Transitions](../results/Cell_transitions.csv) retain the previous sample, signed timing bracket, Q at crossing, missing support and 99.5%, 98%, 95% sensitivities. Use 870–1170 s for D1 and D3 and 720–1020 s for D2. The secondary alignment compares 0–300 s **after each curve's own crossing**. It uses target information. D3 lacks a full aligned window. The sphere predicts the D1 proxy 21.62 s late on average and the D2 proxy 30 s early. D2 still has 1.221 A aligned error versus 0.056 A for the development mean. In the earlier 35 D1 fast files the sphere's fixed error was 0.177 A versus 0.215 A, but its aligned error was 0.123 A versus 0.060 A. That opposite pattern reinforces the need to score timing separately.

### Separate historical full-cell accounting

For 21 native simulated traces (seven triplets, four networks), truncate at the first returned temperature outside 0–50 °C or electrolyte concentration outside 0.35–3 M at any resolved salt node. No exit occurred before charge ended. Exclude relaxation, integrate $Q(t)=\int I\,dt/3600$ and use $SOC=0.10+Q/5.153198326$. Interpolate the 80% crossing in Q. Audit the minimum negative-electrode surface potential difference $\min_x(\phi_{s,n}-\phi_{e,n})$ in V, linearly interpolating its zero crossings. This is a local solid–electrolyte difference in the model. It is neither terminal voltage nor a measured plating signal. Temperature is volume-averaged. The electrolyte support derives from the [transport formulation and data](https://doi.org/10.1149/2.0571912jes) used in the prior parameterization.

The required 3.6072388282 Ah exceeds the 2.5 Ah ideal 10 A ceiling by 1.10724 Ah. The 14.43 A average and 1298.61 s at 10 A are arithmetic bounds. The archived simulations reached 58.51% at 900 s. Opening increases the voltage-hold onset time by 29.88–53.11 s, shortens time to 80% by 13.01–28.21 s and lengthens negative-potential duration by 44.39–82.39 s. The onset of the negative interval advances only 2.43–2.48 s. Most of the increase comes from later recovery. Peak temperature rises 0.089–0.223 °C. [All reference traces](../results/Reference.csv) and [pair effects](../results/Reference_effects.csv) remain separate from the Jeong data. These modeled diagnostics provide no hardware charging recommendation.
