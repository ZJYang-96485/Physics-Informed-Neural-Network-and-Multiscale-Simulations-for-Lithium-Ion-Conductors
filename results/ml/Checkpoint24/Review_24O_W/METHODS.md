# 24O | Mathematical and computational methods

[Locked design](PLAN.md) · [Particle implementation](physics/kinetics.py) · [Native electrode methods](electrode/METHODS.md) · [Independent scoring](scoring/METHODS.md) · [Cell methods](cell/README.md)

## Layer current, inventory and a conditional particle

Let $x$ be the occupied fraction, $C=63104$ mol m⁻³ the concentration at full occupancy, $F=96485.33212$ C mol⁻¹ and $I=-I_{\rm instrument}$ in A for the Kuhn charge record. Positive current removes lithium. The effective layer volume and volume-scaled current obey

$$
V_a=\pi(0.009)^2(74\times10^{-6})(0.77)(0.92)\ {\rm m^3},\qquad
q(t)=\frac{\int_0^t I\,dt}{FCV_a},\qquad
\bar x=x_0-q,\qquad I_p=I V_p/V_a.
$$

Use $x_0=0.7949617296261753$ and zero electrical memory before the record. Inventory scaling enters once. The selected layer is equipotential, isothermal at 298.15 K in the nominal calculation and uniformly loaded. There is no depth-dependent electrolyte or electronic potential. D48 is a synthetic 4 µm long clipped body with nine grains. R assigns a randomly chosen slow Cartesian axis to each grain. F uses the axis with the smallest absolute grain-seed coordinate. The internal slot removes identical solid volumes in B and O. Its walls have zero or full access respectively. The external end face is wet in all four cases.

$$
\mathbf D_g=D_f(\mathbf 1-\tfrac78\mathbf a_g\mathbf a_g^{\mathsf T}),
\quad D_f=4\times10^{-15}\ {\rm m^2\,s^{-1}},\quad
\mathbf J=-C\mathbf D_g\nabla x,\quad C\partial_t x=-\nabla\cdot\mathbf J .
$$

Here $\mathbf 1$ is the identity tensor. The grid uses clipped volumes and face areas. In units of $L=4$ µm, $t_D=L^2/D_f=4000$ s and $K=FCD_f/L$, a bulk link has conductance equal to dimensionless area divided by the sum of the two normal half resistances. Grain boundaries use massless sheet nodes with additional dimensionless resistance 0.03 on each side. Lateral incident weights use 0.006 times edge length divided by tangential distance. Junction elimination gives $w_{ij}=w_iw_j/\sum w$. These are inherited conditional values. No measured grain-boundary diffusivity or energy is inferred.

## Facet coupling and discrete checks

Let $j_f=F\mathbf J_f\cdot\mathbf n_f$ in A m⁻². Impose $\sum_{\mathrm{wet}}A_f j_f=I_p$ with physical areas. Blocked current is zero. At each wet facet retain the solid half resistance $h_f$, and solve

$$
x_f=x_i^{n+1}-h_fj_f/K,\quad
U(x)=4-s(x-x_0),\quad g(x)=2\sqrt{x(1-x)},\quad
j_f=2i_0g(x_f)\sinh\!\left(\frac{\phi-U(x_f)}{B}\right),\quad B=2RT/F .
$$

The common $\phi$ is in volts, $s=1$ V per fraction, $i_0=1$ A m⁻². The small-signal check at $x=0.60$ uses $KB/[2g(0.60)s]=0.159658$ A m⁻². For the historical Robin alternative, solve $j_f=K(x_f-x_b)$ instead, then observe $U(\langle x_f\rangle_A)+B\operatorname{asinh}(\bar j/[2i_0\langle g\rangle_A])$. A prescribed uniform control uses $\bar x$ at all facets. A physical surface excess is the difference from that control. Neither the Robin bath nor an additional reaction voltage is added to the coupled solution.

For dimensionless solid volumes $v_i$, oriented internal weights $w_{ij}$ and dimensionless areas $a_f$, the backward Euler conservation row reads

$$
\frac{t_Dv_i}{\Delta t}(x_i^{n+1}-x_i^n)
+\sum_j w_{ij}(x_i^{n+1}-x_j^{n+1})+\sum_{f\in i}a_f j_f/K=0 .
$$

Sheet rows omit storage. Work in $x_i-\bar x$ and add the known inventory increment to the right-hand side. Linearize the inverse reaction law, update its exchange factor at the new trace and solve the symmetric scaled sparse system by conjugate gradients. Re-evaluate the forward nonlinear residual. A failed step rolls back and halves time. Concentrations are never clipped. At an instantaneous synthetic interruption, fix the stored fractions and re-solve the traces with zero net demand. In the measured record, first advance the last measured arrival interval with its actual integrated current. The [independent replay](physics/independent.py) instead linearizes forward kinetics and eliminates the common potential through a rank-one correction.

Check normalized local, sheet, jump, kinetic and inventory residuals below $10^{-6}$, balance and current below $10^{-3}$, fractions in $[-10^{-7},1+10^{-7}]$. Local normalization uses peak face flow with a $10^{-14}$ floor. Global balance uses absolute summed magnitudes with a $10^{-12}$ floor. Log absolute particle-current defects too. The direct measured-current run accepted 1,408,800 steps without retries. The largest normalized local, sheet, kinetic, inventory and balance defects were $1.92\times10^{-8}$, $7.66\times10^{-9}$, $2.00\times10^{-8}$, $4.27\times10^{-12}$ and $6.56\times10^{-9}$. Stored and surface fractions remained inside 0.1723–0.7950. At the selected events the maximum fixed-current mismatch was $1.15\times10^{-26}$ A. The four two-face reference potentials matched within $1.07\times10^{-14}$ V. These checks test the implemented equations.

## Numerical contrasts and reduced controls

The schedules use the same net inventory and last step. For each arm form $D_h(t)=1000[\phi_h(2)-\phi_h(t)]$ in mV, after the interruption. For a contrast $c^\mathsf T y$ add $\sum_i |c_i|u_i$, where $u_i$ sums observed absolute mesh, half-step, placement and algebraic movements. Require the same sign on both placements and a positive lower bound in magnitude. The half step uses 32³ at one placement. The algebraic proxy is $10^{-6}$ mV per voltage, challenged independently for FB. Endpoint sums give an additional conservative screen. The [paired methods](physics/PAIRED.md) detail individual weights.

For the historical linear filter,

$$
z_{k,n+1}=\frac{\tau_k z_{k,n}+\Delta t \,t_D\dot q}{\tau_k+\Delta t},
\qquad \ell=C\sum_k b_kz_k,\qquad x_s=\bar x-\ell/C .
$$

The coefficients are the fixed 24N 37-mode fits for each arm. For a sphere with radius $3V_p/A_{\rm wet}$ or $(3V_p/4\pi)^{1/3}$ use 256 positive roots of $\tan\lambda=\lambda$, $\tau=R^2/(D_f\lambda^2)$, $b=2\tau/(3t_D)$ and a static tail matching the steady limit. A 512-root truncation check changed the tested signal by at most 0.000657 mV. The fastest filter time is 0.01 s, below the calibration step.

The historical wave test uses RMS reference $R_0$, RMS discrepancy $e$ and $u$ equal to RMS mesh movement plus RMS time movement plus 0.01 mol m⁻³. Require $R_0>11u$, $(e+u)/(R_0-u)<0.10$ and every absolute discrepancy plus local allowance below 631.04 mol m⁻³. Archived 64³ versus 48³ and half-step 48³ support that test only on the previous controls. Event comparisons under measured forcing use 32³, 48³ and half-step 32³. No new equivalence is asserted.

## Forecasting with measured forcing

Keep all 1,375,793 native intervals including signed reversals and pauses. The 36 pulses integrate to 40.20652 C. At each committed clock use the native trapezoidal inventory change over completed intervals. At intervening native reads add the latest committed excess to the instantaneous uniform voltage. The [clock implementation](physics/features.py) supplies 11,740 steps or 23,480 on refinement. The +120 s rest forecast precedes any use of elapsed late rest for the next pulse. Voltage and temperature suffixes cannot drive the physics.

For current in mA, electrical resistances in Ω, voltage in mV and physical excess $p$ averaged over all four scenarios, use

$$
z_j'=e^{-\Delta t/\tau_j}z_j+(1-e^{-\Delta t/\tau_j})I_{\rm avg},\quad
H(q)=s_0 q+\frac{s_1-s_0}{2x_0}q^2,\quad
W=H(q)+R_s I+\sum_j R_jz_j+\gamma p .
$$

The primary prediction is the last five-second median pre-pulse voltage plus $W(t)-W_{\rm pre}$. Zero pre-record memory carries forward continuously. The baseline has constant slope and no extra feature. The electrical addition uses another RC state. The selected pole is 3 s and the extra pole is 1 s. Its fitted gain is zero. The constant equilibrium slope is 1,083.41 mV per fraction. Compare an affine slope and an optional gain interpolated between two nonnegative endpoints using prior $q/x_0$. Select only inside pulses 1–18 with growing 6, 10 and 14 pulse training windows. Each pulse has equal total weight and each loss gives equal weight to the normalized squared loaded and recovery errors. Jointly refit the common electrical coefficients and one nonnegative added gain. The candidate families include both spheres, 37 modes, one-way Robin and coupled kinetics. Examine projections, unit gain and a common predicted endpoint separately.

$$
E_Q=\frac{\int|\widehat U-U|\,dQ}{\int dQ},\quad
Y(t)=U(2)-U(t),\quad
E_D=|\widehat Y(120)-Y(120)|,\quad
E_Y=\frac1{118}\int_2^{120}|\widehat Y-Y|\,dt .
$$

Use positive sustained charge only for $E_Q$, with $\Delta Q=(I_a+I_b)\Delta t/7.2$ mAh for amperes and seconds. Interpolate on union knots, split at residual zero crossings and never extrapolate. For each pulse and source take the maximum absolute change in the paired gain under its perturbations, average by pulse, then sum sources. Keep the enlarged parameter screen separate. Require positive margins against all selected controls and both recovery scores. No resampling of one electrode. See [actual checks and coverage](scoring/FINDINGS.md).

## Free full-cell forecast

For the separate MJ1 step let $Q_c$ denote Ah since step start and $u=Q_c/3$ using the 3 Ah reference interval. Use the smoothed development C/20 reference, measured prefix through 240 s, a common median area residual from 180–240 s and the model

$$
V=U_{\rm ref}(Q_c)+b_0+b_qu+[R_l(1-u)+R_hu]I+b_a\operatorname{asinh}(I/3.5)+b_T(T-25)+\sum_k g_k Z_k+\delta,\qquad
\dot T=a I^2+bI-k(T-25).
$$

The empirical 37-mode controller normalizes each arm's weights by its own sum and averages them. The recurrence above takes midpoint current in A in place of $t_D\dot q$. Multiplying each state by its gain and weight gives an equivalent positive RC sum. For every trial endpoint current, advance from the same committed state, integrate charge by the trapezoid rule and temperature by the exponential solution with held midpoint forcing. Find the 4.2 V root within the allowed current interval if needed and commit once. Compare 1 s and 0.5 s steps. After cutoff the controller receives no suffix measurements.

Charge error uses counter differences between 240 and 900 s. Taper MAE starts at the first measured 4.1995 V reading. Unobserved events stay censored. The alternative 1% current proxy stays secondary. Resample four entire cells together across programs 10,000 times with seed 240301, using paired 2.5th and 97.5th percentiles. Require both gains to clear numerical sensitivity against every eligible control. See [controller diagnostics](cell/diagnosis.md) for temperature, voltage, onset and charge accounting.

## Source lineage

The [24N methods and conditional transport definitions](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/blob/370ee6d271115c54f23745ca7139b3ac2d8cb161/results/ml/Checkpoint24/Review_24N_W/METHODS.md) and the supplied 24O assignment define the physics and controls. [Kuhn et al. v1.0.0](https://zenodo.org/records/15537295) and [Kim et al. v1](https://doi.org/10.17632/75dyz5mt6d.1) supply existing experimental data under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This work changes polarity for 2327, segments and integrates measurements, derives forecasts, scores and visualization coordinates. Input hashes and exposure are in [the source register](sources.csv), [electrode ledger](electrode/ledger.json) and [cell inputs](cell/forecast/inputs.csv).
