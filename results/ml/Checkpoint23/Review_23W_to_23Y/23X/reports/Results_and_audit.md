# Checkpoint 23X numerical and experimental results

The report distinguishes shifts between cells, recombinations of measured orientations, and numerical perturbations of the same particles. All counts below retain the original denominators. The numerical perturbations and optical frames do not add specimens.

## 1  What transferred between cells?

Full and in-span scores below use a common eligible set within each comparison. Error and width are in dex. The factor is the geometric mean absolute error factor. A hit means a GP interval covered the observed value. Scores were rebuilt directly from the frozen per-pulse comparison.

| Arm | Branch | Span | Model | n | MAE | RMSE | Bias | Factor | Within 2× | 90% hits | Width |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pilot | charge | all | median | 35 | 0.15211 | 0.19569 | 0.10315 | 1.41943 | 30 | – | – |
| pilot | charge | all | linear_interp | 35 | 0.13563 | 0.16817 | 0.11384 | 1.36656 | 33 | – | – |
| pilot | charge | all | ridge | 35 | 0.16647 | 0.23200 | 0.14523 | 1.46713 | 28 | – | – |
| pilot | charge | all | GP | 35 | 0.13114 | 0.15784 | 0.11166 | 1.35252 | 33 | 26/35 | 0.3207 |
| pilot | charge | inside | median | 34 | 0.15193 | 0.19668 | 0.10153 | 1.41883 | 29 | – | – |
| pilot | charge | inside | linear_interp | 34 | 0.13843 | 0.17048 | 0.11599 | 1.37539 | 32 | – | – |
| pilot | charge | inside | ridge | 34 | 0.16784 | 0.23448 | 0.14597 | 1.47176 | 27 | – | – |
| pilot | charge | inside | GP | 34 | 0.13279 | 0.15962 | 0.11273 | 1.35764 | 32 | 25/34 | 0.3189 |
| pilot | discharge | all | median | 31 | 0.12484 | 0.15136 | 0.02731 | 1.33302 | 29 | – | – |
| pilot | discharge | all | linear_interp | 31 | 0.16493 | 0.21641 | 0.06186 | 1.46194 | 29 | – | – |
| pilot | discharge | all | ridge | 31 | 0.12788 | 0.16852 | 0.07338 | 1.34239 | 28 | – | – |
| pilot | discharge | all | GP | 31 | 0.15407 | 0.20196 | 0.05936 | 1.42584 | 29 | 19/31 | 0.3223 |
| pilot | discharge | inside | median | 30 | 0.12080 | 0.14716 | 0.02002 | 1.32069 | 28 | – | – |
| pilot | discharge | inside | linear_interp | 30 | 0.14522 | 0.17129 | 0.03872 | 1.39709 | 29 | – | – |
| pilot | discharge | inside | ridge | 30 | 0.11982 | 0.15744 | 0.06350 | 1.31770 | 28 | – | – |
| pilot | discharge | inside | GP | 30 | 0.13505 | 0.15700 | 0.03719 | 1.36476 | 29 | 19/30 | 0.3192 |
| raw | charge | all | median | 35 | 0.14633 | 0.18750 | 0.08661 | 1.40066 | 30 | – | – |
| raw | charge | all | linear_interp | 35 | 0.12113 | 0.16096 | 0.10456 | 1.32168 | 33 | – | – |
| raw | charge | all | ridge | 35 | 0.15448 | 0.20587 | 0.11319 | 1.42717 | 30 | – | – |
| raw | charge | all | GP | 35 | 0.12114 | 0.15225 | 0.10436 | 1.32171 | 33 | 25/35 | 0.3090 |
| raw | charge | inside | median | 34 | 0.14647 | 0.18868 | 0.08499 | 1.40109 | 29 | – | – |
| raw | charge | inside | linear_interp | 34 | 0.12355 | 0.16318 | 0.10650 | 1.32908 | 32 | – | – |
| raw | charge | inside | ridge | 34 | 0.15522 | 0.20770 | 0.11272 | 1.42962 | 29 | – | – |
| raw | charge | inside | GP | 34 | 0.12350 | 0.15432 | 0.10623 | 1.32893 | 32 | 24/34 | 0.3073 |
| raw | discharge | all | median | 31 | 0.12255 | 0.14926 | 0.01077 | 1.32601 | 31 | – | – |
| raw | discharge | all | linear_interp | 31 | 0.15911 | 0.21531 | 0.05418 | 1.44248 | 29 | – | – |
| raw | discharge | all | ridge | 31 | 0.12169 | 0.15349 | 0.03929 | 1.32339 | 29 | – | – |
| raw | discharge | all | GP | 31 | 0.15178 | 0.19927 | 0.05262 | 1.41835 | 29 | 19/31 | 0.3112 |
| raw | discharge | inside | median | 30 | 0.11899 | 0.14584 | 0.00349 | 1.31519 | 30 | – | – |
| raw | discharge | inside | linear_interp | 30 | 0.13943 | 0.17082 | 0.03100 | 1.37858 | 29 | – | – |
| raw | discharge | inside | ridge | 30 | 0.11588 | 0.14638 | 0.03074 | 1.30582 | 28 | – | – |
| raw | discharge | inside | GP | 30 | 0.13321 | 0.15578 | 0.03074 | 1.35896 | 29 | 19/30 | 0.3079 |

For Cell 1, 64 charge and 58 discharge pulses qualified before the voltage cut. One charge had no preceding OCP. For Cell 2, 63 charge and 58 discharge pulses qualified before that cut. The protocol excluded two charge blocks and one discharge block including the missing initial OCP. The window retained 35 charges and 31 discharges in each cell. data/Pulse_counts.csv and the full ledgers retain the exclusions and other cycles.

Every retained Fig. 5 GITT marker matched a raw pulse within 1.61 mV and 0.00666 dex. Four further charge and two discharge symbols missed the 0.60 raster-contrast cut. Four more charges have no distinct matched symbol. Their cause is unresolved. No attempt was made to fabricate missing markers. The supplied retrospective pilot reported about 0.153 and 0.158 dex for ridge and GP on 29 Cell 1 discharges with 20 hits. That is a different test from Cell 2.

The raw-trained GP was closer than interpolation on 16 of 35 charge pulses. Its mean disadvantage was 0.00000967 dex. Deleting one pulse from score aggregation moves this difference between −0.00230 and +0.00196 dex. The ordering reverses in the 34-point training span. The largest charge GP miss was C2R053 at 4.129 V (+0.351 dex). The largest discharge miss was C2R066 at 4.267 V (+0.709 dex), above the raw training maximum of 4.257 V. Its pulse-line R² was 0.993. A good pulse regression therefore did not prevent an extrapolation error. Restricting the analysis to 30 in-span discharges still favors ridge over GP. Retain simple baselines, and validate branch and voltage effects in additional cells before tuning.

## 2  Startup failure and numerical recovery

The original 36 of 36 failed again. 5 would pass a cell-only lower-bound check. Worst original wall minimum -0.012578. The maximum difference in bound excursion from 23W was 1.08e-16. The maximum old peak difference was 3.77e-15.

The first step for reserve seed 30000 had trace minima of −0.010795, −0.002347 and −0.005606 for V9430, V9548 and U12. The corresponding halved-step minima were −0.017369, −0.005688 and −0.009601. All three first systems had positive off-diagonal entries. The offending values were present in the solve before reconstructing flux. Step doubling could conceal the defect and was not adopted as a fix. The full location tables in runs/*_fail.csv give the face normal, cell, position, interface and exterior flags, distances to surface features and all six outward currents. Distances use units of L. The first prototype modified 47.6% of U12 on this step. Restricting ring expansion to still-offending neighborhoods reduced this to 2.69%.

After freezing the local correction, all 13,903 time levels passed in the 36 historical cases. 25 required one corrected step and 11 required two. The largest active fraction was 12.15% of a step. No primary case invoked a global correction. The lowest recorded cell, trace and wall were 8.49e-09, 1.23e-09 and 1.23e-09. Worst normalized step and cumulative inventory errors were 9.38e-15 and 3.69e-13. The largest local residual was 1.57e-11, modified-law residual 2.27e-14 and original-law defect 0.691. The latter is large. The peak and time-to-80% changes from the failed original trajectories were at most 9.35e-06 and 1.49e-05. These are diagnostics, not grounds for admitting the failed histories.

Robin slab and closed cosine errors at the finest analytical level were 0.00236 and 0.000739 in concentration, decreasing over all three levels. The normal jump checks include zero resistance and β = 100. A cyclic rotation permuted geometry, tensors and the driven axis together. The inclined affine check uses a co-rotated mesh frame with an independently assembled tetrahedral reference, so it does not test a curved interface or an arbitrary cut through a voxel. See data/Analytical.csv and data/Tetrahedra.csv.

All 80 steady controls passed at 16³ to 32³. The largest conductance difference from 23W was below 5.5 × 10⁻¹⁴. The 36 reserve directional comparisons use 32³ to 64³. The earlier 9/12 count compares V9430 with V9548 in G. The 6/12 count compares V9548 with U12 in G. None of the corresponding original peak comparisons was eligible. A common seed paired different frame sets. Only the four fresh tests share the same nine frame identities. The difference in volume weights has total variation 0.0848 for the two nine-grain designs and 0.0805 for V9548 versus U12.

### Qualification counts by refinement path

| Path | β | Cohort | Completed | Scalar | Fields | Regions |
| --- | --- | --- | --- | --- | --- | --- |
| bridge | 0.06 | fresh | 12 | 12 | 12 | 12 |
| bridge | 0.06 | nominal | 3 | 3 | 3 | 3 |
| bridge | 0.06 | reserve | 7 | 7 | 7 | 7 |
| fine | 0.06 | fresh | 12 | 12 | 12 | 12 |
| fine | 0.06 | nominal | 3 | 3 | 3 | 3 |
| fine | 0.06 | reserve | 7 | 7 | 7 | 7 |
| historical_path | 0.06 | fresh | 12 | 12 | 12 | 12 |
| historical_path | 0.06 | nominal | 3 | 3 | 3 | 3 |
| historical_path | 0.06 | reserve | 36 | 36 | 36 | 36 |
| primary | 0.02 | fresh | 12 | 12 | 12 | 12 |
| primary | 0.02 | nominal | 3 | 3 | 3 | 3 |
| primary | 0.06 | fresh | 12 | 12 | 12 | 12 |
| primary | 0.06 | nominal | 3 | 3 | 3 | 3 |
| primary | 0.06 | reserve | 36 | 36 | 36 | 36 |
| primary | 0.18 | fresh | 12 | 12 | 12 | 12 |
| primary | 0.18 | nominal | 3 | 3 | 3 | 3 |

Primary comparisons, both states combined, had maximum relative changes of 0.671% in c and 2.397% in J. Minimum hot and cold decile overlaps were 0.923 and 0.943. Maximum hot-region magnitude change was 1.259%. See data/field_changes.csv for every state and transition.

Fine comparisons, both states combined, had maximum relative changes of 0.524% in c and 2.182% in J. Minimum hot and cold decile overlaps were 0.926 and 0.954. Maximum hot-region magnitude change was 0.619%. See data/field_changes.csv for every state and transition.

## 3  Which designs advance?

The 23V and 23W nominal entries agree within 5 × 10⁻¹³ in peak spread and time to 80%. Checkpoint 23W has local stage timestamps. Its HighRes series shares the nominal case and earlier stages with its own Nominal workflow. The original 23V values serve as a numerical cross-check, not new samples. The historical 24³/0.0025 → 32³/0.0025 → 32³/0.00125 path gives nominal gaps 0.001860, 0.001834 and 0.001818. Total paired movement is 0.0000419 compared with 0.0026205 summed across the two trajectories. Reversing the refinement order changes the latter to 0.002638.

At 48³, the nominal positive spread gap of 0.001791 passes the last-change diagnostic of 0.001692. It did not clear at 32³. The post-primary check independently assembled the diagonal two-point finite-volume graph for V9548 and U12. Serial half-cell resistances combine on ordinary faces. At each contact the half jump resistance leads to one common sheet node. Accessible faces use the series combination of half-cell and exchange resistances. This check shares face indexing and the sparse linear algebra backend. It cannot validate oblique tensor transport.

The 64³ check gives 0.000625-step gap 0.0017857 and 0.0003125-step gap 0.0017813. The combined movement of both designs is 0.0007034 versus 0.0000092 for the gap. Decision on the nominal pair is positive. The independent same-grid comparison, time changes and 48³ to 64³ vector changes are in data/FV_changes.csv.

### Baseline decisions

G uses V9430 minus V9548. Peak spread uses V9548 minus U12. R seeds are not texture matched. The final column uses the last tested movement and guards against sign changes. The full path ledger retains any earlier abstention. Counts below combine no repeated numerical levels.

| Seed | Metric | Last gap | Allowance | Decision |
| --- | --- | --- | --- | --- |
| -1 | G | +0.014604 | 0.009819 | positive |
| -1 | peak_sd | +0.001791 | 0.001692 | positive |
| 30000 | G | -0.130128 | 0.006949 | negative |
| 30000 | peak_sd | -0.015086 | 0.000795 | negative |
| 30001 | G | -0.029883 | 0.007431 | negative |
| 30001 | peak_sd | -0.019994 | 0.000801 | negative |
| 30002 | G | -0.095923 | 0.006320 | negative |
| 30002 | peak_sd | -0.002125 | 0.000778 | negative |
| 30003 | G | +0.113654 | 0.006534 | positive |
| 30003 | peak_sd | -0.017536 | 0.001486 | negative |
| 30004 | G | +0.109708 | 0.005115 | positive |
| 30004 | peak_sd | +0.002938 | 0.001538 | positive |
| 30005 | G | +0.089594 | 0.006569 | positive |
| 30005 | peak_sd | -0.005279 | 0.001550 | negative |
| 30006 | G | +0.096272 | 0.007638 | positive |
| 30006 | peak_sd | -0.005251 | 0.001515 | negative |
| 30007 | G | +0.063898 | 0.006204 | positive |
| 30007 | peak_sd | -0.007661 | 0.001488 | negative |
| 30008 | G | +0.109063 | 0.005563 | positive |
| 30008 | peak_sd | -0.004825 | 0.001502 | negative |
| 30009 | G | +0.114549 | 0.006143 | positive |
| 30009 | peak_sd | +0.018560 | 0.001577 | positive |
| 30010 | G | +0.111255 | 0.006270 | positive |
| 30010 | peak_sd | +0.014868 | 0.001515 | positive |
| 30011 | G | +0.091385 | 0.007109 | positive |
| 30011 | peak_sd | +0.026952 | 0.001586 | positive |
| 230810 | G | -0.052586 | 0.005315 | negative |
| 230810 | peak_sd | -0.002032 | 0.000743 | negative |
| 230811 | G | +0.077575 | 0.006281 | positive |
| 230811 | peak_sd | -0.015104 | 0.000761 | negative |
| 230812 | G | +0.022355 | 0.006568 | positive |
| 230812 | peak_sd | -0.019818 | 0.000760 | negative |
| 230813 | G | +0.065853 | 0.005760 | positive |
| 230813 | peak_sd | +0.000045 | 0.000731 | unresolved |

### Uptake at matched filling

| Seed | Design | Peak spread | t*80 | Spread at 80% | Solid | Closed pore | Inaccessible |
| --- | --- | --- | --- | --- | --- | --- | --- |
| -1 | 9430 | 0.119377 | 0.303783 | 0.050329 | 0.791016 | 0.005859 | 0.000000 |
| -1 | 9548 | 0.112781 | 0.302928 | 0.043457 | 0.794922 | 0.001953 | 0.000000 |
| -1 | 12 | 0.110990 | 0.301701 | 0.041403 | 0.796875 | 0.000000 | 0.000000 |
| 230810 | 9430 | 0.120368 | 0.305171 | 0.044173 | 0.791016 | 0.005859 | 0.000000 |
| 230810 | 9548 | 0.116357 | 0.301245 | 0.041312 | 0.794922 | 0.001953 | 0.000000 |
| 230810 | 12 | 0.118389 | 0.302805 | 0.044825 | 0.796875 | 0.000000 | 0.000000 |
| 230811 | 9430 | 0.123036 | 0.306736 | 0.045550 | 0.791016 | 0.005859 | 0.000000 |
| 230811 | 9548 | 0.113555 | 0.298294 | 0.040635 | 0.794922 | 0.001953 | 0.000000 |
| 230811 | 12 | 0.128659 | 0.316014 | 0.049370 | 0.796875 | 0.000000 | 0.000000 |
| 230812 | 9430 | 0.113170 | 0.297696 | 0.040865 | 0.791016 | 0.005859 | 0.000000 |
| 230812 | 9548 | 0.106427 | 0.291673 | 0.038351 | 0.794922 | 0.001953 | 0.000000 |
| 230812 | 12 | 0.126245 | 0.314440 | 0.047948 | 0.796875 | 0.000000 | 0.000000 |
| 230813 | 9430 | 0.111132 | 0.294314 | 0.040763 | 0.791016 | 0.005859 | 0.000000 |
| 230813 | 9548 | 0.118254 | 0.303271 | 0.043709 | 0.794922 | 0.001953 | 0.000000 |
| 230813 | 12 | 0.118209 | 0.303770 | 0.043135 | 0.796875 | 0.000000 | 0.000000 |

The reported 48³ values share a common grid. A closed pore is an insulated void. Zero inaccessible solid does not imply zero porosity. The primary reserve table in data/qualification.csv carries the corresponding quantities for every original case.

### Sensitivity and worst shortfall

For the four fresh draws, V9430 wins 3/4 over V9548 at each β. In the primary V9548 versus U12 spread comparison, the number favoring V9548 rises from 2/4 through 3/4 to 4/4 for β = 0.02, 0.06 and 0.18. The remaining comparisons are unresolved. The nominal through-flow decision is unresolved at low resistance. When all grains share a slow z or slow x axis, V9430 wins both directional checks. Neither common-tensor control resolves uniformity. Orientation assignment and geometry interact.

| Metric | Design | Scenarios | Worst regret | After allowance | Upper diagnostic | Clear wins |
| --- | --- | --- | --- | --- | --- | --- |
| G | 12 | 12 | 0.072144 | 0.066766 | 0.077522 | 0 |
| G | 9430 | 12 | 0.058557 | 0.053003 | 0.064111 | 9 |
| G | 9548 | 12 | 0.079809 | 0.073802 | 0.085816 | 3 |
| peak_sd | 12 | 12 | 0.023137 | 0.021678 | 0.024596 | 0 |
| peak_sd | 9430 | 12 | 0.011122 | 0.009679 | 0.012565 | 3 |
| peak_sd | 9548 | 12 | 0.007456 | 0.006017 | 0.008895 | 8 |

The smallest worst-case shortfalls in this finite comparison favor V9430 for through-flow and V9548 for uniformity. The same choices minimize the upper diagnostics. A user who knows the nominal grain frames can instead consider U12 for spread. A new specimen requires a new orientation and resistance check.

### Refinement cost

Checkpoint 23W Policy_Summary.csv at budget index 4 reports maximum-G families recovered in 4/4 pools by the coarse leader and 0/4 by the GP. The new test asks a different question about spread decisions. The direct and numerically stable GP policies chose the same pair. The original underflow tie is separately billed. The empirical proposal count is too small for policy ranking.

| Seed | Use | Before | After | Gap before | Gap after | CPU s |
| --- | --- | --- | --- | --- | --- | --- |
| 30001 | Rounding tie | negative | negative | -0.020083 | -0.019994 | 1162.02 |
| 30002 | Shared choice | negative | negative | -0.002198 | -0.002125 | 1174.75 |

## 4  What remains unidentified?

An independent particle shows decay of core-minus-rim contrast after the observed interruption. This is a separate Ni-rich composition and a surface-weighted optical measurement. It constrains qualitative time ordering. Neither this signal nor the voltage-conditioned cell test supplies a registered 3D field label. The sensitivity experiment shows that even the same bulk inventory can be consistent with different combinations of exchange, sheet, anisotropy and normal resistance. See Methods_and_evidence.md for the governing equations, data credits and experimental design.

The next decisive experiment is a registered geometry and concentration-time series on independent NMC811 particles, with a separate measurement of the two incident currents and paired wall activities at a known boundary. Do not map these particle times to a full cell, a processing prescription or a lifetime claim.
