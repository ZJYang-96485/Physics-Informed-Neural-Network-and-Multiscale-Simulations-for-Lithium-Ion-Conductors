# What the 2327 cathode relaxation test supports

**The 3D recovery template did not pass the predictive comparison.** On the 12 reserved pulses, its mean absolute error was 0.983 mV for the 2–120 s drop and 0.762 mV for the centered curve. The one-pole electrical circuit gave the smallest endpoint error (0.263 mV), and the two-pole circuit gave the smallest curve error (0.263 mV). Their respective advantages over one another were only 0.073 and 0.014 mV. Those differences are smaller than the paired timing and noise sensitivities. The principal failure was the transfer of recovery amplitude when the protocol returned to lower current.

## Scope and audit

One [Kuhn et al. NMC working electrode against lithium, 2327](https://zenodo.org/records/15537295) supplied all 36 interruptions. Positive extraction reverses the recorded charge-current sign. Within the rest, positive $D=U(2)-U(120)$ means that potential decreased. A positive signed error means the model overpredicted that drop. The curve score is the time-averaged absolute error from 2 to 120 s after centering each curve at its own 2 s value. Raw potential uses the last loaded measurement as an anchor and a predicted loaded-to-2 s voltage difference. See the [equations](METHODS.md) and [source and exposure audit](lineage.md).

The [plan](plan.md) specified three chronological stages. Training used pulses 1–18. Candidate forecasts for 19–36 were frozen before accessing selection rests 19–24. The selected predictions for 25–36 were frozen before final scoring. The [RC clock correction](CAUSAL_CORRECTION.md) preceded the fit and preserved the original code. The [training](results/predictions/receipt.json), [selection](results/selection/receipt.json) and [scoring](results/scores/receipt.json) receipts record the sequence. All four arms, three numerical histories and all 21 forecast variants were available. Separate replay confirmed endpoint and centered-curve scores for all 252 final pulse–model pairs. There are 12 final observations in one record. No inference treats pulses, simulation arms, placements or model variants as independent specimens.

[Selection](results/selection/selection.csv) averaged endpoint plus curve MAE across six families. Its four objectives were 0.514, 0.472, 1.477 and 1.449 mV for intercept alone, addition of current, addition of prior charge and addition of temperature, respectively. The shared regression retained the intercept and current only. All six selection pulses were near 1 mA. Neither the rest potential nor the related 2327 OCV curve informed same-pulse forecasts. This is retrospective transfer within a previously examined record. A separate conditional history replay and any related OCV sensitivity cannot improve this ranking.

## Where the comparison changes

The [forcing](results/predictions/forcing.csv) and [observation](results/scores/features.csv) tables show that nominally repeated protocols sampled very different positions in the charge history. Duration runs from the first sustained extraction sample to the first zero-current sample. The initial opposite-sign transient was retained in the current integral.

| Pulses | Role | Current (mA) | Duration (s) | Prior extracted charge (mAh) | Mean measured drop (mV) |
|---|---|---:|---:|---:|---:|
| 1–10 | Fit | 0.50 | 804 | 0–1.005 | 3.185 |
| 11–18 | Fit | 1.00 | 2010 | 1.117–5.026 | 3.313 |
| 19–24 | Selection | 1.00 | 2010 | 5.584–8.376 | 3.401 |
| 25–26 | Final | 1.00 | 2010 | 8.935–9.493 | 3.337 |
| 27–36 | Final | 0.50 | 804 | 10.052–11.057 | 1.983 |

Every final pulse lay [outside the development range for prior charge](results/predictions/extrapolation.csv). The measured final currents and pre-stop temperatures (25.764–25.788 °C) were inside their development ranges. The selected model cannot represent a changing response at fixed current. At 0.50 mA the measured mean dropped from 3.185 mV early to 1.983 mV late. The 3D model predicted 3.143 mV throughout the late low-current block and overpredicted all ten drops. Its largest errors occurred on pulses 27–30, about +1.427 mV each. Current, pulse duration and cumulative history changed together, so this cannot identify a causal current effect or a material diffusivity.

In the next table each pair gives endpoint MAE / centered-curve MAE in mV. The two ways of partitioning the [final scores](results/scores/summary.csv) overlap.

| Pulses | Flat 3D | One-pole circuit | Two-pole circuit | Empirical curve |
|---|---:|---:|---:|---:|
| 25–36 | 0.983 / 0.762 | 0.263 / 0.277 | 0.336 / 0.263 | 1.020 / 0.747 |
| 25–30 | 0.984 / 0.770 | 0.227 / 0.365 | 0.417 / 0.346 | 1.013 / 0.748 |
| 31–36 | 0.982 / 0.755 | 0.298 / 0.189 | 0.254 / 0.180 | 1.026 / 0.746 |
| 25–26 | 0.098 / 0.126 | 0.388 / 0.593 | 0.674 / 0.561 | 0.095 / 0.079 |
| 27–36 | 1.160 / 0.890 | 0.238 / 0.214 | 0.268 / 0.203 | 1.204 / 0.880 |

The favorable 3D comparison with the circuits on 25–26 covers just two pulses and fails the sensitivity thresholds for that pair. Empirical regression also gave smaller errors there. On all 12, the flat 3D mean drop was 3.159 mV against 2.209 mV measured. Signed endpoint biases were +0.950 mV for 3D, −0.036 mV for the one-pole circuit and +0.131 mV for the two-pole circuit.

## Shape, scale and physical interpretation

The direct 3D forecast here transfers a normalized shape from a 240 s synthetic extraction, then learns its voltage amplitude from development data. It does not reproduce the 804 or 2010 s electrode protocol directly. In the flat simulation, the 2–120 s decrease of bulk-minus-surface lag ranged from 309.9 to 523.8 mol m⁻³ across four D48 configurations. Normalization removes that amplitude. The 4 µm parent has wet-area-equivalent radii of 1.951 µm with blocked walls and 1.625 µm with open walls. Its volume-equivalent radius is 2.265 µm. With the assigned diffusivity of $4\times10^{-15}$ m²/s, the corresponding first decaying spherical modes are 47.1, 32.7 and 63.5 s. These radii describe synthetic controls. The electrode's particle dimensions were not identified.

The [development circuit sweep](results/predictions/electrical.csv) selected 30 s at 4.070 Ω for one pole and 30 and 100 s at 2.771 and 2.174 Ω for two poles. These are effective coefficients of the relaxation signal. They combine possible solid, interfacial, electrolyte and reference effects. The circuit predictions retain the current-derived state and fitted resistance scale. The normalized electrical rows below replace that scale with the same regression used for the particle templates.

| Template | Projected amplitude endpoint MAE (mV) | Projected amplitude curve MAE (mV) | Common endpoint curve MAE (mV) |
|---|---:|---:|---:|
| One-pole shape | 0.856 | 0.760 | 0.932 |
| Two-pole shape | 1.009 | 0.727 | 0.736 |
| Area sphere | 0.810 | 0.800 | 1.029 |
| Volume sphere | 0.914 | 0.776 | 0.882 |
| Flat 3D | 0.983 | 0.762 | 0.793 |

With common predicted endpoints, all five shapes have endpoint MAE 1.020 mV. This isolates relative shape at the same forecast amplitude. The 3D curve improves on both spheres in that comparison, while the two-pole shape still has smaller curve error. As a descriptive check after scoring, the [measured mean drop by 30 s](results/scores/knots.csv) was 1.128 mV, 51.1% of the mean final drop. The flat 3D, area and volume templates had reached 56.9%, 68.8% and 61.1% by that clock. The 3D shape recovers more slowly than these spheres. That ordering alone cannot resolve microstructure in these data. Changing the synthetic 3D drive to matched-end gave 0.971 / 0.767 mV and ramp gave 1.276 / 0.701 mV. Both were prespecified sensitivities.

## Voltage level and uncertainty

The first archival interruption had a 4.005 mV loaded-to-rest jump, a 7.437 mV first-rest-to-120 s decrease and a 4.386 mV 2–120 s drop. The earlier 0.032 mV scalar refers to the second of these clocks. Across the final 12, the corresponding measured means were 2.415, 2.447 and 2.209 mV. The last loaded and first rest samples were separated by 0.122–0.126 s. The measured jump includes unresolved rapid processes during that interval.

The 3D and circuit forecasts shared jump and loaded-to-2 s regressions. Their MAEs for those terms were 1.031 and 2.054 mV. For 3D, the mean loaded-to-2 s error (+2.009 mV) and centered curve bias (+0.754 mV) sum to a raw potential bias of −2.764 mV after reversing the sign. Raw potential MAE was 2.789 mV for 3D, 2.149 and 2.131 mV for the one- and two-pole circuits, 1.415 mV for persistence and 1.341 mV for zero subsequent recovery. The latter benefits from cancellation of the early offset and missed relaxation. Its endpoint MAE was 2.209 mV. A raw voltage ranking alone would hide this failure.

[Paired comparisons](results/scores/paired.csv) required improvement beyond 0.126 mV at the endpoint and 0.158 mV on the curve, plus 0.202 mV of [direct numerical sensitivity](results/predictions/numerical_spread.csv) on the curve. The resulting curve threshold was 0.360 mV. **Only the zero-recovery control cleared both comparisons in favor of 3D.** Against persistence its gains were 0.241 and 0.114 mV. Against the empirical model it gained 0.037 mV at the endpoint and lost 0.016 mV on the curve.

These are sensitivity checks. Numerical propagation varies the normalized template at fixed estimated amplitude and does not include refitting or specimen uncertainty. The robust noise estimate was zero on 11 of 12 final pulses and 0.200 mV on pulse 25. The median late slope was zero on all 12, so the registered drift adjustment left scores unchanged. Repeated voltage levels can conceal small drift and noise. Potential still fell another 1.732 mV on average from 120 s to the end of the rest. Neither a zero late slope nor a nearly flat segment establishes equilibrium.

**Recommended claim.** In one retrospectively scored NMC record, simple current-driven circuits gave the lowest recovery errors. The simulated 3D shape reproduced some of the slower early response, but its learned amplitude failed after the protocol changed. A new test should vary current and pulse duration independently at matched charge history on separately identified electrodes and retain the electrical controls. No particle assignment, grain-boundary mechanism or experimental validation of local lithium flux follows from these voltages.
