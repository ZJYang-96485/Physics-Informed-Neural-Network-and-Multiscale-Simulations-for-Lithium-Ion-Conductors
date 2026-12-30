# Forecasting the 2327 working electrode

One 2327 charge experiment contributes 36 ordered interventions. The [plan](PLAN.md) and [ledger](ledger.json) precede training. The 24N observations, prior labels and kit calculations were already known. This is retrospective evaluation outside the calibration range. All voltages and errors in this directory are mV unless indicated.

## Inputs and clocks

The source is [Kuhn et al., Zenodo 15537295 v1.0.0](https://zenodo.org/records/15537295), CC BY 4.0. The paired Parquet and JSON contain the native series and program. The 24N lineage and workflow ledger connect the NMC working potential to the lithium-metal reference and document the sign change in [preprocessing](https://zenodo.org/records/15535256). We checked both member digests, the recorded field units, row-group indices, command pairs, zero-current pauses and actual transitions. Electrode identity and reference provenance come from the deposit lineage. The two structured members alone cannot prove the physical wiring or a D48 assignment. Excluded related 2327 OCV outputs and empirical positive OCP curves share data with this record. EIS comparability and independent-specimen status are unresolved.

Extraction current is minus the recorded current in A for this member. Trapezoids over 1,375,793 intervals, including the initial 10,800 s zero-current history, give 11.16847824413846 mAh. The 48,384 Charge rows include one reverse sample per command. Each reverse sample precedes sustained extraction by 1.993–2.266 ms. Keep this signed transient in every state, then score sustained positive increments. The gap between last loaded and first zero is 121.8–126.2 ms. Store the first-zero state after its trapezoid. Electrical relaxation to +120 s uses prescribed zero forcing. Only afterward may remaining elapsed duration advance the state for the next pulse. No pulse resets. The forecast grid uses 0.25 s to +2 and 1 s through +120. The independent scorer uses native clocks and merged-knot quadrature.

[Chronology](chronology.json) records event IDs, transition neighborhoods, pre-pulse temperatures, signed integrals and the 36 exact drive hashes. The first audit had reconstructed +0 instead of retaining signed −0 for serialization of Pause currents. Reading the recorded signed zeros restored the exact 24N hashes. All native forcing and interval-count guards remain active.

PyArrow decodes individual preceding Pause row groups to select the last five seconds. Only median prefix voltage and temperature enter the predictor interface. The late anchor serves the **next** intervention. No forecast uses its own Charge voltage, observed interruption level, rest voltage or measured future temperature. Temperature is recorded for support. Nominal physics fixes 298.15 K and electrical fits have no learned temperature term. The transport interface removes voltage anchors entirely. Unknown pre-record electrical polarization is set to zero and lithium is initially uniform.

## Predictions and calibration

For an interval ending at the present sample, propagate the electrical state in mA using the signed mean extraction current. Evaluate the following model relative to the last prefix state, with q the removed fraction (net mAh divided by FCVact/3.6).

~~~text
z' = z + (1 − exp(−Δt/τ)) (I_mean − z)
H(q) = s0 q + (s1 − s0) q² / (2 x0)
W = H(q) + Rseries I_now + Σ Rj zj + gain × extra
Vhat = median(prefix) + W − Wpre
~~~

Rows of the bidiagonal electrical system are lower triangular in time. They reproduce the corrected 24N first-zero clock to 2.0 × 10⁻¹⁵ mA. A second implementation uses the forward recurrence. In B, s0 = s1, gain is absent, and each resistance is nonnegative. Regress the equilibrium change on training pre-pulse anchors with free intercept and nonnegative slopes. The fitted intercept cancels in differences. The constant slope is 1.08341 V per fraction. The affine slope sensitivity fits 1.22940 and 0.11298 V per fraction at zero removed and at x0. Those endpoints parameterize a global polynomial. No measured OCP table enters the fit. Even the prospective direction of curvature is fragile. The endpoint slope at x0 was 5.14 V per fraction on the first ten pulses.

The extra feature is one distinct electrical pole in RC. For each physical family take the equal-arm mean of its voltage minus the corresponding spatially uniform prediction, including the same reaction law, forcing, inventory and temperature. Subtract the pre-pulse excess. Preserve the absolute and prefix-referenced prescribed predictions separately. No arm selection occurs. A calibrated gain cannot identify a material diffusivity.

Fit on pulses 1–18 only. Each pulse has weight one, split equally between squared loaded waveform error integrated over positive extracted charge and squared relaxation-change error integrated over 2–120 s. Both are trapezoidal, normalized by the respective span. The latter uses forecast knots and interpolated training voltage. Score absolute error independently after freezing. Every matched fit jointly re-estimates the baseline resistances and one nonnegative gain without regularization. The extra RC gain is in ohms. Physical gains are dimensionless. The extra electrical pole and comparison sphere are selected by blocked validation in training.

| Addition | Blocked MSE (mV²) | Fitted gain | Energy explained by electrical columns | Remaining weighted norm |
|---|---:|---:|---:|---:|
| No addition | 34.6072 | — | — | — |
| 1 s RC | 34.6072 | 0.0000 | 99.9724% | 0.03838 mA |
| Area sphere | 35.1053 | 7.7169 | 98.4014% | 0.21949 mV |
| Volume sphere | 35.5039 | 5.0457 | 97.8595% | 0.39684 mV |
| 37-mode excess | 37.9330 | 1.3276 | 96.9078% | 0.75415 mV |

B selects one 3 s pole, tied within 10⁻¹⁰ mV² with 1 + 3 s. B has 5.80579 Ω series and 5.84280 Ω polarization resistance. The selected extra 1 s coefficient sits at zero, so B and RC coincide up to rounding. The area sphere wins the two-sphere development comparison. Both sphere fits put the original 3 s coefficient at zero. Explained fraction is the uncentered energy of the unconstrained weighted projection onto the series and selected pole columns, after removal of the common equilibrium change. Remaining norm is the square root of the summed weighted squared residual over all training pulses. The 37-mode gains are positive across the 6, 10 and 14 pulse fits but vary from 6.545 to 5.726 to 0.253. Its final gain reduces training RMS only from 3.41832 to 3.41017 mV. Full profiles, signs, singular ratios and bound hits are in development.json.

Pulses 25–36 start at 8.93474–11.05679 mAh removed. Training starts span 0–5.02583 mAh. All late extrapolations are unsupported by calibration at the same state. The ~0.5 mA and ~1 mA commands also change duration (~804 and ~2010 seconds). A state trend may reflect reference drift, kinetics, changing equilibrium slope or unresolved electrolyte relaxation. The electrical poles and scoring drift sensitivity are alternative explanations. This record cannot isolate them.

## What the names mean

| Model or suffix | Prediction |
|---|---|
| current | Common equilibrium change and instantaneous scale only |
| B, RC, sphereA, sphereV, m37, robin, coupled | Matched prefix-assisted models, where supported |
| _abs, _prefix | Prescribed absolute potential and prescribed change from the observed pre-pulse median |
| _uniform, _uniform_prefix | Spatially uniform prescribed control at the same loading and reaction area |
| _unit | Fixed unit excess gain and refitted electrical baseline |
| _cont | Continuous history referenced once to the first prefix |
| _slope | Affine equilibrium slope with fixed pole choice |
| _state | Affine slope plus gain interpolated between nonnegative endpoint gains using prior q/x0 |
| _shape | Scale the candidate recovery after +2 s to B's predicted endpoint while preserving the candidate's +2 s prediction |
| RC1_24N, RC2_24N | Rest-only relative circuit curves replayed at the original 2 s knots, no loaded or absolute score |

For the 37-mode feature, the independent scorer on pulses 25–36 obtained mean loaded errors of 271.589 mV in the prescribed absolute scenario, 6.124 mV in the prescribed prefix scenario, 3.290 mV with unit excess gain on a refitted baseline, and 3.272 mV with a fitted gain. Removing subsequent anchors gives 120.697 mV. The comparable B result changes from 3.345 to 120.644 mV. A large part of the practical fit depends on repeated voltage anchoring. The common-endpoint rest curve errors are 0.3504 mV for m37 and 0.2696 mV for area sphere. The shared endpoint isolates a shape test from the measured amplitude.

## Replay and controls against leakage

- eaudit.py verifies pinned 24N chronology and lineage without requesting voltage. e24.py validates inputs, exposes anchors and replays sealed models. efit.py requests training targets only. eforecast.py constructs model trajectories without an outcome reader.
- eleak.py deletes suffix voltage and temperature at the reader boundary separately on every pulse. It changes later current by 13.7% and poisons later physical feature values for an independent test of the downstream calculations. It compresses the late rest clock to end at +361 s. An initial attempt to truncate rows failed the native row-count guard, so the corrected test changes the clock while retaining every row. The full pulse and rest stay identical under deleted voltages and changed rest duration. All earlier loaded predictions stay identical under changed future current. Direct transport causality is checked separately by the physics branch.
- erun.py writes nominal.npz with full float64 primary forecasts concatenated in pulse order, each native load followed by the fixed rest grid. Model-specific cumulative offsets and metadata.json identify boundaries and supported pulses. The predictions.json file contains binary-array hashes for all models and perturbations. Scoring runs a fresh numeric replay before accessing targets. No cached raw traces are needed.
- The first reduced receipt and all 36 deterministic forecast hashes are retained in [reduced_lock](reduced_lock). An extension with newly available direct solutions has to reproduce every original candidate and perturbation. echeck.py verifies that condition, independently reconstructs voltages and training losses, checks constrained normal equations and compares all 4,320 historical rest ordinates. The [reduced check](reduced_lock/crosscheck.json) found maximum errors of 9.55 × 10⁻¹² mV for reconstructed matched forecasts and 2.67 × 10⁻¹⁵ mV for 24N recovery.

The direct numerical availability and current-group decisions come from the physical records and independent score tables. One specimen, four unassigned simulated arms and repeated pulses do not yield a population interval.

## Verification entry points

After the physics feature arrays are available, use the coordinator's metered launcher. The following argument lists assume BUNDLE points to this directory, PARQUET is the native file with companion JSON and PREVIOUS points to the verified 24N electrode directory.

~~~text
erun.py replay PARQUET BUNDLE
echeck.py BUNDLE PARQUET PREVIOUS
everify.py BUNDLE PARQUET
~~~

The first command regenerates all forecasts with fixed parameters. The second adds the independent calculations and compares the common predictions against the earlier reduced lock. The third re-estimates from development labels and repeats the suffix tests. The original erun.py verify mode serialized spread rows in alphabetical receipt order, which triggered a comparison failure. Its frozen source remains unchanged. Use everify.py for the refit check. It restores the original physical-family order and requires byte-identical spread, support, test, parameter and development files. This verification passed on the reduced bundle.
