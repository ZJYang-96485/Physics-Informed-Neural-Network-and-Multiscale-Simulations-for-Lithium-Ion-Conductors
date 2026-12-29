# Cathode recovery test

The [precommitted plan](plan.md) and the [measurement audit](lineage.md) explain how the physical reference, polarity, timing and candidate set were chosen. The experiment measures one NMC electrode against lithium. This diagnostic asks whether its **future relaxation** is predictable using the information available when extraction ends. The four synthetic arms describe alternative templates for the same electrode prediction. They do not increase the measured sample size.

## Observation and error

For pulse $p$, let $L_p$ be the last positive-electrode potential under load and $U_p(0)$ the first recorded zero-current rest potential. Use native clock offsets from this first rest sample. Compute $J_p=L_p-U_p(0)$, $H_p=L_p-U_p(2)$, $D_p=U_p(2)-U_p(120)$ and the recovery $Y_p(t)=U_p(2)-U_p(t)$ for $2\le t\le120$. Units are mV throughout. Positive differences denote a voltage drop. The earlier reported 120 s decrease is $H_p-J_p+D_p$. The exposure ledger distinguishes these definitions.

Forecast $J_p$, $H_p$ and $Y_p$ without reading the corresponding rest voltage. The prior loaded measurement anchors the predicted raw level as $\hat U_p(t)=L_p-\hat H_p-\hat Y_p(t)$. Consequently an accurate curve shape can coexist with a poor absolute potential prediction. The predicted $D_p$ is $\hat Y_p(120)$. The primary scores per pulse are $|\hat D_p-D_p|$ and

$$
E_p=\frac{1}{118}\int_2^{120}|\hat Y_p(t)-Y_p(t)|\,dt.
$$

Use linear interpolation within the rest only. Take the union of native sample times and 2 s model knots. At adjacent knots with errors $a,b$ of opposite signs, the exact mean absolute linear error on the segment is $(a^2+b^2)/(2(|a|+|b|))$. Otherwise it is $(|a|+|b|)/2$. Multiply each value by the segment length before summing. Signed errors and biases use prediction minus measurement. An observed endpoint is never used to normalize its forecast.

## Candidate models

Use 18 pulses for fitting. At each of four budgets, $X$ contains the intercept and a nested set of training-standardized covariates. The first slope uses the median positive extraction current in the final five loaded seconds, the second uses net charge extracted before pulse onset and the third uses the last recorded temperature under load. History is integrated trapezoidally in mAh from the beginning of the acquired record, including the small preceding opposite-sign transient. The true pre-stop measurements are allowed, even where the state lies outside the training range.

For any development response matrix $Y$, solve

$$
B=(X^\mathsf T X+\operatorname{diag}(0,1,\ldots,1))^{-1} X^\mathsf T Y .
$$

The empirical curve regression uses all 60 recovery ordinates as the training responses. The template models use the same regression on a scalar amplitude. For a unit response $s_p$ and trapezoidal weights $W$ over the 60 model times, the primary training response is $(s_p^\mathsf T W Y_p)/(s_p^\mathsf T W s_p)$. Only development labels enter this projection. The endpoint-only sensitivity uses $D_p$ as the training response. All normalized templates then have the same predicted endpoint for a given pulse and budget. Differences between those endpoint-only scores therefore isolate shape. Jumps and offsets are fitted with the common regression, except for persistence of the measured differences on pulse 18. The zero baseline uses no 2–120 s relaxation and retains the offset model.

### Electrical response

Propagate a state in mA for each time constant in {1, 3, 10, 30, 100, 300} s from the complete preceding current history. For interval mean extraction $i$ use $x'=\exp(-\Delta t/\tau)x+(1-\exp(-\Delta t/\tau))i$. The electrical recovery on the rest is

$$
g_p(t)=\sum_k R_k x_{p,k}(0) [\exp(-2/\tau_k)-\exp(-t/\tau_k)] .
$$

Exhaustively compare each single pole and two-pole subset using development curves, nonnegative least squares for the resistances and trapezoid-weighted squared voltage error. Use both $g_p$ as a direct circuit forecast and $g_p(t)/g_p(120)$ as a shape. Zero state at the start is an assumption about pre-record memory. No simulated rest potential is included in later pulse features.

### Particle templates

Prescribe equal total removal on the registered flat, ramp and matched-end histories. Only the flat history is primary. For the sphere, set $R=3/a$ for equal reacting area per solid volume or $R=(3V_p/4\pi)^{1/3}$ for equal solid volume. Use $D=4\times10^{-15}$ m²/s and $\tau=R^2/D$. For each positive root of $\tan\lambda=\lambda$, the lag mode for a constant removal rate $r$ approaches $2r\tau/(3\lambda^2)$ with time constant $\tau/\lambda^2$. Use exact exponential updates during the driving intervals and rest. Compare 256 with 512 roots. The static tail is zero during rest.

For each direct or sphere arm $h$, the model input is $s_h(t)=[\ell_h(2)-\ell_h(t)]/[\ell_h(2)-\ell_h(120)]$, where $\ell$ is mean bulk concentration minus wet, solid-side surface concentration. Require the denominator to exceed its numerical allowance in magnitude. For the two placements use the supplied direct mean and envelope. Evaluate the four combinations of numerator and denominator endpoint bounds and average the resulting lower and upper shape bounds over arms. Normalization fixes 2 and 120 s. The nominal template is the equal-weight mean of four separately normalized shapes. The arm spread represents sensitivity to the simulated alternatives for that prescribed forcing. Shape amplitudes are estimated with exactly the same budget as the normalized electrical templates.

## Selection and interpretation

Commit all fitted candidates for 19–36 before reading any corresponding relaxation voltage. Select one common budget on 19–24 by minimum equal-weight mean of the sum of both primary errors across the preregistered families. Commit the selected predictions before opening the last 12 outcomes. No refit follows selection. Preserve protocol changes, clock uncertainty, failed candidates and calibration extrapolation. A shared endpoint, or a favorable average over pulses, cannot establish that one crystal texture generated the recorded voltages.

Perturb both endpoints by half local sample spacing, their nearest measurements and the interruption sampling gap. Also bound the endpoint by bracket discrepancies. Bound curve changes by adjacent samples and clock shifts. A Gaussian-equivalent noise scale comes from the median absolute deviation of first differences in the last 300 s, multiplied by $1.4826/\sqrt{2}$. Quantization can give a zero estimate even when systematic uncertainty remains. For each endpoint or curve use the timing allowance plus $2\sqrt{2}$ times that scale. A paired gain must exceed twice the mean allowance because two model scores can move in opposite directions. Add the directly computed 3D template sensitivity to its curve requirement. Repeat the comparison after subtracting a straight late-time trend, with median pairwise slope in the last 300 s. This tests sensitivity to drift. Neither that slope nor measured jitter is used for fitting the forecast. The bounds are diagnostic sensitivities and have no probabilistic coverage claim.
