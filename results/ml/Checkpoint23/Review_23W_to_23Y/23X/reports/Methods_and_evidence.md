# From voltage to uptake and through-flow

The evidence has three different units of observation. A pulse belongs to one cell. A masked optical frame belongs to one particle. An orientation draw comes from a single two-dimensional electron backscatter diffraction (EBSD) bank. Only the first test evaluates predictions of an experimental numerical target. The simulated particles preserve three-dimensional labels and measured orientations separately. They are hypothetical arrangements.

## 1  A locked cell transfer

[Chien et al., Nature Communications 14, 2289 (2023)](https://doi.org/10.1038/s41467-023-37989-6) supply the [measurement records and R code, v2](https://zenodo.org/records/5569522) under CC BY 4.0. The working material was NMC811 in two three-electrode Li cells, with three precycles and a nominal 22 °C laboratory. Cell temperature was not tightly controlled. The authors report a median particle diameter of 4 μm and specific BET area of 1.5 m² g⁻¹. That size does not register individual grains to the simulated masks.

The archive was already present at Checkpoint 22Q. Its MD5 is 5581662e25011d46c5e1c582a5eece73. The locked source receipt has the SHA-256. Inventory and the author scripts were examined first. This project transcribed the relevant parts of data_processing.R and functions.R into Python. The source receipt describes the staging step. Receipts GITT1 and GITT2 describe the subsequent reads. The extraction used the _02 modified-GITT files only. Cell 1 uses 3E182. Cell 2 joins 4 to 4-2 after the author's clock adjustment and nine-row continuation exclusion. The two ICI and impedance comparisons can share history with these same cycles and were excluded from prediction.

Use the first charge and discharge pair of the modified protocol, after formation. Remove AC measurements and identify blocks of positive or negative current followed by a rest. The current sign distinguishes charge from discharge. Preserve the authors' rest exclusions before lagging the relaxed voltage. Use the positive electrode potential relative to Li/Li⁺. Fit a line with intercept over the inclusive 5–40 s part of each current step. If $E_0$ and $E_4$ are the preceding and following relaxed potentials, $t_p$ is the measured current duration in seconds and $s$ is the signed slope, the author's convention gives

$$
E(t)=b+s\sqrt{t},\qquad D_{\rm app}=10^{-4}\frac{4}{\pi}\left(\frac{V_m}{A_m}\right)^2
\left(\frac{E_4-E_0}{s\,t_p}\right)^2.
$$

The specific volume and area in their R code are 0.63056 cm³ g⁻¹ and 15,000 cm² g⁻¹. The leading factor converts cm² s⁻¹ to m² s⁻¹ once. An area error rescales all inferred diffusivities quadratically. This short-time, semi-infinite approximation supplies an apparent electrode-scale quantity. Relaxation, interfacial polarization and the voltage slope can influence it. Most steps lasted 600 s. The median elapsed rest between the first and last retained zero-current samples is about 5,260 s, including time occupied by the interleaved measurements. Seven points typically enter the fit. No residual or goodness-of-fit filter was added after the test.

### Prediction rule

Predict $y=\log_{10}[D_{\rm app}/(\mathrm{m^2\,s^{-1}})]$ using $V=E_0$ alone, conditioned on a measured OCP in 3.80–4.30 V. This is a conditional prediction at a supplied voltage, not a forward forecast of the voltage curve. The target uses the same $E_0$, so voltage noise and target error can covary. Separate raw and digitized training arms use only Cell 1 charge. Compare the charge median, piecewise linear interpolation in $y$ with constant endpoints, and

$$
(\hat a,\hat b)=\arg\min_{a,b}\sum_i(y_i-a-bV_i)^2+0.0025\,{\rm V}^2 b^2 .
$$

The GP has constant training mean $m$, amplitude 0.25 dex, length 0.05 V and independent noise $\sigma=0.08$ dex. With $r=\sqrt{5}|V-V'|/(0.05\,{\rm V})$, the covariance and predictions are

$$
k=0.25^2(1+r+r^2/3)e^{-r},\quad A=K+\sigma^2 I,\quad
\hat y=m+k_*^\mathsf{T}A^{-1}(y-m\mathbf1),\quad
s_*^2=k_{**}+\sigma^2-k_*^\mathsf{T}A^{-1}k_* .
$$

The raw model is evaluated at exact test OCPs. The supplied pilot uses its locked 501-point grid. The 90% predictive band is $\hat y\pm1.644853627s_*$. Bias is prediction minus observation. The absolute factor is $10^{\mathrm{MAE}}$ and the twofold threshold is $\log_{10}2$. Report within-training-span results separately. Coverage counts are descriptive. With one held-out cell, resampling correlated pulses cannot establish population calibration. Deleting one pulse from the *score* is a sensitivity diagnostic with predictions held fixed.

The complete lock is under work/locked, with its sibling lock receipt. The checksum records provenance and cannot enforce access controls. Checkpoint 22Q previously inventoried the archive. No earlier use of held-out outcomes was located in the checked project code. Earlier human exposure cannot be ruled out. The public paper reports both cells. The supplied pilot had seen Cell 1 discharge. No Cell 2 pulse values informed the locked decisions here. The supplied scoring program ran once. An order-dependent post-check then failed because model rows differed in order. scripts/benchmarks.py independently aggregates the saved per-pulse errors and verifies keyed agreement without changing predictions.

## 2  Physical model and numerical repair

The parent equations and case recipes come from Checkpoints 23V and 23W. scripts/vendor.py copies the topology, local hybrid operator, joined sheet, manufactured controls and field diagnostics with their source hashes in logs/Source_parents.json. The correction, acceptance checks and independent postprocessing are new for 23X. No physical calibration of these coefficients follows from the voltage test.

Let $L=4$ μm, $D_0$ be a fast reference diffusivity, $\Delta C$ a concentration scale and $C_{\min}$ an offset. Use $\mathbf x^*=\mathbf x/L$, $c^*=(C-C_{\min})/\Delta C$, $t^*=tD_0/L^2$, and $\mathbf J^*=\mathbf J L/(D_0\Delta C)$. Drop stars in the equations below. In grain $g$,

$$
D_g=R_g\,{\rm diag}(1,1,1/8)\,R_g^\mathsf{T},\qquad
\mathbf J=-D_g\nabla c,\qquad \partial_t c=-\nabla\cdot\mathbf J .
$$

The third frame column is the slow axis. This linear, fixed-state model omits phase separation, evolving mechanics, interfacial storage, thermodynamic factors varying with state of charge and the surrounding electrolyte. A cap problem fixes $c=1$ at $x=0$, $c=0$ at $x=1$ and insulates the rest. $G^*$ is the average of left inflow and right outflow for unit drop. A separate bath problem starts empty. Only open surfaces exchange lithium with the unit reservoir, with $J_n=\mathrm{Bi}(z-1)$ positive outward, $\mathrm{Bi}=k_s L/D_0=1$. Enclosed pores have no imposed exchange. The increasing concentration is a discharge-like uptake experiment. Charge of the positive electrode extracts Li.

### Local flux, interface and conservation

For cell width $h$ and six outward unit normals in the rows of $B$, the original integrated half-face fluxes $q_i$ obey

$$
H=h\{B D_gB^\mathsf{T}+|B|\,{\rm diag}(s_g)|B|^\mathsf{T}\},\qquad
q=H(c\mathbf1-u),\qquad u_i=z_i+\frac{\beta_i q_i}{2h^2}.
$$

Here $z$ is a shared trace and $u$ is the solid-side wall. Spectral stabilization uses the largest eigenvalue in all three entries for mixed tensors. For diagonal tensors it uses the three diagonal entries. The normal half jumps vanish on single-grain faces. At a contact, dimensionless normal resistance $\beta=0.06$ and sheet conductance $\tau=0.003$ are independent scenario parameters. The wall-to-wall jump is $\beta(q_a-q_b)/(2h^2)$ for two outward currents. Across a joined sheet edge of multiplicity $m$, the condensed link flow from $i$ to $j$ is $2\tau(z_i-z_j)/m$. Balance requires

$$
\sum_{\text{incident cells}} q_i
=\sum_j I_{i\rightarrow j}^{\rm sheet}+q_i^{\rm ext},\qquad
h^3(c^{k+1}-c^k)/\Delta t+\sum_i q_i^{k+1}=0 .
$$

Ordinary internal currents cancel pairwise. The two currents need not cancel on an active sheet. Cell vectors are reconstructed as $B^\mathsf{T}q/(2h^2)$. Inventory uses the integrated exchange from the same linear solve, never the vector reconstruction. The boundary has no storage or source. With $W=(H^{-1}+{\rm diag}(\beta_i/(2h^2)))^{-1}$, $w=W\mathbf1$ and $d=\mathbf1^\mathsf{T}w+h^3/\Delta t$, static condensation yields the local trace matrix $W-ww^\mathsf{T}/d$. Positive off-diagonal terms can prevent a discrete maximum principle even with backward Euler. This is a spatial mechanism whose strength can depend on $\Delta t/h^2$.

### Correction and what it changes

First solve the unchanged problem. If a cell, trace or wall leaves the physical interval by more than $10^{-9}$, mark incident cells. In those cells use

$$
P_{ij}=\max(H_{ij},0)\quad(i\ne j),\quad P_{ii}=0,\quad
H'=H+{\rm diag}(P\mathbf1)-P .
$$

The added quadratic form is a sum of nonnegative weighted squared wall differences. It preserves constant states and row sums. The corrected local matrix has nonpositive off-diagonal entries. In the fully corrected limit the augmented cell, wall and trace graph has positive conductances and nonnegative storage and exchange. This statement does not prove a maximum principle in every partially corrected system. Recompute the condensed matrix and resolve from the *same* previous state. If needed, expand only around residual defects by one to five cell rings. A global last resort is logged. Restart each step with the original operator. The original tensor, contrast, jump and exchange laws remain inputs. The local discrete flux approximation changes and can lose affine exactness in activated cells. A large difference from the old flux law at startup matters even if the corrected residual is tiny. No concentration is clipped.

The law residual uses the actual corrected local operator. The independent reconstruction records the old-law defect separately. The trace solve uses a reusable symmetric direct factor for the unmodified matrix, with Jacobi-preconditioned conjugate gradients for repairs and the large steady cases. A SciPy sparse factor is available where oneMKL is absent. Residuals use the maximum absolute integrated face flow with a $10^{-12}$ floor. The normalized global imbalance has its own flux scale. Step and cumulative inventory errors are divided by accessible solid volume. Inspect each history.csv for the original predictor, number of passes and affected fraction.

### Qualification and decisions

Every time level must keep cells, traces and both walls in $[-10^{-7},1+10^{-7}]$. Global balance, incremental and cumulative inventory errors must each stay below 0.001. Local, sheet, external, constitutive and jump residuals must stay below $10^{-6}$. The steady pair must also pass the 5% relative conductance check. The transient stops above 92% mean uptake after $t^*=0.10$, with a hard ceiling of 2.5. The peak is the maximum sampled population standard deviation across accessible solid cells. Interpolate time and standard deviation at 80% filling. Snapshot arrays interpolate concentration and vector components before forming magnitudes. The standard deviation of an interpolated snapshot can differ slightly from the interpolated standard deviation.

At $t^*=0.10$ and $\bar c=0.80$, restrict fine concentration and vector components by exact voxel overlap. The aligned 8³ parent mask makes this possible even for nonnested subdivisions. Compare magnitudes only after restriction. Require relative L² changes below 10% each. Below reference RMS $10^{-10}$ use absolute RMS at most $10^{-9}$ and leave rankings undefined. Require Jaccard indices at least 0.5 for both highest and lowest deciles of magnitude and a regional integrated magnitude change below 10% on the fine hottest decile. A scalar pass alone supports no spatial claim. Intermediate animation frames illustrate the solved trajectory. They have no separate refinement certificate.

The primary comparison takes 24³ to 32³ at 0.00125 and 0.0025 to 0.00125 at 32³. The historical path reverses the order of the two refinements. The fine comparison takes 32³ to 48³ at 0.000625 and 0.00125 to 0.000625 at 48³. A second path checks the mesh first. The stress trio also includes 16³. Individual time-to-80% and peak changes must stay below 5% and 10%. For designs $a,b$ compare $g=m_a-m_b$ with

$$
U=|\delta_hm_a|+|\delta_hm_b|+|\delta_tm_a|+|\delta_tm_b|,\qquad
U_g=|\delta_hm_a-\delta_hm_b|+|\delta_tm_a-\delta_tm_b|.
$$

A sign that changes or a margin $|g|\le U$ warrants abstention. Small $U_g$ can be caused by cancellation. Neither diagnostic is a rigorous error bound or a statistical confidence interval. Positive gaps favor V9430 in conductance and U12 in peak spread. Smaller spread does not necessarily mean faster filling.

## 3  What the external evidence constrains

[Xu et al., Joule 6, 2535–2546 (2022)](https://doi.org/10.1016/j.joule.2022.09.008) and the [Cambridge optical and electrochemical data](https://doi.org/10.17863/CAM.89944), CC BY 4.0, supply a separate qualitative test. The authors report nominal LiNi₀.₈₇Mn₀.₀₅Co₀.₀₈O₂ single crystals. The optical view is near a basal surface. Their supplementary methods give 34.7 nm per pixel and approximately 200 nm optical probing depth. F's 91 by 96 pixel footprint corresponds to roughly 3.16 by 3.33 μm if native sampling is retained. The exposed side area, carbon contacts, hidden facets and full thickness of F are unmeasured here. The rest just before the charge was near 3.52 V. An exact initial lithium fraction is unavailable.

Figure 2B Cell G was the development particle. Its files labeled 5 and 10 min are byte-identical, and the optical files recur in Figure 3. They are not additional particles. Figure 2C/D Cell F, cycle 02, was reserved in full for the contrast extraction. Published qualitative behavior was known. With the fixed largest connected nonzero component, two isolated pixels are outside the 6,263-pixel mask. Use Euclidean inward distance divided by its maximum. Average the fractional optical change in the core at ≥0.60 and subtract that in the rim at ≤0.25. Prespecified alternatives are (rim, core) of (0.15, 0.70) and (0.35, 0.50). Optical units are fractional intensity changes relative to the initial image. Absolute errors in calibrated concentration cannot be computed from them.

scripts/spatial.py drives a conservative annular diffusion control with the measured electrode current shape up to the interruption, then imposes zero normal flow. It assumes a uniform initial state, exchange through the perimeter only, and positive contrast with extraction. The forcing is normalized to unit integrated extraction. The output is a relative response per unit mean extracted amount, not a lithium fraction. No electrode current was assigned directly to one particle. The three ratios of pulse time to diffusive time (0.03, 0.3 and 3) illustrate nonuniqueness. The fast limit reaches numerical equilibrium during rest. Only the sign and attenuation of contrast are interpretable. Figure 3 modeling and comparison sheets were excluded from the measured trajectory.

### Normal resistance

A concentration-driven transfer law $J_n=(C^- - C^+)/R_C$ has $R_C$ in s m⁻¹ for molar concentration and molar flux. Thus $\beta=R_C D_0/L$. In an alternative chemical-potential law $J_n=(\mu^- - \mu^+)/R_\mu$, $R_\mu$ has units J m² s mol⁻². Conversion requires the thermodynamic derivative at matched composition. For a thin sheet $\tau=D_{\rm sheet}\delta/(D_0 L)$, and $k_s$ is a separate external velocity. Neither electrode charge-transfer impedance nor an apparent GITT diffusivity is $R_C$.

| Evidence | Quantity available | Reason it cannot set the NMC811 jump |
|---|---|---|
| [Chien et al.](https://doi.org/10.1038/s41467-023-37989-6) | Cell-dependent apparent transport and impedance | No co-located boundary traces and normal flux |
| [Xu et al.](https://doi.org/10.1016/j.joule.2022.09.008) | Optical surface response of monolithic Ni-rich particles | Different composition and no cross-boundary flux measurement |
| [NCM synthesis and grain density](https://doi.org/10.1002/advs.77448) | Low-temperature kinetic trends and grain density | Ensemble kinetics do not isolate a paired jump and flux |
| [LiCoO₂ strain and cycling](https://doi.org/10.1038/s41467-025-68166-6) | Orientation, distortion and electrode-scale GITT | Different material, cycling and multiple kinetic contributions |
| [LiMn₂O₄ isotope exchange](https://doi.org/10.1039/C9CP05128G) | Bulk and boundary tracer transport in pellets | Different chemistry and tracer geometry. An along-boundary product is distinct from a normal drop |

This targeted search found no transferable, state-matched pair of normal flux and concentration jump. The range 0.02–0.18 is a dimensionless stress bracket around 0.06 inherited from the design studies. It is not an empirical prior. A useful experiment would identify the same boundary in 3D at known lithiation, record both wall concentrations or activities across a controlled current reversal and infer the incident normal currents from a calibrated local mass balance. Measure tangential export, particle length, bulk diffusion and the surface condition independently. Repeat on a second length and specimen.


## 4  Sensitivity and refinement choices

For the synthetic measurement comparison, the baseline was the qualified nominal V9548 simulation. Vary each log coordinate of $\theta=(\beta,\mathrm{Bi},\tau,r)$ by ±0.18 at fixed fast diffusivity, where $r$ is the fast-to-slow eigenvalue ratio. Repeat at 24³ and 32³ with $\Delta t=0.00125$ and at 32³ with $\Delta t=0.0025$. Each perturbation passes the scalar and field gates before analysis. Define a whitened derivative matrix and nuisance projection

$$
A_{ij}=\frac{f_i(\theta_j e^{0.18})-f_i(\theta_j e^{-0.18})}{0.36\,s_i},\qquad
S_\beta=\min_b\|A_\beta-A_{\mathrm{other}}b\|_2 .
$$

The first five rows are mean filling at 0.025, 0.05, 0.10, 0.20 and 0.25. Append eight solid-averaged bins along x at 0.10. Then append the root mean square of the opposing wall difference and of the mean normal flux across all internal contacts at that time. The signed face law was checked before taking RMS. Assume independent standard deviations of 0.002 in concentration and 0.02 in normalized flux for this design exercise. Larger $S_\beta$ means a local perturbation is harder to reproduce with the other three parameters. The jump and flux are linked by the very law being tested. Treating their errors as independent would require two independent instruments.

At 32³ and the smaller step, $S_\beta$ rose from 0.00374 through 1.20 and 5.09 to 5.67. Inventory alone had a condition number near 308,000 and its sensitivity changed materially with mesh. The final augmented system still had a condition number above 1,000. An inverse local sensitivity in the CSV is a formal linearized scale. It cannot serve as a measured error bar. Neither the assumed noise nor a unique fit has been established.

### Prospective refinement audit

Use only numerically qualified historical reserve pairs 30001–30011 for this within-bank exercise. The representative 30000 stress pair was already being refined. For each candidate, predict the next spatial increment of its spread gap using the other ten pairs' 24³ to 32³ increments. The four standardized features are current gap, time-to-80% difference, spread difference at 80%, and sum of the two peak spreads. The heuristic Matérn 3/2 GP uses length 2 in feature units and 0.15 signal standard deviations of noise. The probability proxy assumes another similar increment and half the numerical allowance. This extrapolation is not a calibrated decision probability.

Both policies had one paired refinement each. The direct rule selects the smallest absolute current margin. The GP's original subtraction of nearly equal numbers returned zero for all candidates. The original tie selected 30001. Before starting any of these refinements, the identical utility was recomputed with a log normal CDF. Even its largest tail was over 92 standard deviations away. This ranks 30002 first, coinciding with the direct rule. There is one shared choice plus the original tie diagnostic. See both dated locks in logs, and the raw and stable values in data/proposal_tail.csv. No result from either selected pair was used to adjust the rules.

### Robustness across the tested scenarios

For the three designs use loss $-G^*$ for through-flow and peak spread for uniformity. Keep these objectives separate. Within each of the twelve combinations of four matched draws and three resistance scenarios, subtract the best achieved loss from each loss. Report the maximum regret, the maximum excess remaining after subtracting the two individual movement allowances, and an envelope after adding those allowances to pair differences. These are descriptive stress tests on a balanced 32³ uptake and 32³ to 64³ driven comparison. There is no probability measure over these states and no guarantee about new manufactured specimens.

The geometry-only diagnostic in alignment uses the same labels with identical high-contrast tensors on all grains. The slow direction is either z or x. Retaining finite resistive partitions with identical adjacent tensors is an idealized numerical control. It isolates the effects of the labeled geometry, pores and interface network for a common directional tensor. It does not establish that perfectly aligned grains would have the same contact properties.


## 5  Orientation provenance

J. Gott, D. Proprentner, G. West, L. F. J. Piper, R. Docherty, S. J. Cooper and A. Vamvakeros supplied the Battery Imaging Library NMC811 electrode EBSD data. The [native acquisition](https://zenodo.org/records/18037709) and [processed maps](https://zenodo.org/records/18037703) are recorded under CC BY 4.0 in the local 23S acquisition manifest. Area 2 is registered to Site 5, not a second specimen. The 23V grain table supplies 1,605 section-interior frames. This study resamples those rotations into fixed synthetic 3D partitions. See data/historical_sources.csv for hashes, data/cases.csv for grain IDs and volume weights, and logs/Draw_lock.json for the predeclared mapping. No original EBSD files were modified.

