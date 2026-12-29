# Why the memory terms vanished and why the forecasts changed

**The voltage calibration forced both gains to zero.** The sphere and simulated memory each smooth the charging current. On 5,040 development samples from four cells, the two filtered currents had correlation 0.9955. The [base voltage terms](diagnostics/conditioning.csv), including charge, current and temperature, already explained 96.96% and 97.36% of their variance, respectively.

Let $r=V_{\rm area}-V_{\rm measured}$ in mV, $h$ denote a filtered current in A and $g\ge0$ the gain in mΩ. For either added term,

$$
\left.\frac{\partial}{\partial g}\operatorname{mean}[(r+gh)^2]\right|_{g=0}
=2\operatorname{mean}(hr).
$$

Rebuilding both histories from the frozen coefficients gave [positive slopes](diag2/gradient.csv) of **4.485 and 5.223 mV²/mΩ**, respectively. The six base coefficients were interior and their largest absolute gradient was below $10^{-12}$ in the fitted coordinates. For this convex least-squares problem those conditions establish the constrained minimum at zero. A positive gain pushes voltage in the wrong direction on balance. The previously recorded late-window sensitivity gave positive gains, yet reduced training RMSE by less than 0.30 mV. The data cannot separate particle diffusion from an electrical response with identical time constants. A zero gain gives no basis for ruling out solid diffusion.

## Timing and decay at 3C

Both studies scored native added charge from 240 to 900 s and time-weighted current error from the first measured 1 s sample reaching 4.1995 V, including any predicted constant-current period. Four historical cells contribute at each rate.

| Area control | Onset MAE (s) | Charge MAE (mAh) | Taper MAE (A) | Signed timing (mAh) | Signed aligned taper (mAh) | Total bias (mAh) |
|---|---:|---:|---:|---:|---:|---:|
| [24M-I Mac](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/161feedbf7728ab70aa7ebbecb0ca1f585d8f45e/results/ml/Checkpoint24/Review_24MI_M) | 22.84 | 5.09 | 0.188 | +31.18 | −33.10 | −1.91 |
| [24N Windows](diag2/comparison.csv) | 19.00 | 63.38 | 0.736 | +26.06 | +37.31 | +63.38 |

The [secondary accounting](diag2/phase_by_cell.csv) compares equal elapsed times from each taper onset through the shorter available taper. Timing captures the remaining unequal durations, pairing extra constant-current time with the displaced taper tail. Shared early charge and counter residuals contribute another +0.010 and −0.002 mAh on Windows. The original [clock-time split](FINDINGS.md) instead locates when bias accumulated. Both sums close.

The earlier timing and decay errors nearly cancelled. Here they reinforce each other. Moving the measured start to a 2 s grid or a 1% current drop yields 0.737 or 0.739 A. Even after aligning taper ages the remaining MAE is 0.465 A.

Mac reported gains as comparator minus sphere. At 3C the shared-offset sphere improved timing by 2.48 s on average. Taper MAE rose in all four cells, averaging +0.018 A (paired 95% interval +0.012 to +0.027 A). The Windows sphere effectively reproduced its own area forecast. Mac reported four temperature extrapolations versus zero here under broader calibration. The Mac summaries lack individual traces and executable settings to establish identical controller clocks or isolate a cause. Recover those before comparing implementations. A matched cathode potential under pulse and relaxation with verified loading would better constrain a physical interpretation.

All 60 primary records rescored consistently. No refitting occurred.
