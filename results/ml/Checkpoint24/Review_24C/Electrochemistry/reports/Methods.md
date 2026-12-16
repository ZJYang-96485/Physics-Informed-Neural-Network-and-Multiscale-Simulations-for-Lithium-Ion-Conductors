# 24C • Electrochemistry, held curves and particle transport

## The decision and the clock

The engineering goal is 80% full-cell state of charge (SOC) by 900 seconds. A particle average, a fitted voltage, a microstructure conductance and the deposited full-cell charge answer different questions. Every assertion below concerns a specified observable. The [registration](../Protocol.md), [numerical gates](../locks/criteria.csv) and [candidate lock](../locks/new_design.md) precede the corresponding held tests.

Take positive current into the cell and convert PyBaMM's sign once. From the charge request, including interruptions,

$$Q(t)=\frac1{3600}\int_0^t I(u)\,du,\qquad S(t)=S_0+\frac{\eta Q(t)}{Q_{\rm use}},\qquad
\overline C_{\rm required}=\frac{4(0.80-S_0)}{\eta}.$$

Here $S$ is a fraction, $I$ is in A, $Q$ is in Ah, and time is in seconds. At unit efficiency the minimum mean rate on the usable window is 3.2C from zero or 2.8C from 10%. The requests in the reference use **5 Ah nominal**, so the 10% case needs an average 14.43 A on a 5.15320 Ah window. A prescribed integral alone cannot validate an arrival model. Score the voltage, transition and current tail. Each missed event has a censoring or failure reason. At 3.2 nominal C the request is 16 A. A successful time test alone says nothing about degradation or allowable temperature.

## What the instruments recorded

**Sunwoda.** [Tao et al.](https://doi.org/10.1039/D4EE03839H), [dataset 10715209](https://zenodo.org/records/10715209), [supplement, Table 1](https://www.rsc.org/suppdata/d4/ee/d4ee03839h/d4ee03839h1.pdf), [pinned MATLAB code](https://github.com/terencetaothucb/TBSI-Sunwoda-Battery-Dataset/tree/074106b2cdd20567e446dd734970290403536b97). The provider's MD5 for the 32-cell raw archive matched. Source retrievals and SHA-256 values are in logs and input. See [cell lock](../locks/cells.csv) and [inventory](../results/Sun_Inventory.csv). Decode the MATLAB table references in each cycle. Join Ch1–Ch9 by cumulative recorded step duration. Integrate current separately within each step, never across a reset. The concatenated clock cannot detect a gap omitted from the recording. Split discharge at the last clock reset and retain the final continuous segment. Exclusions are tabulated.

The printed 2C × 3 min step contributes 10%, versus the printed 11.1%. The feature script's unused 1.15 Ah and README's 1.1 Ah cannot resolve the operating denominator. Ch2 is consistent with about 1.18 A per nominal C early, with a change after the capacity checks. The supplied schedule implies 68.66% from the stated intermediate 8% on its ideal timings. The held raw integral conditional on the same origin and 1.1 Ah implies about 73%. Neither independently establishes the starting SOC. Evaluate the ±2 point origin, ±5% capacity and 0.98–1 efficiency scenarios as sensitivity bounds only. Do not award false positives or successes when true class is unknown.

At 25, 35 and 45 °C keep the last two naturally sorted IDs out, for 19 development and six familiar-temperature cells. All seven 55 °C cells are a separate extrapolation test. A cell stays in its group over its lifetime. Original pilot outcomes are already known in the companion study. Distinguish reproduction from unseen cells. Later-cycle tests use only earlier history at the forecast date. Threshold replay, future recorded-current replay and elapsed-time forecast have separate labels.

The training-only lookup interpolates voltage within each commanded step. The one-RC model estimates a monotone piecewise-linear equilibrium proxy, an immediate drop and one polarization term,

$$V=U(x)+I R_0+R_1 z,\qquad z(t+\Delta t)=I+[z(t)-I]\exp(-\Delta t/\tau).$$

Fit nonnegative coefficients with equal aggregate squared weight per channel and cell. Choose $\tau$ by leaving out a whole development cell at a time over 10, 30, 75, 150, 400 and 1000 s. The fitting coordinate advances with charge divided by 1.18 Ah. It is a regression coordinate. The transferred DFN and its fitted discrepancy use an LG parameterization on a different cell. Out-of-window transfer is a diagnostic failure. Repeated exact cutoff timings from a duration rule do not prove controller skill. See [forecasts](../locks/cell_forecasts.json), [forward test](../locks/forward_predictions.json), scoring code (local archive) and [paired errors](../results/Paired_cells.csv).

**LG M50.** [Chen et al.](https://doi.org/10.1149/1945-7111/ab9050), [observations](https://zenodo.org/records/4032561), especially Table IX of [the paper](https://doi.org/10.1149/1945-7111/ab9050). Cells 02–04 provide same-study controls. Preserve the event-duration error when comparing within a phase. Report time-weighted and sample-weighted errors separately. Each trace has a repeated-time rest marker. Omit the ambiguous marker and retain a record of each exclusion. Near-zero voltage error during voltage control mostly reflects the imposed setpoint.

**LG M50T.** [Kirkaldy et al.](https://doi.org/10.1016/j.jpowsour.2024.234185), [data and protocol](https://zenodo.org/records/10637534). The companion study has a separate training and test exercise after break-in. Its interpretation and the additional transfer test are in the integrated methods. Groups have different future aging plans. A beginning-of-life check does not test the aging temperatures. Public numerical sources use attribution under CC BY 4.0 as recorded in their metadata. Author software and the local briefs are recorded separately.

**Statistics.** At each observed sample within common support use $e=1000(\hat V-V)$ in mV. Report mean absolute error (MAE), signed mean, absolute 95th percentile, supported fraction and the time integral of absolute error divided by supported duration. Average within a cell before averaging across cells. Paired intervals use cell differences with a Student multiplier when available. Repeated measurements, time points and multiple numerical meshes cannot increase the number of independent cells. Temperature groups remain distinct. Small groups, shared instruments and within-study protocols limit generalization.

## Reference electrochemistry

Reproduce the supplied reference script (local archive) and sensitivity study (local archive) in the pinned Python environment. See the [full constitutive functions](../results/parameter_dictionary.csv), [grid and controller results](../results/Rate_cases.csv) and [model documentation](https://docs.pybamm.org/en/stable/source/api/models/index.html). The Chen2020 Doyle–Fuller–Newman (DFN) model treats graphite/SiOₓ as one effective negative electrode. It cannot resolve component currents independently. The SPMe is a simplification used as a numerical comparator. The equations below describe the balances in this implementation, with $j$ positive out of the solid.

$$Q_i=\frac{F A L_i\epsilon_{s,i}c_{s,i}^{\max}|\theta_{i,1}-\theta_{i,0}|}{3600}.$$

The area is 0.1027 m². Negative and positive coating thicknesses are 85.2 and 75.6 µm, solid fractions 0.750 and 0.665, maximum concentrations 33,133 and 63,104 mol m⁻³. The negative stoichiometry runs from 0.02635 to 0.91062, positive from 0.85397 to 0.26385. Each independent calculation gives 5.15319833 Ah. Their full-stoichiometry capacity ratio is 0.6674. The ratio of the two utilized windows is one by construction. This calculation cannot identify a project's independently measured N/P ratio. Full-cell equilibrium voltage is $U_+(\theta_+)-U_-(\theta_-)$. A drifting rest is an OCV proxy.

For each spherical active particle and through-thickness coordinate $x$,

$$\partial_t c_s=r^{-2}\partial_r(r^2D_s\partial_r c_s),\qquad
 \partial_r c_s(0)=0,\qquad -D_s\partial_r c_s(R_s)=j/F.$$

$$\partial_x i_s=-a_s j,\quad \partial_x i_e=a_s j,\quad i_s=-\sigma_{\rm eff}\partial_x\phi_s,\quad
\partial_t(\epsilon_e c_e)=\partial_x(D_{e,\rm eff}\partial_x c_e)+(1-t_+^0)a_sj/F.$$

$$i_e=\kappa_{\rm eff}\left[-\partial_x\phi_e+\frac{2RT}{F}(1-t_+^0)\chi\,\partial_x\ln c_e\right],\qquad
 j=2i_0\sinh\!\left[\frac{F(\phi_s-\phi_e-U)}{2RT}\right].$$

The electrode reaction area $a_s=3\epsilon_s/R_s$ has units m⁻¹. Use consistent electrolyte concentration units, the supplied thermodynamic factor $\chi$, and Bruggeman transport factors. Exchange follows $i_0=k_{298}\exp[(E/R)(1/298.15-1/T)]\sqrt{c_ec_{ss}(c_{\max}-c_{ss})}$. In SI concentration units the positive and negative prefactors are 3.42×10⁻⁶ and 6.48×10⁻⁷ A m⁻² (m³ mol⁻¹)³ᐟ². Activation energies are 17.8 and 35 kJ mol⁻¹. These are source-model inputs. Their precision does not imply measured project accuracy.

$$C_{\rm th}\dot T=\dot Q_{\rm reaction}+\dot Q_{\rm ohmic}+\dot Q_{\rm reversible}-hA_{\rm cool}(T-T_\infty).$$

The lumped model starts at 25 °C and uses the tabulated properties. It omits a resolved cooling fixture and degradation. Stop constant current (CC) at 4.2 V, then hold voltage (CV) to 0.25 A. Check both anode and cathode SOC, integrated current, lithium inventory, positive electrolyte concentration and admissible surface fractions. Negative anode potential difference indicates a risk requiring independent assessment. Its sign does not measure plating. The 45 °C and 0.1 M values are descriptive warning lines only.

## Diagnostic curves

For C/5 compare voltages on the common stored-charge interval. Integrate $\int V\,dQ$ separately for each branch. Match 0–4.7821 Ah, yielding 18.0729 Wh in and 17.5121 Wh out. The unmatched end differs by 0.0665 Ah. Calling the entire raw cycle closed would obscure this difference. On monotone CC portions resample every 0.002 Ah. Compare raw gradients and cubic Savitzky–Golay windows 31, 51 and 81. Exclude half-window ends and reciprocal slopes ≤0.005 V Ah⁻¹. Peaks use fixed 15 mV or 0.07 Ah half-width integrals, with positions, heights and areas across windows. These spans quantify smoothing sensitivity.

Separate a 120 s 5 A pulse and relaxation at 50% from the experimental pulse protocols. Triangular voltage scans after the ramp use 0.25 and 0.50 mV s⁻¹ between 3.35 and 4.10 V. They differ from the CV hold. Linearize at equilibrated 20, 50 and 80% SOC with differential surface potentials and double layers. For internal discharge-positive convention $Z=-\delta V/\delta I_{\rm dis}$. Keep complex sign in data and display $-\operatorname{Im}Z$ upward. The finite bandwidth and model capacitances matter. Extending from 1 to 10 kHz moves the real part by about 36%. The 1 kHz endpoint cannot isolate contact resistance. No compatible measured sweep or EIS spectrum was used for calibration.

## Directional transport and inverse design

Use the generator (local archive), [historical 24B geometry](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/blob/9edb0d1f12674ad1a02c945230a10750554dbdd7/results/ml/Checkpoint24/Review_23Z_to_24B/24B/reports/Methods.md) and [new geometry manifest](../results/geometry_new.csv). Nine grains partition each synthetic 4 µm particle. Parent seeds are 24062000 + ID for sites and 24063000 + ID for orientations. Axial frames approximate empirical orientation frequencies. Parents 11 and 12 reverse the frequencies as a texture challenge. Retain exactly matched centers, grains and crystal frames when cutting each twin. This construction does not constitute a registered image of an experimental cell.

$$\mathbf D_g^*=\mathbf R_g\operatorname{diag}(1,1,1/8)\mathbf R_g^\mathsf{T},\quad
\partial_{t^*}c^*=-\nabla^*\!\cdot\mathbf J^*,\quad \mathbf J^*=-\mathbf D_g^*\nabla^* c^*.$$

Across a contact with normal resistance $\beta$, the two half jumps obey the series relation $\Delta c^*=(\beta/2)J_n^*$ on each side of the interface sheet. Include tangential flow with coefficient $\tau=0.012/L_{\mu m}$ and the joined-sheet junction law from 24B. The reference $\beta=0.06$, tensor ratio and face exchange are hypotheses. At a wet face $J_n^*=\mathrm{Bi}(c_{\rm wall}^*-b^*)$. Insulated faces have zero exchange. Finite supply uses a one-dimensional diffusive channel with a reservoir at the mouth and a closed end. Prescribed extraction solves the unknown common bath per implicit step. An auxiliary unit response enforces total current. Reject a nonphysical bath crossing in that model. Avoid clipping. The bath does not define an electrode potential.

Let $q=V_{\rm active}/V_{\rm intact}$ and $r^*$ be normalized removal per intact volume. Then $q(1-\bar c^*)=\int r^*dt^*$. In the linear constant-drive problem write $b^*=1-r^*H(t^*)$. Find the event $b^*(r,0.8/r)=0$ on verified monotone paths. Confirm with direct solves on either side and record the first limiting event. The current ratio $r^*_{\rm slot}/r^*_{\rm intact}$ is the equal absolute removal comparison. For own capacity use removal $0.8q$ and for the compensated footprint multiply its allowable rate by $1/q$. The steady axial conductance ratio $g$ is a separate observable.

Keep $g,q\ge0.95$ before compensation. For count factor $m$ and thickness factor $\ell$, solid fraction is $0.665qm/\ell$, outer pore fraction $1-0.665m/\ell$, and total pore fraction one minus the solid fraction. Bound the ionic resistance ratio by $\ell(0.335/\epsilon_{\rm connected})^{1.5}$. Equal construction uses $m=\ell=1$. Equal nominal active mass uses $m=1/q$ with $\ell=1$ or $1/q$. Actual usable areal capacity needs measurement. The old 10% bath-controlled speed rule remains specific to the 24B protocol.

Correct coarse conductance with a unit-penalty ridge on seven standardized descriptors including coarse conductance, retained volume, diagonal tensor summaries, slot width, rotation and depth. Center the fine-minus-coarse target on historical P01–06 only. Use the training dispersion for scaling. Compare to uncorrected transport, the locked policy and abstention on P07–12. Verify held parents directly. A conservative uncertainty band sums absolute mesh, step, station, bracket and clock changes, adding both twins' contributions for differences. The inverse rule requires a rate lower ratio above 1.005 and the original gates. Test 45° separately with off-diagonal components. Axial GPU solves cannot validate that case.

Compare vector and concentration fields using exact overlapping voxel volumes on shared active solid. Require relative vector and concentration changes below 10%, upper and lower decile Jaccard overlap at least 0.5 and upper-decile magnitude error below 10%. Check conductance to 5%, inventory to 0.1% and local balances to 10⁻⁶. Time, mesh and channel refinement are separate checks. The additional P07 128³ study leaves the primary screen in place. Its prescribed waveform maps one dimensionless diffusion time to 900 s by assumption. See [the field registry](../results/Maps_registry.csv) and [time and space errors](../results/Field_secondary.csv).

## Limits on cross-scale transfer

The 23V LiCoO₂ vacancy barrier of 0.66338 eV remains chemistry-specific. An 80 ps trajectory with zero jumps cannot determine an absolute NMC811 hopping rate. The prior LiFePO₄ phase-field calculation conserved mean composition 0.46 while changing conductance by −41.39% or −67.06% under different mobility assumptions. These controls motivate testing morphology and chemistry separately. None supplies NMC811 kinetic constants. See archived transfer decisions (local archive).

