# From microstructure to a transport decision

The primary prediction target is the dimensionless directional two-cap conductance. A separate transient experiment asks how long a matched particle takes to transfer a specified amount of lithium. All slot comparisons are simulations. The experimental component models below have separate responses, scales and specimens. The framework follows the team scope, [23Z local formulation](../../23Z/reports/Physics_and_method.md) and 24A rules (local). Model constants are inherited scenarios unless a measurement is named.

## Grain geometry and governing equations

The rounded prism has length L and full reference area L². A parent partition is cut without assigning new grains. Synthetic grain axes are permutations of Cartesian axes. They represent a discrete approximation to texture. The geometry generator (local) uses nearest nuclei with an axial distance multiplier of 0.45 along x. For the 4 µm axial design nine nuclei receive slow-axis classes from the archived N_9430 template frequencies. A slot extends inward from the side, retaining identical end caps. The seed table (local), fresh assignments (local) and saved inputs fix centers, masks and rotations. S1–S3 are the original blocks, S4–S9 new held parent partitions. For new block b the 4 µm seeds are 73712004 + 100b and 88534004 + 100b. Old blocks also used the length in the units position. Frozen full templates allow exact replay.

Use $x^*=x/L$, $t^*=D_0 t/L^2$ and $c^*=(C-C_{\min})/\Delta C$. In grain g the concentration and flux satisfy

$$
K_g=R_g\,\mathrm{diag}(1,1,1/8)\,R_g^\mathsf T,\qquad
\partial_{t^*}c^*+\nabla^*\cdot \mathbf J^*=0,\qquad
\mathbf J^*=-K_g\nabla^*c^*,\qquad
\mathbf J=(D_0\Delta C/L)\mathbf J^* .
$$

$D_0$ is the fast-axis reference coefficient. A spatial constant and a linear law omit concentration dependence, phase coexistence, stress coupling, field drift and hysteresis. The solver asserts vanishing off-diagonal entries for this experiment. Arbitrary EBSD rotations would require a compatible full-tensor discretization.

On an active exterior face, outward normal flux is $Bi(c_w^*-c_b^*)$. Here $Bi=k_s L/D_0$. Replace Bi by $Bi\,k_{\rm rel}$ on a wet internal face and by zero on a dry one. The bath starts at one and the solid at zero for lithiation. For the matched charging-direction check these values are independently reversed. No common imposed total current fixes the answer.

The dimensionless grain-boundary jump and tangential sheet parameters are

$$
\beta=R_nD_0/L,\qquad \tau=P/(D_0L).
$$

An interfacial node has concentration $b$ and zero storage. The two adjacent walls have normal drops $c_w^*-b=(\beta/2)j_n^*$. Tangential flow is $-\tau\nabla_s^* b$. Sheet divergence balances arrival from the grains. The interface is passive. A dry crack does not conduct through liquid.

### Discrete balance

With dimensionless cell width h, the integrated half-cell conductance for an axis-aligned normal is $d=2hK_{nn}$. Ordinary opposing halves combine in series. For a half-cell adjoining a boundary node the integrated conductance is $[1/d+\beta/(2h^2)]^{-1}$. Exterior exchange uses $[1/d+1/(Bi_{\rm face}h^2)]^{-1}$ when active. A zero rate gives exactly zero current. Each pair of sheet faces meeting at a common edge with multiplicity m has weight $2\tau/m$. Write outward integrated rates $q_{ij}=w_{ij}(u_i-u_j)$. The implicit update is

$$
h^3\frac{c_i^{n+1}-c_i^n}{\Delta t^*}+\sum_j q_{ij}^{n+1}=0,\qquad
\sum_j q_{bj}^{n+1}=0,\qquad
\mathbf J_i^*=\frac{1}{2h^2}\sum_{f\in i}q_{if}\mathbf n_{if}.
$$

The last expression reconstructs a cell vector from opposing face rates. Integrated section transfer uses crossing links, including tangential sheet links. Summing displayed arrow lengths would lose signs and the sheet contribution. See CPU equations (local), CUDA implementation (local), events (local) and wall paths (local). CPU uses sparse factorization for the small transient systems and preconditioned conjugate gradients for steady cases. The GPU works in double precision on the same conductance network. The matched strip pilot gave maximum absolute discrepancy below 6.2 × 10⁻¹¹ in stored event arrays. CUDA timings measure event intervals on device for the solver and field reconstruction. Wall receipts include assembly and transfers.

### Steady and transient tests

For the steady test apply unit concentration difference from x = 0 to x = L, with every other surface insulated. Positive net flow points along +x. The code averages positive inflow and negative outflow in magnitude. With dimensional rate $\dot N$ and cap spacing $\ell$,

$$
G^*=\frac{\dot N}{D_0 L\Delta C},\qquad
D_{\rm eff}/D_0=G^*\frac{L\ell}{A_{\rm ref}}.
$$

Here $\ell=L$ and $A_{\rm ref}=L^2$ for every design, so the reported apparent ratio equals G*. Transverse controls apply the unit drop along the alternate axis using the same bounding footprint. The cut surface is insulating in a cap solve. One cap label therefore serves the wet and sealed members of the same geometry. [Sections](../results/sections.csv) record bulk and sheet contributions, normalized active area and net transfer at each cut for S1. The local active-area normalization is diagnostic only.

Let $r_d=V_d/V_I$ for uniform capacity density, measured from the active cells and removed mask on each grid. Let $f_d$ be the mean inserted fraction, or $1-\bar c_d$ for extraction. With outward flux positive and $\sigma=+1$ for insertion and $-1$ for removal,

$$
Q_d^*=r_df_d=\frac{-\sigma}{V_I^*}
\sum_{n=1}^N\Delta t^*\sum_{f\in\rm exterior,slot}q_f^n.
$$

Integrated slot and outer rates are retained separately. Solve for $f_d=q/r_d$ at $q=0.50,0.70,0.80$. The own-filling sensitivity instead uses $f_d=0.80$. A design with $q>r_d$ cannot reach q. Never infer capacity from the last sample. Only complete interior brackets qualify. Interpolate the full concentration and flux arrays at the crossing. Recompute spatial SD as $\sqrt{\langle(c^*-\bar c^*)^2\rangle}$ on retained solid. Peak SD is the discrete maximum, required to precede the trajectory end. The common-time sample uses $t^*=0.10$. [Events and brackets](../results/all_events.csv), [integrals](../results/all_balance.csv) and [pair contrasts](../results/all_pairs.csv) cover the 261 primary conditions. A repeated sealed or intact ID is a reference link.

### Access, scaling and resolution

Wet faces must be reachable from the exterior through liquid voxels and a shared-edge wet path to a mouth. A breadth-first traversal establishes depth. Mouth bands prioritize shallow faces. A strip tracks one wall toward the tip. Face counts are discrete. Record the eligible area, connected area, actual wet fraction, depth and $I_k=\sum_f k_{{\rm rel},f} A_f$ in µm². Compare equal integrals only within a width. In the original narrow slot 25% target coverage became 25.2033%. The separate corrected control used approximately 0.99194 local strength. The ideal bath and the sensitivity $k_{\rm rel}(d)=1/(1+1.5d)$ with d in µm are distinct. Here d uses the integer liquid path depth times pitch. Reported face-center depths include half a pitch. The sensitivity is a bounded series loss without an electrolyte evolution timescale.

At 4 µm use $Bi=1,\ \tau=0.003,\ \beta=0.02,0.06,0.18$. The length controls use $Bi=L_{\rm µm}/4,\ \tau=0.012/L_{\rm µm},\ \beta=0.24/L_{\rm µm}$ to preserve dimensional products. The nominal $R_n D_0$ is 0.24 µm. The other settings are 0.08 and 0.72 µm. Absolute resistance in s/m is unknown until $D_0$ is known. To require a particle event at exactly 900 s at fixed dimensionless groups,

$$
D_{0,\rm req}=\frac{t^*_{80}L^2}{900\ {\rm s}},\quad
k_s=BiD_{0,\rm req}/L,\quad k_w=k_{\rm rel}k_s,\quad
R_n=\beta L/D_{0,\rm req},\quad P=\tau D_{0,\rm req} L.
$$

Using L in m gives m²/s, m/s, m/s, s/m and m³/s respectively. See the calculation (local), [joint refinements](../results/joint_refinements.csv) and [all scenarios](../results/access_requirements.csv). The conversion scales several coefficients together. Holding any dimensional coefficients fixed while changing $D_0$ requires a new solve. Seconds, margin to 900 s, inventory at 900 s and SI flux remain unavailable without an independently constrained state and concentration basis.

The initial master pitch is 250 nm. The original 4 µm masks use 16³ and 32³ grids at step 0.00125 plus 32³ at 0.0025. The centered 125 nm master uses 32³ and 64³ grids, reaching 62.5 nm. A separate 62.5 nm raster rebuilt from the same nuclei checks geometric sensitivity at fixed grid. The additional disputed-pair study compares 32³ and 64³ at 0.000625 against 64³ at 0.00125 on the original mask. These refinements answer different questions.

Bounds on cells, traces and walls are [−10⁻⁷, 1+10⁻⁷] without clipping. Step and accumulated mass errors must stay below 0.001 and local and constitutive residuals below 10⁻⁶. Relative conductance movement must be below 5%. Compare averaged fine concentration and vectors separately to coarse values and compare on a second time step. Each relative L² difference must stay below 10%, with RMS above 10⁻¹⁰. Local claims also require hot and cold decile Jaccards at least 0.50 and less than 10% mean magnitude change on the fine hot region. A field failure withholds spatial interpretation at that time.

For metric z define $e_d=|z_f-z_s|+|z_f-z_t|$ for spatial and time controls. Require the sign of $z_B-z_A$ to agree on all levels and $|z_B-z_A|>e_A+e_B$ at fine resolution. Use $100(1-t_A/t_B)$ for time saving. A sign flip, unqualified member or smaller gap blocks selection. Movements quantify numerical sensitivity. Sampling uncertainty is evaluated separately.

## Experimental models

For each Li particle let $A=\sum_j A_j$ in µm² and $p_j=A_j/A$. The constant predicts mean training $\log_{10}R$. The area model predicts $-\bar g-\log_{10}A$, where $g=-\log_{10}(R A)$ has a fixed input-unit convention. For the facet adjustment standardize each p on the six development rows, yielding z, and solve

$$
\hat w=(Z^\mathsf T Z+I)^{-1} Z^\mathsf T(g-\bar g),
\qquad
\widehat{\log_{10} R}=-\bar g-z^\mathsf T\hat w-\log_{10} A.
$$

Score by mean absolute log error, prediction minus fit, and the back-transformed ratio on the three additional particles. Keep the same features, penalty and training-only standardization in every sensitivity. Independent uniform multiplicative perturbations use reported fit-error percentages or ±5% area changes, or both, for 2,000 draws each with seed 240415. This is a stress analysis. The projected-area variant addresses a different geometry convention. See benchmark (local) and sensitivity (local).

For each electrode rest subtract its first available reading. Freeze amplitudes and time constants after the slow protocol. Persistence predicts no change. The relaxation basis is $H(t)=1-e^{-t/T}$. The diffusion sensitivity solves a linear unit slab with one driven surface, an insulated back and zero net current during rest. For mode $m=1,\dots,40$ let $\lambda_m=m^2/T$ and use the signed pre-rest current $I_j$ over each right-end interval of duration $\Delta t_j$. With elapsed time $s_j$ between the interval end and the last drive sample,

$$
B_m=\sum_j I_j e^{-\lambda_m s_j}\frac{1-e^{-\lambda_m\Delta t_j}}{\lambda_m},
\quad H(t)=\sum_m B_m (e^{-\lambda_m t}-1),
\quad \widehat{\Delta S}(t)=a[H(t)-H(t_0)].
$$

The uniform mode cancels during rest. The free amplitude absorbs units, optical sign and constants of the slab expansion. Estimate the amplitude by least squares at each trial T with a bounded optimization in log T over 30–30,000 s on the development leg alone. The exponential and slab gave T of 825 and 1,438 s. Since the optical observation operator, clock and diffusion length are uncertain, neither value determines a material diffusivity. Extraction (local), models (local) and post-score diagnostics (local) preserve the failed high-rate prediction.

## Learning and verification

Use nested coarse and fine responses for normalized axial G*, equal-inventory time, peak SD and late SD. Each task fits fine minus coarse, with coarse alone as a zero-residual baseline. Include coarse response, β, width, solid fraction, size and retention. Candidate families add slow-axis fractions and the fraction of contacts with either slow normal, boundary area density, number of connected grains and mean contact degree. For transient targets add actual wet area, penetration depth, local exchange and integrated exchange. Nominal strip and mouth are represented through geometry. Continuous variables use development means and standard deviations. Drop training-constant columns. No name, held label, future event field or fine metric is a feature. Report family ablation on the initial predictions.

Ridge uses a free intercept with squared slope penalty one. The GP uses standardized residuals, covariance

$$
k(x,x')=(1+u+u^2/3)e^{-u},\quad u=\sqrt{5}\lVert x-x'\rVert/3,\qquad K_y=K+0.01I.
$$

Its conditional residual mean in standardized units is $k_*^\mathsf T K_y^{-1} r$ and covariance is $K_{**}-K_*^\mathsf T K_y^{-1}K_*$. Undo centering and scaling before adding the coarse response. Latent 90% intervals use ±1.64485 conditional SD. They omit model discrepancy and numerical movement. Check empirical coverage and total width by parent.

Development contains 27 unique cap targets and 135 primary Tier 0–2 bath conditions on S1–S3. A separate wall-integral correction never augments the training sample count. The initial prediction lock (local) covers coarse feature sets, models, forecasts and policy order. The 63 Tier 3 paired units are new wall scenarios on known parent networks. Intact and sealed twins are shared known controls. The same pair incurs its full reference and temporal-control cost in every policy that uses it.

For a proposed pair U, compute the GP time gap to the known intact time, $d_i$. Weight near-ties by $w_i=0.02+\exp[-(d_i/\max(\sigma_i,0.0015))^2/2]$. With current covariance C and noise variance v, choose the largest

$$
\frac{\sum_i w_i[C_{:U}(C_{UU}+vI)^{-1}C_{U:}]_{ii}}{\widehat{\mathrm{cost}}(U)}.
$$

The denominator multiplies coarse times by the development median ratio of reference worker seconds to coarse dimensionless time. Update covariance for each batch choice before seeing outcomes. Coarse selection prioritizes the minimum predicted time gap. Random order uses seed 240415. Evaluate the longest complete prefix within 35, 70 and 105 serial solver seconds. This is a prespecified batch acquisition with retrospective budget scoring. The actual union was solved to score all policies. Paid estimates replace a common initial forecast for those cases only. Regret is the percentage excess true time of the selected candidate over the true minimum. A hit can still be unresolved when the gap is within numerical movement.

Only the 12 eligible outcomes selected by the 105 s GP prefix were added to development. The updated lock (local) precedes all verification fine runs. S4–S9 have fresh parent label hashes and seeds and stay out of training. Each supplies three resistance settings crossed with three unique cap masks, and nine transient cases per setting. The numerical sensitivity runs were commissioned only after scoring, never used for retraining. Parent resampling uses 20,000 paired resamples of the six group means with seed 240412. Interpret the percentiles descriptively given the limited number of networks.

The 23Z transfer analysis (local) uses three rotations of the held seed block. It separately omits an architecture family or every 16 µm row from the remaining training blocks. The matched control samples the same number of training rows using seed 240415. The historical late endpoint is own filling and is kept distinct from the new matched-inventory endpoint. Historic parent labels are retrospective. The initial model (local), feedback (local), ranking correction (local) and uncertainty checks (local) allow inspection without relabeling fine data.

## Multiscale transfer limits

[Mechanism table](../results/Mechanism_transfer.csv) and [phase-field contrast](../results/phase_control.csv) document admissible use. The 23V ordered-vacancy LiCoO₂ barrier of 0.66338 eV supplies no NMC811 rate. Bond-valence pathways suggest connectivity. The 80 ps MD record had zero resolved hops. Neither prefactors nor a directional diffusion estimate can be justified. Re-evaluating the previously admitted LiFePO₄ phase-field probe at fixed mean composition 0.46, the fast-axis G fell 41.39% for vacancy mobility and 67.06% for symmetric mobility from scaled time zero to 0.08. The frozen comparator is the initial field under each law. This order parameter is local composition. The contrast motivates state-dependent testing and leaves actual NMC grain motion and wall evolution open.
