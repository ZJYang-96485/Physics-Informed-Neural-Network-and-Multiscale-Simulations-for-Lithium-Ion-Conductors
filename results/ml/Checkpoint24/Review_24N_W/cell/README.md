# Forecasting the initial MJ1 charging steps

## What is tested

This is a new historical controller forecast on Dain Kim et al., [Mendeley Data v1, DOI 10.17632/75dyz5mt6d.1](https://data.mendeley.com/datasets/75dyz5mt6d/1), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The authors recorded eight LG INR18650 MJ1 cylindrical cells on a Neware BTS-4008Q system at nominal 25 °C. These authors and version apply to every derived table here. We matched temperature and electrical samples, retained the last duplicate per step second, computed scores, and generated independent predictions. The packet excludes source workbooks and full experimental traces.

**Use the initial characterization files.** The later aging cycle in the deposit description uses 7 A to 4.1 V followed by 3.5 A to 4.2 V. In contrast, the `test` worksheets of the initial records prescribe a single CC–CV charge in each step studied here. Steps 28, 32 and 36 command 7.0, 8.75 and 10.5 A respectively up to 4.2 V, then hold to 0.175 A. Each follows a discharge at 1.75 A to 2.5 V and a 30 min rest. The archived [program](metadata/program.csv) gives the row order and time limits. The [input identities](metadata/books.csv) link all workbooks to acquisition SHA-256 digests. The `record` channel reports a combined CCCV label. It does not mark the within-step switch independently. A first measured ≥4.1995 V and a 1% current-decline sensitivity therefore answer different questions.

Use the step-time origin, positive charging current, capacity counter in Ah, cumulative energy in Wh, terminal voltage and auxiliary T1 surface temperature. For the initial charge step at C/20 use a median low-rate voltage reference across training cells only. Use elapsed step seconds for each higher-rate charge, retaining the same 240 s origin for forecasts. Cells 1–4 supply calibration. All three test rates stay together within each previously assessed cell 5–8. A time shift at the phase boundary would change both primary metrics, so score on the original clock without phase alignment.

## Controls and assumptions

The objective is a **free terminal forecast after a measured prefix**. The 24M-I Mac archive provided aggregate scores, not parameter files or cell predictions sufficient to rerun its calibration. The replacements below use explicit, reproducible whole-cell closures. No candidate assigns a simulated network to a cell. The nominal program uses the stated 3.5 Ah current basis. Measured step capacities remain separate from nominal capacity.

Use $q=Q(t)-Q(0)$ in Ah and $x=q/3$ for regression scaling only. $x$ is neither positive-electrode stoichiometry nor an SOC estimate. The common $U_{\rm low}(q)$ is the median C/20 trace on a 1 mAh grid up to 3 Ah, smoothed with a 3 mAh Gaussian and made nondecreasing. It includes residual polarization. The voltage model is

$$
V = U_{\rm low}(q)+b_0+b_q x+
 [R_l(1-x)+R_h x]I + b_a\,\operatorname{asinh}(I/3.5)
 + b_T(T-25) + \sum_m g_m Z_m + \delta .
$$

The area-only control uses $g_m=0$. Its population-average exchange and series terms assume one constant representative area, without particle-level variation. The inverse hyperbolic sine uses a fixed current scale of 3.5 A. The surfaces, reactions, thermal state, contacts and counter electrode contribute jointly to terminal voltage. This equation cannot identify them separately. The step-voltage fit uses constrained least squares at 5 s spacing over 5–900 s on seven higher-rate steps 12, 16, 20, 24, 28, 32 and 36 per development cell. Both resistances are 0.001–0.2 Ω. The exchange coefficient is 0–0.7 V, memory gains are 0–0.2 Ω, the thermal coefficient is ±0.015 V/K, intercept ±0.4 V and charge slope ±0.5 V. The [coefficients and numerical condition diagnostics](forecast/fit.json) expose coefficients on their bounds.

Each memory starts at zero at the beginning of a charge step following the scheduled rest. A fixed time constant $\tau$ in seconds defines
$$
z_{j,n+1}=e^{-\Delta t/\tau_j}z_{j,n}
  +(1-e^{-\Delta t/\tau_j}) I_{\rm mid},\qquad Z_m=\sum_j w_{mj}z_j .
$$
The state retains its entire prefix. $I_{\rm mid}$ is the mean of adjacent sample currents.

1. **Sphere** uses one gain and 64 positive roots $\tan\lambda_j=\lambda_j$ with weights $10/\lambda_j^2$. Treat the remaining static weight instantaneously. Times are $1/(\lambda_j^2\omega)$, with $\omega$ the geometric mean of four archived numerical $D/R^2$ values in s⁻¹. This tests the fading-memory shape without fitting a radius or assigning a D48 positive-electrode state.
2. **Electrical** uses two independently scaled filters with 20 s and 200 s time constants.
3. **Kernel** uses one gain and the arithmetic mean of individually unit-normalized nonnegative simulated mode weights across all four frozen D48 arms. It filters the terminal-current history in amperes. No measured waveform is mapped into a D48 particle, and no numerical surface concentration is inferred. Because a set of RC states with identical time constants and weights gives exactly the same voltage contribution, a gain from this empirical filter would not identify a 3D mechanism.
4. **Rate** forecasts the pointwise arithmetic mean of same-rate training trajectories at the original step clocks, using charge and energy increments from 240 s. Retain the measured state at 240 s. This comparator does not require a mechanistic controller.

All voltage controllers use the same $\delta$, the median measured-minus-area voltage over 180–240 s on the test prefix. The `own` sensitivity uses each model's own prefix instead. Separately estimate the surface thermal response

$$
\dot T=a I^2+b I-k(T-25)
$$

on nonoverlapping 20 s development windows using constrained least squares. Bounds are 0–0.005 K s⁻¹ A⁻² for $a$, 0–0.02 K s⁻¹ A⁻¹ for $b$, and $10^{-6}$–0.01 s⁻¹ for $k$. Forecast the thermal state with its exact constant-current update using $I_{\rm mid}$. This is a cell-sensor response model. Without heat capacity and heat-flux measurements it cannot establish thermal energy conservation. Log the discrete thermal residual, terminal electrical work and native counter closure as separate checks.

Advance a trial endpoint at commanded current. If the predicted voltage would exceed 4.2 V, solve for an endpoint current in $[0,I_{\rm cmd}]$ by bracketing. Each trial evaluates the state from the last committed endpoint. Commit exactly once. Integrate charge and terminal energy with the trapezoidal rule. The 1 s primary step has a 0.5 s sensitivity. Store on the 1 s comparison grid. A modeled first limiting interval, a first sampled proxy and the first current decline need not agree.

## Scoring and uncertainty

Charge error uses the native capacity counter,
$$
e_Q=1000\{\hat Q(900)-\hat Q(240)-[Q(900)-Q(240)]\}\ {\rm mAh}.
$$

Taper current error uses a trapezoidal integral of $|\hat I-I|$ divided by the elapsed seconds from the **observed** threshold sample to 900 s. It includes any segment of continuing CC in the forecast. The common-taper diagnostic starts at the later threshold. If there is no observed event, leave current taper error undefined and count predicted false switches. Report early and missed switches. Mean absolute errors in the [summary](scores/summary.csv) retain metric-specific denominators. The [paired differences](scores/paired.csv) are method minus area-only, percentile intervals from 10,000 paired whole-cell resamples using seed 240301. Four reused test cells limit generality.

Let $t_a,t_b$ be the earlier and later proxy times after censoring at 900 s. Split signed current error integrals at $t_a,t_b$, convert A s to mAh by dividing by 3.6 and add the difference between predicted and measured counter-versus-integral residuals. The three terms quantify disagreement before either proxy, during unequal phases and during shared taper. This is an accounting identity. It does not attribute error causally to kinetics or a particle.

[Support](scores/support.csv) uses a generous all-active upper volume $2(0.615)(0.058)(71\times10^{-6})(1-0.171)$ m³. It applies the original v1 current density and lower mean concentration bound for each arm and assumes unit positive Faradaic share only to diagnose domain pressure. Unknown loading, active stoichiometry, depth states, thermal state, potential reference and specimen assignment remain unknown from onset. The measured thermal proxy is surface T1. No dynamic fitting or scaling can remove the initial physical eligibility restriction.
