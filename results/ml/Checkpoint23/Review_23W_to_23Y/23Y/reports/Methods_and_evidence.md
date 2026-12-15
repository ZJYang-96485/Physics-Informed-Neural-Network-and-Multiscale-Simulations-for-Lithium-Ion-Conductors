# Methods and evidence | NMC811 transport

## 1. What was measured

The [experimental ledger](../data/experimental_ledger.csv) lists specimen identity, conditions, rights, endpoints and exclusions. [Primary lock](../locks/protocol.md) · [spatial and digitization lock](../locks/optical_protocol.md) · [prediction hashes](../locks/optical.json). Figure trends in the literature and all of the 23X comparisons were already known. Only the modeled numerical predictions on the new orientation blocks have a prospective holdout within this campaign.

### Voltage-only control

[Chien et al.](https://doi.org/10.1038/s41467-023-37989-6) and the [raw records and R code](https://zenodo.org/records/5569522) support an executable check of previously seen electrodes. [Python reduction](../scripts/replay.py) removes impedance points, rejoins the second cell's two files with the published offset and nine-row overlap handling, and groups by current pulses and rests. Exclude the authors' rest indices 124 in Cell 1 and 65, 108 and 125 in Cell 2. Require two relaxed voltages, a single current sign, a positive duration and a finite slope-based result within the input sanity range. See the [training](../data/cell1_ledger.csv) and [test](../data/cell2_ledger.csv) pulse records for every exclusion. For the modified GITT protocol, regress pulse voltage on the square root of seconds from 5 through 40 s. With slope $s$, duration $t_p$ and relaxed change $\Delta E$,

$$
 D_{\rm app}=\frac4\pi\left(\frac{0.63056}{1.5\times10^4}\right)^2
 \left(\frac{\Delta E}{s\,t_p}\right)^2\,10^{-4}\quad\mathrm{m^2\,s^{-1}} .
$$

The ratio in parentheses uses the source volume and BET area convention in centimetre units. The final factor converts cm² to m². Treat this apparent quantity as protocol dependent. It does not identify a directional single-grain diffusivity. Pulse length is 600 s at nominal 22 °C with an hour of rest before impedance measurement. Neither ICI nor EIS estimates enter the regression.

Predict $y=\log_{10}[D_{\rm app}/(1\,\mathrm{m^2\,s^{-1}})]$ using preceding OCP versus Li/Li⁺. Cell 1 first-cycle charge in 3.80–4.30 V supplies 35 raw training records spanning 3.80637–4.25715 V. Compare median, endpoint-clamped linear interpolation, linear ridge with free intercept and 0.0025 slope penalty, and a constant-mean GP. The fixed covariance is $k=0.25^2(1+r+r^2/3)e^{-r}$ for $r=\sqrt5 |V-V'|/0.05$ in volts, with independent noise SD 0.08 dex. Add this noise variance to the predictive variance and use ±1.64485 SD for the nominal 90% interval. Report prediction minus observation as signed error, fraction within $\log_{10}2$ and mean interval width. Use both full test window and training support. The earlier digitized training arm is labeled pilot. All four models use the same points within each arm. The one test cell cannot support interval calibration or inference about between-study variability.

### Independent class contrast

[Raju et al.](https://doi.org/10.1149/1945-7111/ad6378), [repository version](https://eprints.whiterose.ac.uk/id/eprint/216250/), Fig. 3c. The 25% porosity SC and PC electrodes differ in thickness (70 and 80 µm). The protocol uses 30 min pulses at 20 mA/g and 12 h rests. Pulse-level rest potentials, temperature, cycle alignment, active area and slope convention could not be matched to Chien. Other porosities appear in the study but do not solve this mismatch. No usable author table was located. No messages were sent.

The [extraction](../scripts/raju.py) uses manually selected symbol centers in the native embedded image, checks color in a 5 × 5 neighborhood and excludes overlaps. The horizontal axis is the plotted lithium fraction removed, $x$, running backwards on discharge. Use 0.05 bins within ±0.02 and require the actual pair separation ≤0.02. Calibrate the left ordinate against the $10^{-11}$ and $10^{-7}$ tick marks. Report log differences on the printed scale, without converting those values to absolute SI measurements. Allow five vertical pixels per center including calibration, summed over the two marks. This covers reading precision only. The zero control is an algebraic consequence of identical potential input. Similar $x$ does not establish identical OCP.

For a limiting one-dimensional series path with $n$ contacts, the predicted log contrast is $\log_{10}[d_{\rm SC}(1/d_{\rm PC}+n\beta)]$ with $d$ relative to the fast diffusivity. [Scenarios](../data/SC_PC_mechanism.csv) use 1, 2 or 4 contacts, both bulk limits 1 and 1/8, and the three prescribed resistances. Equal bulk coefficients and positive normal resistance favor SC. Reversing the bulk advantage can reverse the sign. No orientation or effective contact count is known from the class names.

### Spatial observation and its limitations

[Pandya et al.](https://doi.org/10.1038/s41565-023-01466-4), supplement and [Cambridge data](https://doi.org/10.17863/CAM.96940) (MD5 710f9194a6c6416c9d6dcb1e7774681f). The accessible Fig. 4a profiles represent one NMC811 agglomerate, with ten depths and 15, 35 and 60 time columns at 2C, 1C and C/2. The publication used volumetric imaging. The released depth profiles already reduce lateral information. [File inventory](../data/Pandya_files.csv) distinguishes example current logs, the Fig. 2 byte-string scalar, Fig. 5 coordinate and signal channels and Fig. 6 electrolyte fluorescence. No verified frame-to-current link or matched orientations were recovered. The earlier [Xu archive](https://doi.org/10.17863/CAM.89944) used in 23X instead addresses a different Ni-rich composition. There is no identified shared object.

Define edge response as the mean of the outer two planes at each end and core as the middle two. Record the difference versus time. Interpolate the first zero crossing in the specified direction within each half of the cycle and subtract edge time from core time. Missing crossings remain missing. Compare one-plane shifts with end replication and an outermost-plane rim. The criterion for a sustained positive order is a delay of at least one native sampling interval in *all four* definitions.

[Precomputed optical model](../scripts/optical.py) uses a laterally uniform 8 µm slab with equal flux into both ends. Starting at a uniform delithiation proxy of 0.35, change its spatial mean by 0.30 over half the specified duration and reverse the drive. Solve $\partial_t u=D\partial_{zz}u$ with 160 cell-centered volumes using a cosine expansion. A constant forcing contribution for eigenvalue $\lambda$ integrates as $(e^{\lambda t}-1)/\lambda$, with limit $t$ for the mean. Reverse by superposition. Blur axially with a reflecting Gaussian of FWHM 0.841 µm and sample ten depths. Normalize each simulated trace to its extrema. The uniform control has zero edge delay. Test 320 cells, FWHM 0.5 and 1.3 µm, and half and double the scenario diffusivity of 0.01 µm²/s. These are observation hypotheses, without fitted amplitude or lag.

The locked increasing-charge sign and 62, 122, 231 min schedule failed. The [post-exposure diagnostic](../scripts/reconcile_optics.py) uses a decreasing charge signal, 5 µm printed span and 48.1, 122.1, 233.5 min inferred from ticks. Spearman correspondence between supplied array and printed red-minus-blue values was 0.918, 0.920 and 0.736, each stronger than either tested axis reversal. This supports row ordering but does not resolve the source's scale conflict. All adjusted comparisons are exploratory. No absolute trajectory error, orientation correction or lithium vector inversion is defensible.

### Independent 3D orientation evidence

The [Battery Imaging Library](https://www.batteryimaginglibrary.com/) links [processed Site 5 EBSD](https://doi.org/10.5281/zenodo.18037703), a 2D orientation bank, and a separate NREL series, including [slice 88](https://zenodo.org/records/18556042). The series lists 512 × 512 × 100 pixels at 0.1 µm pitch on one specimen. [Record metadata](../data/BIL_final.csv) and [ZIP directory audit](../data/slice_final.csv) distinguish filenames from processed orientation volumes. The [S3DXRD record](https://doi.org/10.5281/zenodo.19461798) lists a cross-section. No registered indexed independent 3D object with a measured transport outcome was established. No optical specimen was linked to a different particle by chemistry alone.


## 2. Controlled numerical experiments

### Geometry, axes and perturbations

The [approved manifest](../data/loads.csv) separates 144 pilot, 432 reserved, 54 size and 27 optional loads. A seed search covered 50,489 prior code and text files with no match to the 44 planned seeds. The exact-mask audit compared joint labels and frames against all materialized 23X inputs, which include the V/W replay cases. Earlier binary files without a seed record cannot be searched exhaustively by text. The assignment excludes every identified Site 5 grain ID already sampled in the historical V, reserved W and fresh X draws. Of 698 remaining frames, 288 were drawn without replacement and 410 remain. The nominal, F03 and R06 controls intentionally repeat prior masks.

The [generator](../scripts/prepare.py) retains each 8³ parent label field exactly under integer refinement. V9430 and V9548 have nine grains, U12 has nineteen. For O01–O32, the same nine EBSD perturbations are paired across all three candidates and at each resistance. Order grains by descending volume and break ties by label. Remaining U12 grains take the largest fractional volume deficit from the V9430 weight vector. The weights cannot match exactly. For measured slow axis $\mathbf u$ choose the hemisphere with $u_z\ge0$. Apply 40% of the shortest rotation from $\mathbf e_z$ to $\mathbf u$ to each candidate's local frame. The fixed 40% is a modeling choice to retain intended texture. This experiment differs from the full frame substitution in 23X. It does not imply a measured process tolerance. [Assignment table](../data/assignment.csv) · [Geometry and texture](../data/input_parameters.csv) · [Exclusions](../locks/exclusions.json).

For each S block use a fresh perturbed nearest-nucleus partition on a rounded prism with opposing x caps. Axial grains use a 0.45 axial metric stretch, radial grains a local radial metric and equiaxed grains a Euclidean metric. The target grain counts scale as $9(L/4)^3$ or $19(L/4)^3$. Split disconnected voxel components and absorb isolated one-voxel islands by face contacts. Assign the template frequencies of Cartesian slow axes by a seeded balanced permutation, with integer rounding. Every new family is a synthetic architecture. A solid grain intersected by the slot can split into disconnected components. Actual grain counts, equivalent sphere diameter distributions and surface areas are recorded. Across sizes, new realizations retain the physical target volume per grain and the same construction rule. Changes in shape rasterization, actual grain sizes, slot position and solid fraction remain possible confounders.

Each master mask has 250 nm voxels, with a single slot opening on the positive y side. Its width is $L/16$ and its axial extent is $3L/4$. Slot dimensions therefore also scale with length. The reference and selected finer grids repeat master voxels at 125 and 62.5 nm. Mesh tests keep that staircase geometry fixed, giving zero label-volume change on subdivision. This is not a continuum shape-convergence test. The reported distances in input_parameters are the 95th percentile of voxel-center distances to the nearest void center, including external padding, using the appropriate slot mask. They are proximity indicators, not ionic path tortuosities. Grain-size summaries average over grains within each generated object. Named O candidates and new S families are never pooled.

### Anisotropic diffusion, contact resistance and interfacial sheets

Use $x^*=x/L$, $t^*=D_0t/L^2$, $c^*=(C-C_{\min})/\Delta C$, and $\mathbf J^*=\mathbf J L/(D_0\Delta C)$. Here $L$ is the bounding length. $D_0$ is a scenario scale. Dropping stars within the governing equations,

$$
 D_g=R_g\operatorname{diag}(1,1,1/8)R_g^T,\qquad
 \mathbf J=-D_g\nabla c,\qquad \partial_t c=-\nabla\cdot\mathbf J.
$$

The nominal coefficients below are inherited sensitivity parameters from the 23V–X design studies. They were checked against archived run tables. Under fixed dimensional normal resistance $R_n$, exchange coefficient $k_s$ and sheet permeability $P$,

$$
 \beta=R_nD_0/L,\qquad \mathrm{Bi}=k_sL/D_0,\qquad \tau=P/(D_0 L).
$$

Use $(\beta,\mathrm{Bi},\tau)=(0.06,1,0.003)$ at 4 µm and scale by $(4/L,L/4,4/L)$ when $L$ is in µm. O cases also use $\beta=0.02$ and 0.18. The thermal state, stoichiometry dependence, concentration-dependent transport, possible phase separation, electrolyte depletion and changing crack apertures are outside this linear model. No barrier or molecular-dynamics diffusivity from a different chemistry enters it.

A cap problem sets $c=1$ and $0$ on opposing x caps with all other surfaces insulated. $G^*$ is the mean of total inlet and outlet rates per unit drop. For uptake, $c(t=0)=0$ and the unit bath gives outward $J_n=\mathrm{Bi}(z-1)$ on exterior faces, with an optional additional exchange on slot faces connected to exterior void. Both access states have the same solid. With mean $\bar c$ and solid-volume standard deviation $\sigma_c$, report the largest sampled $\sigma_c$ and values at interpolated $\bar c=0.2,0.5,0.8$. Continue to more than 92% mean and at least $t^*=0.1$. $t^*_{80}L^2$ has units µm². Dividing by an independently established $D_0$ in µm²/s would give seconds. An absorptive particle in a reservoir is insufficient to predict cell charge time.

These equations and discrete laws are project implementations. The [23X methods](../../23X/reports/Methods_and_evidence.md) document their origin. With six outward normals as rows of $B$, cell width $h$, normal stabilization $s_g$, cell value $c$, shared trace $z$, wall values $u$, and integrated outward half-face flows $q$,

$$
 H=h\{BD_gB^T+|B|\operatorname{diag}(s_g)|B|^T\},\quad
 q=H(c\mathbf 1-u),\quad u_i=z_i+\frac{\beta_i q_i}{2h^2}.
$$

Use the diagonal of $D_g$ for an aligned tensor and the largest eigenvalue in each stabilization entry for a mixed tensor. $\beta_i$ vanishes on ordinary faces. For a grain contact, $u_a-u_b=\beta(q_a-q_b)/(2h^2)$. Where $m$ facets share an edge, the link current is $I_{ij}=2\tau(z_i-z_j)/m$. The sheet has no storage. The balances are

$$
 \sum_{\rm adjacent}q_i=\sum_j I_{ij}+q_i^{\rm ext},\qquad
 h^3(c^{k+1}-c^k)/\Delta t+\sum_i q_i^{k+1}=0,\qquad
 \mathbf J_{\rm cell}=B^Tq/(2h^2).
$$

The nonlinear-looking repair is a local change in the discrete operator. On an inadmissible predictor beyond $10^{-9}$, mark incident cells, form $P_{ij}=\max(H_{ij},0)$ off the diagonal and $P_{ii}=0$, then resolve the same step using $H'=H+\mathrm{diag}(P\mathbf1)-P$. Expand the activated region if necessary, then restart the next step from the original operator. No concentration is clipped. The repair changes the local flux approximation. The original-law defect is recorded separately from the residual for the operator actually used. The independent analytical test uses $c=\mathrm{erfc}[x/(2\sqrt{D_{xx}t})]$ with its exact Dirichlet values on all six faces, slow axis $(0.8,0.48,0.36)$, and exact cell-averaged $\mathbf J=-D_{\cdot x}\partial_x c$. This tests startup behavior under a known solution. Its boundary loading differs from the particle bath.

The [hybrid solver](../scripts/solver.py) uses oneMKL sparse direct factors for repeated trace solves and preconditioned conjugate gradients for corrections, steady solves and the larger startup checks. The [independent diagonal assembly](../scripts/diag.py) eliminates ordinary and exterior traces. An ordinary conductance is $hD_{ii}$ between equivalent half-cells. A cell-to-sheet link has inverse conductance $1/(2hD_{ii})+\beta/(2h^2)$. For the largest aligned grids a [separate PyTorch CUDA implementation](../scripts/cuda_check.py) enumerates positive-axis cell pairs and sheet nodes and solves the symmetrically scaled matrix by double-precision conjugate gradients. Direct face reconstruction checks flux continuity and the contact law. Ordinary conservation is exact by using one flux with opposite signs. Positive half-link weights give ordinary trace values between adjacent cells. The oblique cases retain the hybrid stencil. [Cross-code results](../data/same_grid.csv) compare the implementations. The 96³ value is a bridge from 32³ on the same physical mask. The primary doubling tests are 32→64 and 64→128.

### Decision rules

- Require every cell, trace and solid wall within $[-10^{-7},1+10^{-7}]$. Step, cumulative inventory and global imbalance must be below 0.001. Local conservation, constitutive, sheet, exterior and jump residuals must be below $10^{-6}$ using a peak integrated-current scale with a $10^{-12}$ numerical floor.
- Require relative change in $G^*$ below 5%. For resolved states require both $c$ and vector $\mathbf J$ relative L² changes below 10%. Average components by physical overlap before calculating magnitudes. Near-zero RMS at or below $10^{-10}$ is ineligible. For a hotspot interpretation also require upper and lower decile Jaccard indices of at least 0.50 and a relative change below 10% in the sum of magnitudes over the fine hot region. This does not certify a pointwise maximum.
- For the O screen compare 16³ to 32³ at $\Delta t^*=0.00125$ and 0.0025 to 0.00125 on 32³. S uses the same step sizes on the 250/125 nm pair. Selected S01 checks halve pitch and time step again. Compare events at each solution's own maximum or interpolated fill. Peak fields are compared directly, never inferred from the late-time map. The maximum is a discrete event. The peak time differences and fill levels remain in the state table. A comparison across mesh levels uses the same model unless explicitly identified as a cross-code comparison.
- Let $A$ denote V9430 for conductance or V9548 for spread, $B$ denote V9548 or U12 respectively. For $\delta=A_f-B_f$, define $M=|A_f-A_h|+|B_f-B_h|+|A_f-A_t|+|B_f-B_t|$, omitting the time terms for a steady solve. Require the sign at both preceding comparisons and $|\delta|>M$, in addition to qualification of both members. This empirical movement is not a rigorous error bound. Sign flips, small gaps, failed fields and missing loads are distinct. A reported positive peak difference favors **U12**. The percent reduction for the winning uptake design uses V9548 as denominator, whereas the signed relative column in the general pair table uses the subtracted member.
- A change in slot access is evaluated at identical geometry. The time comparison uses its own time-to-fill differences on the same two refinements. Compare size shifts within S block and family. Multiple size levels and resistance settings from a block are repeated conditions.


## 3. Prediction, acquisition and parameter information

### What the simulated ML task predicts

Every candidate receives a cheap physical solution $y_c$. Predict the corresponding scalar $y_f$ on the next reference grid, either steady $G^*$ or the maximum sampled spread. There is no experimental field supervision. The model has no sample ID or block indicator. Its inputs are $y_c$, the two diagonal slow-axis second moments $M_{xx},M_{yy}$, internal grain-boundary area per box volume, $L$, grain count, $\beta$ and dimensionless active exchange area. For the cap load the exposure feature is zero. The moments use weights $V_g/\sum V_g$ and slow axes $u_g$, so $M=\sum_gV_gu_gu_g^T/\sum_gV_g$. The projected mean axial coefficient is $1-(7/8)M_{xx}$. These are descriptors of a supplied orientation scenario.

Standardize features within training data, dropping constant columns. The baseline predicts $y_c$. Fit residuals $r=y_f-y_c$ with ridge (unit penalty, free intercept) and a fixed GP with standardized outputs. Use a Matérn 5/2 kernel with length 3 in feature standard deviations, unit amplitude and training-noise standard deviation 0.1. No hyperparameter fitting. Predict $y_c+\hat r$. Saved GP uncertainty is for the latent residual, conditional on the feature vector, with no calibration to other chemistries or experiments. A feature outside the training minima/maxima is flagged. Correlated descriptors and discrete roughness can cause extrapolation even when the range test is negative.

- The first block and remaining pilot and core S cases train on the 51 nominal, fresh and reserve 23X masks at the same nominal coefficients, with the auxiliary sensitivity perturbations excluded. The 16³ cap solutions were recomputed and paired to the 32³ column in the historical 32→64 table. Uptake uses historical 16³ and 32³ results at step 0.00125. This is extrapolation to changed resistance, domain and access.
- All 24 O test blocks are withheld from training. Train only on the eight pilot blocks, using all three resistances. The holdout forecast and its SHA-256 were saved before running any fine or doubled-step reference on those blocks. No outcome-informed budget selection was used.
- For the 16 µm extension, leave the entire corresponding S block out of the 4 and 8 µm training data. Predict all 27 references from the affordable GPU screens and seal the table first. This is a size extrapolation from two training blocks per fitted model.
- Aggregate absolute errors within each block first. Compare with the cheap baseline by resampling complete blocks with replacement 10,000 times at seed 23774. Confidence intervals describe the sampled perturbation law conditional on the bank, templates and coefficients. There is no corresponding population interval from three size replicates. Comparisons across state and resistance are exploratory. No multiplicity-adjusted superiority claim follows.

For each model form the acquisition score

$$
 a=\left|\hat y_A-\hat y_B\right|-
 \left|\hat y_A-y_{c,A}\right|-\left|\hat y_B-y_{c,B}\right|.
$$

The smallest score across resistance levels prioritizes the entire paired block for each task. The replay compares equal block counts at 25%, 50% and 100% and records actual reference CPU-hours, excluding the shared coarse cost. The primary yield counts a sign change or conversion of an apparent coarse ordering into an abstention. Failures are excluded. Pure sign changes are also reported. Repeated β values are distinct decisions within a selected block. They are not independent trials. A model needs decision value as well as a lower prediction error to displace coarse physics. [Model code](../scripts/forecast.py) · [Acquisition replay](../scripts/screen.py) · [Manifest](../locks/protocol.md).

### Why resistance remains uncalibrated

[Physical profiling code](../scripts/joint.py) reuses the qualified 23X central differences in $\ln\beta,\ln \mathrm{Bi},\ln\tau,\ln r$ for nominal V9548. It adds a new clock term by resolving the nominal transient at the relevant meshes. Here $r$ is the fast-to-slow ratio. The five physical log parameters are $R_n,D_0,k_s,P,r$. At fixed dimensional time and box size,

$$
 J_R=J_\beta,\quad
 J_D=t^*\frac{\partial y}{\partial t^*}+J_\beta-J_{\mathrm{Bi}}-J_\tau,\quad
 J_k=J_{\mathrm{Bi}},\quad J_P=J_\tau .
$$

The current observable includes an additional derivative equal to its value because the physical scale is proportional to $D_0$. Synthetic measurements add, successively, five means at $t^*=0.025,0.05,0.10,0.20,0.25$, eight x-profile means at 0.10, RMS wall jump at the same time, and independent RMS contact current. The final case also constrains $\ln D_0$ and $\ln k_s$ with standard deviations of 0.1. The base assumed measurement errors are 0.002 in normalized concentration or jump and 0.02 in normalized current. Repeat with threefold larger errors. These are assumed design sensitivities, not precision estimates from actual instrumentation.

For whitened target column $v$ and nuisance columns $Z$, profile a local log shift $a$ by minimizing over nuisance shifts $b$,

$$
 \Delta\chi^2(a)=\min_b\|av+Zb\|_2^2=a^2\|(I-ZZ^+)v\|_2^2.
$$

Report both the unconstrained diagnostic and whether the shifts remain within the local perturbation range ±0.18. The 3.84 reference is a conventional one-parameter diagnostic, not a fitted experimental confidence interval. Do not use a local extrapolation to claim a finite physical bound. The measurement needed is a jump with a co-located normal current under the same state and temperature, together with independent bulk and exchange evidence. Apparent GITT diffusion and charge-transfer impedance are different observables.

### Scope across materials

[Min et al.](https://doi.org/10.1039/D3EE00953J) measured individual polycrystalline NMC532 particles using potentiostatic intermittent titration. The small voltage-step current relaxation after open-circuit equilibration motivates the crack-access question. It is distinct from the unit-bath inventory time used here. No quantitative NMC532 validation, multi-particle electrode prediction, full-cell 900-second inference or cross-chemistry kinetic transfer is claimed.


## 4. Secondary comparisons and source checks

The extra 32³-to-64³ steady study addresses the large numerical allowances in the 16³-to-32³ pilot. The [secondary plan](../locks/supplement.json) was added after seeing pilot uncertainty and before any 64³ O outcome. It includes **all** 32 paired V9430 and V9548 blocks at all three resistances, in order. The 192 supplemental solves are refinements of existing loads. They add no experimental units. The first 48 forecasts use the unchanged 23X steady training table. For the remaining 144 use the 48 earlier pilot 32³-to-64³ records. No transfer of 64³ outcomes into the primary 32³ table is allowed. The numerical gate, sign and gap rule are unchanged. [Script](../scripts/extra_steady.py) · [transitions](../data/second_margins.csv) · [scores](../data/second_scores.csv).

[Secondary analyses](../scripts/secondary.py) also apply the same movement test to each sealed-minus-connected spread and to the time savings at 80% filling. The 62.5 nm check reuses the S01 axial pair. The stricter budget replay spends at most 25%, 50% or 100% of the actual total paired-reference CPU time for that task. Take the longest prefix of the same frozen priority list whose cumulative cost fits. Do not skip an expensive block to use up the remainder. Measured costs are known retrospectively. This complements the equal block-count replay.

The archive directory audit covered every serial-section ZIP. In the first pass 84 directories were recovered. Bounded retries and an alternate repository file link for slice 22 completed the remaining 16. Each directory lists exactly one UP2 pattern file. The total is 168.538 GB compressed and 221.538 GB by uncompressed directory sizes. These are decimal gigabytes. Only the directory tails were needed. The study did not download or decode a 100-slice raw pattern stack. The check says what these particular containers contain. A separate indexed deposit might exist.

An [electrical-file audit](../data/current_audit.csv) found 14 usable current and voltage tables among 33 example files, 10 different channel layouts and nine without a CURVE table. The 2C example marked 8 has median currents of +106 and −107 µA over about 31.8 and 33.3 min. The 2C folder also includes other filenames and amplitudes. Rate or duration cannot establish a unique match. Fig. 1aii contains a wavelength and five response columns, with the final two numerically equal, while the README specifies four responses. The nominal near-800 nm spectrum and Fig. 1b LCO example cannot supply the missing particle-level NMC811 intensity calibration.

At the assumed slab diffusivity, varying Gaussian width over 0.5–1.3 µm gives a combined range of 7.69–10.84 min for the original predicted delays across rates and branches. Doubling the slab grid changes those delays by ≤0.00252 min. Under the retrospective 5 µm interpretation the range is 2.29–4.56 min and the resolution difference ≤0.00091 min. The acquisition-time and depth ambiguity is much more important than the slab discretization. A frame-based order is the most defensible comparison here. [Source audit](../scripts/optical_aux.py) · [blur and grid data](../data/optical_resolution.csv).

