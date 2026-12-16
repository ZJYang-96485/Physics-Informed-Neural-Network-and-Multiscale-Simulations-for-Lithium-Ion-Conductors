# Which particle should the team test?

**Pursue the full-depth 0.25 µm opening as a controlled experiment with intact and sealed twins.** Confirm electrolyte contact before interpreting any time advantage. Retain intact if directional conductance, capacity or uncertain access governs. Preserve the wide control for studying uniformity. X01 is a credible shallower alternative when conductance retention is prioritized within new designs. The evidence does not justify filling five recommendation slots.

## What was held fixed

The active material is an idealized NMC811-like solid. A 4 µm axial body has nine grains, the same centers in each matched block and slow axes along y for three grains and z for six. The 90° test rotates the full lattice about laboratory y, leaving geometry fixed. The 45° cases require off-diagonal diffusion. This is a texture sensitivity, without fabrication assurance. The [grain database](../results/grain_dimensions.csv) gives a held median volume-equivalent diameter of 2.10 µm, range 1.36–3.12 µm. Median bounding spans are 3.96, 2.13 and 1.96 µm. Grains share a parent.

Slots run for 3 µm along x, are centered across z and penetrate from positive y. Full nominal depth is 2.19 µm. Half depth is 1.095 µm, three quarters 1.6425 µm. Each mesh resolves the same continuous surfaces anew. The body remains connected. One P06 grain separates across the wide cut at 96³. This microstructural disruption is a possible design cost. Cutting thin openings at aspect ratio 8.76, preserving crystal texture and maintaining connected liquid in them have not been demonstrated. The orientation sequence is idealized and the aperture is a prescribed mask. No specific synthesis route follows from the optimization.

## Four options worth distinguishing

Each entry uses the base orientation, full contact, β = 0.06 and the same effective driving potential. The 96³ numbers are means of matched ratios for P03–06. Columns t, g and q normalize arrival time, axial conductance and usable solid by the base intact reference. Forecast columns use the frozen GP acquisition arm and model. The final columns are changes in dimensionless concentration SD.

| Role and aperture | Depth | Predicted t / g | Verified t / g | q | Peak change | Late change |
|---|---:|---:|---:|---:|---:|---:|
| Robust reference, intact | 0 | 1 / 1 | 1 / 1 | 1 | 0 | 0 |
| Speed candidate, 0.25 µm | 100% | 0.8692 / 0.9595 | 0.8689 / 0.9613 | 0.9671 | −0.0128 | −0.0098 |
| New directional option X01, 0.25 µm | 50% | 0.9492 / 0.9798 | 0.9452 / 0.9803 | 0.9832 | +0.0010 | −0.0013 |
| Uniformity control, 0.50 µm | 100% | 0.9131 / 0.9192 | 0.9153 / 0.9199 | 0.9346 | −0.0140 | −0.0153 |

1. **Intact** maximizes worst-case axial conductance over the checked feasible alternatives. It also meets the three-state stress request by identity. This is the default if exchange is unknown. It is slower under the specified full-access bath.
2. **Full-depth narrow** saves 12.84–13.54% of intact extraction time. Even the worst time upper bound is 0.8952 or less. Minimum conductance lower bound is 0.9520 or higher. All four pass 10% saving and 95% retention of both g and q. At a 96% common retention floor none passes with the same bounds. These are illustrative thresholds, independent of the 900 s goal. At fixed intact time the observed fine times allow 14.73–15.66% growth in narrow time before tying. This margin is in time units relative to the candidate and cannot be translated into lost wet fraction.
3. **X01** meets the directional request on four held parents when all anchors are excluded. It loses to intact in the full pool. The nominal time advantage comes with a small mean peak-spread increase, including adverse point changes on P03 and P06. It misses the speed request on every parent. X04, the three-quarter-depth exploratory alternative, averages 9.44% saving with t upper bounds of 0.929–0.935. It remains unresolved against a 10% requirement.
4. **Wide** gives the lowest mean late SD of the three anchors. It is slower than narrow on every paired access test at base orientation and loses too much active solid for the illustrative 95% capacity floor. Its smaller late spread merits study if uniformity becomes the binding objective. Do not rank it first on its own smaller inventory.

The narrow and wide controls each need 82.72% and 85.59% of their own usable range to remove 80% of the intact amount. Under equal loading they would require 1.0340 and 1.0699 times as many particles. At constant packing fraction that multiplies required particle-envelope volume or coating thickness by the same factors. The added openings also require electrolyte. At fixed electrode thickness this would consume other pore, binder or conductor volume. No compensating packing, electronic or cell calculation has been validated.

## Why contact controls the result

Mean differences below are percentages of matched intact time, with positive numbers denoting faster extraction. The count is the number of resolved faster / slower / open cases out of four. Open includes sign reversals across numerical levels.

| Mode | Narrow saving | Counts | Wide saving | Counts |
|---|---:|---|---:|---|
| Full | 13.11% | 4 / 0 / 0 | 8.47% | 4 / 0 / 0 |
| Finite supply | 9.55% | 4 / 0 / 0 | 5.79% | 4 / 0 / 0 |
| Whole wall at quarter rate | 0.83% | 0 / 0 / 4 | −5.91% | 0 / 4 / 0 |
| Connected entrance | −2.51% | 0 / 2 / 2 | −9.78% | 0 / 4 / 0 |
| Connected tip path | −0.29% | 0 / 0 / 4 | −7.44% | 0 / 4 / 0 |
| Sealed, same cut | −6.21% | 0 / 4 / 0 | −14.19% | 0 / 4 / 0 |

The sealed controls lose active material without gaining an electrolyte pathway. Under full exchange, the internal wall carries 15.35% of cumulative narrow removal. Finite supply reduces this to 12.60%. At equal integrated wall strength, weak, entrance and deep scenarios transfer 5.49%, 3.75% and 4.65% through the slot. The field and wall position affect how much local driving potential remains. These point differences do not resolve the time ranking of all three partial modes. [Paired contrasts](../results/pairs.csv) and [wall integrals](../results/wall_ledger.csv) give the full data.

The nominal narrow H/G setting of one becomes 1.008 on the 96³ grid and 0.557 for wide with the same liquid coefficient. Supply was a scenario, without a supported pore conductivity calibration. On both development parents the fine signs change between relative rates 0.125 and 0.25 for narrow, and 0.50 and 0.625 for wide. After decision screening the closest tested opposite resolved signs span sealed to 0.375 and 0.375 to 0.75 respectively. No interpolation or universal threshold is justified. [Rate samples](../results/access_boundaries.csv) and [brackets](../results/sign_brackets.csv) include unresolved points and the coarser results.

With a 90° rotation, full narrow and wide save 14.23% and 9.38% against their own rotated intact. However, rotation lowers mean intact axial G* by 62.72% against the base reference. A design such as X06 appears fast while retaining only 36.08% of base conductance. A model trained on one orientation needs a separate texture transfer test.

## Decision quality and scope

[Locked proposals](../results/Frozen_shortlist.csv) were chosen on P01–02 only. [Per-parent comparisons](../results/Inverse_verification.csv) include forecast versus measured numerical violations, loss and candidate coverage. The original 15 choices include three controls and 12 opening–orientation combinations. Eight aligned new geometries have full held fine tests. Four mixed candidates lack a qualified transient verification. Thus regret refers to the best evaluated feasible result. [Pareto comparisons](../results/pareto.csv) keep time, conductance, capacity and peak heterogeneity separate. Absence of a strict dominator under wide numerical bounds is not proof of optimality.

For the main arm both physics and GP selected intact for directional and stress objectives across the full pool, and X01 for directional in the new-only pool. Each accepted selection met its respective constraints in all four parents. Both abstained on speed in both pools and on stress among new designs. Ridge also abstained on the restricted directional search. Speed abstention avoided a false positive but missed the verified narrow control. The random directional choices X09 and X03 met the permissive directional constraints with much lower axial conductance. Random speed and stress draws failed. This is one random draw per pool. [All policy scores](../results/policy_score.csv), [cost by policy](../results/policy_costs.csv) and [retention sweep](../results/retention.csv) show why the evidence supports neither a superior GP decision rule nor a manufactured recommendation. The figures and tables preserve the five-design goal without assigning five validated designs.
