# Reconstructing the 2327 comparison

[Source and excerpt dictionary](SOURCE.md) · [Locked plan](PLAN.md) · [Findings](README.md)

## Predictors and calibration

The [parameter file](parameters.json) stores the 24O parameters exactly. The [forecast receipt](forecast.json) links every pulse to the frozen model arrays and physical stress scenarios. The 24O measurements and derived models were exposed before this study. The secant is a retrospective diagnostic. There is no 24P training or tuning.

The 24O calibration used pulses 1–18, growing fits of 6, 10 and 14 pulses each validated on the next four, nonnegative least squares and no ridge penalty. Each pulse received equal weight, split equally between normalized charge-weighted loaded squared error and time-weighted 2–120 s recovery squared error. The fitted equilibrium law used only pre-pulse anchors. Pole candidates were 1, 3, 10, 30, 100 and 300 s. Within 10⁻¹⁰ mV² blocked-score ties favor fewer poles then numerical order. Selection gave 3 s for B and 1 s for the additional electrical pole, whose fitted coefficient is zero. The area sphere was selected before evaluation. The [original study](https://github.com/ZJYang-96485/Physics-Informed-Neural-Network-and-Multiscale-Simulations-for-Lithium-Ion-Conductors/tree/73eb0886b5e24b9bcbbda0f32a72e8782d4e0266/results/ml/Checkpoint24/Review_24O_W) contains the full fold and profile evidence. No OCP function extracted from 2327 enters these models.

For signed interval-mean current in mA, update the electrical states from zero pre-record memory. Let A denote the preceding 5 s voltage median in mV, ΔQ the net signed mAh through the current sample relative to that cutoff, and P the pre-pulse-subtracted extra feature.

~~~text
z' = mean I + (z − mean I) × exp(−dt / τ)
V_fixed = A + s × ΔQ + R_series × I_now + R_3 × (z_3 − z_3,pre) + γ × P
s = 48.02116104430518 mV/mAh
s_i = (A_i − A_(i−1)) / (prior_mAh_i − prior_mAh_(i−1))
V_secant = V_fixed + (s_i − s) × ΔQ
~~~

The first pulse uses s. Every later denominator is positive. Use the exact 24O equilibrium coefficient divided by FCVactive/3.6, including the layer volume π × 0.009² × 74 × 10⁻⁶ × 0.77 × 0.92 m³, F = 96,485.33212 C/mol and C = 63,104 mol/m³. During rest ΔQ stays at its first-zero value. This preserves the independently forecast rest drop. The alternative horizontal origin used by the kit's plotting export is checked separately as origin_Q.

[Initial states](initial.csv) provide the electrical and extra terms before each selected pulse. [Components](components.csv.gz) supplies the physical P columns in mV, indexed within the complete native load or the forecast rest grid. For each model average its voltage excess over an otherwise equivalent spatially uniform control across four unassigned synthetic arms, then subtract the corresponding pre-pulse value. The area and volume spheres use the respective matched radii. The 37-mode model approximates a scalar surface lag. Robin uses a one-way voltage observer. Coupled solves common-potential Butler–Volmer kinetics with solid transport. B omits P and RC uses the 1 s electrical change instead. Coefficient order is series Ω, 3 s Ω, optional extra gain (Ω for RC, dimensionless for physical excesses). Alternative state-dependent gains have two endpoint coefficients. No measured voltage is used for the excess. The physical columns are simulated model inputs.

[Loaded](fixed_loaded.csv.gz) and [rest](fixed_rest.csv.gz) predictions are mV. Each forecast rest grid uses 0.25 s steps through +2 and 1 s steps thereafter. The [causal tests](causality.csv.gz) separately remove post-cutoff voltage and temperature fields, shorten the pause after +120 s, and perturb later currents and future feature values. Earlier corrected predictions match byte for byte. The separate upstream solver suffix checks are inherited from 24O. This replay loads its direct solutions without re-solving 3D transport.

## Scoring, scope and limitations

[Case results](case.csv.gz) give 62 fixed and 40 secant-shifted series per pulse. The primary matched seven use the expression above. The correction is also applied mechanically to secondary fitted variants with an available loaded curve. These include _unit, _cont, _slope, _state and _shape. Treat those additions as descriptive, particularly when they already use a state-dependent slope or change anchor information. The prescribed _abs, _prefix and _uniform controls retain their original scale. Historical rest-only circuits have no loaded forecast.

[Summary](summary.csv.gz) reports equal-pulse means for calibration, diagnostics, evaluation and both current groups. The omit rows remove one contiguous protocol block from all 36 cases with the original fit held fixed. The higher and lower rows are also the two evaluation-only leave-one-block results. Repeated time points and four arms never increase the independent electrode count.

- Q and T are absolute voltage errors averaged over sustained extracted charge and time. Q_bias and the early, middle and late biases are signed voltage errors, forecast minus measurement, integrated over charge or each third of its span. The underlying time and charge axes are monotonic within this phase. Integrate piecewise-linear errors exactly by splitting sign crossings.
- D is absolute error in the independently predicted +2 minus +120 s drop. Y is the time-mean absolute error in +2 minus later rest voltage over those 118 seconds, using the union of native and forecast knots. Rise, remaining and lost are predicted last loaded minus prefix, +120 minus prefix and last loaded minus +120 respectively. The corresponding _err fields are signed mV. Their observations are in events.
- [Paired](paired.csv.gz) records control error minus candidate error and source-wise maximum absolute changes in this gain for every pulse. [Sensitivity](sensitivity.csv.gz) averages these maxima before summing. Observation sources include timing brackets, nearest, half-step and interruption-gap shifts, late jitter, ±95.5 µV reading steps and measured late linear drift. Numerical sources are half steps, mesh and placement. The ±5 K physical scenario uses assumed activation energy 40 kJ/mol. The combined guard retains the exact 24O grouping. The separate anchor column challenges each prefix median by ±95.5 µV including propagation through the secant. This additional diagnostic does not alter the locked decision.
- Expanded sensitivity adds the available one-at-a-time 24O slope (0.5 or 2 V/fraction), exchange (0.1 or 10 A/m²), effective volume (0.8 or 1.2 times nominal), diffusivity (0.5 or 2 times nominal), and state-dependent transport or exchange perturbations. When only one model supplies a scenario the other retains its nominal forecast. In particular Robin lacks distinct slope, exchange and state-dependent exchange runs. Missing scenarios cannot establish robustness. The [decision](decision.csv) requires gains beyond the base guard against B, RC and both spheres, no resolved reversal on either subgroup and no resolved loss on the companion metrics. Both D and Y must pass for rest. The guard is a sensitivity allowance without probabilistic coverage.

## Reproduction

From this directory run the standard-library commands on Python 3.11 or newer.

~~~text
python -B verify.py
python -B overview.py
python -B inspection.py
~~~

The verifier checks all stage payloads used in calculations. It directly reconstructs predictions and integrated scores on the five excerpts. It uses stored per-case scores for omitted pulses, then recomputes paired gains, group summaries, uncertainty sums and gates. It cannot verify unprovided raw readings, physical inputs or acquisition integrity. To render the figure separately with NumPy and Matplotlib, use **python -B figure.py --render NEW_DIRECTORY**. All plotted coordinates derive from events, case, summary and sensitivity.

For a full native audit use the versions in the parent environment record, one numerical library thread and the verified 24O reproduction and 24N Windows directories. Supply the named arguments in this order.

~~~text
python -B native.py verify PARQUET O24_ROOT N24_ROOT
~~~

PARQUET must have the companion JSON beside it. O24_ROOT contains the original 24O_Reproduce manifest and solver histories. N24_ROOT contains the pinned 24N solver and coefficients. Full verification checks member identities before importing archived code, rebuilds the audit and all predictions, tests causality, and recomputes the sensitivities. The original Windows environment reproduced every result payload. A different compression library, floating-point backend or interpreter can change byte hashes. The portable numerical test has a 2 × 10⁻⁷ mV tolerance on exported trajectories. See [native.py](native.py), [audit24p.py](audit24p.py), [predict24p.py](predict24p.py) and [score24p.py](score24p.py). The full run deliberately excludes the training of new models and generation of new direct particle trajectories.
