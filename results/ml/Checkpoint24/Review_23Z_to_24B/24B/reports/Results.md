# 24B · What can be predicted on a new particle?

## Two comparisons change the decision

At full electrolyte contact, a **0.25 µm opening at full depth** met the illustrative faster-extraction screen on four withheld axial networks. Three frozen policies had declined to nominate a design for that objective. The tested control would have been missed without mandatory verification. The same opening fails to establish a robust time advantage across the access scenarios. Keep intact as the reference when exchange conditions are unknown.

For axial conductance the numerical correction transferred to four withheld networks and to a finer check. For extraction time the apparent improvement changed with the mesh. No experiment here validates a predicted local lithium current or an absolute particle charging time. [Evidence and measured observables](Experimental_evidence.md) and [measurement priorities](Measurement_plan.md) give the separate experimental result.

## Forward prediction

A parent is one new synthetic nine-grain structure. Two parents supported fitting and four were withheld. Each paired rotation or contact condition is a repeated calculation. Models forecast from one coarse physics evaluation and geometry descriptors. A fast numerical correction still pays for this coarse solve. The label for the time model is the signed difference from **base intact**, which is negative for an improvement. Figures showing time saved use the opposite sign and divide by the intact time. The cap problem has no exposure predictors.

Four-parent means of within-parent absolute errors are shown below. All quantities use the units of the normalized observable. This is the frozen GP acquisition arm, which evaluates all three predictors on the same labels. Training targeted the 64³ discretization. The independently rebuilt 96³ evaluation uses the same predictions unchanged. The 104 transient conditions include four exact self-differences. See [scores excluding identities](../results/parent_nonidentity.csv).

| Reference and quantity | 32³ physics | Ridge correction | GP correction |
|---|---:|---:|---:|
| 64³ axial G*, 24 cases | 0.007511 | 0.000680 | 0.002995 |
| 96³ axial G*, 24 cases | 0.009775 | 0.001873 | 0.004015 |
| 64³ time contrast, 104 cases | 0.001748 | 0.001919 | 0.001595 |
| 96³ time contrast, 104 cases | 0.001363 | 0.001996 | 0.001689 |
| 64³ peak SD | 0.001149 | 0.000857 | 0.000966 |
| 96³ peak SD | 0.001037 | 0.000837 | 0.000784 |
| 64³ SD at equal removal | 0.000577 | 0.001412 | 0.000329 |
| 96³ SD at equal removal | 0.000467 | 0.001373 | 0.000354 |

The 64³ rows answer a scalar discretization question. Direct 32³→64³ flux checks admit none of the 104 transient targets and 21 of the 24 axial fields. All 104 equal-removal fields and 24 axial fields pass their 64³→96³ checks. An accurate prediction of a scalar does not recover vector flux. The accepted vector maps come from independent solves. Local hotspot eligibility is separately recorded for each event.

The ridge G* gain versus coarse physics remains positive after removing each test parent, spanning 0.00648–0.00726 on the 64³ target. The corresponding GP gain on the time difference spans −0.000168 to +0.000536. When the reference is 96³, coarse physics has the smallest time MAE. The GP sign is wrong on 4 of 100 non-identity 64³ settings before abstention. Its numerical band allowed 88 calls and no sign errors among those. Physics made 85 such calls and ridge made none. These are prediction checks, separate from paired design resolution.

The 64³ GP time band covers 91.3% with mean full width 0.007305. For G*, coverage at 64³ is 100% for both ridge and GP but average widths are 0.06605 and 0.01114. At 96³ the corresponding coverage is 100% and 58.3%. Two calibration parents cannot establish a population coverage guarantee. [Paired predictions](../results/paired_predictions.csv), [individual parents](../results/parent_scores.csv), [deletion, ablation and coverage](../results/scores.csv) and [unconstrained ranking losses](../results/rank_loss.csv) preserve all outcomes including mismatches.

### Why additional simulation did not automatically help

All three acquisition policies paid for three development blocks, one static solve and nine transient runs per block. Overlapping requests share a physical run but carry full counterfactual budget charges. [Actual block costs](../results/acquisition_cost.csv) total about 222 s for GP, 198 s for physics and 209 s for random versus 255 s estimated per policy. Matching used the prospective estimate. The realized wall times differ.

For ridge G*, initial, random, physics and GP selection gave 0.000834, 0.000598, 0.001317 and 0.000680. For GP time, the corresponding results were 0.001527, 0.001542, 0.001594 and 0.001595. A single fixed-seed round gives no consistent reason to expand Bayesian optimization. In the GP arm, omitting orientation, network or access descriptors changed GP time MAE to 0.001576, 0.001586 and 0.001600. The coarse solve already contains their effect. Dropping a second description does not remove the underlying physics.

A separate retrospective stress test trained on base texture alone, then scored 90° descendants of the reserved parents. At 64³, physics, ridge and GP achieved 0.00436, 0.00244 and 0.00575 for G*, and 0.00120, 0.00390 and 0.00332 for time difference. The feature shock is consequential. [Texture-excluded test](../results/orientation_scores.csv) uses a different fit from the primary trial. [24A size exclusion](Historical_audit.md) belongs to the earlier insertion branch.

### Mixed tensors

The 45° designs were screened with a full tensor assembly. Their off-diagonal terms were retained. Twenty 64³ cap checks include the rotated intact diagnostic. Nineteen pass the scalar-plus-vector requirement. All 16 full-access 45° held transients passed the independent time-step check, while vector changes across the two meshes were 12.79–15.67% at 80% removal. No such case qualifies for an inverse decision. [Cap comparisons](../results/mixed_G.csv) and [transient checks](../results/mixed_checks.csv) record the shortfall. Mixed geometry predictions remain visible. No missing outcome was counted as successful.

## How to read the design results

The [design rules](Design_rules.md) compare t, g and q against the base intact particle, including for lattice rotations. The [matched mechanism comparisons](../results/access_boundaries.csv) instead compare with intact at the same orientation. Material uncertainty is outside all the reported numerical bounds. A smaller peak SD, a smaller SD at equal inventory, a smaller conductance loss and a shorter time are separate objectives.

A common drive removes ambiguity about inventory. Under a fixed bath the rate can respond to accessible surface. Under a fixed total current the integral fixes the arrival time whenever feasible. In the 32³ P01 control at normalized rate 0.5, every tested design reached 0.8 at t* = 1.6. At 1.5 none reached that amount before the normalized bath would have to be negative. Final feasible removal was 0.7163 intact, 0.6900 sealed narrow, 0.7350 active narrow and 0.7163 active wide at the finer step. The active narrow and wide potential drops were 0.237 and 0.232 versus 0.282 for intact. These drops are dimensionless. The bound on bath potential is a model constraint, separate from an electrode voltage limit. [Common-current traces](../results/drive_trace.csv) and [summary](../results/drive.csv) supply both steps.

The two-parent [mobility clock sensitivity](../results/state_clock.csv) rescales every conductance by the same function of average removal. It preserves the state trajectory and changes the clock. Unknown composition-dependent diffusivity, electrochemical hysteresis, surface chemistry and nonlinear activity can change the path itself. No compatible data identify those functions here.

## Engineering interpretation

The 900 s inversion conditions D₀ and every coupled coefficient together. The mean full-contact narrow values imply D₀ ≈ 4.79 × 10⁻¹⁵ m² s⁻¹, kₛ ≈ 1.20 × 10⁻⁹ m s⁻¹, Rₙ ≈ 5.01 × 10⁷ s m⁻¹ and P ≈ 5.75 × 10⁻²³ m³ s⁻¹. These requirements apply to a 4 µm model at the chosen dimensionless groups. Their experimental values remain unknown. [All inversions](../results/Transport_targets.csv) include numerical movement and the extra supply coefficient where active. The full-cell verdict remains open. Absolute inventory at 900 s requires an independently measured usable density window and matched kinetic scales.
