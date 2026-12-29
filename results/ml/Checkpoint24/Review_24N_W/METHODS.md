# From a simulated cathode surface to an observable voltage

## 1. Geometry and solid transport

The independent simulation unit is the previously examined synthetic D48 particle. The extruded cross section obeys $|y|^{2.4}+|z|^{2.4}<(1.94\,\mu\mathrm{m})^{2.4}$ with length $L=4\,\mu\mathrm m$. An internal slot is removed from the solid in **both** access conditions. The solid volume is $4.86652\times 10^{-17}\,\mathrm{m^3}$. Nine seeded grains share this shape. The F assignment takes the Cartesian direction of smallest absolute coordinate of each seed as the slow axis. R uses a fixed pseudorandom assignment. B blocks the slot and O wets it. B and O have 74.843 and 89.821 µm² of wet area respectively. These changes do not represent additional particles or observations.

The inherited model is linear, single phase and isothermal. Let $x=c/C$, $C=63\,104\,\mathrm{mol\,m^{-3}}$, $x_0=0.7949617296261753$, $F=96\,485.33212\,\mathrm{C\,mol^{-1}}$. For slow axis $\mathbf e$,

$$
\mathbf D=D_f\!\left(\mathbf I-\tfrac78\mathbf e\mathbf e^\mathsf T\right),\qquad
\mathbf J=-C\mathbf D\nabla x,\qquad C\partial_t x=-\nabla\!\cdot\mathbf J,\qquad
D_f=4\times10^{-15}\,\mathrm{m^2\,s^{-1}},\quad t_D=L^2/D_f=4000\,\mathrm s .
$$

The dimensionless drive $k$ sets extraction $r=kC/t_D$. A particle of volume $V_p$ and wet area $A_w$ has $a=A_w/V_p$, mean current density $j=Fr/a$ and layer current $I=jaV_\mathrm{act}$. Thus changing accessible area redistributes demand at fixed total current. The synthetic tests use $V_\mathrm{act}=6\times 10^{-7}\,\mathrm{m^3}$. Neither that value nor $k$ is transferred to a measured cell.

With coordinates normalized by $L$, a Cartesian link inside a grain has conductance $A/(h_i+h_j)$ for face area $A$. Each $h_i$ is the normal center distance divided by the normalized normal diffusivity. Two sides of a grain boundary connect to a massless sheet with conductances $A/(h_i+0.03)$ and $A/(h_j+0.03)$. Tangential sheet links use edge length over host width times 0.006, eliminating the shared edge potential by conductance weighting. This approximation uses a full host width even on a clipped sheet. On the exterior and slot, $g=\eta A/(1+\eta h)$, where $\eta=1$ on wetted surfaces and zero elsewhere. The dimensionless sheet and bath coefficients are inherited hypotheses.

Write $u=x-\bar x$ and $\Delta q=k\Delta t/t_D$. With diagonal dimensionless cell volumes $M$ (zero on bath and sheets), link incidence $B$, conductances $G$, and bath basis vector $e_b$, solve

$$
\left[\frac{t_D}{\Delta t}M+B^\mathsf T G B\right]u^{n+1}
=\frac{t_D}{\Delta t} M(u^n+\Delta q\,\mathbf 1)-e_b\left(\sum_i M_{ii}\right)k,\qquad
\bar x^{n+1}=\bar x^n-\Delta q .
$$

The inherited solver uses symmetrically scaled conjugate gradients in float64 with relative tolerance $1.5\times10^{-13}$. Its signed dimensionless external flow is $f=g(u_i-u_b)$ outward. The solid trace is $x_f=\bar x+u_i-h f/A$, and $c_s=C\sum_{\mathrm{wet}}A_fx_f/\sum_{\mathrm{wet}}A_f$. The lag $\ell=\bar c-c_s$ is positive for an extraction-depleted surface. The bath and the adjacent cell center are different from this solid trace. Physical facet current is $FD_fCLf$. Summing those currents, internal storage and imposed charge separately checks conservation. Opposite signed local flows can coexist at net rest.

Each accepted step checks the original scaled local, integrated, interface and sheet defects, including Robin traces and both sides of finite jumps. The original flux floors are $10^{-14}$ in local scaling and $10^{-12}$ for total rate and balance. Concentration ratios must stay within $[-10^{-7},1+10^{-7}]$, local defects and normalized inventory below $10^{-6}$, rate and balance below $10^{-3}$. No clipping, resets or relaxation of these tests are allowed. The original geometry and physics remain byte-identical to 24M-I. Direct runs add clocks, geometry verification and per-step audits. The separate incidence assembly reuses the shape only. Cartesian alignment simplifies the interior anisotropy. Curvature introduces an oblique normal and nonorthogonality. Mesh movement alone cannot bound that approximation.

## 2. Reduction and controls

Training uses a single 0.40 step through 160 s followed by a rest through 900 s on a fine clock. The target averages the two 64³ placements per arm. For 37 fixed logarithmic time constants 0.01–6400 s and zero initial memory,

$$
z_{m,n+1}=\frac{z_{m,n}+(\Delta t/\tau_m)C k_n}{1+\Delta t/\tau_m},\quad
\hat\ell_n=\sum_m b_m z_{m,n},\qquad
\min_{b\ge0}\sum_n\frac{(\hat\ell_n-\ell_n)^2}{\max(|\ell_n|,5)^2}+10^{-8}\lVert b\rVert_2^2.
$$

The denominator is in mol m⁻³. This nonnegative regression is the only new fitted particle reduction. It predicts surface lag while the bulk follows charge exactly. No instantaneous term was added. The update matches backward Euler in the direct integrator. An exponential update of identical weights diagnoses the dependence on that choice. The v1 and FAST1 coefficients and exact exponential updates are frozen separately. The zero-lag model and two sphere controls use the same command. For a sphere with $\omega=D/R^2$, the roots $\tan\lambda_m=\lambda_m$ are strictly positive, $\tau_m=1/(\omega\lambda_m^2)$ and

$$
\ell_\mathrm{sph}=\sum_{m=1}^{256}\frac{2\tau_m}{3t_D}z_m+
Ck\left(\frac{1}{15\omega t_D}-\sum_{m=1}^{256}\frac{2\tau_m}{3t_D}\right),\qquad
\tau_m\dot z_m=Ck-z_m.
$$

The tail is the residual of the constant-flux steady limit. Use the exponential update of each mode on each constant interval. One sphere uses exported frequencies. The other minimizes the same weighted calibration residual over $\log_{10}(\omega/\mathrm{s^{-1}})\in[-6,-1]$. The measured-history sphere sensitivities instead use given radii and fixed $D_f$. No test-specific scale or diffusivity is fitted.

The table columns are aligned interval ends in seconds and concentration lags in mol m⁻³. Per arm, drive and placement compute $R=\operatorname{RMS}(\ell_{64})$, $e=\operatorname{RMS}(\hat\ell-\ell_{64})$ and $u=\operatorname{RMS}(\ell_{64}-\ell_{48})+\operatorname{RMS}(\ell_{48,h/2}-\ell_{48})+0.01$. The wave passes for $R>11u$, $(e+u)/(R-u)<0.10$ and all $|\hat\ell_i-\ell_{64,i}|+u_i<631.04$. The point allowance $u_i$ substitutes absolute differences for RMS. For the long drives, recovery is $c_s(360)-c_s(242)=\ell(242)-\ell(360)$. For any linear contrast $d=\sum_i w_i y_i$ use $u_d=\sum_i |w_i|u_i$. Resolve only if $|d|>u_d$. Count inside if $|\hat d-d|\le u_d$ and resolved. Require both placements. No empirical confidence level attaches to a grid allowance. Independent arithmetic also checks signed contrasts and their errors against the supplied gate implementation. See the [fixed plan](PLAN.md) for denominators.

## 3. Conditional measured-current replay

The new conditional case N24-COND1 uses the NMC working potential against lithium in [Kuhn et al., 2327](https://zenodo.org/records/15537295). It assumes every signed terminal coulomb is Faradaic extraction after reversing the recorded sign. A single uniform layer represents the 18 mm disk at thickness 74 µm, solids fraction 0.77 and active multiplier 0.92. This gives $V_\mathrm{act}=1.3340\times10^{-8}\,\mathrm{m^3}$. These are priors from the [parameter lineage](electrode/lineage.md). The recorded charge tests a swing, with no identification of the initial lithiation, gradients or species-specific transport coefficient.

Integrate piecewise-linear current between every recorded sample, including the initial rest, reversals and each interval between two commands. Define

$$
q(t)=\frac{\int_{t_0}^t-I_\mathrm{instrument}\,dt}{F C V_\mathrm{act}},\quad
\bar x=x_0-q,\quad k_i=t_D(q_{i+1}-q_i)/\Delta t,\quad
\alpha(T)=\exp\!\left[\frac{E_a}{R_g}\left(\frac1{298.15}-\frac1T\right)\right].
$$

The baseline uses $E_a=0$. The sensitivity scales all rates together via effective intervals $\alpha\Delta t$ and $k/\alpha$, at measured midpoint temperature and $E_a=40$ kJ mol⁻¹, including ±1 K offsets. This is a common time scaling, with no independent thermal calibration. The marcher refines across transitions and preserves integrated current under bisection. At each event it re-solves the algebraic bath using the instantaneous sampled end current and the committed state. At zero current the net surface demand vanishes immediately. Observe the loaded and first zero samples separately. No interfacial potential is inferred from the auxiliary bath variable.

For an affine illustrative positive-electrode equilibrium potential $U(x)=4-s(x-x_0)$ V with $s\in\{0.5,1,2\}$ V per unit lithiation, use $s=1$ as the reference. The absolute intercept cancels from all scored differences. With $g(x)=2\sqrt{x(1-x)}$ and an exchange scale $i_0$ of 0.1, 1 or 10 A m⁻², the mean-overpotential approximation reads

$$
U_+=U(\bar x_s)+\frac{2R_gT}{F}\operatorname{asinh}\!\left(\frac{j}{2i_0\langle g(x_f)\rangle_A}\right)+U_e+U_\mathrm{drift}.
$$

Compare this facet exchange factor with $g(\bar x_s)$. Positive extraction has positive overpotential. The baseline has zero added contact, electrolyte and reference terms. A jump is the loaded potential minus the first zero-current potential. At zero current the kinetic term in this closure vanishes. For the 2–120 s interval, the positive drop in mV is $1000s[x_s(120)-x_s(2)]$. Long drift extends from 120 s through the end of the unforced rest. The supplementary facet calculation solves for a common solid potential given each facet's own OCP, then checks its implied local currents against the Robin field. It is a one-way observation check. Neither closure couples Butler–Volmer kinetics back into the transport solution.

Other controls are zero lag at the same wet area and the area-radius $R=3/a$ and volume-radius $R=(3V_p/4\pi)^{1/3}$ spheres with their own areas. The [related OCV](https://zenodo.org/records/15537435) sensitivity uses a shape-preserving cubic on positive extracted coulombs, evaluated at $(x_0-x_s)FCV_\mathrm{act}$ without extrapolation. It reuses the target record and is excluded from predictive comparisons. Uniform initial shifts and loading multipliers use $x'=x'_0+(x-x_0)/v$ under the linear law only, checking all-step bounds. The current-driven electrolyte sensitivity obeys $\tau\dot U_e+U_e=A I/(0.5\,\mathrm{mA})$ for $\tau=10,60,300$ s and $A=0$ to 10 mV. Drift up to ±1 mV per 120 s is a scenario. The ranges quantify ambiguity under specific assumptions.

## 4. Experimental comparisons and predictions

The [electrode study](electrode/METHODS.md) centers the rest curve at 2 s, integrates absolute prediction error over the union of native and model timestamps and freezes one training and selection path across all candidates. An empirical comparison of shapes and a replay with measured current answer different questions. A predicted D48 shape can aid a regression without identifying the particle that generated the experimental data.

The [cell study](cell/README.md) uses [Kim et al. v1](https://doi.org/10.17632/75dyz5mt6d.1). It forecasts from 240 s on a common time base, preserving whole cells, the area model's common prefix correction and the observed voltage-proxy event for scoring. Only the independent numerical tests use the historical Loop25 controller. The [cell diagnosis](cell/diagnosis.md) separates a calibration boundary from a statement about physical diffusion.
