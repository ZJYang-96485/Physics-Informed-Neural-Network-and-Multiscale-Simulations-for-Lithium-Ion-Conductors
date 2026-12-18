# Methods and equations | 24E

**Question.** Can an inexpensive calculation predict the response of an unseen grain network, and can an independent experiment distinguish the mechanisms behind that response? The geometry study, cell study and optical study have different samples, chemistries and observation operators. A pass in one never substitutes for a pass in another.

The code, dimensional constants and checks below refer to this dated run. See [the frozen plan](../locks/plan.json), [source ledger](../results/Source_ledger.csv), [deviations](Deviations.md) and [case decisions](../results/Decisions.csv). Paths to earlier checkpoints in the production scripts are read dependencies. The small replay has its own dependencies.

## Evidence and grouping

* The 24D archive and its published checks at git revision 62566a8 are a consistency test. Raw measurement reprocessing, analytical truth tests and additional production solves have separate receipts. The kit disclosed all first-period Schmitt pairs, the Kim high-rate comparison and the four Xu contrast values. The primary measurement comparisons are diagnostic replications.
* Eight Kim MJ1 cells, first workbook only. Development uses cells 1–4 through 1.5C, including the C/20 reference. Held cell IDs 5–8 recur at three rates. Ten Schmitt MJ1 cells recur at two programmed rates. The units are cells within study. Omission sensitivity removes all rates for a cell together where rates are pooled. There is one eligible external study for the main CC test and none for the fast-rate transfer test. Dropping the only study leaves no test.
* The optical unit is one line on one particle from one study. No independent electrode replication is established. The four times and 69 positions are repeated samples. The two structural units are synthetic seed families D17 and D18. Each comprises two textures R and F, three twin conditions and all depths, times, transformations, grid sizes and model variants. D13 is a debug parent and D16 a historical control. D01–D08 train the conductance and spatial controls. D18 is the final primary evaluation, with subsequent fixed numerical diagnostics kept separate.
* The full roster, including unavailable sample identifiers, seeds, tolerances and clocks, is in locks/plan.json and supplementary locks. The program-only Kim curves and model parameters are in Forecasts.csv.gz and MJfit.json. Each predicted charge coordinate and voltage pair also defines the predicted V(Q). The disclosed external CC predictions are in the local archive at input/kit/derived/frozen.csv. Low_frozen.csv.gz contains the corrected slow programs. Projected.csv.gz and the two frozen prediction tables preserve model outputs before their corresponding scores. Historical outcomes were already public to this analysis.

## A. Whole-cell observations and the fast-charge error

For Kim et al. [initial workbooks, v1](https://doi.org/10.17632/75dyz5mt6d.1), the instrument step clock and record identifiers provide one-second I, V and temperature joins. Charge is positive. The 7, 8.75 and 10.5 A programs reach 4.2 V and then taper, with 0.175 A or 3600 s termination. See Kim_program.csv for all eight tests at each rate. The operational switch is the first recorded point at or above 4.1995 V. The measured termination time is separate. All 12 high-rate records reach the hour cap above 0.175 A.

The empirical rate control extrapolates median switch charge from 1 and 1.5C. For charge current $I$ in A, $f=(I-5.25)/1.75$, so $Q_s=Q_{1.5}+f(Q_{1.5}-Q_1)$ in Ah and $t_s=3600Q_s/I$ in s. The two voltage profiles are rescaled to their relative position along CC and extrapolated with the same factor. The CV tail uses $I\exp[-(t-t_s)/\tau]$ with $\tau=3600(Q_{end,1.5}-Q_s)/(I-0.175)$. This is a fitted within-study extrapolation.

The one-RC and particle controls share an effective voltage model. $U(Q)$ is the smoothed mean slow-charge terminal curve, extended linearly at the upper end. It is a pseudo-equilibrium reference. With $\Delta t=1$ s, current in A, voltages in V, temperature differences in K and resistance in ohms,

$$
z_{j,k+1}=a_j z_{j,k}+(1-a_j)I_k,\qquad a_j=\exp(-\Delta t/\tau_j),
$$
$$
E_k=U(Q_k)+b+R_p\sum_j w_j z_{j,k},\qquad
R_k=R_0+R_T\exp[-(T_k-T_0)/(20\,\mathrm K)],
$$
$$
I_k=\min\{I_{\mathrm{program}},(4.2-E_k)/R_k\},\quad
V_k=E_k+R_k I_k,\quad Q_{k+1}=Q_k+I_k\Delta t/3600 ,
$$
$$
T_{k+1}=T_k+\Delta t[\alpha I_k^2+\gamma I_k-\lambda(T_k-T_0)] .
$$

Here $z$ has units A. The three thermal coefficients have units K A⁻² s⁻¹, K A⁻¹ s⁻¹ and s⁻¹. They come from finite temperature increments over 30 s. The RC control uses one fitted decay. The particle control uses a nonnegative normalized spectrum fitted to a D01R lag response. Its seven time constants span 9.6 to 9600 s, with zero weight on the last. The fit uses every sixth sample with equal trace weighting. The current clamp follows the program. Measured-current input is confined to Kim_drive_only.csv as an oracle diagnostic.

The column-normalized training matrix has columns $I,\sum w_jz_j,1,I\exp[-\Delta T/20]$. Its condition numbers are 18.22 for RC and 22.05 for the particle model. Closely aligned current and temperature-scaled current columns leave an uncertain trade between the two resistances. A fitted offset absorbs both initial polarization and reference error. These coefficients cannot establish a unique microscopic mechanism. Identifiability.json records singular values, cosines and the weakest normalized direction.

For each held cell, let $a$ and $b$ be the earlier and later switches, each capped at $T=900$ s. Use the union of native sample times and endpoints, with linear interpolation within each trace. For $\delta I=\widehat I-I$,

$$
\Delta Q_{\rm native}={1\over3600}\left(\int_0^a+\int_a^b+\int_b^T\right)\delta I\,dt .
$$

The three terms measure shared CC, differing controller modes and shared CV. Divide the last signed integral or the integral of its absolute value by $T-b$ for mean bias or MAE in A. If $T=b$, the statistic is missing. Compute historical error separately from the predicted left-step state minus observed trapezoidal charge. Their difference is quadrature. The decision requires improvement in both absolute switch and 900 s charge errors beyond two seconds and $2I/3600$ Ah, or worse documented resolution, with no material held-rate regression on a genuinely new study.

For [Schmitt et al.](https://doi.org/10.14459/2022mp1690455) and their [protocol](https://doi.org/10.1016/j.est.2022.106517), compare at the same voltage threshold and separately at the end of the forecast controller. Report CC voltage through the shorter common interval, first 900 s and error at the experimental crossing. The same-rate control uses the nominal training C-rate. The ampere-interpolated control uses neighboring training programs. Start clock, reference capacity, rest offset, nominal initial charge, resistance and thermal one-factor perturbations are diagnostic. No test-derived adjustment is scored as prospective. SOC and temperature history are unresolved. The corrected slow diagnostics use C/6 and C/8. Current-integrated charge before switching largely restates the programmed input.

## B. Optical observation operator

Use [Xu et al. supporting data](https://doi.org/10.17863/CAM.89944), [article](https://doi.org/10.1016/j.joule.2022.09.008) and [supplement](https://doi.org/10.17863/CAM.88703). Read only the position and four experimental columns of Figure 3E. The charge-branch signal is positive for depletion. The composition is nominal LiNi₀.₈₇Mn₀.₀₅Co₀.₀₈O₂. The idealized basal prism has suppressed out-of-plane transport. No Euler angles were inferred. A common nonzero mask in the Figure 3C experimental maps supplies 3,874 pixels at 35.2 nm, or 4.8000 µm². Its raster boundary and approximate chord are sources of uncertainty.

At 70 A kg⁻¹, an assumed density of 4780 kg m⁻³ and site density $c_*=\rho/M=49044.35$ mol m⁻³ give mean occupancy loss $s=70\rho/(F c_*)=7.071\times10^{-5}$ s⁻¹. At the reference area/perimeter ratio $4.87/8.06$ µm, $i=F c_* s A/P=0.2022$ A m⁻². Here $F=96485.33212$ C mol⁻¹. The solver distributes the prescribed total extraction over lateral raster faces. It starts at $\theta=0.95$ and conserves the integrated mean occupancy $\theta_0-st$.

$$
\partial_t\theta=\nabla^2 H(\theta),\qquad H(\theta)=\int^\theta D_{\rm chem}(u)\,du,\qquad
D_{\rm chem}=D_{\rm hop}\theta {F\over RT}{dU\over d(1-\theta)} .
$$

Use T = 298.15 K and $R=8.314462618$ J mol⁻¹ K⁻¹. Convert Figure 3B from cm² s⁻¹ to µm² s⁻¹ for the planar solver. The unscaled sensitivity multiplies the source-scaled hopping curve by 3.5. The published calibration remains a separate diagnostic. A shape-preserving cubic derivative uses approximate readings of Supplementary Figure S1A in GITT_readout.csv. Endpoint continuation and a positive 0.005 V derivative floor regularize this approximation. The thermodynamic factor enters once. Constant chemical diffusivity takes the value at 0.95. Uniform depletion, hopping alone, axis-aligned slow directions, current ±30%, morphology ±1 pixel, and a tighter BDF tolerance test model assumptions. See Optical_numerics.csv for bounds and inventory errors.

The projected quantity is $(0.95-\theta)/0.95$, a contrast proxy. Convolve the masked numerator and mask separately with a Gaussian of 0.10 µm standard deviation, then divide. Sample the centered 69-point horizontal chord across the centroid row using linear interpolation and nearest supported endpoints. The common chord is only about 68 pixels wide. Ideal depth weighting cancels under constant depth. Shifted rows with exponential weights approximate a tilted sampling plane. Separate one-pixel shifts, zero and 0.20 µm blur and edge trimming test registration. No fitted time shift was used. The edge statistic subtracts the central 20% mean from the combined outer 20% on either side. Compare uncentered RMSE, peak-normalized error, centered shape, finite-difference gradient angle and the first sampled time at half of each series' global peak. A discrete lag is interval-limited by 10 min observations and 30 s model samples. A one-dimensional gradient angle is a profile statistic. Neither absolute concentration nor three signed flux components are observed.

## C. Oriented solid and current balance

The 4 µm box has a rounded cross section $|y|^{2.4}+|z|^{2.4}<1.94^{2.4}$ with coordinates in µm. Nine nearest-seed grains use metric weights $(0.45,1,1)$ on coordinate distances. Random textures choose a cardinal slow axis per grain. The radial rule selects the slow axis least aligned with the grain-center radius. The slot has $|x|<1.5$ µm, $y>-0.25$ µm and $-0.125\le z<0.125$ µm. Blocked and open share the cut geometry. Only wall exchange changes. Intact has no cut.

$$
D_g=D_0 R_g\,{\rm diag}(1,1,1/8)\,R_g^\mathsf{T},\qquad
\mathbf J=-D_g\nabla c,\qquad\partial_t c=-\nabla\cdot\mathbf J.
$$

Here $D_0=4\times10^{-15}$ m² s⁻¹, $c_{\max}=63104$ mol m⁻³ and $L=4$ µm. Thus $t_D=L^2/D_0=4000$ s. The vector scale is $c_{\max}D_0/L=63.104$ µmol m⁻² s⁻¹. Positive outward solid flux means extraction. $j=F\mathbf J\cdot\mathbf n$ in A m⁻², and $I=\int j\,dA$. Integrate actual wetted faces once. Local particle currents are fractions of the total electrode current. The boundary law allocates the imposed electrode-depth extraction to solid faces via a common bath and Robin conductance. It does not identify local exchange kinetics from data.

On the nondimensional grid $h=1/n$, $u=c/c_{\max}$ and $d_k=D_{kk}/D_0$. A same-grain edge carries $q=hd_k(u_i-u_j)$. A face connected to a grain-boundary node has conductance $[(2hd_k)^{-1}+\beta/(2h^2)]^{-1}$ with $\beta=0.06$. Adjacent sheet faces sharing an edge have weight $2\tau/m$ for $m$ incident faces and $\tau=0.003$ at 4 µm. One massless sheet node per boundary face prevents double counting. The solid update satisfies

$$
h^3(u_i^{k+1}-u_i^k)/\Delta t^*+\sum_{f\in i}q_f^{k+1}=0 .
$$

The surface half cell and dimensionless Bi = 1 exchange are in series. The prescribed loss is integrated over the actual time increment including event endpoints. Cell-vector components average signed opposing face densities, preserving component signs. Flux in a saved snapshot represents the last implicit step ending at its timestamp. Instantaneous variation within that step is unresolved. The three cardinal axes are admissible in the production graph. Off-diagonal tensors require a consistent mixed stencil. The periodic test injects transverse differences only into a separate verification path.

The independent periodic reference and the production check compare point samples of decaying Fourier modes to exact vector and divergence values. They also rotate the tensor and mode. The axial slab has analytical normalized conductance $[0.5/d_1+\beta+0.5/d_2]^{-1}$. With $d_1=1,d_2=0.125$ the result is 0.219298. The zero control checks the equilibrium floor. The physical rotation test transforms voxel geometry, crystal axes, normals and common scalar loading by +90° about x before transforming the vector back. Half-voxel translation samples the same continuous geometry on a shifted y grid. The aperture spans 4, 6, 8 and 10 cells on the four meshes.

## D. The full-cell link and numerical screens

In the inherited thermal porous-electrode model, $a_*=A_{\rm wet}/V_{\rm solid}$ in normalized coordinates gives dimensional specific area $a_*/L$. Particle population changes by $1/q$ for retained volume ratio $q$ at fixed active inventory, 75.6 µm thickness and 0.665 solid fraction. This idealization ignores packing cost. The nonnegative spectrum fits the normalized difference between mean and wetted surface concentration. The positive-electrode diffusion closure at every electrode position obeys

$$
\dot z_j={w_j t_D(-\dot{\bar c})-z_j\over \tau_j t_D},\qquad
c_s=\bar c-\sum_j z_j .
$$

Here $z_j$ is in mol m⁻³ and $\tau_j$ is a dimensionless pole. The full cell supplies local molar flux and current for a separate direct 3D replay. Its vector field does not feed back a second time. This is a reduced coupling with prescribed local extraction. The second size scales L to 2 µm, reducing $t_D$ by four and doubling specific area. The whole particle and slot scale together. The dimensionless kernel is held fixed, so this test cannot establish a size-invariant dimensional boundary law.

The [Landesfeind–Gasteiger property source](https://doi.org/10.1149/2.0571912jes) is a scenario for LiPF₆ in EC:EMC 3:7 by mass. It does not identify the exact commercial electrolyte. With $x$ the numerical molarity and $T$ in K,

$$
D_e=1.01\times10^{-7}\exp(1.01x-1560/T-487x/T)\ {\rm m^2\,s^{-1}},
$$
$$
\kappa={0.0521(T-227)x[1-1.06\sqrt{x}+0.353x(1-0.00359e^{1000/T})]\over1+0.00148x^4 e^{1000/T}}\ {\rm S\,m^{-1}} .
$$

Transference and thermodynamic factor use 24D graph fits k and h in Graph_fits.json in basis $(1,x,y,x^2,xy,y^2,x^3,x^2y,xy^2)$, $y=(T-273.15)/50$. Recheck the 0.35–3 M and 0–50 °C intersection at every returned adaptive step and salt node. No guarantee is made for hidden nonlinear iterations. Truncate evidentiary support at the first exit. The 10 A simulation begins at 10%, reaches 4.2 V then holds to C/20 and rests. The cell's capacity window is 5.153198326 Ah. For unity efficiency,

$$
Q_{\rm need}=0.70 Q_{\rm window},\quad I_{\rm need}=3600Q_{\rm need}/900,\quad
{\rm SOC}(t)=0.10+Q_{\rm accepted}(t)/Q_{\rm window}.
$$

At common CC the 0.4 Ah event is at 144 s, the 100 s event at 0.2778 Ah and the 900 s event at 2.5 Ah. Also compare 5 s before the earliest matched switch and at each controller's own switch. The latter events are not simultaneous. The model SOC is for this full-cell scenario only.

For each comparison restrict the fine field to coarse voxels by exact overlap of active solid volumes. Use common support weights $w_i$, reporting discarded fractions for both grids. For field $v$ and reference $r$,

$$
e={\left[\sum_i w_i\lVert v_i-r_i\rVert^2\right]^{1/2}\over\left[\sum_i w_i\lVert r_i\rVert^2\right]^{1/2}} .
$$

Use the full vector or a single component's own denominator. Tables include dimensional RMS and signed mean bias. At both magnitudes above 0.001 normalized, compute the volume-weighted angle between vectors and sign flips. An absolute numerical allocation $\epsilon=10^{-4}$ in normalized flux units corresponds to 0.0063104 µmol m⁻² s⁻¹. A component below $10\epsilon$ RMS is indeterminate. The optimistic movement bound is $\max(0,\mathrm{RMS}(v-r)-2\epsilon)/(\mathrm{RMS}(r)+\epsilon)$. It is a sensitivity bound, never a replacement for measured movement. Zero-control residuals do not exceed this allocation. Concentration has its own scale.

Require vector and concentration movement below 10%, intersection over union at least 0.5 for each extreme decile of magnitude and change below 10% in mean magnitude on the finer hot decile. Apply the signed 10% gate separately to every component. Run 64³ to 96³ at 5 s and halve time at 64³. Report the additional 96³ to 128³ and 96³ half-step comparisons separately, first at 100 s and then at all five clocks in a full-duration replay. Local zones in priority order are slot, remaining exterior, triple or higher junction, two-grain interface, bulk. Aggregate interface and boundary masks can overlap. Sheet and solid residual controls, bounded occupancy, positive salt, <0.1% inventory error, ≤1 mA current mismatch and <5% conductance movement remain distinct requirements.

## E. Frozen controls and limits

A training-only ridge correction minimizes $\lVert y-G_{32}-Xb\rVert_2^2+\lVert b\rVert_2^2$ with standardized inputs and intercept. It uses directional Voigt response, geometry class, loading axis, radial alignment, coarse solution and retention. The orientation control uses the orientation average, mask, axis and interactions. The coarse control uses the 32³ solution directly. Compare to the accepted 96³ response. The 95% rule is $G_{\rm slotted}/G_{\rm intact}\ge0.95$. Move numerator and denominator in opposite directions by their respective absolute refinement changes to form a numerical sensitivity envelope. This is not a statistical confidence interval.

Auxiliary spatial models predict RMS flux, three signed moments $\langle(x_k-\bar x_k)J_k\rangle$ with positions normalized by L, and bulk–surface lag for the middle 100 s frame. Training uses standardized D01–08 unit-extraction responses rescaled to the held input. No measured response enters the predictors. Eligibility depends on the corresponding numerical quantity. See spatial_predict.py and Fine_spatial.csv. A spatial summary cannot certify a voxel-level vector. A concentration movie constrains divergence under assumptions about sources and exchange. Adding a divergence-free, tangential field leaves that observation unchanged. Full vector identification needs additional information.
