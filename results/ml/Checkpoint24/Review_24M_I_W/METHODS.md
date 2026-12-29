# From crystallographic mobility to the reacting surface

This is a numerical validation of one simulated nine-grain solid. The physical endpoint is the mean concentration on the **solid side** of its wetted surface. The earlier networks test prediction of that quantity. A separate experimental screen asks which measurements share the model's operating conditions. The [source register](sources.csv) links each paper or record to its specific use.

## 1. What changes between particles?

The D48 solid spans 4 µm in x. Its outer cross-section obeys $|y|^{2.4}+|z|^{2.4}<(1.94\,\mathrm{\mu m})^{2.4}$. The slot removes $|x|<1.5$, $y>-0.25$, $|z|<0.125$ in µm. The same solid occupies 48.66523 µm³ in every arm. Nine nearest-site regions use the inherited metric with x scaled by 0.45. The grain is assigned at the clipped cell centroid. F and R change the slow-axis assignment. B blocks exchange on the internal wall and O opens it. Q is a separate sensitivity with one quarter of the interface exchange factor over the whole slot.

The constitutive prior is

$$
\partial_t c=-\nabla\cdot\mathbf J,\qquad
\mathbf J=-\mathbf D_g\nabla c,\qquad
\mathbf D_g=D_0\left(\mathbf I-\tfrac78\mathbf a_g\mathbf a_g^\mathsf T\right).
$$

Here $D_0=4\times10^{-15}$ m²/s, $\mathbf a_g$ is a Cartesian unit vector and $D_\parallel=D_0/8$ along that axis. The domain starts uniform at $c_0=50165.26498633016$ mol/m³ and 298.15 K. The concentration scale is 63104 mol/m³. These are inherited linear model assumptions. No DFT barrier, MD trajectory, EBSD assignment, phase-field evolution or measured constitutive law enters the calculation. Temperature and state dependence remain unconstrained.

The two assignments share the same seeds, 24160048 and 24170048. With $\hat{\mathbf r}$ measured from the analytic origin, the volume mean of $D_r/D_0=1-\frac78(\mathbf a_g\cdot\hat{\mathbf r})^2$ is 0.800 for F and 0.650 for R on the nominal mesh. These values describe an axis preference, not the texture of an individual measured cathode. [W1](https://doi.org/10.1038/s41467-019-13884-x) motivates testing radial alignment and chemical gradients separately. [W2](https://doi.org/10.1149/1945-7111/ab9a2c) and [W3](https://doi.org/10.1002/aenm.202506427) motivate distinguishing an open void, its wet fraction and its interface conductance.

## 2. Finite volumes and charge conservation

Scale lengths by $L=4$ µm, time by $t_D=L^2/D_0=4000$ s, concentration by $C=c_{\max}$ and molar rates by $Q_0=CD_0L$. In these variables, for area $A$ and normal distance $d_i$ let $h_i=d_i/(\mathbf n^\mathsf T\mathbf D_i\mathbf n/D_0)$. A same-grain face has conductance $A/(h_i+h_j)$. At a boundary each cell connects separately to a massless sheet node with $g_{is}=A/(h_i+0.03)$. The full normal interface resistance factor is 0.06. For a shared edge of length $l$ and host width $w_s$, use $k_s=0.006l/w_s$ and $g_{sm}=k_sk_m/\sum k$. The two normal rates can differ when there is lateral transport in the sheet.

A wet face connects to a common bath with $g_f=\eta_f A_f/(1+\eta_f h_i)$. Exterior $\eta=1$. Wall $\eta$ is 0, 1 or 0.25 in B, O or Q. With $u$ relative to the moving mean, $f_f=g_f(u_i-u_b)$ is positive outward and $c_{s,f}=\bar c+C(u_i-h_i f_f/A_f)$ is the solid trace. Dry faces carry zero current and have no weight. Use $c_s=\sum A_fc_{s,f}/\sum A_f$ over wet faces and $\ell=\bar c-c_s$. The bath is a distinct unknown. A zero net current permits local return currents.

Let $M$ be the diagonal cell volumes with zeros for sheets and bath, $V$ the total scaled volume, $\mathcal L$ the symmetric conductance Laplacian and $\delta$ the imposed fractional removal in one step. Backward Euler solves

$$
(Mt_D/\Delta t+\mathcal L)u^{n+1}
= M(u^n+\delta\mathbf 1)t_D/\Delta t
-\mathbf e_b V\delta t_D/\Delta t.
$$

The graph implements the resistance law at the current step. Diagonally scaled conjugate gradients use a relative tolerance of $1.5\times10^{-13}$. Every step checks local and sheet residuals, jump and bath relations, inventory, and extrema. Local rate defects are divided by the largest absolute link rate or $10^{-14}$, whichever is larger. Balance uses the larger summed absolute storage or outer exchange rate, floored at $10^{-12}$. Total rate uses the larger absolute target or summed absolute exchange rate with the same floor. These floors are in scaled units and apply during rest. The separate integrated audit compares cumulative storage, imposed removal and signed face totals with the bulk inventory. Fractional bounds are [−10⁻⁷, 1+10⁻⁷], local and inventory tolerances 10⁻⁶ and balance and rate tolerances 10⁻³. No concentration repair is applied.

The graph law check alone reuses the constitutive formula. Independent controls include a series slab, explicit oblique tensor response, a finite interface, an inclined junction, sparse direct versus iterative solves, a curl-like circulation, stale neighbor, reversed current and omitted area. The injected circulation passes an incidence-only balance but violates the link law. Cut exterior volumes do not remove the stepped internal boundaries.

## 3. What enters a cell model?

For one electron per lithium, $F=96485.33212$ C/mol. Consistent with [J2, Eqs. 10–15](https://escholarship.org/content/qt61g2r55k/qt61g2r55k.pdf), let

$$
I_p=F\int_{A_w}\mathbf J\cdot\mathbf n\,dA=-FV_p\dot{\bar c},\quad
a=A_w/V_p,\quad j=I_p/A_w,\quad I_d=a j V_{\mathrm{solid},d}.
$$

Here $a$ is per **active solid** volume. The external current is $\sum_d I_d+I_{\rm side}+I_{\rm cap}$ after applying the consistent sign convention. Loading, both electrode faces, depth allocation and active fraction each enter once. A terminal current alone cannot determine a particle's current density. The synthetic layer uses $6\times10^{-7}$ m³ and no parasitic current. For fixed extraction, $k=-4000\dot{\bar c}/C$ and $j=kCF/(4000a)$. Opening the slot increases the area from 74.84316 to 89.82127 µm² and multiplies j by about 0.833. Fixing j instead would change total charge.

For each depth, $r=aj/F$, $\tau_i=t_D\tau_i^*$ and the seven nonnegative archived coefficients $b_i$ give the exact constant-input update

$$
\bar c_{n+1}=\bar c_n-r\Delta t,\qquad
z_{i,n+1}=e^{-\Delta t/\tau_i}z_{i,n}
 + b_i t_D r(1-e^{-\Delta t/\tau_i}),\qquad c_s=\bar c-\sum_i z_i.
$$

Each trajectory begins at equilibrium with zero memory. The state cannot be reconstructed from an arbitrary set of seven values. The time constants in seconds are 1.6, 8, 24, 72, 200, 560 and 1600. The independent evaluator uses a direct affine voltage root. The untouched kit uses bisection. All 450 two-second steps per arm are compared. See [the fixed commands](PLAN.md) and the [exchange specification](scripts/kit/PAIRING.md).

Loop25 tests the artificial law $V=4.03+2.5(c_0-c_s)/C+0.20 I_d$. It first prescribes the reduced current in 3D. A separate free controller uses a zero-input trial at the existing state and the incremental response of a zero state to 0.32. Half-amplitude and independently solved accepted steps check superposition. It limits k to 0.32 and solves at 4.2 V without updating trial history. Switch time is the first limited interval end. Linear interpolation compares trajectories over their common charge range. At 240 s in the original schedules the integrated extraction is identical while the previous 120 s consist of rest in Pulse25 and continued extraction in Loop25.

No verified surface kinetic law applies to these particles. Export 100 area-quantile samples per nominal tick for a downstream quadrature of, for example, $\sum_f A_f i(c_{s,f})/A_w$ versus $i(c_s)$. The native square-root dispersion diagnostic has no fitted kinetic interpretation. Evaluate the solid trace with a physically supported OCP and electrolyte, negative-electrode, thermal and contact model. Avoid applying the common-bath exchange drop again. Neither $\lVert\mathbf J\rVert$ nor a hotspot determines volts.

## 4. Qualification and paired comparisons

On each placement compare 48³ against 32³ plus a 32³ half step. Repeat with 64³ against 48³ plus a 48³ half step, preserving both decisions. Time-weighted RMS means $\|y\|_t=(\sum_n\Delta t_n y_n^2/\sum_n\Delta t_n)^{1/2}$. Let $R=\|\ell_h\|_t$, $e=\|\hat\ell-\ell_h\|_t$ and $u=\|\ell_h-\ell_l\|_t+\|\ell_{l,1/2}-\ell_l\|_t+0.01$ mol/m³. Require $R>11u$ for resolution, $(e+u)/(R-u)<0.10$ and guarded absolute surface error below 631.04 mol/m³ at all prescribed events. The latter sums the absolute prediction error and the two pointwise absolute changes and floor. The tables also test every tick, including early transients. Both placements must pass. These are engineering sensitivities. They supply neither confidence intervals nor a rigorous continuum bound.

At fixed wall compare F minus R. At fixed texture compare B minus O. Contrast allowances sum the absolute contributions of their members. Take the union of both placement intervals. The exact decomposition on Pulse25 is

$$
\ell_B-\ell_O=[\ell_B-(\bar c_O-c_{s,O,\rm ext})]
+\frac{A_{\rm slot}}{A_w}(c_{s,O,\rm slot}-c_{s,O,\rm ext}).
$$

The first term is the change seen by the exterior. The second reweights the opened particle's two surfaces. A geometric reweighting and an altered transport solution can have opposite signs. This algebra does not identify microscopic changes in wetting kinetics.

[J1](https://doi.org/10.1149/1945-7111/ae7cb8) motivates a secondary sphere test. Fit only 0–240 s of simulated lag. Continue through 900 s without resetting memory. For sphere radius $R_s$, $t_s=R_s^2/D_{\rm app}$ and roots $\tan\lambda_m=\lambda_m$, a uniform initial state under piecewise volumetric extraction rate r has lag modes with $\tau_m=t_s/\lambda_m^2$ and steady contribution $2t_s r/(3\lambda_m^2)$. Update as above with these targets. The static sum is $t_s r/15$. Use 256 roots and the static tail, check 512 roots. Optimize log₁₀ D between −16 and −12 in SI units. Compare $R_s=(3V_p/4\pi)^{1/3}$ and $3/a$. Only their time scale is identified. The optional joint shifts of the early lag by its pointwise allowance test sensitivity. They do not define confidence bounds.

## 5. Spatial test and microscopy

The cell vector is a first face moment,
$\mathbf J_i=Q_0\sum_f f_{if}(\mathbf x_f-\mathbf x_i)/(L^2 v_i)$
using dimensionless positions and volumes and opposite outward signs for internal neighbors. The saved vectors are multiplied by 10⁶ to obtain µmol m⁻² s⁻¹. Compare the two native piecewise fields over exact intersection volumes on the common curved support using independent cross-section integration. Also integrate both fields onto the 32³ bins. Reference movement uses 48³/64³ and 64³/96³, each with half steps on the lower grid. Replace the scalar floor by 0.0063104 µmol m⁻² s⁻¹ and compute spatial volume RMS using all three components or each signed component. A passing binned value cannot qualify a native field.

Use common masks on the nominal 32³ predictor cells. Report all solid, grain-sheet neighbors, outer-face neighbors and cells whose centers lie within 0.25 µm of the slot box. Masks can overlap. The angle uses pairs with both vector norms above 0.063104 µmol m⁻² s⁻¹. Upper-decile overlap is intersection over union using volume and stable rank on the common pieces. Exact ties and a split threshold cell can perturb overlap. Inclined-facet comparisons use adjacent cell moments, with analytic arc-integrated normals in the high-resolution check. The nominal diagnostic uses a centroid normal. The exact rate is the primary conserved quantity. The two-point operator omits a tangential contribution to normal flux at an oblique anisotropic interface.

An analogue of [W1](https://www.nature.com/articles/s41467-019-13884-x) uses interior centered concentration-depletion gradients and the inward radius to the solid centroid. Bin their angles at 5° weighted by volume and gradient magnitude. Compare all interior stencils with single-grain stencils only. [W4](https://doi.org/10.1016/j.joule.2022.09.008) motivates comparing the outer and inner radial volume quintiles through loading and rest. [W5](https://doi.org/10.1016/j.xcrp.2021.100647) motivates an x-path projection using 37.4 nm pitch, a fixed material mask and separate Gaussian smoothing of path and signal with widths 0, 2 and 4 pixels. Sampling 62.5 nm nominal cells more finely adds no spatial resolution. These are forward diagnostics, without a measured transfer function or matched particle.

## 6. Data independence and reproducibility

All counts on D48 are repeated calculations on one known network. D119–124 are a retrospective replay of six earlier simulated networks. Each condition has two mesh placements. Compute 24 F-minus-R contrasts per method by taking absolute errors per placement before averaging. Resample the six whole networks together across methods 20,000 times, seed 241219. The interval estimates reflect network variation only. Waveforms and pixels do not increase sample size. [Eligibility](ELIGIBILITY.md) gives experimental evidence and [replay instructions](REPLAY.md) give executable checks.
